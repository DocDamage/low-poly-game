"""Mesh builder: metres, Z up. One recipe draws every LOD: small parts drop out and round parts lose sides."""
from math import cos, pi, sin, tau
import numpy as np
from mathutils import Matrix, Vector
from .chamfer import chamfer

DROP = {0: 0.0, 1: .035, 2: .11, 3: .24, "C": 0.0}
SIDES = {0: 1.0, 1: .7, 2: .5, 3: .36, "C": .5}


class Part:
    def __init__(s, pivot=(0, 0, 0), parent=None):
        s.pivot, s.parent, s.v, s.f, s.n = pivot, parent, [], [], 0


class B:
    def __init__(s, lod=0, rad=1.0):
        s.lod, s.rad, s.M, s.stack = lod, rad, Matrix(), []
        s.parts = {"base": Part()}
        s.cur = s.parts["base"]
        s.solid = True

    # ---- placement
    def part(s, name, pivot=(0, 0, 0), parent="base"):
        if name not in s.parts:
            s.parts[name] = Part(tuple(pivot), parent)
        s.cur = s.parts[name]
        return s

    def at(s, x=0, y=0, z=0, rz=0.0, rx=0.0, ry=0.0):
        s.stack.append(s.M.copy())
        s.M = s.M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
        return s

    def __enter__(s):
        return s

    def __exit__(s, *_):
        s.M = s.stack.pop()

    def ghost(s, on=True):
        s.solid = not on
        return s

    # ---- core
    def add(s, v, f, m, c, jit=0.03, raw=False):
        if s.lod == "C" and not s.solid:
            return
        v = np.asarray(v, float)
        ext = v.max(0) - v.min(0)
        big = float(ext.max())
        if big < DROP[s.lod] * s.rad or (s.lod == "C" and (big < .45 or sorted(ext)[1] < .04)):
            return
        if len(f) > 3 and not raw:                                     # keep faces outward: flip a shape whose signed volume is negative
            o, vol = v.mean(0), 0.0
            for q in f:
                a, e, g = v[q[0]] - o, v[q[1]] - o, v[q[2]] - o
                vol += a[0] * (e[1] * g[2] - e[2] * g[1]) + a[1] * (e[2] * g[0] - e[0] * g[2]) + a[2] * (e[0] * g[1] - e[1] * g[0])
            if vol < -1e-7:
                f = [q[::-1] for q in f]
        M = np.array(s.M)
        v = v @ M[:3, :3].T + M[:3, 3]
        p = s.cur
        p.v.append(v)
        for q in f:
            p.f.append((tuple(i + p.n for i in q), m, c, jit))
        p.n += len(v)

    def sides(s, n):
        return max(4 if s.lod in (3, "C") else 5, int(round(n * SIDES[s.lod]))) if s.lod else n

    # ---- shapes
    def box(s, x, y, z, w, d, h, m="paint", c="cccccc", rz=0.0, bev=None):
        """Centred on x, y and standing on z."""
        a = np.array([w, d, h]) / 2
        bev = (min(.05, .16 * min(w, d, h)) if min(w, d, h) > .07 else 0) if bev is None else bev
        if s.lod != 0 or bev <= 0:
            v = [(i * a[0], j * a[1], k * a[2]) for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        else:
            v, f = chamfer(a, bev)
        with s.at(x, y, z + h / 2, rz):
            s.add(v, f, m, c)

    def beam(s, p, q, w=.1, h=.1, m="paint", c="cccccc"):
        p, q = Vector(p), Vector(q)
        d = q - p
        L = d.length
        if L < 1e-6:
            return
        R = d.to_track_quat("Y", "Z").to_matrix().to_4x4()
        s.stack.append(s.M.copy())
        s.M = s.M @ Matrix.Translation((p + q) / 2) @ R
        s.box(0, 0, -h / 2, w, L, h, m, c, bev=0)
        s.M = s.stack.pop()

    def cyl(s, p, q, r, m="paint", c="cccccc", r2=None, n=14, cap=True):
        s.lathe([(0, r), ((Vector(q) - Vector(p)).length, r if r2 is None else r2)], p, q, m, c, n, cap)

    def lathe(s, prof, p=(0, 0, 0), q=(0, 0, 1), m="paint", c="cccccc", n=14, cap=True):
        """prof: (distance along p->q, radius) pairs."""
        p, d = Vector(p), Vector(q) - Vector(p)
        n = s.sides(n)
        R = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        v = [(r * cos(tau * i / n), r * sin(tau * i / n), z) for z, r in prof for i in range(n)]
        f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
        if cap:
            f += [tuple(range(n - 1, -1, -1)), tuple(range(len(v) - n, len(v)))]
        s.stack.append(s.M.copy())
        s.M = s.M @ Matrix.Translation(p) @ R
        s.add(v, f, m, c, .012, not cap)               # an open shell keeps the side it was given
        s.M = s.stack.pop()

    def ball(s, x, y, z, r, m="paint", c="cccccc", n=12, sq=1.0):
        k = max(3, s.sides(n) // 2)
        s.lathe([(-r * sq * cos(pi * i / k), max(.002, r * sin(pi * i / k))) for i in range(k + 1)], (x, y, z), (x, y, z + 1), m, c, n, False)

    def ring(s, x, y, z, R, r, m="paint", c="cccccc", axis="z", n=20, k=6, a0=0.0, a1=tau):
        n, k = s.sides(n), max(4, s.sides(k))
        full = abs(a1 - a0 - tau) < 1e-6
        e = {"z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "x": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "y": ((0, 0, 1), (1, 0, 0), (0, 1, 0))}[axis]
        e = [np.array(q, float) for q in e]
        rows = n if full else n + 1
        v = [np.array((x, y, z)) + (R + r * cos(tau * j / k)) * (e[0] * cos(t) + e[1] * sin(t)) + r * sin(tau * j / k) * e[2] for t in (a0 + (a1 - a0) * i / n for i in range(rows)) for j in range(k)]
        f = [(i * k + j, ((i + 1) % rows) * k + j, ((i + 1) % rows) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
        s.add(v, f, m, c, .012)

    def prism(s, pts, a, b, m="paint", c="cccccc", axis="z", caps=True):
        """A 2D outline (counter-clockwise) pushed from a to b. axis x takes (y, z) points, axis y takes (x, z)."""
        n = len(pts)
        mk = {"z": lambda p, t: (p[0], p[1], t), "x": lambda p, t: (t, p[0], p[1]), "y": lambda p, t: (p[0], t, p[1])}[axis]
        v = [mk(p, a) for p in pts] + [mk(p, b) for p in pts]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        if caps:
            f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        if (axis == "y") != (b < a):
            f = [q[::-1] for q in f]
        s.add(v, f, m, c)
