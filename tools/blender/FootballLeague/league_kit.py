"""Teams, jerseys and helmets for the New Avalon football league.

Same body parts and pivots as FootballPlayers (resident.gd rig). Colours are literal vertex colours.
"""
import importlib.util
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Avalon1928"))
import avalon1928_kit as kit
from avalon1928_kit import *
HERE = kit.HERE = Path(__file__).resolve().parent     # the star import brings in the 1928 folder
_s = importlib.util.spec_from_file_location("fb_team", HERE.parent / "FootballPlayers" / "build_football_team.py")
fb = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fb)

WHITE, DARK = "f6f1e4", "1c2029"
kit.EMISSIVE = ("ffe89a", "7ff0ff", "fff27a")


class M(kit.Builder, fb.MeshBuilder):
    def build_mesh(self, name, coll):
        used = sorted({i for f in self.faces for i in f})   # the recolour pass can leave loose verts
        at = {v: k for k, v in enumerate(used)}
        self.verts[:] = [self.verts[i] for i in used]
        self.faces[:] = [tuple(at[i] for i in f) for f in self.faces]
        return super().build_mesh(name, coll)

    def refine(self, start, fn):
        """fn(colour, centroid) returns the new colour, or None to drop the face."""
        faces, cols = self.faces[:start], self.colors[:start]
        for f, c in zip(self.faces[start:], self.colors[start:]):
            mid = sum((Vector(self.verts[i]) for i in f), Vector()) / len(f)
            c = fn(c, mid)
            if c is not None:
                faces.append(f)
                cols.append(c)
        self.faces[:], self.colors[:] = faces, cols


# key, place, nickname, mascot name, (primary, secondary, accent), jersey, sleeve,
# helmet (shell, pattern, stripe, facemask, cage), emblem, sample number, number colour
TEAMS = [
    ("Owls", "Bell Street", "Night Owls", "Hoot Gibbons", ("2d2a5a", "8f7bd0", "f2c14e"), "yoke", "cuff", ("2d2a5a", "crown", "f2c14e", "f2c14e", "qb"), "owl", "12", "f2c14e"),
    ("Lobsters", "Pier Seven", "Lobsters", "Thermidor", ("c2342b", WHITE, "1f3350"), "hoops", "hoops", (WHITE, "solid", "c2342b", "1f3350", "line"), "claw", "7", "1f3350"),
    ("Foxes", "East Ridge", "Foxes", "Rusty Vale", ("e0702a", "3b2a26", WHITE), "sash", "band", ("e0702a", "rear", "3b2a26", "3b2a26", "rb"), "fox", "21", WHITE),
    ("Moose", "North County", "Moose", "Big Antler Al", ("5a3a26", "d9b06b", "2f5d46"), "band", "band", ("5a3a26", "solid", "d9b06b", "d9b06b", "line"), "antler", "64", WHITE),
    ("Hammerheads", "Harbor", "Hammerheads", "Mallet", ("1d6f8c", "a9dbe0", "11222f"), "waves", "cuff", ("a9dbe0", "low", "1d6f8c", "11222f", "rb"), "fin", "54", WHITE),
    ("Bullfrogs", "Reservoir", "Bullfrogs", "Croak Monsieur", ("3f8a3a", "e8d84a", "1e3a24"), "side", "solid", ("3f8a3a", "solid", "e8d84a", "e8d84a", "qb"), "frog", "8", "e8d84a"),
    ("Rhinos", "Quarry Hill", "Rhinos", "Gravel", ("5c6470", "c9ced6", "d4442e"), "chevron", "band", ("5c6470", "low", "d4442e", "d4442e", "line"), "horn", "90", WHITE),
    ("Snappers", "River Bend", "Snappers", "Sheldon Hardback", ("2c6b57", "c98f3a", "efe2b8"), "argyle", "cuff", ("c98f3a", "checker", "2c6b57", "2c6b57", "rb"), "shell", "55", "efe2b8"),
    ("Billies", "Summit", "Billy Goats", "Gruff McGrath", (WHITE, "2a4b8d", "d4a437"), "pinstripe", "hoops", ("2a4b8d", "solid", WHITE, WHITE, "kicker"), "ram", "1", "2a4b8d"),
    ("Wolves", "Timber Gap", "Timberwolves", "Howl Holliday", ("39424f", "8fb4cf", "e9eef2"), "zigzag", "solid", ("39424f", "rear", "8fb4cf", "8fb4cf", "rb"), "moon", "24", "e9eef2"),
    ("Raccoons", "Back Alley", "Raccoons", "Bandit Binsley", ("6b6b75", "16161c", "8ee04a"), "quarters", "split", ("16161c", "split", "8ee04a", "8ee04a", "qb"), "mask", "13", "8ee04a"),
    ("Roosters", "Sunrise Flats", "Roosters", "Colonel Crow", ("f0b429", "b3261e", "234f3c"), "sunburst", "band", ("b3261e", "crown", "f0b429", "f0b429", "qb"), "comb", "6", WHITE),
    ("Stingers", "Clover Park", "Stingers", "Buzz Aldo", ("f5c518", "1c1c22", WHITE), "stripes", "hoops", ("f5c518", "bands", "1c1c22", "1c1c22", "rb"), "hex", "88", WHITE),
    ("Pigeons", "Union Square", "Pigeons", "Coo Reeves", ("7f8fa8", "5c3f86", "3fa98f"), "ombre", "cuff", ("7f8fa8", "crown", "5c3f86", "3fa98f", "qb"), "wing", "11", WHITE),
    ("Ironworks", "Foundry", "Ironworks", "Rivet", ("a8adb5", "e06a1f", "2b2f38"), "plate", "split", ("a8adb5", "low", "e06a1f", "2b2f38", "line"), "gear", "99", "2b2f38"),
    ("Dragons", "Lantern Row", "Dragons", "Ember", ("7a1f5c", "f08a24", "2fb3a0"), "flames", "solid", ("7a1f5c", "checker", "f08a24", "f08a24", "rb"), "flame", "5", WHITE),
    ("Saguaros", "Dry Wells", "Saguaros", "Prickly Pete", ("d99a5b", "2f7d4f", "e25c8a"), "center", "band", ("2f7d4f", "solid", "e25c8a", "d99a5b", "kicker"), "cactus", "42", WHITE),
    ("Thunderheads", "High Plains", "Thunderheads", "Boomer", ("26406e", "ffd23e", "c7d3e3"), "bolt", "split", ("c7d3e3", "crown", "26406e", "ffd23e", "line"), "bolt", "77", WHITE),
    ("Beacons", "Lighthouse Point", "Beacons", "Captain Beam", (WHITE, "cf3b34", "1c3d6b"), "halves", "solid", (WHITE, "bands", "cf3b34", "1c3d6b", "qb"), "beacon", "10", "1c3d6b"),
    ("Moonshots", "Launch Coast", "Moonshots", "Major Tomlin", ("12183a", "e7e9ef", "ff6b3d"), "orbit", "cuff", ("e7e9ef", "rear", "ff6b3d", "ff6b3d", "qb"), "planet", "51", WHITE),
    ("Walruses", "Ice Harbor", "Walruses", "Tusk Tuskegan", ("a9cfe6", "734a37", "16304a"), "collar", "band", ("734a37", "low", "a9cfe6", "a9cfe6", "line"), "tusks", "79", "16304a"),
    ("Octopi", "Old Docks", "Octopi", "Inky Delgado", ("b04a8f", "2b1a4a", "7fd6c9"), "dots", "hoops", ("2b1a4a", "solid", "7fd6c9", "b04a8f", "rb"), "tentacle", "80", "7fd6c9"),
    ("AllStars", "League", "All-Stars", None, ("14224a", "c8102e", WHITE), "stars", "split", (WHITE, "split3", "c8102e", "14224a", "qb"), "star", "28", WHITE),
]

# ---------------------------------------------------------------- jerseys
SIZES = {"player": (.188, .256, .140, .172), "mascot": (.210, .265, .155, .180)}


def torso_profile(size):
    ww, ws, dw, dc = SIZES[size]
    return [(-.02, ww, dw), (.065, ww + .006, dw + .004), (.24, ww + .026, dw + .016), (.375, ws, dc), (.455, ws - .008, dc - .014), (.502, .126, .116)]


def at_height(prof, z):
    for (z0, a0, b0), (z1, a1, b1) in zip(prof, prof[1:]):
        if z <= z1:
            t = max(0, (z - z0) / (z1 - z0))
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return prof[-1][1:]


def tri(t):
    return abs((t % 1) * 2 - 1) * 2 - 1


def sleeve_base(style, P, S, s):
    if style in ("halves", "quarters"):
        return P if (s < 0) == (style == "halves") else S
    return S if style in ("yoke", "collar", "chevron", "stars") else P


def design(style, P, S, A):
    """(border heights, vertical shift of the borders by angle, colour by height / degrees from chest centre / column)."""
    flat = lambda a: 0
    return {
        "yoke": ([.34, .365], flat, lambda z, d, j: S if z > .365 else A if z > .34 else P),
        "hoops": ([.04, .09, .16, .21, .28, .33, .4], flat, lambda z, d, j: S if .04 < z < .09 or .16 < z < .21 or .28 < z < .33 or z > .4 else P),
        "sash": ([.15, .18, .3, .33], lambda a: .11 * cos(a), lambda z, d, j: S if .18 < z < .3 else A if .15 < z < .33 else P),
        "band": ([.14, .16, .33, .35], flat, lambda z, d, j: S if .16 < z < .33 else A if .14 < z < .35 else P),
        "waves": ([.06, .1], lambda a: .022 * sin(6 * a), lambda z, d, j: A if z < .06 else S if z < .1 else P),
        "side": ([], flat, lambda z, d, j: S if 64 < abs(d) < 116 else A if 56 < abs(d) < 124 else P),
        "chevron": ([.16, .2, .24, .28], lambda a: -.1 + .2 * abs(cos(a)), lambda z, d, j: A if .16 < z < .2 or .24 < z < .28 else S if z > .28 else P),
        "argyle": ([.02 + .04 * k for k in range(12)], flat, lambda z, d, j: S if (int((z + .02) / .04) + j // 2) % 4 == 0 else P),
        "pinstripe": ([], flat, lambda z, d, j: S if j % 4 == 0 else P),
        "zigzag": ([.11, .2], lambda a: .035 * tri(a * 8 / tau), lambda z, d, j: A if z < .11 else S if z < .2 else P),
        "quarters": ([.2], flat, lambda z, d, j: P if (z > .2) == (d > 0) else S),
        "sunburst": ([], flat, lambda z, d, j: S if (j // 3) % 2 else P),
        "stripes": ([.08, .17, .26, .35, .44], flat, lambda z, d, j: S if .08 < z < .17 or .26 < z < .35 or z > .44 else P),
        "ombre": ([.05, .12, .19, .455], flat, lambda z, d, j: S if z < .05 else "6a5894" if z < .12 else "75749f" if z < .19 else A if z > .455 else P),
        "plate": ([.1, .12, .36, .38], flat, lambda z, d, j: A if .1 < z < .12 or .36 < z < .38 else S if 52 < abs(d) < 128 and .12 < z < .36 else P),
        "flames": ([.08, .14], lambda a: .05 * tri(a * 12 / tau), lambda z, d, j: S if z < .08 else "f6c544" if z < .14 else P),
        "center": ([], flat, lambda z, d, j: S if abs(d) < 30 or abs(d) > 150 else A if abs(d) < 38 or abs(d) > 142 else P),
        "bolt": ([.34, .395], lambda a: .05 * tri(a * 4 / tau), lambda z, d, j: S if .34 < z < .395 else P),
        "halves": ([], flat, lambda z, d, j: P if d > 0 else S),
        "orbit": ([.2, .22, .31, .33], lambda a: .09 * sin(a), lambda z, d, j: A if .2 < z < .22 or .31 < z < .33 else P),
        "collar": ([.05, .07, .36, .4], lambda a: -.07 * abs(sin(a)) ** 3, lambda z, d, j: S if z > .4 else A if z > .36 or .05 < z < .07 else P),
        "dots": ([.04 * k for k in range(1, 12)], flat, lambda z, d, j: S if int((z + .02) / .04) % 2 and (j // 2 + int(z / .08)) % 4 == 0 else P),
        "stars": ([], flat, lambda z, d, j: S if 56 < abs(d) < 124 else P),
    }[style]


def jersey(m, team, size):
    """Torso with colour borders lying on mesh edges, so every stripe is crisp."""
    (P, S, A), style = team[4], team[5]
    prof, n = torso_profile(size), 48
    edges, warp, col = design(style, P, S, A)
    edges = [round(e, 4) for e in edges]
    zs = sorted(set(edges + [p[0] for p in prof] + [round(-.02 + k * .0522, 4) for k in range(1, 10)]))
    zs = [z for z in zs if z in edges or z in (-.02, .502) or all(abs(z - e) > .016 for e in edges)]
    rows = []
    for z in zs:
        fade = max(0, min(1, (z + .02) / .13, (.502 - z) / .13))
        row = []
        for j in range(n):
            a = j * tau / n
            q = z + warp(a) * fade
            rx, ry = at_height(prof, q)
            row.append((rx * cos(a), ry * sin(a), q))
        rows.append(row)
    for k in range(len(rows) - 1):
        o, mid = len(m.verts), (zs[k] + zs[k + 1]) / 2
        m.verts.extend(rows[k] + rows[k + 1])
        for j in range(n):
            b = (j + 1) % n
            d = ((j + .5) / n * 360 - 90 + 180) % 360 - 180
            m.faces.append((o + j, o + b, o + b + n, o + j + n))
            m.colors.append(col(mid, d, j))
    for row in (rows[0], rows[-1]):                        # dark openings at hem and neck
        o = len(m.verts)
        m.verts.extend(row)
        m.faces.append(tuple(range(o, o + n)))
        m.colors.append(DARK)
    ww, ws, dw, dc = SIZES[size]
    for s in (-1, 1):
        m.oval(s * (ws - .041), 0, .415, .062, .118, .078, sleeve_base(style, P, S, s), tilt_y=-.16 * s, n=12, m=7)
        m.strand([(s * .105, dc - .064, .494, .015), (s * .062, dc - .022, .454, .015), (0, dc - .004, .414, .015)], A, 6)
    m.band(.482, .132, .12, .026, A, n=22)
    m.band(-.026, ww + .004, dw + .004, .02, A, n=24)
    if style == "stars":
        for s in (-1, 1):
            for z in (.07, .17, .27):
                x = at_height(prof, z)[0]
                m.surface([[(s * (x + d), u * .036, z + v * .036) for u, v in star()] for d in (-.004, .006)], WHITE)
    number, ink = team[9], team[10]
    edge = WHITE if ink in ("1f3350", "2a4b8d", "1c3d6b", "16304a", "2b2f38") else DARK
    for side, z, k in ((1, .248, 1.0), (-1, .26, 1.1)):     # outline first, then the numeral on top
        numeral(m, number, side, z, k, edge, size, .0055, 0)
        numeral(m, number, side, z, k, ink, size, 0, .006)


O8 = [(-.3, 1), (.3, 1), (.68, .7), (.68, .3), (.3, .06), (.76, -.2), (.76, -.7), (.35, -1), (-.35, -1), (-.76, -.7), (-.76, -.2), (-.3, .06), (-.68, .3), (-.68, .7), (-.3, 1)]
GLYPH = {"0": [[(-.5, 1), (.5, 1), (.8, .65), (.8, -.65), (.5, -1), (-.5, -1), (-.8, -.65), (-.8, .65), (-.5, 1)]],
         "1": [[(-.45, .62), (.1, 1), (.1, -1)], [(-.5, -1), (.65, -1)]],
         "2": [[(-.75, .6), (-.35, 1), (.45, 1), (.8, .6), (.75, .15), (-.75, -1), (.8, -1)]],
         "3": [[(-.75, 1), (.75, 1), (.0, .2), (.5, .15), (.8, -.2), (.8, -.65), (.4, -1), (-.4, -1), (-.8, -.65)]],
         "4": [[(.45, -1), (.45, 1), (-.8, -.35), (.85, -.35)]],
         "5": [[(.75, 1), (-.7, 1), (-.75, .1), (.4, .15), (.8, -.15), (.8, -.68), (.35, -1), (-.5, -1), (-.8, -.72)]],
         "6": [[(.65, .78), (.25, 1), (-.45, 1), (-.8, .55), (-.8, -.65), (-.4, -1), (.45, -1), (.8, -.65), (.8, -.1), (.4, .15), (-.75, .05)]],
         "7": [[(-.8, 1), (.8, 1), (-.2, -1)]], "8": [O8],
         "9": [[(.75, -.05), (-.4, -.1), (-.8, .2), (-.8, .65), (-.4, 1), (.4, 1), (.8, .65), (.8, -.6), (.4, -1), (-.5, -1), (-.7, -.8)]]}


def numeral(m, text, side, z0, k, col, size, grow, lift):
    prof = torso_profile(size)
    h, w, xd = .066 * k, .034 * k, -side

    def on(x, z):
        rx, ry = at_height(prof, z)
        return (x, side * (ry * max(.05, 1 - (x / rx) ** 2) ** .5 + .006 + lift), z, .0135 * k + grow)
    for i, ch in enumerate(text):
        cx = 0 if len(text) == 1 else xd * (i * 2 - 1) * .054 * k
        for seg in GLYPH[ch]:
            m.strand([on(cx + xd * px * w, z0 + pz * h) for px, pz in seg], col, 6)


def sleeve(m, team, s, skin=None):
    """Upper arm in the team's cuff design; with skin, the arm below the cuff is filled in."""
    (P, S, A), cuff = team[4], team[6]
    base = sleeve_base(team[5], P, S, s)
    alt = S if base == P else P
    prof = [(-.172, .076, .08), (-.115, .08, .086), (-.03, .09, .096), (.034, .074, .082), (.056, .048, .054)]
    bands = {"solid": [(-.172, base)], "cuff": [(-.172, A), (-.146, base)],
             "band": [(-.172, base), (-.14, A), (-.126, alt), (-.085, A), (-.071, base)],
             "hoops": [(-.172, alt), (-.142, base), (-.112, alt), (-.082, base), (-.052, alt), (-.022, base)],
             "split": [(-.172, alt), (-.092, A), (-.076, base)]}[cuff]
    cuts = sorted({b[0] for b in bands} | {p[0] for p in prof})
    ringat = lambda z: [(at_height(prof, z)[0] * cos(t * tau / 16), at_height(prof, z)[1] * sin(t * tau / 16), z) for t in range(16)]
    for z0, z1 in zip(cuts, cuts[1:]):
        m.surface([ringat(z0), ringat(z1)], [c for z, c in bands if z <= z0 + 1e-6][-1], caps=False)
    for z, c in ((-.172, DARK), (.056, base)):
        o = len(m.verts)
        m.verts.extend(ringat(z))
        m.faces.append(tuple(range(o, o + 16)))
        m.colors.append(c)
    if skin:
        m.lathe([(-.165, .07, .074), (-.282, .068, .072)], skin, 14)


# ---------------------------------------------------------------- helmets
SHELL, STRIPE, CAGE = "010203", "010204", "010205"
RINGS = [(.085, .275, .235), (.155, .308, .268), (.255, .318, .276), (.355, .312, .272), (.445, .282, .246), (.515, .215, .188), (.558, .11, .098)]


def star(n=5, inner=.42, r=1, cx=0, cy=0):
    return [(cx + r * (inner if k % 2 else 1) * sin(k * pi / n), cy + r * (inner if k % 2 else 1) * cos(k * pi / n)) for k in range(2 * n)]


def disk(r=1, cx=0, cy=0, n=12):
    return [(cx + r * cos(k * tau / n), cy + r * sin(k * tau / n)) for k in range(n)]


def emblem(kind, P, S, A):
    """Stacked flat shapes in a unit square, +x towards the facemask."""
    k6 = range(6)
    moon = [(cos(radians(a)), sin(radians(a))) for a in range(60, 301, 24)] + [(.3 + .62 * cos(radians(a)), .78 * sin(radians(a))) for a in range(285, 74, -21)]
    gear = [p for k in range(8) for p in ((cos(k * pi / 4 + t) * r, sin(k * pi / 4 + t) * r) for t, r in ((-.26, .7), (-.15, 1), (.15, 1), (.26, .7)))]
    return {
        "owl": [([(-1, .95), (-.5, .5), (.5, .5), (1, .95), (.95, -.3), (0, -.95), (-.95, -.3)], S), (disk(.42, -.45, .1), A), (disk(.42, .45, .1), A), (disk(.18, -.45, .1, 8), DARK), (disk(.18, .45, .1, 8), DARK), ([(-.16, -.15), (0, -.7), (.16, -.15)], A)],
        "claw": [([(-.9, -.8), (-.5, -.95), (-.1, -.4), (.5, -.35), (.95, .1), (.55, .05), (.15, .15), (.6, .35), (.95, .85), (.3, .95), (-.35, .6), (-.5, 0)], P)],
        "fox": [([(-.95, .95), (-.35, .5), (.35, .5), (.95, .95), (.85, 0), (0, -.95), (-.85, 0)], WHITE), ([(-.35, .45), (.35, .45), (.5, 0), (0, -.9), (-.5, 0)], P), (disk(.15, 0, -.75, 8), DARK), (disk(.1, -.22, .08, 6), DARK), (disk(.1, .22, .08, 6), DARK)],
        "antler": [([(-.12, -1), (.12, -1), (.2, -.3), (.75, -.1), (1, .5), (.72, .25), (.75, .9), (.5, .35), (.35, .95), (.2, .2), (0, .1), (-.2, .2), (-.35, .95), (-.5, .35), (-.75, .9), (-.72, .25), (-1, .5), (-.75, -.1), (-.2, -.3)], S)],
        "fin": [([(-1, -.55), (-.5, .1), (.3, .95), (.35, .2), (.95, -.55)], P), ([(-1, -.65), (1, -.65), (.8, -.95), (-.8, -.95)], A)],
        "frog": [([(-.15, -1), (.15, -1), (.3, -.3), (.95, .25), (.8, .5), (.25, .1), (.2, .9), (-.2, .9), (-.25, .1), (-.8, .5), (-.95, .25), (-.3, -.3)], S)] + [(disk(.22, x, y, 8), S) for x, y in ((-.88, .42), (0, .88), (.88, .42))],
        "horn": [([(-.9, -.6), (.45, -.6), (.6, -.1), (.95, .95), (.25, .3), (-.4, 0)], WHITE), ([(-.95, -.7), (.6, -.7), (.5, -.95), (-.95, -.95)], A)],
        "shell": [(disk(1, n=6), P), (disk(.46, n=6), A)] + [(disk(.2, .7 * cos(k * pi / 3 + .52), .7 * sin(k * pi / 3 + .52), 6), S) for k in k6],
        "ram": [([(.95, -.1), (.75, .65), (.1, .95), (-.6, .7), (-.95, 0), (-.7, -.65), (-.1, -.85), (.35, -.5), (.35, -.05), (0, .2), (-.28, 0), (-.15, -.25), (.05, -.2), (.1, -.4), (-.3, -.5), (-.58, -.05), (-.3, .45), (.2, .5), (.55, .1)], A)],
        "moon": [(moon, A), (star(5, .42, .36, .45, 0), S)],
        "mask": [([(-1, .15), (-.7, .6), (-.2, .35), (.2, .35), (.7, .6), (1, .15), (.6, -.55), (.12, -.1), (-.12, -.1), (-.6, -.55)], WHITE), (disk(.18, -.5, .05, 8), A), (disk(.18, .5, .05, 8), A)],
        "comb": [([(-.9, -.4), (-.95, .25), (-.6, .1), (-.5, .75), (-.15, .3), (.1, .95), (.35, .3), (.7, .6), (.65, 0), (.9, -.4)], P), ([(-.9, -.5), (.9, -.5), (.3, -1)], WHITE)],
        "hex": [(disk(.5, x, y, 6), c) for x, y, c in ((-.5, .45, S), (.5, .45, S), (0, -.42, WHITE))],
        "wing": [([(-1, -.1), (-.6, .55), (.2, .9), (1, .75), (.7, .35), (.85, 0), (.5, -.1), (.5, -.45), (.1, -.4), (-.1, -.8), (-.5, -.5)], WHITE), ([(-.7, -.05), (-.3, .4), (.5, .5), (0, .05)], A)],
        "gear": [(gear, A), (disk(.36, n=10), S)],
        "flame": [([(-.6, -.7), (-.85, 0), (-.5, .45), (-.4, .05), (-.1, .95), (.25, .35), (.4, .6), (.8, -.1), (.55, -.7), (0, -1)], S), ([(-.25, -.75), (-.3, -.3), (0, .25), (.35, -.3), (.25, -.75)], "f6d24a")],
        "cactus": [([(-.22, -1), (.22, -1), (.22, -.35), (.85, -.2), (.85, .45), (.55, .45), (.55, 0), (.22, -.05), (.22, .8), (0, .98), (-.22, .8), (-.22, .15), (-.55, .2), (-.55, .65), (-.85, .65), (-.85, -.05), (-.22, -.2)], P)],
        "bolt": [([(.35, 1), (-.65, -.05), (-.08, -.05), (-.4, -1), (.7, .2), (.12, .2), (.75, 1)], S)],
        "beacon": [([(-.4, -1), (.4, -1), (.22, .25), (-.22, .25)], S), ([(-.33, -.5), (.33, -.5), (.28, -.15), (-.28, -.15)], WHITE), ([(-.2, .3), (.2, .3), (.2, .6), (0, .95), (-.2, .6)], A), ([(.25, .45), (1, .85), (1, .15)], "f2c14e"), ([(-.25, .45), (-1, .85), (-1, .15)], "f2c14e")],
        "planet": [(disk(.6), A), ([(-1.05, -.45), (-.95, -.65), (1.05, .4), (.95, .6)], P), (star(4, .3, .3, .65, -.6), P)],
        "tusks": [([(s * .12, .8), (s * .7, .8), (s * .62, 0), (s * .3, -.95), (s * .22, 0)], WHITE) for s in (-1, 1)],
        "tentacle": [([(-.9, -.95), (-.2, -.95), (.4, -.4), (.5, .2), (.15, .55), (-.2, .35), (-.1, .05), (.1, .15), (.18, -.1), (-.2, -.2), (-.5, .2), (-.3, .8), (.3, .95), (.9, .5), (.95, -.3), (.6, -.95)], A)],
        "star": [(star(), P), (star(5, .42, .64), WHITE), (star(5, .42, .4), S)],
    }[kind]


def decal(m, shape, col, s, level, size=.092, cy=-.03, cz=.285):
    """Lay a flat polygon on the side of the shell, following its curve."""
    def on(u, v, lift):
        y, z = cy + u * size, cz + v * size
        rx, ry = at_height(RINGS, z)
        return (s * (rx * max(.05, 1 - ((y + .012) / ry) ** 2) ** .5 + lift), y, z)
    n, o = len(shape), len(m.verts)
    for lift in (-.004, .011 + .008 * level):
        m.verts.extend(on(u, v, lift) for u, v in shape)
    for j in range(n):
        b = (j + 1) % n
        m.faces.append((o + j, o + b, o + b + n, o + j + n))
        m.colors.append(col)
    m.faces.append(tuple(range(o + n, o + 2 * n)))
    m.colors.append(col)


def helmet(m, team):
    P, S, A = team[4]
    shell, pattern, stripe, cage, style = team[7]
    alt = S if shell == P else P
    start = len(m.faces)
    fb.add_helmet(m, helmet_col=SHELL, stripe_col=STRIPE, mask_col=CAGE, mask_style=style)

    def tone(c, p):
        base = c[0] if isinstance(c, tuple) else c
        if base == HAIR:
            return None
        if base in (STRIPE, CAGE) and abs(p.x) > .296 and abs(p.y + .035) < .07 and abs(p.z - .31) < .05:
            return None                                                      # the old logo discs
        if base != SHELL:
            return {STRIPE: stripe, CAGE: cage}.get(base, c)
        rx, ry = at_height(RINGS, p.z)
        if p.z < .44 and ((p.x / rx) ** 2 + ((p.y + .012) / ry) ** 2) ** .5 < .958:
            return DARK                                                      # padding inside
        back = p.y < -.06
        hit = {"solid": False, "crown": p.z > .44, "rear": back and p.z < .44, "low": p.z < .155, "split": p.x > 0, "split3": back,
               "bands": .155 < p.z < .255 and back or p.z > .515, "checker": p.y < .1 and int(p.z * 10) % 2 == int(p.y * 14 + 20) % 2}[pattern]
        return alt if hit else shell
    m.refine(start, tone)
    marks = emblem(team[8], P, S, A)
    for s in (-1, 1):
        face = alt if pattern == "split" and s > 0 else shell
        if pattern in ("checker", "rear", "split3", "bands") or marks[0][1] == face:
            decal(m, disk(1.25, n=14), WHITE if face != WHITE and marks[0][1] != WHITE else A, s, 0)
        for k, (shape, c) in enumerate(marks):
            decal(m, shape, c, s, k + 1)


def uniform(coll, team):
    """Jersey, two sleeves and a helmet at the resident pivots, ready to reparent onto any player."""
    tag = f"FL_{team[0]}"
    root = bpy.data.objects.new(f"{tag}_Uniform", None)
    coll.objects.link(root)
    m = M()
    jersey(m, team, "player")
    body = m.build_mesh(f"{tag}_Jersey", coll)
    body.parent = root
    for s, L in ((1, "L"), (-1, "R")):
        sleeve(m, team, s)
        ob = m.build_mesh(f"{tag}_Sleeve_{L}", coll)
        ob.parent, ob.location, ob.rotation_euler = body, (.232 * s, 0, .415), (0, -.22 * s, 0)
    helmet(m, team)
    ob = m.build_mesh(f"{tag}_Helmet", coll)
    ob.parent, ob.location, ob.scale = body, (0, 0, .542), (1.13,) * 3
    root.location.z = .05
    return root
