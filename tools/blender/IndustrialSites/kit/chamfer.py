"""The bevelled box used by LOD0."""


def chamfer(a, b):
    """A box with every edge cut: 24 corners, 26 faces."""
    v, idx = [], {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                g = (sx, sy, sz)
                for ax in range(3):
                    idx[g, ax] = len(v)
                    v.append([g[i] * (a[i] if i == ax else a[i] - b) for i in range(3)])
    f = []
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for t in (-1, 1):
            def g(i, j):
                k = [0, 0, 0]
                k[ax], k[u], k[w] = t, i, j
                return tuple(k)
            q = [idx[g(i, j), ax] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f.append(tuple(q if t > 0 else q[::-1]))
        for i in (-1, 1):
            for j in (-1, 1):
                e = [0, 0, 0]
                e[u], e[w] = i, j
                lo, hi = list(e), list(e)
                lo[ax], hi[ax] = -1, 1
                q = [idx[tuple(lo), u], idx[tuple(hi), u], idx[tuple(hi), w], idx[tuple(lo), w]]
                f.append(tuple(q if i * j < 0 else q[::-1]))
    for (g, ax), k in list(idx.items()):
        if ax == 0:
            q = (idx[g, 0], idx[g, 1], idx[g, 2])
            f.append(q if g[0] * g[1] * g[2] > 0 else q[::-1])
    return v, f
