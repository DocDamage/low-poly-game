"""Collects everything placed in a world and writes layout.json for the Godot streamer."""
import json
import random
from math import atan2, cos, hypot, pi, sin
from .assets import OUT

ARMS = {"straight": "SN", "corner": "SE", "tee": "SEW", "cross": "NESW", "end": "S"}
DIRS = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}
RING = "SENW"                                              # quarter turns anticlockwise


class World:
    def __init__(s, name, ground):
        s.name, s.g, s.items, s.out = name, ground, [], OUT / name
        s.out.mkdir(parents=True, exist_ok=True)
        s.info = {}
        for f in (OUT / "assets").glob("*.json"):
            s.info.update(json.loads(f.read_text()))
        s.lay = dict(name=name, doors=[], lights=[], rooms=[], uses=[], rigs=[], people=[], lifts=[], waters=[], tunnels=[], routes={}, zones=[], collect=[], info={})
        s.assets = []
        s.index = {}

    def z(s, x, y):
        return float(s.g.at(x, y))

    def put(s, asset, x, y, z=None, rz=0.0, scale=1.0, dz=0.0):
        """Place a static instance and expand its hooks. Returns the height used."""
        assert asset in s.info, f"unknown asset {asset}"
        z = (s.z(x, y) if z is None else z) + dz
        if asset not in s.index:
            s.index[asset] = len(s.assets)
            s.assets.append(asset)
        s.items.append([s.index[asset], round(x, 3), round(y, 3), round(z, 3), round(rz, 4), round(scale, 3)])
        s.hooks(asset, x, y, z, rz)
        return z

    def hooks(s, asset, x, y, z, rz):
        c, n = cos(rz), sin(rz)
        for h in s.info[asset]["hooks"]:
            hx, hy, hz = h["at"]
            p = (x + hx * c - hy * n, y + hx * n + hy * c, z + hz)
            a = rz + h["rz"]
            k = h["kind"]
            if k == "spot":
                s.put(h["asset"], *p, a)
            elif k == "door":
                s.lay["doors"].append([*(round(q, 3) for q in p), round(a, 4), h["w"], h["h"]])
            elif k == "light":
                s.lay["lights"].append([*(round(q, 3) for q in p), h.get("big", 0)])
            elif k == "room":
                s.lay["rooms"].append(dict(name=h["name"], at=r3(p), of=asset))
            elif k == "use":
                s.lay["uses"].append(dict(use=h["use"], at=r3(p), rz=round(a, 4), of=asset, item=len(s.items) - 1, **({"unit": h["unit"]} if "unit" in h else {})))

    def rig(s, asset, x, y, z=None, rz=0.0, **kw):
        """A moving object with its own node: vehicle, gate, crane, lift car."""
        assert asset in s.info, f"unknown asset {asset}"
        z = s.z(x, y) if z is None else z
        s.lay["rigs"].append(dict(asset=asset, at=r3((x, y, z)), rz=round(rz, 4), **kw))

    def use(s, use, x, y, z=None, **kw):
        s.lay["uses"].append(dict(use=use, at=r3((x, y, s.z(x, y) if z is None else z)), **kw))

    def collect(s, asset, x, y, z=None, group="find", **kw):
        s.lay["collect"].append(dict(asset=asset, at=r3((x, y, s.z(x, y) if z is None else z)), group=group, **kw))

    def person(s, model, x, y, z=None, rz=0.0, name="", lines=(), walk=None):
        s.lay["people"].append(dict(model=model, at=r3((x, y, s.z(x, y) if z is None else z)), rz=round(rz, 3), name=name, lines=list(lines), walk=[r3(p) for p in walk] if walk else []))

    def net(s, kit, cells, x0, y0, z, skip=(), extra=None, dig=True):
        """Autotile a set of 10 m cells. kit maps a cell to an asset prefix. Every cell joins all its neighbours."""
        cells = set(cells)
        for i, j in sorted(cells):
            links = {d for d, (a, b) in DIRS.items() if (i + a, j + b) in cells} | set((extra or {}).get((i, j), ""))
            form, turn = tile(links)
            x, y = x0 + i * 10, y0 + j * 10
            if dig:
                s.lay["tunnels"].append([round(x, 2), round(y, 2), round(z, 2)])
            if (i, j) in skip:
                continue
            pre = kit((i, j)) if callable(kit) else kit
            s.put(f"{pre}_{form}", x, y, z, turn * pi / 2)

    def scatter(s, names, n, box, ok, seed=0, scale=(.8, 1.3), sink=.1, group=1, spread=0.0):
        """Random planting where ok(x, y, z, slope) holds. Larger groups make clumps."""
        r = random.Random(seed)
        x0, x1, y0, y1 = box
        done = tries = 0
        while done < n and tries < n * 14:
            tries += 1
            cx, cy = r.uniform(x0, x1), r.uniform(y0, y1)
            for _ in range(group):
                x, y = cx + r.gauss(0, spread), cy + r.gauss(0, spread)
                if not (x0 < x < x1 and y0 < y < y1) or done >= n:
                    continue
                z = s.z(x, y)
                if ok(x, y, z, hypot(s.z(x + 2, y) - z, s.z(x, y + 2) - z) / 2):
                    s.put(r.choice(names), x, y, z, r.uniform(0, 6.28), r.uniform(*scale), -sink)
                    done += 1
        return done

    def along(s, asset, pts, gap, side=0.0, turn=0.0, z=None, start=0.0, end=0.0):
        """Repeat an asset beside a polyline, facing along it."""
        pos, total = start, sum(hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:])) - end
        while pos < total:
            x, y, zz, a = walk(pts, pos)
            s.put(asset, x - sin(a) * side, y + cos(a) * side, zz if z == "path" else z, a - pi / 2 + turn)
            pos += gap

    def save(s):
        g = s.g
        s.lay.update(assets=s.assets, items=s.items, cell=g.cell, chunk=g.chunk, origin=[g.x0, g.y0], size=[g.nx, g.ny], collision=[])
        (s.out / "layout.json").write_text(json.dumps(s.lay, separators=(",", ":")))
        used = {a for a in s.assets} | {r["asset"] for r in s.lay["rigs"]} | {c["asset"] for c in s.lay["collect"]}
        print(f"DONE layout {s.name}: {len(s.items)} instances of {len(s.assets)} assets, {len(s.lay['rigs'])} rigs, {len(s.lay['uses'])} uses, {len(s.lay['rooms'])} rooms, {len(s.lay['doors'])} doors, {len(s.lay['tunnels'])} tunnel cells, {len(used)} assets used")
        return used


def r3(p):
    return [round(float(q), 3) for q in p]


def tile(links):
    """Form and quarter turns whose arms match the links."""
    for form, arms in ARMS.items():
        if len(arms) == len(links):
            for t in range(4):
                if {RING[(RING.index(a) + t) % 4] for a in arms} == links:
                    return form, t
    return "end", 0


def walk(pts, pos):
    """Point and heading at a distance along a polyline of (x, y, z)."""
    for p, q in zip(pts, pts[1:]):
        L = hypot(q[0] - p[0], q[1] - p[1])
        if pos <= L:
            t = pos / max(L, 1e-9)
            return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, atan2(q[1] - p[1], q[0] - p[0])
        pos -= L
    p, q = pts[-2], pts[-1]
    return (*q[:3], atan2(q[1] - p[1], q[0] - p[0]))


def curve(pts, n=8, closed=False):
    """Catmull-Rom through control points of any dimension."""
    P = [tuple(p) for p in pts]
    if closed:
        P = [P[-1]] + P + P[:2]
    else:
        P = [P[0]] + P + [P[-1]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - u) * t * t + (3 * q - p - 3 * r + u) * t ** 3) for p, q, r, u in zip(a, b, c, d)))
    out.append(P[-2] if not closed else out[0])
    return out
