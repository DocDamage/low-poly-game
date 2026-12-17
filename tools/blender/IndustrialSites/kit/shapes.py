"""Shapes built from the basic ones: rails, stairs, trusses, pipes, wheels, crawlers, motors, rocks, lettering."""
from math import cos, pi, sin, tau
import bpy
from mathutils import Vector

YEL, ORG, RED, BLU, NAV, GRN, TEA = "f0b429", "e2762b", "c8402f", "2f7fc1", "24405e", "4f8f5b", "2f8f94"
WHT, CRM, LGR, GRY, DGR, BLK, STL, RST = "f2eee2", "ead9b5", "b9bcb8", "8b9092", "4d5559", "23272b", "a9b2b8", "a5583a"
WOD, TIM, CON, BRS, COP, GLS, LIT, CYA = "a87746", "7d5634", "c3beb2", "d8b05a", "c47a4a", "9fc8d4", "ffe7b0", "8ff0ff"


def rail(b, pts, h=1.05, c=YEL, closed=False, kick=True):
    """Handrail along a polyline."""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else [])
    for p, q in zip(P, P[1:]):
        n = max(1, round((q - p).length / 1.8))
        for k in range(n + 1):
            a = p.lerp(q, k / n)
            b.beam(a, a + Vector((0, 0, h)), .05, .05, "paint", c)
        for z in (h, h * .52):
            b.beam(p + Vector((0, 0, z)), q + Vector((0, 0, z)), .05, .05, "paint", c)
        if kick:
            b.beam(p + Vector((0, 0, .08)), q + Vector((0, 0, .08)), .02, .14, "paint", c)


def ladder(b, x, y, z0, z1, rz=0.0, c=YEL, cage=True):
    with b.at(x, y, z0, rz):
        h = z1 - z0
        for s in (-.22, .22):
            b.box(s, 0, 0, .05, .05, h, "paint", c)
        for k in range(int(h / .32)):
            b.box(0, 0, .25 + k * .32, .42, .035, .035, "steel", STL, bev=0)
        if cage and h > 4:
            for k in range(int((h - 2.3) / 1.2) + 1):
                b.ring(0, -.32, 2.3 + k * 1.2, .38, .02, "paint", c, n=10, k=4)


def stairs(b, x, y, z, rise, run, w, rz=0.0, c=DGR, rc=YEL, m="steel", rails=True):
    """Climbs along +y from (x, y, z)."""
    with b.at(x, y, z, rz):
        n = max(2, round(rise / .19))
        for k in range(n):
            b.box(0, (k + .5) * run / n, (k + 1) * rise / n - .06, w, run / n + .02, .06, m, c, bev=0)
        for s in (-1, 1):
            b.beam((s * w / 2, 0, 0), (s * w / 2, run, rise), .06, .24, "paint", rc)
            if rails:
                rail(b, [(s * w / 2, 0, .1), (s * w / 2, run, rise + .1)], c=rc, kick=False)


def ramp_hull(b, x, y, z, rise, run, w, rz=0.0):
    """A walkable slope that only the collision mesh has."""
    if b.lod == "C":
        with b.at(x, y, z, rz):
            b.prism([(0, -.3), (run, rise - .3), (run, rise), (0, 0)], -w / 2, w / 2, axis="x")


def truss(b, p, q, w=1.2, h=1.2, c=YEL, t=.1, bay=1.4):
    p, q = Vector(p), Vector(q)
    d = (q - p).normalized()
    s = d.cross(Vector((0, 0, 1)))
    s = (s.normalized() if s.length > .01 else Vector((1, 0, 0))) * w / 2
    u = s.cross(d).normalized() * h
    n = max(1, round((q - p).length / bay))
    for e in (s, -s, s + u, -s + u):
        b.beam(p + e, q + e, t, t, "paint", c)
    for k in range(n):
        a, e = p.lerp(q, k / n), p.lerp(q, (k + 1) / n)
        for g in (s, -s):
            b.beam(a + g + (u if k % 2 else Vector()), e + g + (Vector() if k % 2 else u), t * .7, t * .7, "paint", c)
        b.beam(a + s, a - s, t * .7, t * .7, "paint", c)
        b.beam(a + s + u, a - s + u, t * .6, t * .6, "paint", c)


def pipe(b, pts, r, m="paint", c=LGR, n=12, flange=True, cf=None):
    """A pipe run with rounded elbows and flanges."""
    P = [Vector(p) for p in pts]
    path = [P[0]]
    for a, o, e in zip(P, P[1:], P[2:]):
        i, j = (a - o), (e - o)
        k = min(r * 2.4, i.length * .48, j.length * .48)
        s, t = o + i.normalized() * k, o + j.normalized() * k
        path += [s.lerp(o, u).lerp(o.lerp(t, u), u) for u in (0, .33, .67, 1)]
    path.append(P[-1])
    sweep(b, path, r, m, c, n)
    if flange:
        for a, e in ((P[0], P[1]), (P[-1], P[-2])):
            d = (e - a).normalized()
            b.cyl(a, a + d * r * .35, r * 1.35, "paint", cf or c, n=n)


def sweep(b, path, r, m="rubber", c=BLK, n=8):
    path = [Vector(p) for p in path]
    n, v, up = b.sides(n), [], Vector((0, 0, 1))
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        x = d.cross(up)
        x = x.normalized() if x.length > .05 else d.cross(Vector((1, 0, 0))).normalized()
        y = x.cross(d).normalized()
        rr = r[i] if isinstance(r, (list, tuple)) else r
        v += [p + x * rr * cos(tau * j / n) + y * rr * sin(tau * j / n) for j in range(n)]
    f = [(i * n + (j + 1) % n, i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n)[::-1] for i in range(len(path) - 1) for j in range(n)]
    f += [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))]
    b.add([tuple(q) for q in v], f, m, c, .012)


_txt = {}


def text(b, words, x, y, z, size=.4, rz=0.0, c=WHT, m="paint", up=True):
    """Raised lettering facing -y before the turn; flat on the ground when up is False."""
    if b.lod in (2, 3, "C"):
        return
    if words not in _txt:
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.align_x, cu.align_y, cu.resolution_u = words, "CENTER", "CENTER", 1
        o = bpy.data.objects.new("t", cu)
        bpy.context.scene.collection.objects.link(o)
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        _txt[words] = ([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        bpy.data.objects.remove(o)
    v, f = _txt[words]
    if v:
        with b.at(x, y, z, rz, pi / 2 if up else 0):
            b.add([(p[0] * size, p[1] * size, .02) for p in v], f, m, c, 0)


def sign(b, words, x, y, z, w, h=.5, rz=0.0, c=NAV, ink=WHT, both=False):
    with b.at(x, y, z, rz):
        b.box(0, 0, 0, w, .06, h, "paint", c)
        size = min(h * .62, 1.55 * w / max(4, len(words)))
        text(b, words, 0, -.03, h / 2, size, 0, ink)
        if both:
            text(b, words, 0, .03, h / 2, size, pi, ink)
