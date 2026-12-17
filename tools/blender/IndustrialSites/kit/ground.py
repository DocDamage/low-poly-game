"""Height-field terrain: shaping with numpy, then chunk export with four LODs and skirts."""
import time
import bpy
import numpy as np
from .assets import OUT
from .cook import lin, material
from .textures import SETS
from .ground_mesh import *  # noqa: F401,F403


class Ground:
    def __init__(s, x0, x1, y0, y1, cell, chunk=200):
        s.x0, s.y0, s.cell, s.chunk = x0, y0, cell, chunk
        s.nx, s.ny = round((x1 - x0) / cell), round((y1 - y0) / cell)
        s.X, s.Y = np.meshgrid(x0 + np.arange(s.nx + 1) * cell, y0 + np.arange(s.ny + 1) * cell)
        s.H = np.zeros(s.X.shape)
        s.paved = np.zeros(s.X.shape, int)                 # 0 natural, 1 gravel road, 2 asphalt, 3 packed yard
        s.hole = np.zeros((s.ny, s.nx), bool)

    def at(s, x, y):
        """Height on the LOD0 triangles."""
        u, v = np.clip((np.asarray(x, float) - s.x0) / s.cell, 0, s.nx - 1e-6), np.clip((np.asarray(y, float) - s.y0) / s.cell, 0, s.ny - 1e-6)
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u - i, v - j
        h00, h10, h01, h11 = s.H[j, i], s.H[j, i + 1], s.H[j + 1, i], s.H[j + 1, i + 1]
        one = np.where(a >= b, h00 + a * (h10 - h00) + b * (h11 - h10), h00 + b * (h01 - h00) + a * (h11 - h01))
        two = np.where(a + b <= 1, h00 + a * (h10 - h00) + b * (h01 - h00), h11 + (1 - a) * (h01 - h11) + (1 - b) * (h10 - h11))
        return np.where(np.abs(h00 - h11) <= np.abs(h10 - h01), one, two)

    def near(s, pts):
        """Distance to a polyline and the interpolated third coordinate there."""
        best, z = np.full(s.X.shape, 1e9), np.zeros(s.X.shape)
        for p, q in zip(pts, pts[1:]):
            dx, dy = q[0] - p[0], q[1] - p[1]
            L2 = dx * dx + dy * dy
            if L2 < 1e-9:
                continue
            m = 90                                         # only cells near the segment matter
            w = (s.X > min(p[0], q[0]) - m) & (s.X < max(p[0], q[0]) + m) & (s.Y > min(p[1], q[1]) - m) & (s.Y < max(p[1], q[1]) + m)
            X, Y = s.X[w], s.Y[w]
            t = np.clip(((X - p[0]) * dx + (Y - p[1]) * dy) / L2, 0, 1)
            d = np.hypot(X - p[0] - t * dx, Y - p[1] - t * dy)
            b, zz = best[w], z[w]
            n = d < b
            b[n], zz[n] = d[n], (p[2] + t * (q[2] - p[2]))[n]
            best[w], z[w] = b, zz
        return best, z

    def road(s, pts, half=5, cut=1.4, fill=.8, kind=1, reach=80):
        """Bench a road into the land: level across, sides no steeper than cut above and fill below."""
        d, z = s.near(pts)
        w = d < reach
        e = np.maximum(0, d - half - s.cell)
        s.H[w] = np.clip(s.H, z - e * fill, z + e * cut)[w]
        s.paved[d < half] = kind

    def pad(s, x, y, w, d, z=None, rz=0.0, kind=3, margin=14):
        """Level a rectangular site."""
        c, n = np.cos(rz), np.sin(rz)
        u, v = np.abs((s.X - x) * c + (s.Y - y) * n) - w / 2, np.abs(-(s.X - x) * n + (s.Y - y) * c) - d / 2
        e = np.hypot(np.maximum(u, 0), np.maximum(v, 0))
        z = float(s.at(x, y)) if z is None else z
        t = 1 - smooth(s.cell, margin, e)
        s.H = s.H * (1 - t) + z * t
        if kind:
            s.paved[(u < 0) & (v < 0)] = kind
        return z

    def cut_hole(s, x0, x1, y0, y1, above=-1e9):
        """Remove surface cells so a tunnel mouth can open."""
        cx, cy = s.X[:-1, :-1] + s.cell / 2, s.Y[:-1, :-1] + s.cell / 2
        s.hole |= (cx > x0) & (cx < x1) & (cy > y0) & (cy < y1) & (np.maximum(s.H[:-1, :-1], s.H[1:, :-1]) > above)

    # ---- export
    def mesh(s, name, ci, cj, step, paint):
        n = round(s.chunk / s.cell)
        i0, j0 = ci * n, cj * n
        I = np.arange(i0, min(i0 + n, s.nx) + 1, step)
        J = np.arange(j0, min(j0 + n, s.ny) + 1, step)
        X, Y, Z = s.X[np.ix_(J, I)], s.Y[np.ix_(J, I)], s.H[np.ix_(J, I)]
        k = len(I)
        a, b = np.meshgrid(np.arange(k - 1), np.arange(len(J) - 1))
        q = (b * k + a).ravel()
        z = Z.ravel()                                      # split each cell along its flatter diagonal so cliffs stay clean
        one = (np.abs(z[q] - z[q + k + 1]) <= np.abs(z[q + 1] - z[q + k]))[:, None]
        T = np.stack([np.where(one, np.column_stack([q, q + 1, q + k + 1]), np.column_stack([q, q + 1, q + k])),
                      np.where(one, np.column_stack([q, q + k + 1, q + k]), np.column_stack([q + 1, q + k + 1, q + k]))], 1)
        flat = s.paved[np.ix_(J, I)].ravel()
        whole = np.stack([flat[q], flat[q + 1], flat[q + k], flat[q + k + 1]]).min(0)
        if step <= 4:
            h = s.hole[np.ix_(J[:-1], I[:-1])].ravel()
            if step > 1:
                h = h & False
            T, whole = T[~h], whole[~h]
        V = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
        P = V[T.reshape(-1, 3)]                            # triangles, flat shaded
        pav = flat[T.reshape(-1, 3)]
        pav[(np.repeat(whole, 2) == 0) & (np.sort(pav, 1)[:, 1] == 3)] = 0  # square yards keep square edges
        drop = s.cell * step * 1.5 + 1
        edge = [(np.arange(k), 1), (np.arange(k) + k * (len(J) - 1), -1), (np.arange(len(J)) * k, -1), (np.arange(len(J)) * k + k - 1, 1)]
        sk = []
        for e, o in edge:
            p, r = V[e[:-1]], V[e[1:]]
            d = np.array([0, 0, drop])
            f = np.stack([p, p - d, r - d, p, r - d, r], 1).reshape(-1, 3, 3)
            sk.append(f if o > 0 else f[:, ::-1])
        nm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        nm /= np.maximum(np.linalg.norm(nm, axis=1, keepdims=True), 1e-9)
        c = P.mean(1)
        mat, rgb = paint(c[:, 0], c[:, 1], c[:, 2], nm[:, 2], np.sort(pav, 1)[:, 1])
        S = np.concatenate(sk)
        near = np.clip(((S[:, 0, 1] - Y[0, 0]) // (s.cell * step)).astype(int), 0, len(J) - 2) * 0
        P, mat, rgb = np.concatenate([P, S]), np.concatenate([mat, np.full(len(S), mat[near[0]] if len(near) else 0)]), np.concatenate([rgb, np.tile(rgb.mean(0), (len(S), 1))])
        org = np.array([s.x0 + ci * s.chunk, s.y0 + cj * s.chunk, 0])
        return tri_mesh(name, P - org, mat, rgb, org)

    def export(s, out, paint):
        (out / "chunks").mkdir(parents=True, exist_ok=True)
        for f in (out / "chunks").glob("*.glb"):
            f.unlink()
        t0, n = time.time(), 0
        for cj in range(int(np.ceil(s.ny * s.cell / s.chunk))):
            for ci in range(int(np.ceil(s.nx * s.cell / s.chunk))):
                clear()
                for k, step in enumerate((1, 2, 4, 8)):
                    bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"L{k}", s.mesh(f"L{k}", ci, cj, step, paint)))
                write(out / "chunks" / f"{ci}_{cj}.glb")
                n += 1
        s.H.astype("<f4").tofile(out / "height.f32")
        s.hole.astype(np.uint8).tofile(out / "hole.u8")
        print(f"DONE terrain {n} chunks, {time.time() - t0:.0f}s")


def far_ring(out, fn, paint, box, reach, cell):
    """Coarse land around the playable area so the horizon is never empty."""
    x0, x1, y0, y1 = box
    xs, ys = np.arange(x0 - reach, x1 + reach + 1, cell), np.arange(y0 - reach, y1 + reach + 1, cell)
    X, Y = np.meshgrid(xs, ys)
    Z = fn(X, Y)
    inner = (X > x0 + 1) & (X < x1 - 1) & (Y > y0 + 1) & (Y < y1 - 1)
    Z = np.where(inner, Z - 60, Z)
    V, k = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()]), len(xs)
    a, b = np.meshgrid(np.arange(k - 1), np.arange(len(ys) - 1))
    q = (b * k + a).ravel()
    c = V[q] + [cell / 2, cell / 2, 0]
    q = q[~((c[:, 0] > x0 + cell) & (c[:, 0] < x1 - cell) & (c[:, 1] > y0 + cell) & (c[:, 1] < y1 - cell))]
    P = V[np.concatenate([np.column_stack([q, q + 1, q + k + 1]), np.column_stack([q, q + k + 1, q + k])])]
    nm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    nz = nm[:, 2] / np.maximum(np.linalg.norm(nm, axis=1), 1e-9)
    m = P.mean(1)
    mat, rgb = paint(m[:, 0], m[:, 1], m[:, 2], nz, np.zeros(len(P), int))
    clear()
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("far", tri_mesh("far", P, mat, rgb)))
    write(out / "far.glb")
    print("DONE far ring", len(P), "tris")
