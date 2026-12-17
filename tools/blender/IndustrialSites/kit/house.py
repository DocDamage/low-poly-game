"""Enterable buildings: walls with openings, floors, stairs, roofs and the hooks that furnish them."""
from math import atan2, hypot, pi
from .shapes import *  # noqa: F401,F403


def hook(b, kind, x, y, z=0.0, rz=0.0, **kw):
    """A point the world builder reads: door, spot (furniture), light, room, use."""
    if b.lod == 0:
        p = b.M @ Vector((x, y, z))
        d = b.M.to_3x3() @ Vector((cos(rz), sin(rz), 0))
        b.hooks.append(dict(kind=kind, at=[round(q, 3) for q in p], rz=round(atan2(d.y, d.x), 4), **kw))


def soft(c, k=.5, to="efe4cf"):
    """A paint colour let down toward cream."""
    return "".join(f"{round(int(c[i:i + 2], 16) * (1 - k) + int(to[i:i + 2], 16) * k):02x}" for i in (0, 2, 4))


def wall(b, p, q, z, h, t=.25, out=CRM, inn=WHT, m="plaster", holes=(), trim=DGR, mi="plaster", dado=None, both=False):
    """Wall from p to q; holes are (distance, width, sill, head, kind). The left side of p->q is inside."""
    L, a = hypot(q[0] - p[0], q[1] - p[1]), atan2(q[1] - p[1], q[0] - p[0])
    with b.at(p[0], p[1], z, a):
        def slab(x0, x1, z0, z1):
            if x1 - x0 > .01 and z1 - z0 > .01:
                if not both:
                    b.box((x0 + x1) / 2, -t * .25, z0, x1 - x0, t * .5, z1 - z0, m, out, bev=0)
                for s, mm, cc in ((1, mi, inn), (-1, m, out)) if both else ((1, mi, inn),):
                    y, mid = s * t * .25, min(z1, 1.1) if dado and z0 < 1 else z0
                    if mid > z0:
                        b.box((x0 + x1) / 2, y, z0, x1 - x0, t * .5, mid - z0, *dado, bev=0)
                        if b.lod in (0, 1) and mid == 1.1:
                            b.box((x0 + x1) / 2, y * 2 + s * .015, 1.06, x1 - x0, .03, .07, "paint", trim, bev=0)
                    if z1 > mid:
                        b.box((x0 + x1) / 2, y, mid, x1 - x0, t * .5, z1 - mid, mm, cc, bev=0)
        x = 0.0
        for s, w, lo, hi, kind in sorted(holes):
            slab(x, s - w / 2, 0, h)
            slab(s - w / 2, s + w / 2, 0, lo)
            slab(s - w / 2, s + w / 2, hi, h)
            x = s + w / 2
            for e in (-1, 1):
                b.box(s + e * (w / 2 - .04), 0, lo, .1, t + .1, hi - lo, "paint", trim, bev=0)
            b.box(s, 0, hi - .08, w, t + .1, .1, "paint", trim, bev=0)
            if kind == "win":
                b.box(s, 0, lo, w + .14, t + .2, .08, "paint", trim, bev=0)
                b.box(s, 0, lo, w, .03, hi - lo, "glass", GLS, bev=0)
                for k in range(1, max(1, round(w / 1.1))):
                    b.box(s - w / 2 + k * w / max(1, round(w / 1.1)), 0, lo, .05, .07, hi - lo, "paint", trim, bev=0)
            elif kind == "door":
                hook(b, "door", s, 0, 0, 0, w=w, h=hi)
        slab(x, L, 0, h)


def outside(b, w, d, z, h, doors, win, **kw):
    """Four walls with evenly spaced windows wherever there is no door. doors: (side, offset, width, height)."""
    c = {"S": ((-w / 2, -d / 2), (w / 2, -d / 2)), "E": ((w / 2, -d / 2), (w / 2, d / 2)), "N": ((w / 2, d / 2), (-w / 2, d / 2)), "W": ((-w / 2, d / 2), (-w / 2, -d / 2))}
    for side, (p, q) in c.items():
        L, sgn = (w if side in "SN" else d), (1 if side in "SE" else -1)
        holes = [(L / 2 + sgn * o, dw, 0, dh, "door" if dw < 2.6 else "gap") for s, o, dw, dh in doors if s == side]
        if win:
            n = int((L - 1) / win[0])
            for k in range(n):
                s = (k + .5) * L / n
                if all(abs(s - g[0]) > (g[1] + win[1]) / 2 + .2 for g in holes):
                    holes.append((s, win[1], win[2], win[3], "win"))
        wall(b, p, q, z, h, holes=holes, **kw)


def floor(b, x0, x1, y0, y1, z, hole=None, m="tile", c=WHT, t=.2, ceil=True):
    """A slab, optionally with a stairwell (x0, x1, y0, y1)."""
    if hole:
        hx0, hx1, hy0, hy1 = hole
        for a in ((x0, x1, y0, hy0), (x0, x1, hy1, y1), (x0, hx0, hy0, hy1), (hx1, x1, hy0, hy1)):
            if a[1] - a[0] > .02 and a[3] - a[2] > .02:
                floor(b, *a, z, None, m, c, t, ceil)
        return
    b.box((x0 + x1) / 2, (y0 + y1) / 2, z - .04, x1 - x0, y1 - y0, .04, m, c, bev=0)
    b.box((x0 + x1) / 2, (y0 + y1) / 2, z - t, x1 - x0, y1 - y0, t - .04, "plaster", WHT, bev=0)


def house(b, w, d, floors=1, h=3.4, doors=(("S", 0, 1.3, 2.3),), win=(2.6, 1.5, .95, 2.4), rooms=(), m="plaster", out=CRM, inn=WHT, trim=DGR, roof="flat", rc=DGR, fm="tile", fc=CRM, title=None, stair=None, lamp=6.0, base=CON):
    """rooms: partitions per storey (storey, axis, position, from, to, door offsets). stair: (x, y, run, turn)."""
    dado = ("wood", "a9744a") if fm == "wood" else ("plaster", soft(trim))
    inn = "fbf1dc" if inn == WHT else inn
    b.box(0, 0, -.6, w + .5, d + .5, .6, "concrete", base, bev=0)
    for k in range(floors):
        z = k * h
        outside(b, w, d, z, h, [q for q in doors if k == 0], win, m=m, out=out, inn=inn, trim=trim, dado=dado)
        hole = None
        if stair and k:
            sx, sy, run, _ = stair
            hole = (sx - .75, sx + .75, sy, sy + run)
        floor(b, -w / 2, w / 2, -d / 2, d / 2, z + .02, hole, fm, fc, .06 if k == 0 else .25)
        if stair and k < floors - 1:
            stairs(b, stair[0], stair[1], z, h, stair[2], 1.4, 0, "a87746" if fm == "wood" else GRY, trim, "wood" if fm == "wood" else "concrete")
        if stair and k:
            rail(b, [(hole[0], hole[3] - .05, z), (hole[0], hole[2], z), (hole[1], hole[2], z), (hole[1], hole[3] - .05, z)], c=trim, kick=False)
        for st, ax, pos, a0, a1, gaps in rooms:
            if st == k:
                p, q = ((a0, pos), (a1, pos)) if ax == "x" else ((pos, a0), (pos, a1))
                wall(b, p, q, z, h - .2, .16, inn, inn, "plaster", [(g - a0, 1.15, 0, 2.2, "door") for g in gaps], trim, dado=dado, both=True)
        nx, ny = max(1, round(w / lamp)), max(1, round(d / lamp))
        for i in range(nx):
            for j in range(ny):
                x, y = (i + .5) * w / nx - w / 2, (j + .5) * d / ny - d / 2
                b.box(x, y, z + h - .33, 1.3, .3, .07, "glow", LIT, bev=0)
                hook(b, "light", x, y, z + h - .6)
        if k:
            b.box(0, -d / 2 - .03, z - .12, w + .12, .12, .24, "paint", trim, bev=0)
    top = floors * h
    if roof == "flat":
        b.box(0, 0, top - .2, w, d, .3, "asphalt", GRY, bev=0)
        for x, y, ww, dd in ((0, -d / 2, w + .4, .35), (0, d / 2, w + .4, .35), (-w / 2, 0, .35, d), (w / 2, 0, .35, d)):
            b.box(x, y, top - .2, ww, dd, .75, "paint", trim, bev=0)
    else:
        r = w * .2 if roof == "gable" else w * .1
        b.box(0, 0, top - .2, w, d, .2, "plaster", WHT, bev=0)
        for e in (-1, 1) if roof == "gable" else (0,):
            x0, x1 = (0, e * (w / 2 + .5)) if e else (-w / 2 - .5, w / 2 + .5)
            z0, z1 = top + r, top - (.25 if e else 0)
            pts = [(x0, z0), (x1, z1), (x1, z1 + .16), (x0, z0 + .16)]
            b.prism(pts if x1 < x0 else pts[::-1], -d / 2 - .5, d / 2 + .5, "paint", rc, "y")
        g = [(-w / 2, top), (w / 2, top), (0, top + r)] if roof == "gable" else [(-w / 2, top), (w / 2, top), (-w / 2, top + r)]
        b.prism(g, -d / 2, d / 2, m, out, "y")
    if title:
        s = next((q for q in doors if q[0] == "S"), ("S", 0, 1, 2.3))
        sign(b, title, s[1], -d / 2 - .22, min(h - .85, s[3] + .12) if floors == 1 else h + .25, min(w - .6, max(3.2, len(title) * .34)), .62)
