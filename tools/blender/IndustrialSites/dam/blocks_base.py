"""The dam body in curved blocks, the spillway bays, the crest road and its fittings: part 1 of 2."""
from kit.assets import asset
from kit.house import hook
from kit.running import *  # noqa: F401,F403
from .shape import BAY, CREST, GR, LIFTS, R, SILL, STEP, polar, thick

C = "dam_structure"
DC, DD = "c9c3b4", "aea798"


def skin(b, rows, a0, a1, n, m="concrete", c=DC, jit=.02):
    """Sweep a profile of (r, z) through an angle range about the arch centre, relative to the block origin."""
    n = {0: n, 1: max(2, n // 2)}.get(b.lod, 2)
    v = [polar(r, a0 + (a1 - a0) * i / n, z) for i in range(n + 1) for r, z in rows]
    k = len(rows)
    b.add(v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)], m, c, jit, True)


def cap(b, a0, a1):
    """Top of the block just under the road, left open where a lift shaft comes through."""
    z, r1 = CREST - .05, R - thick(CREST)
    for a in (c * STEP for c in LIFTS):
        if a0 < a < a1:
            g, o, i = .42, GR + 5.4, GR + 1.8
            skin(b, [(R, z), (r1, z)], a0, a - g, 3)
            skin(b, [(R, z), (r1, z)], a + g, a1, 3)
            skin(b, [(R, z), (o, z)], a - g, a + g, 1)
            skin(b, [(i, z), (r1, z)], a - g, a + g, 1)
            return
    skin(b, [(R, z), (r1, z)], a0, a1, 4)


def block(b, a0, a1, base, ribs, lo=12.0):
    """Upstream face, crest, downstream face down to `lo`, ribs and string courses."""
    ox, oy, _ = polar(R, (a0 + a1) / 2)
    zs = [lo] + [z for z in range(26, 168, 14)] + [168, CREST]
    with b.at(-ox, -oy, 0):
        skin(b, [(R, base), (R, CREST)], a0, a1, 4)
        cap(b, a0, a1)
        for z0, z1 in zip(zs, zs[1:]):
            skin(b, [(R - thick(z1), z1), (R - thick(z0), z0)], a0, a1, 4, c=DC if (z0 // 14) % 2 else "c2bbab")
            if b.lod in (0, 1):
                skin(b, [(R - thick(z0) - .5, z0 + .5), (R - thick(z0) - .7, z0 + .1), (R - thick(z0) - .1, z0 - .6)], a0, a1, 4, c=DD)
        for k in range(ribs):
            a = a0 + (a1 - a0) * (k + .5) / ribs
            pts = [(R - thick(z), z) for z in (30, 60, 90, 120, 146)]
            for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
                p, q = polar(r0 - 1, a, z0), polar(r1 - 1, a, z1)
                b.beam(p, q, 3.2, 3.4, "concrete", DD)


def bay(b):
    """One spillway bay on the crown axis: ogee, chute, flip lip and half piers. Turned into place eight times."""
    a0, a1 = -BAY / 2, BAY / 2
    if True:
        prof = [(R, -14), (R, SILL - 4), (R - 1.2, SILL - 1), (R - 4, SILL), (R - 8, SILL - 1.5), (R - 12, SILL - 6)]
        prof += [(R - thick(z) - 1.5, z) for z in range(int(SILL) - 18, 20, -14)] + [(R - thick(14) - 2, 14), (R - thick(8) - 5, 6), (R - thick(4) - 12, 2.5), (R - thick(0) - 20, 3.5), (R - thick(0) - 20, -6)]
        skin(b, prof, a0, a1, 2, c="bdb6a7")
        for s in (a0, a1):
            for z in range(14, int(SILL) - 10, 14):
                p, q = polar(R - thick(z) - 2.2, s, z), polar(R - thick(z + 14) - 2.2, s, z + 14)
                b.beam(p, q, 1.3, 3.6, "concrete", DD)
            x, y, _ = polar(R - 8.5, s)
            b.box(x, y, SILL - 10, 1.8, 20, CREST - SILL + 8.6, "concrete", DC, -s * pi / 180, 0)
            x, y, _ = polar(R - thick(0) - 8, s)
            b.box(x, y, -4, 1.3, 26, 13, "concrete", DD, -s * pi / 180, 0)


def road(b, bridge, lift=False):
    """Ten metres of crest: carriageway, walks, parapets. Local +y points upstream; the arch axis is x = 0."""
    w, r0, r1 = 10.04, -19.5, -6.2                         # y offsets from the upstream face
    if bridge:
        for y in (-18, -13, -8):
            b.box(0, y, -1.6, w, .8, 1.3, "concrete", DD, bev=0)
    b.box(0, (r0 + r1) / 2, -.35, w, r1 - r0, .35, "concrete", DC, bev=0)
    b.box(0, -12.8, 0, w, 7.6, .06, "asphalt", "6b7075", bev=0)
    for y in (-17.9, -7.7):
        b.box(0, y, 0, w, 2.2, .2, "concrete", "d6d0c2", bev=0)
    b.box(0, -12.8, .06, 4, .16, .012, "paint", WHT, bev=0)
    for y in (r0 + .25, r1 - .2):                          # the walk opens toward the lift door
        for x0, x1 in ((-w / 2, -3.2), (4.3, w / 2)) if lift and y > r0 + 1 else ((-w / 2, w / 2),):
            b.box((x0 + x1) / 2, y, .2, x1 - x0, .3, .55, "concrete", DC, bev=0)
            rail(b, [(x0, y, .7), (x1, y, .7)], .5, TEA, kick=False)
    if not bridge:
        if lift:                                           # opening for the shaft; the tower brings its own floor
            for x, y, p, q in ((0, -5.7, w, 1), (0, -.7, w, 1.8), (-4.2, -3.4, 1.65, 3.6), (4.75, -3.4, .55, 3.6)):
                b.box(x, y, -.35, p, q, .35, "concrete", "b7b0a1", bev=0)
        else:
            b.box(0, -3, -.35, w, 6.4, .35, "concrete", "b7b0a1", bev=0)
        b.box(0, -.15, 0, w, .35, 1.05, "concrete", DC, bev=0)
        for y in (-4.6, -1.4):
            b.box(0, y, 0, w, .12, .12, "steel", DGR, bev=0)
