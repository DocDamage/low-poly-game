"""Build a self-contained field guide from New Avalon world data. Requires Pillow.

Run python tools/expedition_atlas.py from the game directory, or pass
an alternate input .world.json and output .html as positional arguments.
"""

import argparse
import base64
import io
import json
import math
import re
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

from PIL import Image


def number(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if abs(x) > .00005 else "0"


def point(x, z):
    return f"{number(x)} {number(z)}"


def boundary(image):
    """Trace water-cell edges, including inland islands. Coordinates in mask pixels."""
    # Row and column runs avoid tracing every interior cell of open water.
    edges = defaultdict(set)
    for vertical, bitmap in [(True, image), (False, image.transpose(Image.Transpose.TRANSPOSE))]:
        w, h = bitmap.size
        lines = bitmap.tobytes()
        for i in range(h):
            row = lines[w*i:w*(i+1)]
            for run in re.finditer(b"\xff+", row):
                for j, start in [(run.start(), True), (run.end(), False)]:
                    a, b = ((j, i), (j, i+1)) if vertical else ((i, j), (i+1, j))
                    if start == vertical:
                        a, b = b, a
                    edges[a].add(b)

    out = []
    while edges:
        first = p = next(iter(edges))
        points = [p]
        while True:
            nxt = edges[p].pop()
            if not edges[p]:
                del edges[p]
            if nxt == first:
                break
            if len(points) > 1 and (points[-2][0] == nxt[0] or points[-2][1] == nxt[1]):
                points.pop()
            points.append(nxt)
            p = nxt
        out.append("M%d %d" % first)
        for (x, z), (u, v) in pairwise(points):
            out.append(f"H{u}" if z == v else f"V{v}")
        out.append("Z")
    return "".join(out)


def footprint(obj):
    """Project the rotated local asset bounds onto the X/Z plane."""
    x, _, z = obj["position"]
    w, _, h = [abs(a*b)/2 for a, b in zip(obj["asset"]["size"], obj["scale"])]
    angle = math.radians(obj["rotation_deg"][1])
    c, s = math.cos(angle), math.sin(angle)
    pts = [(x+a*c+b*s, z-a*s+b*c) for a, b in [(-w, -h), (w, -h), (w, h), (-w, h)]]
    if abs(c*s) < 1e-6:
        a, b = min(i for i, j in pts), min(j for i, j in pts)
        return f"M{point(a,b)}H{number(2*x-a)}V{number(2*z-b)}H{number(a)}Z"
    return "M" + "L".join(point(*p) for p in pts) + "Z"


def road(path):
    """Match the centerlines, widths and Bezier handles in avenues.gd."""
    pts = path["points"]
    kind = int(path["kind"])
    width = {1: 14, 2: 5}.get(kind, 7) + 3*path["bike"] + 4.4*path["parking"]
    if kind == 3:
        x, z = pts[0]
        r = max(12, min(math.dist(*pts), 150))
        pts = [(x+r*math.cos(i*math.tau/64), z+r*math.sin(i*math.tau/64)) for i in range(65)]
        return width, "M" + "L".join(point(*p) for p in pts) + "Z"
    if len(pts) == 2:
        return width, "M" + "L".join(point(*p) for p in pts)
    curve = ["M" + point(*pts[0])]
    for i, (a, b) in enumerate(pairwise(pts)):
        prev, nxt = pts[max(0, i-1)], pts[min(len(pts)-1, i+2)]
        left = [u+(v-w)/6 for u, v, w in zip(a, b, prev)]
        right = [v-(w-u)/6 for u, v, w in zip(a, b, nxt)]
        curve.append("C" + " ".join(point(*p) for p in (left, right, b)))
    return width, "".join(curve)


def sites(city):
    targets = city.get("expedition_sites", {})
    districts = city["district_centers"]
    items = []
    used = set()
    for name in ("West Rock", "East Rock", "Old Quarry"):
        if name in targets:
            items.append(dict(name=name, kind="cave", at=targets[name]))
            used.add(name)
    for deep in targets:
        if deep.endswith(" Deep"):
            name = deep.removesuffix(" Deep")
            shore = name if name.endswith(" Shore") else name + " Shore"
            items.append(dict(name=name, kind="dive", at=targets[shore], deep=targets[deep], shore=shore))
            used.update([shore, deep])
    for name in sorted(set(districts) | (set(targets)-used)):
        entry = dict(name=name, kind="town", at=(targets[name] if name in targets else districts[name]),
                     trip=name in targets)
        if name in districts and entry["at"] != districts[name]:
            entry["center"] = districts[name]
        items.append(entry)
    return items


def generate(world):
    w, h = world["world"]["size"]
    water = world["water"]
    bitmap = Image.open(io.BytesIO(base64.b64decode(water["mask"]))).convert("L")
    bitmap = bitmap.point(lambda v: 255 if v >= 128 else 0)
    span = water["span"]
    if (span, span) != (w, h):
        raise ValueError("Expected a square water mask matching world size.")
    coast = boundary(bitmap)
    wet_area = bitmap.histogram()[255]*span**2 / (bitmap.width*bitmap.height)
    layers = defaultdict(list)
    for obj in world["objects"]:
        layer = obj["layer"]
        if layer == "nature" and "Tree" in obj["asset"].get("name", ""):
            x, _, z = obj["position"]
            layers["trees"].append(f"M{point(x,z)}h0")
        elif layer in ("structure", "road") and "size" in obj["asset"]:
            group = "landmark" if obj["asset"]["id"].startswith("@site/Landmark/") else layer
            layers[group].append(footprint(obj))

    streets = defaultdict(list)
    for path in world["city"]["paths"]:
        width, line = road(path)
        streets[width].append(line)
    roads = "".join(f'<path stroke-width="{number(width)}" d="{"".join(lines)}"/>'
                    for width, lines in sorted(streets.items()))
    data = dict(width=w, height=h, waterArea=wet_area, sites=sites(world["city"]),
                footprints=len(layers["landmark"])+len(layers["structure"]),
                paths=len(world["city"]["paths"]))
    render = dict(
        data=json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c"),
        bounds=point(-w/2, -h/2) + " " + point(w, h),
        coast=coast, coastScale=f"translate({point(-span/2,-span/2)}) scale({span/bitmap.width} {span/bitmap.height})",
        roads=roads, trees="".join(layers["trees"]), structures="".join(layers["structure"]),
        landmarks="".join(layers["landmark"]), tiles="".join(layers["road"]),
    )
    return re.sub(r"@@(\w+)@@", lambda m: render[m[1]], TEMPLATE)


TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>New Avalon · Expedition Atlas</title>
<style>
:root{color-scheme:dark;--panel:#0c2028;--muted:#a3b9ba;--ink:#f7f1dd;--line:#2c4850;--blue:#70e9ec;--orange:#ffbf6c;--mono:ui-monospace,"SFMono-Regular",Consolas,"Liberation Mono",monospace}
*{box-sizing:border-box}
body{margin:0;background:#081922;color:var(--ink);font:14px/1.45 system-ui,sans-serif}
h1,h2,p{margin:0}
button,summary,input{color:inherit;font:inherit}
button,summary{padding:0;background:none;border:0;cursor:pointer;touch-action:manipulation}
button:hover,summary:hover{color:white}
button:disabled{opacity:.35;cursor:default}
:focus-visible{outline:2px solid var(--blue);outline-offset:-2px}
svg{display:block}
[hidden]{display:none!important}
main{display:grid;grid-template-columns:clamp(315px,25vw,372px) minmax(0,1fr);height:100vh;height:100dvh;min-height:480px}
aside{display:flex;min-height:0;flex-direction:column;background:var(--panel);border-right:1px solid #476163}
header{padding:24px 22px 21px;background:linear-gradient(125deg,#17343a,#0c2028);border-bottom:1px solid var(--line)}
.kicker,h3,.small{font:600 11px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.13em}
.kicker{color:var(--orange);display:flex;gap:9px;align-items:center}
.kicker svg{width:24px;height:24px}
h1{font:normal clamp(36px,3.25vw,49px)/1.12 Georgia,serif;letter-spacing:-.04em;margin:5px 0 9px}
#facts{color:#c2d1ca;font:12px/1.4 var(--mono)}
#searchbox{padding:17px 18px 11px}
.search{display:flex;align-items:center;border:1px solid #42616a;background:#071a22;border-radius:6px;padding:0 11px;gap:8px;color:#afc2c2}
.search:focus-within{border-color:var(--blue)}
input{outline:0!important;background:none;color:var(--ink);width:100%;min-width:0;border:0;padding:10px 0}
input::placeholder{color:#9cb2b4}
#filters{display:flex;gap:3px;margin-top:13px}
#filters button{border-radius:4px;flex:1;padding:6px 4px;font-weight:500;font-size:13px;color:#c7d6d2}
#filters button[aria-pressed=true]{background:#e7e3ce;color:#122933}
#filters button:hover:not([aria-pressed=true]),.row:hover,.tool:hover,summary:hover{background:#23414b}
#selection{padding:13px 18px 14px;background:#16333b;border-block:1px solid #41616b;font-size:13px;line-height:1.42}
#close{float:right;width:28px;height:28px;font-size:22px;color:#c6d7d4;line-height:1}
#selection h2{font:normal 24px/1.2 Georgia,serif;margin:4px 0 8px}
#coords{display:grid;gap:5px}
#coords button{color:var(--accent);display:flex;align-items:center;justify-content:space-between;border:1px solid #4a686c;background:#0b232c;border-radius:4px;padding:6px 9px;gap:6px;white-space:nowrap}
#coords button:hover{border-color:currentColor}
#coords span{font:13px var(--mono);color:var(--ink)}
#note{margin-top:9px;color:#d2e0dd}
#results{overflow-y:auto;min-height:0;flex:1;scrollbar-width:thin;scrollbar-color:#44616a transparent;padding:0 13px 15px}
h3{margin:16px 7px 7px;color:var(--accent);display:flex;gap:9px;align-items:center}
h3 b{font-weight:normal;color:var(--muted);letter-spacing:0}
.town{--accent:var(--ink)}
.dive{--accent:var(--blue)}
.cave{--accent:var(--orange)}
.row{color:#e3e9df;display:flex;align-items:center;gap:11px;width:100%;border-radius:4px;text-align:left;padding:10px 9px}
.row[aria-pressed=true]{background:#24464e;color:var(--accent)}
.row em{margin-left:auto;font:12px var(--mono);color:#b0c6c7}
.row .sigil{display:grid;place-items:center;width:16px;height:16px;color:var(--accent)}
.row .sigil:before{content:"";display:block;width:6px;height:6px;border-radius:50%;background:currentColor}
.cave.row .sigil:before{width:15px;height:13px;clip-path:polygon(50% 0,100% 100%,68% 100%,50% 60%,32% 100%,0 100%);border-radius:0}
.dive.row .sigil:before{width:8px;height:8px;background:none;border:2px solid currentColor;transform:rotate(45deg);border-radius:0}
footer{padding:14px 20px;color:#c9d8d6;border-top:1px solid var(--line);font-size:13px}
footer button{display:flex;align-items:center;width:100%;gap:9px;text-align:left}
footer svg{margin-left:auto}
kbd{font:12px var(--mono);border:1px solid #506d72;border-bottom-width:2px;border-radius:4px;padding:2px 6px;background:#102c35;color:var(--ink)}
#map{position:relative;isolation:isolate;overflow:hidden;background:#081b26}
#viewport{width:100%;height:100%;position:relative;touch-action:none;cursor:grab;overflow:hidden;user-select:none;-webkit-user-select:none}
#viewport:active{cursor:grabbing}
#chart,#leaders,#markers{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#viewport:focus-visible{outline-offset:-3px}
#map:after{content:"";pointer-events:none;position:absolute;inset:0;box-shadow:inset 0 0 60px #06131d4f}
#markers{z-index:1}
.pin{position:absolute;display:block;width:8px;height:8px;margin:-4px;overflow:visible;color:var(--accent);pointer-events:auto}
.pin i{position:absolute;display:block;top:50%;left:50%;width:9px;height:9px;background:var(--accent);border:2px solid #102128;border-radius:50%;box-shadow:0 0 0 1px #f5ffe969;transform:translate(-50%,-50%)}
.pin i:after{content:"";width:18px;height:18px;position:absolute;top:50%;left:50%;transform:translate(-50%,-50%)}
.cave.pin i{width:21px;height:19px;background:#101f24;border:none;border-radius:4px;box-shadow:0 0 0 1px var(--accent)}
.cave.pin i:before{content:"";position:absolute;inset:3px;background:var(--accent);clip-path:polygon(50% 0,100% 100%,68% 100%,50% 60%,32% 100%,0 100%)}
.dive.pin i{width:11px;height:11px;box-shadow:0 0 0 1px var(--accent)}
.dive.pin.deep i{background:#081c2a;border-color:var(--accent);box-shadow:0 0 0 2px #082330;transform:translate(-50%,-50%) rotate(45deg);border-radius:1px}
.pin span{margin:4px;white-space:nowrap;position:absolute;padding:2px 4px;font:500 13px/17px system-ui,sans-serif;color:var(--accent);border-radius:3px;text-shadow:0 1px 2px #05161e,1px 0 2px #05161e,-1px 0 2px #05161e,0 -1px 2px #05161e;background:#071d23a8}
.pin:not(.town) span{font-weight:650;background:#081b23ed}
.pin:focus-visible,.pin:hover,.pin.current{z-index:5}
.pin:focus-visible i,.pin:hover i,.pin.current i{outline:2px solid var(--accent);outline-offset:4px}
.pin:focus-visible span,.pin:hover span,.pin.current span{display:block!important;background:var(--accent);color:#081e25;text-shadow:none}
.glass,summary{background:#0a1f29f5;border:1px solid #46646d;border-radius:6px;box-shadow:0 3px 10px #00111936}
#layers,.zoom,#scale,#readout,#rose,#guide{position:absolute;z-index:2}
#layers{top:17px;left:17px}
summary{display:flex;align-items:center;gap:9px;font-size:13px;font-weight:550;list-style:none;padding:9px 13px}
summary::-webkit-details-marker{display:none}
#layers div{margin-top:6px;padding:9px 16px 10px;position:absolute;width:204px}
#layers label{display:flex;align-items:center;gap:10px;padding:6px 0;cursor:pointer}
#layers input{accent-color:#53d5c9;width:16px;height:16px;margin:0}
.zoom{bottom:50px;right:17px;display:flex;flex-direction:column;overflow:hidden}
.tool{height:40px;width:40px;display:grid;place-items:center;font:22px system-ui}
.tool+.tool{border-top:1px solid #3f5b64}
#scale{left:17px;bottom:15px;padding:6px 10px;font:11px var(--mono);pointer-events:none}
#scale i{display:block;height:6px;border:solid var(--ink);border-width:0 1px 2px;margin-top:3px}
#readout{bottom:15px;right:17px;text-shadow:1px 1px 3px #061721,-1px -1px 3px #061721;font:12px var(--mono);pointer-events:none}
#rose{top:17px;right:17px;color:#efe6c9;pointer-events:none;filter:drop-shadow(0 1px 2px #051622)}
#guide{left:50%;bottom:14px;transform:translateX(-50%);white-space:nowrap;padding:5px 10px;color:#c2d4d2;font-size:12px;pointer-events:none}
dialog{background:var(--panel);color:var(--ink);border-radius:10px;border:1px solid #50727b;max-width:min(440px,92vw);padding:24px;line-height:1.65}
dialog::backdrop{background:#031019b5}
dialog h2{font:28px Georgia,serif}
dialog h3{margin:18px 0 5px;color:var(--orange)}
dialog p{color:#d3dfdc}
dialog button{display:block;margin-top:20px;width:100%;padding:9px;color:#11262c;background:var(--ink);border-radius:5px;font-weight:600}
dialog button:hover{color:#11262c;background:white}
@media(max-width:1080px){#guide{display:none}.pin span{font-size:12px}}
@media(max-height:720px){header{padding:13px 18px 12px}h1{font-size:32px}#searchbox{padding:11px 14px 6px}#filters{margin-top:7px}.row{padding:7px 9px}footer{padding:10px 18px}}
@media(max-width:760px),(max-height:540px){
main{height:auto;display:flex;flex-direction:column;min-height:100dvh}
#map{order:-1;height:clamp(290px,55dvh,630px);border-bottom:1px solid #42616b}
aside{display:contents}
header{order:-2;display:flex;align-items:center;justify-content:space-between;padding:10px 14px}
header .kicker{font-size:10px;gap:6px;letter-spacing:.09em}
header .kicker svg{width:16px;height:16px}
h1{font-size:28px;margin:1px 0 0}
#facts{max-width:135px;text-align:right;font-size:11px}
#searchbox{order:1;padding:11px 14px 4px}
#filters{margin-top:7px}
#results{order:2;overflow:visible}
#selection{order:0}
footer{order:3}
#layers{left:10px;top:10px}
#scale{left:10px;bottom:8px}
#rose{width:40px;right:10px;top:5px}
.zoom{bottom:35px;right:10px}
.tool{width:36px;height:36px}
#readout{right:10px;bottom:11px;font-size:11px}
.pin span{font-size:12px;padding:1px 3px}
}
@media(max-height:540px){#map{height:80dvh}}
</style>
</head>
<body>
<main>
<aside aria-label="Site index">
<header>
<div><div class="kicker">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" aria-hidden="true">
<circle cx="12" cy="12" r="8.5"/><path d="M2 12 10 10 12 1 14 10 22 12 14 14 12 23 10 14Z" fill="currentColor"/><circle cx="12" cy="12" r="1.8" fill="#0d2630"/>
</svg>Expedition atlas</div>
<h1>New Avalon</h1></div>
<p id="facts"></p>
</header>
<div id="searchbox">
<label class="search">
<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="8.5" cy="8.5" r="6.3"/><path d="m13.5 13.5 4.7 4.7"/></svg>
<input type="search" id="search" aria-label="Find a site or district" placeholder="Find a site or district" autocomplete="off">
</label>
<div id="filters" role="group" aria-label="Show locations"></div>
</div>
<section id="selection" hidden aria-live="polite">
<button id="close" aria-label="Close location details">×</button>
<p class="small" id="category"></p>
<h2 id="place"></h2>
<div id="coords"></div>
<p id="note"></p>
</section>
<nav id="results" aria-label="Locations"></nav>
<footer>
<button id="help"><kbd>P</kbd> Travel &amp; chart controls
<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 2l6 6-6 6"/></svg></button>
</footer>
</aside>
<section id="map" aria-label="World chart">
<div id="viewport" tabindex="0" aria-label="Interactive map. Pan with arrow keys and zoom with plus or minus. Home resets the view.">
<svg id="chart" aria-hidden="true" viewBox="@@bounds@@" xmlns="http://www.w3.org/2000/svg">
<defs>
  <pattern id="grid" width="500" height="500" patternUnits="userSpaceOnUse">
    <path d="M500 0H0V500" stroke="#c5dbd4" stroke-opacity=".21" fill="none" stroke-width="4"/>
    <path d="M1 14V1H14" stroke="#d2e3d9" stroke-opacity=".5" fill="none" stroke-width="5"/>
  </pattern>
  <pattern id="ripples" width="148" height="92" patternUnits="userSpaceOnUse">
    <path d="M12 12q9 -9 18 0t18 0t18 0M86 60q9 -9 18 0t18 0t18 0" stroke="#9adbe2" stroke-opacity=".13" fill="none" stroke-width="3"/>
  </pattern>
  <linearGradient id="sea" x2=".2" y2="1">
    <stop stop-color="#184d62"/><stop offset="1" stop-color="#0a3047"/>
  </linearGradient>
  <linearGradient id="ground" x2=".8" y2="1">
    <stop stop-color="#2b4945"/><stop offset=".55" stop-color="#29403f"/><stop offset="1" stop-color="#223b3d"/>
  </linearGradient>
  <path id="waterline" transform="@@coastScale@@" fill-rule="evenodd" d="@@coast@@"/>
  <g id="roads" fill="none" stroke-linecap="round" stroke-linejoin="round">@@roads@@</g>
</defs>
<svg id="world" viewBox="@@bounds@@" overflow="hidden">
  <rect width="100%" height="100%" id="land" fill="url(#ground)"/>
  <g id="water">
    <use href="#waterline" fill="none" stroke="#abc891" stroke-width="6" stroke-opacity=".22" stroke-linejoin="round"/>
    <use href="#waterline" fill="url(#sea)" stroke="#79bbb7" stroke-width="1.5" stroke-linejoin="round"/>
    <use href="#waterline" fill="url(#ripples)"/>
    <g id="sound" fill="#a3d9dd" fill-opacity=".68" text-anchor="middle" font-family="Georgia,serif">
      <text y="0" font-size="103" letter-spacing="35">THE SOUND</text>
      <path d="M-460 66h335m250 0h335M-58 66q14-14 28 0t28 0t28 0t28 0" fill="none" stroke="#a3d9dd" stroke-opacity=".55" stroke-width="4"/>
    </g>
  </g>
  <path id="trees" stroke="#719976" stroke-width="9" stroke-linecap="round" stroke-opacity=".62" d="@@trees@@"/>
  <g id="streets">
    <use href="#roads" stroke="#cfbe8f"/>
    <path fill="#c4b293" d="@@tiles@@"/>
  </g>
  <g id="buildings">
    <path fill="#e7dec5" fill-rule="nonzero" d="@@structures@@"/>
    <path fill="#ffa864" d="@@landmarks@@"/>
  </g>
  <rect width="100%" height="100%" id="graticule" fill="url(#grid)"/>
</svg>
</svg>
<svg id="leaders" aria-hidden="true"></svg>
<div id="markers"></div>
</div>
<details id="layers"><summary><svg width="17" height="17" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round" aria-hidden="true"><path d="m9 1 8 4-8 4-8-4zM1 9l8 4 8-4M1 13l8 4 8-4"/></svg>Layers</summary>
<div class="glass">
<label><input type="checkbox" checked value="labels">Place names</label>
<label><input type="checkbox" checked value="streets">Roads</label>
<label><input type="checkbox" checked value="buildings">Structures</label>
<label><input type="checkbox" checked value="water">Water</label>
<label><input type="checkbox" checked value="trees">Trees</label>
<label><input type="checkbox" checked value="graticule">500 m grid</label>
</div></details>
<svg id="rose" aria-hidden="true" width="58" height="77" viewBox="0 0 58 77" fill="none" stroke="currentColor">
<text x="29" y="11" font-family="Georgia,serif" font-weight="bold" text-anchor="middle" stroke="none" fill="currentColor" font-size="13">N</text>
<g transform="translate(29 46)">
<circle r="20" stroke-opacity=".65"/><circle r="24" stroke-opacity=".6" stroke-dasharray="1 3.71"/>
<path d="M-14-14l28 28M-14 14l28-28" stroke-opacity=".65"/>
<path d="M0-28 5-4 23 0 5 4 0 26-5 4-23 0-5-4Z" fill="#102e37"/>
<path d="M0-28V0L-5-4ZM23 0H0L5-4ZM0 26V0L5 4ZM-23 0H0L-5 4Z" fill="currentColor" stroke="none"/>
</g></svg>
<div class="zoom glass">
<button id="plus" class="tool" title="Zoom in (+)" aria-label="Zoom in">+</button>
<button id="minus" class="tool" title="Zoom out (−)" aria-label="Zoom out">−</button>
<button id="fit" class="tool" title="Fit the whole world (Home)" aria-label="Fit the whole world"><svg viewBox="0 0 20 20" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2 7V2h5M13 2h5v5M18 13v5h-5M7 18H2v-5"/><circle cx="10" cy="10" r="2.5"/></svg></button>
</div>
<div id="scale" class="glass"><span></span><i></i></div>
<div id="guide" class="glass">Drag to pan &nbsp;·&nbsp; Scroll to zoom &nbsp;·&nbsp; Select a site</div>
<div id="readout"></div>
</section>
</main>
<dialog id="tips">
<h2>Using the atlas</h2>
<h3>Travel in New Avalon</h3>
<p id="travel"></p>
<h3>Read the chart</h3>
<p>North is up. X increases east and Z increases south. Coordinates are in metres from the world origin. Choose any coordinate to zoom there.</p>
<p id="legend"></p>
<h3>Move around</h3>
<p>Drag or pinch the chart. With the chart focused, press the arrow keys to pan, + or − to zoom and Home to fit the whole world. Tab through locations and press Enter to select one.</p>
<h3>World measurements</h3>
<p id="measure"></p>
<form method="dialog"><button>Back to map</button></form>
</dialog>
<script>
'use strict';
(()=>{
const world=@@data@@;
const $=id=>document.getElementById(id), viewport=$('viewport'), chart=$('chart');
const {width:W,height:H,sites}=world;
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(v,hi)), fmt=n=>n.toLocaleString('en-US');
const xy=([x,z])=>'X '+Math.round(x)+'   Z '+Math.round(z);
const make=(tag,cls,label)=>{
  const node=document.createElement(tag);
  if(cls)node.className=cls;
  if(label!==undefined)node.textContent=label;
  return node;
};
for(const name of ['world','land','graticule']){
  const node=$(name);
  for(const [key,value] of Object.entries({x:-W/2,y:-H/2,width:W,height:H}))node.setAttribute(key,value);
}
$('sound').setAttribute('transform','translate(0 '+H*.367+') scale('+W/5680+')');
const groups={cave:'Cave entrances',dive:'Dive routes',town:'Districts'};
const channels={all:'All',cave:'Caves',dive:'Dives',town:'Districts'};
const markers=[], rows=new Map(), pointers=new Map(), controls=[];
const small=matchMedia('(max-width:760px), (max-height:540px)');
let active=null, selected=null, filter='all', visible=sites, names=true;
let width,height,base,cx=0,cz=0,ratio=1,dragged=false,lastPair;
const hasTours=sites.some(s=>s.kind!=='town');
$('facts').textContent=(W/1000)+' × '+(H/1000)+' km  ·  '+(W*H/1e6).toFixed(2)+' km²';
$('measure').textContent=(world.waterArea/1e6).toFixed(2)+' km² of water in the surface mask. The chart shows '+fmt(world.footprints)+' measured structure footprints and '+fmt(world.paths)+' road segments, plus the harbor road tiles.';
$('travel').textContent=hasTours?'Press P and open Expeditions. Choose Neighborhoods for a plaza, Cave entrance for a gate or Dive log for a shore. Swim from the circle to the diamond. Inspect with E or D-pad right.':'Press P to open the in-game phone. Use the district centers for orientation.';
$('legend').textContent=' Cream dots mark districts. Orange buildings are landmarks.'+(hasTours?' Zoom in to see the small crosses that mark district centers near the plazas.':'');
$('help').onclick=()=>$('tips').showModal();
$('close').onclick=()=>choose(null);

function distance(site){
  const [x,z]=site.at,[u,v]=site.deep;
  return Math.round(Math.hypot(u-x,v-z));
}
function direction(site){
  const [x,z]=site.at,[u,v]=site.deep;
  return ['north','northeast','east','southeast','south','southwest','west','northwest'][Math.round(Math.atan2(u-x,z-v)*4/Math.PI+8)%8];
}
function detail(site){
  const card=$('selection');
  card.hidden=!site;
  if(!site)return;
  card.className=site.kind;
  $('category').textContent=site.kind==='dive'?'Dive route':site.kind==='cave'?'Cave entrance':site.trip?'District plaza':'District center';
  $('place').textContent=site.name;
  $('coords').replaceChildren();
  const location=(name,pos)=>{
    const b=make('button',null,name), desc=make('span',null,xy(pos));
    b.append(desc,make('b',null,'⊕'));
    b.title='Zoom to '+name.toLowerCase();
    b.setAttribute('aria-label',b.title+' at '+xy(pos));
    b.onclick=()=>{selected=pos;focusAt(pos,Math.max(5,ratio));};
    $('coords').append(b);
  };
  location(site.deep?'Shore':site.trip?'Plaza':site.kind==='cave'?'Entry':'Center',site.at);
  if(site.deep)location('Deep',site.deep);
  if(site.center)location('Center',site.center);
  let tip;
  if(site.deep)tip=distance(site)+' m '+direction(site)+' from shore. P → Expeditions → Dive log for travel. Hold C to dive or Space to surface.';
  else if(site.kind==='cave')tip='P → Expeditions → Cave entrance drops you 9 m south. E enters or clips a rope. G faces the next passage.';
  else if(site.trip)tip='P → Expeditions → Neighborhoods drops you 9 m south of the plaza. Zoom in for the center cross.';
  else tip='Use this district center as a reference when walking or driving. Choose a coordinate for a close-up.';
  $('note').textContent=tip;
}
function choose(site,pos=site?.at,fromList=false){
  active=site;selected=pos;
  for(const [entry,row] of rows)row.setAttribute('aria-pressed',String(entry===site));
  detail(site);
  if(site&&fromList){
    focusAt(pos,Math.max(2.4,ratio));
    if(small.matches)$('map').scrollIntoView({block:'start'});
  }else draw();
  if(!small.matches&&site&&rows.has(site)){
    const row=rows.get(site), list=$('results');
    const delta=row.getBoundingClientRect().top-list.getBoundingClientRect().top;
    if(delta<0||delta+row.offsetHeight>list.clientHeight)list.scrollTop+=delta-list.clientHeight/2;
  }
}
for(const [key,label] of Object.entries(channels)){
  if(key!=='all'&&!sites.some(s=>s.kind===key))continue;
  const b=make('button',null,label);
  b.onclick=()=>{filter=key;updateList();};
  controls.push([key,b]);$('filters').append(b);
}
function updateList(){
  const search=$('search').value.trim().toLowerCase();
  for(const [key,b] of controls)b.setAttribute('aria-pressed',String(key===filter));
  visible=sites.filter(s=>(s.kind===filter||filter==='all')&&
      (s.name+' '+(s.shore||'')+' '+(s.deep?s.name+' Deep':'')).toLowerCase().includes(search));
  const list=$('results');
  rows.clear();list.replaceChildren();
  if(!visible.includes(active)){active=selected=null;detail(null)}
  for(const [kind,title] of Object.entries(groups)){
    const matches=visible.filter(s=>s.kind===kind);
    if(!matches.length)continue;
    const h=make('h3',kind,title);
    h.append(make('b',null,matches.length));list.append(h);
    for(const s of matches){
      const row=make('button','row '+kind);
      row.setAttribute('aria-pressed',String(s===active));
      row.append(make('i','sigil'),make('span',null,s.name));
      if(s.deep)row.append(make('em',null,distance(s)+' m'));
      else if(s.trip)row.append(make('em',null,'Plaza'));
      row.onclick=()=>choose(s,s.at,true);
      rows.set(s,row);list.append(row);
    }
  }
  if(!visible.length)list.append(make('p',null,'No locations found. Try another name or filter.'));
  list.scrollTop=0;
  if(width)draw();
}
$('search').oninput=updateList;
$('search').onkeydown=e=>{if(e.key==='Enter'&&visible.length)choose(visible[0],visible[0].at,true)};
for(const input of $('layers').querySelectorAll('input'))input.onchange=()=>{
  if(input.value==='labels'){names=input.checked;$('sound').style.display=names?'':'none';draw()}
  else $(input.value).style.display=input.checked?'':'none';
};
document.addEventListener('pointerdown',e=>{if(!$('layers').contains(e.target))$('layers').open=false});
document.addEventListener('keydown',e=>{
  if(e.key!=='Escape'||$('tips').open)return;
  if($('layers').open)$('layers').open=false;
  else if(active)choose(null);
});
function addMarker(site,at,part=''){
  const b=make('button','pin '+site.kind+' '+part), dot=make('i'), label=make('span',null,site.name);
  const name=part==='deep'?site.name+' Deep':site.shore||site.name;
  b.setAttribute('aria-label',name+', '+xy(at));
  b.title=name+' · '+xy(at);
  b.append(dot,label);
  b.onclick=e=>{
    if(dragged&&e.detail)return;
    choose(site,at);
  };
  $('markers').append(b);markers.push({site,at,part,b,label});
}
for(const s of sites){
  addMarker(s,s.at,s.deep?'shore':'');
  if(s.deep)addMarker(s,s.deep,'deep');
}
function screen([x,z]){
  return [width/2+(x-cx)*base*ratio,height/2+(z-cz)*base*ratio];
}
function locationAt(x,y){
  return [cx+(x-width/2)/(base*ratio),cz+(y-height/2)/(base*ratio)];
}
function focusAt([x,z],zoom){
  cx=x;cz=z;ratio=clamp(zoom,1,32);draw();
}
function zoomAt(factor,x=width/2,y=height/2){
  const [u,v]=locationAt(x,y);
  ratio=clamp(ratio*factor,1,32);

  cx=u-(x-width/2)/(base*ratio);
  cz=v-(y-height/2)/(base*ratio);
  draw();
}
function overlaps(a,b){
  return a[0]<b[2]&&a[1]<b[3]&&a[2]>b[0]&&a[3]>b[1];
}
const font=document.createElement('canvas').getContext('2d');
function draw(){
  const scale=base*ratio,pw=width/scale,ph=height/scale;
  const limit=(size,page)=>ratio===1?0:Math.max(0,size/2-page*.28);
  cx=clamp(cx,-limit(W,pw),limit(W,pw));cz=clamp(cz,-limit(H,ph),limit(H,ph));
  chart.setAttribute('viewBox',[cx-pw/2,cz-ph/2,pw,ph].join(' '));
  $('minus').disabled=ratio<=1;$('plus').disabled=ratio>=32;
  const metres=[5,10,20,25,50,100,200,250,500,1000,2000,5000].filter(x=>x*scale<=Math.min(115,width*.25)).pop()||5;
  $('scale').querySelector('span').textContent=metres>=1000?metres/1000+' km':metres+' m';
  $('scale').querySelector('i').style.width=(metres*scale)+'px';
  $('readout').textContent=xy([cx,cz]);
  const narrow=width<580;
  const blocked=narrow?[[0,0,100,54],[width-50,0,width,66],[width-50,height-149,width,height],[0,height-48,125,height]]:
    [[0,0,111,62],[width-70,0,width,96],[width-68,height-184,width,height],[0,height-64,145,height]];
  if(width>760)blocked.push([width/2-148,height-48,width/2+148,height]);
  const ready=[];
  let lines='';
  for(const m of markers){
    const {at,b,site,part}=m;
    const [x,y]=screen(at);
    b.hidden=!visible.includes(site)||x<0||x>width||y<0||y>height;
    if(b.hidden)continue;
    b.classList.toggle('current',site===active&&(!site.deep||at===selected));
    b.setAttribute('aria-pressed',String(b.classList.contains('current')));
    b.style.left=x+'px';b.style.top=y+'px';
    const radius=site.kind==='cave'?12:site.kind==='dive'?7:5;
    blocked.push([x-radius,y-radius,x+radius,y+radius]);
    ready.push({m,x,y});
  }
  for(const s of visible){
    const [x,y]=screen(s.at);
    if(s.deep){
      const [u,v]=screen(s.deep);
      const d='M'+x+' '+y+'L'+u+' '+v;
      lines+='<path d="'+d+'" stroke="#0a1e29" stroke-width="4"/><path d="'+d+'" stroke="#74eff0" stroke-width="2" stroke-dasharray="4 3"/>';
    }
    if(s.center&&scale*45>16){
      const [u,v]=screen(s.center);
      lines+='<path d="M'+u+' '+v+'h-5h10m-5-5v10" stroke="#fff5d6" stroke-width="2"/>';
    }
  }
  const priority=m=>(m.at===selected?10:0)+(m.site.kind==='dive'?2:m.site.kind==='cave'?1:0);
  ready.sort((a,b)=>priority(b.m)-priority(a.m));
  for(const {m,x,y} of ready){
    const {site,label,part}=m;
    const separate=site.deep&&distance(site)*scale>42;
    let name=site.name;
    if(separate)name=part==='deep'?site.name+' Deep':site.shore;
    else if(site.deep&&!narrow)name=site.name+' · Dive';
    if(narrow&&ratio<1.6&&site.deep)name=site.name.replace(/^Lake /,'');
    label.textContent=name;
    font.font=(site.kind==='town'?'500 ':'650 ')+(innerWidth<=1080?'12':'13')+'px system-ui';
    const w=Math.ceil(font.measureText(name).width)+(narrow?7:10),h=narrow?19:22;
    const dx=site.kind==='cave'?17:11,dy=site.kind==='cave'?15:10;
    const candidates=[[dx,-h/2],[-dx-w,-h/2],[-w/2,-h-dy],[-w/2,dy],[dx,-h-dy],[-dx-w,-h-dy],[dx,dy],[-dx-w,dy]];
    if(site.kind!=='town'){
      for(const dist of [18,32,50,69]){
        for(const side of [1,-1]){
          const a=side>0?dx:-dx-w;
          for(const dy2 of [-dist-h,dist]){
            candidates.push([a,dy2],[Math.max(5-x,Math.min(width-x-w-5,-w/2)),dy2]);
          }
        }
      }
    }
    const fits=([u,v])=>{
      const r=[x+u-2,y+v-2,x+u+w+2,y+v+h+2];
      return r[0]>0&&r[1]>0&&r[2]<width&&r[3]<height&&!blocked.some(p=>overlaps(p,r));
    };
    let choice=candidates.find(fits);
    if(!choice&&site.kind!=='town'&&(part!=='deep'||separate)){
      // Use small leader lines to keep the expedition names legible on phones.
      let best=Infinity;
      for(let X=Math.max(4,x-w-88);X<Math.min(width-w-3,x+88);X+=4){
        for(let Y=Math.max(4,y-h-96);Y<Math.min(height-h-3,y+96);Y+=3){
          const score=Math.hypot(X+w/2-x,Y+h/2-y);
          if(score<best&&fits([X-x,Y-y])){
            choice=[X-x,Y-y];best=score;
          }
        }
      }
    }
    const show=names&&(part!=='deep'||separate)&&Boolean(choice);
    const [u,v]=choice||candidates[x>width/2?1:0];
    label.style.left=u+'px';label.style.top=v+'px';label.style.display=show?'block':'none';
    if(show)blocked.push([x+u,y+v,x+u+w,y+v+h]);
    if(show&&Math.hypot(clamp(0,u,u+w),clamp(0,v,v+h))>12){
      const X=x+clamp(0,u,u+w),Y=y+clamp(0,v,v+h);
      lines+='<path d="M'+x+' '+y+'L'+X+' '+Y+'" stroke="#c7d9cd" stroke-opacity=".65"/>';
    }
  }
  $('leaders').innerHTML=lines;
}
function resize(){
  width=viewport.clientWidth;height=viewport.clientHeight;
  base=Math.min((width-18)/W,(height-22)/H);
  draw();
}
$('plus').onclick=()=>zoomAt(1.55);
$('minus').onclick=()=>zoomAt(1/1.55);
$('fit').onclick=()=>focusAt([0,0],1);
viewport.onkeydown=e=>{
  const jump=60/(base*ratio);
  if(e.key==='+'||e.key==='=')zoomAt(1.55);
  else if(e.key==='-')zoomAt(1/1.55);
  else if(e.key==='Home')focusAt([0,0],1);
  else if(e.key.startsWith('Arrow')){
    cx+=jump*((e.key==='ArrowRight')-(e.key==='ArrowLeft'));
    cz+=jump*((e.key==='ArrowDown')-(e.key==='ArrowUp'));draw();
  }else return;
  e.preventDefault();
};
function local(e){
  const r=viewport.getBoundingClientRect();
  return [e.clientX-r.left,e.clientY-r.top];
}
viewport.addEventListener('wheel',e=>{
  if(e.ctrlKey||e.metaKey)return;
  e.preventDefault();
  zoomAt(Math.exp(-clamp(e.deltaY*(e.deltaMode?16:1),-250,250)*.0025),...local(e));
},{passive:false});
function pair(){
  const [p,q]=pointers.values();
  return q?[(p[0]+q[0])/2,(p[1]+q[1])/2,Math.hypot(p[0]-q[0],p[1]-q[1])]:p;
}
viewport.onpointerdown=e=>{
  if(e.button!==0)return;
  if(!pointers.size)dragged=false;
  pointers.set(e.pointerId,local(e));lastPair=pair();
  e.target.setPointerCapture(e.pointerId);
};
viewport.onpointermove=e=>{
  const p=local(e);
  if(!pointers.has(e.pointerId)){
    const [x,z]=locationAt(...p);
    $('readout').textContent=Math.abs(x)<=W/2&&Math.abs(z)<=H/2?xy([x,z]):'Outside world';
    return;
  }
  pointers.set(e.pointerId,p);
  const cur=pair(),dx=cur[0]-lastPair[0],dy=cur[1]-lastPair[1];
  if(!dragged&&pointers.size===1&&Math.hypot(dx,dy)<4)return;
  dragged=true;
  cx-=dx/(base*ratio);cz-=dy/(base*ratio);
  if(lastPair[2]&&cur[2])zoomAt(cur[2]/lastPair[2],cur[0],cur[1]);
  else draw();
  lastPair=cur;
};
viewport.onpointerup=viewport.onpointercancel=e=>{
  pointers.delete(e.pointerId);
  if(pointers.size)lastPair=pair();
};
viewport.onpointerleave=()=>{$('readout').textContent=xy([cx,cz])};
updateList();resize();
new ResizeObserver(resize).observe(viewport);
})();
</script>
</body>
</html>
'''


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, default=root/"build/Examples/NewAvalon.world.json")
    parser.add_argument("output", nargs="?", type=Path, default=root.parent/"New_Avalon_Atlas.html")
    args = parser.parse_args()
    content = generate(json.loads(args.source.read_text(encoding="utf-8")))
    args.output.write_text(content, encoding="utf-8")
    print(f"Wrote {args.output.name} ({len(content.encode('utf-8')):,} bytes)")
