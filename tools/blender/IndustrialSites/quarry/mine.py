"""Two mine levels, their shaft, tramway and finds."""
from math import pi
from .land import PORTALS, SHAFT

X0 = 120


def span(j, i0, i1):
    return {(i, j) for i in range(i0, i1 + 1)}


def rise(i, j0, j1):
    return {(i, j) for j in range(j0, j1 + 1)}


UP = dict(main=rise(0, 0, 30) | span(26, 0, 3) | rise(18, 6, 14), timber=span(6, -20, 18) | rise(-20, 6, 14) | span(14, -24, 20), cave=span(20, -14, 14) | rise(-14, 20, 30) | span(30, -14, 0))
LOW = dict(main=rise(0, 0, 37) | span(37, 0, 3), timber=span(15, -14, 12) | span(23, -12, 18) | rise(-12, 15, 23), cave=span(31, -16, 10) | rise(-16, 23, 31) | rise(12, 15, 23))
TRAM = span(6, -20, 0) | span(14, -20, 0) | rise(-20, 6, 14) | rise(0, 6, 14)


def dig(w):
    total = 0
    for (px, py, pz), level, deep in zip(PORTALS, (UP, LOW), (False, True)):
        kind = {c: k for k in ("cave", "timber", "main") for c in level[k]}
        y0 = py + 5
        stop = (3, round((SHAFT[1] - y0) / 10))
        assert stop in kind, stop
        kind.update({(4, stop[1]): "main", (3, stop[1] + 1): "main", (3, stop[1] - 1): "main"})
        w.put("portal_deep" if deep else "portal_main", px, py, pz)
        w.net(lambda c: "tunnel_" + kind[c], kind, X0, y0, pz, skip={stop}, extra={(0, 0): "S"})
        w.put("shaft_station", *SHAFT, pz, -pi / 2)
        for i, j in kind:
            x, y = X0 + i * 10, y0 + j * 10
            lid = min(float(w.g.at(x + a, y + b)) for a in (-5, 5) for b in (-5, 5))
            assert j < 1 or lid > pz + 6.5, f"tunnel {i, j} breaks the surface: {lid:.1f} over {pz}"
        total += len(kind) * 10
        furnish(w, sorted(kind), kind, y0, pz, deep)
    w.lay["info"]["tunnel_m"] = total
    y0, z = PORTALS[0][1] + 5, PORTALS[0][2]
    w.net("mine_track", TRAM, X0, y0, z + .02, dig=False)
    loop = [(0, 6), (0, 14), (-20, 14), (-20, 6), (0, 6)]
    w.lay["routes"]["tram"] = [[X0 + i * 10, y0 + j * 10, z + .02] for i, j in loop]
    w.lay["info"]["tram_m"] = 560
    shaft(w)
    finds(w, y0, z)


def shaft(w):
    x, y = SHAFT
    top, up, low = w.g.at(x, y), PORTALS[0][2], PORTALS[1][2]
    for z0, rings in ((low + 4.4, (15, 15, 15, 5, 5)), (up + 5.7, (15, 15, 15, 15, 15, 5, 5))):
        for L in rings:
            w.put(f"shaft_ring_{L}", x, y, z0)
            z0 += L
    w.g.cut_hole(x - 3.6, x + 3.6, y - 3.6, y + 3.6)
    w.put("headframe_30", x, y, top, pi / 2)
    w.put("winding_house", x - 33, y, top, pi / 2)
    w.lay["lifts"].append(dict(name="Mine cage", car="shaft_cage", at=[x, y], stops=[[float(top), "Surface"], [up, "Upper level"], [low, "Deep level"]], rz=-pi / 2))
    w.put("pump_house", x + 40, y + 4, top)
    w.put("mine_lamp_rack", x + 8, y - 5, top)
    for n, dx, dy in (("generator_trailer", 30, -16), ("fan_main", 46, -14), ("compressor", 52, -14), ("mine_crate", 10, 6), ("yard_bench", -8, -8), ("sign_hard_hats_on", -6, -12), ("light_mast", 18, 14)):
        w.put(n, x + dx, y + dy, top)


def furnish(w, cells, kind, y0, z, deep):
    """Machines stand against the wall so the passages stay open."""
    props = {"main": ("mine_crate", "mine_phone", "extinguisher", "mine_first_aid", "mine_lamp_rack", "mine_exit"), "timber": ("mine_crate", "pickaxe", "shovel", "light_lantern", "mine_drill_hand", "mine_cable_reel"), "cave": ("mine_geode", "stalagmites_1", "stalagmites_2", "boulder_basalt_1", "mine_water_pool", "light_lantern")}
    r = __import__("random").Random(z)
    for i, j in cells:
        x, y, k = X0 + i * 10, y0 + j * 10, kind[(i, j)]
        ns = (i, j + 1) in kind and (i, j - 1) in kind and (i + 1, j) not in kind and (i - 1, j) not in kind
        ew = (i + 1, j) in kind and (i - 1, j) in kind and (i, j + 1) not in kind and (i, j - 1) not in kind
        if k == "main" and ns and j % 2 == 0:
            w.put("mine_duct", x - 1.6, y, z + 3.3)
        if (ns or ew) and r.random() < .5:
            s, t = r.choice((-2, 2)), r.uniform(-3, 3)
            w.put(r.choice(props[k]), x + (s if ns else t), y + (t if ns else s), z, (pi / 2 if s < 0 else -pi / 2) if ns else (pi if s < 0 else 0))
        if k == "cave" and r.random() < .35:
            w.put(r.choice(("stalactites_1", "stalactites_2")), x + r.uniform(-1, 1), y + r.uniform(-1, 1), z + 4)
    at = lambda i, j: (X0 + i * 10, y0 + j * 10)
    if deep:
        for n, c, dx, dy, t in (("drill_jumbo", (12, 23), 0, 0, -pi / 2), ("mine_lhd", (18, 23), 0, 0, pi / 2), ("mine_refuge", (0, 28), 1.7, 0, 0), ("mine_flooded", (-12, 31), 0, 1.8, 0), ("mine_water_pool", (-14, 31), 0, 0, pi / 2), ("mine_regulator", (-6, 23), 0, 0, pi / 2), ("pump_dewatering", (-9, 31), 0, 1.6, 0)):
            x, y = at(*c)
            w.put(n, x + dx, y + dy, z, t)
        w.use("pump", *at(-9, 31), z, unit="sump")
        w.use("rescue", *at(10, 31), z, who="miner_lost", label="Trapped miner")
    else:
        for n, c, dx, dy, t in (("mine_fan_door", (0, 3), 0, 0, 0), ("mine_collapse", (20, 14), 0, 0, -pi / 2), ("mine_no_entry", (17, 14), 0, 1.9, 0), ("mine_ore_pass", (8, 6), 0, 1.8, 0), ("fan_tunnel", (0, 1), 1.8, 0, 0), ("mine_refuge", (0, 17), 1.7, 0, 0), ("mine_deep_level", (1, 26), 0, 2, 0), ("mine_ladderway", (14, 20), 0, 1, 0)):
            x, y = at(*c)
            w.put(n, x + dx, y + dy, z, t)
        w.use("clear", *at(19, 14), z, label="Rockfall")
        w.use("rescue", *at(-24, 14), z, who="surveyor", label="Lost surveyor")
        w.use("discover", *at(-14, 30), z, label="Abandoned workings")


def finds(w, y0, z):
    low = PORTALS[1][2]
    for k, (n, c) in enumerate((("mineral_amethyst", (-14, 25)), ("mineral_emerald", (14, 20)), ("mineral_quartz", (-8, 30)), ("mineral_citrine", (-24, 14)), ("fossil_fern", (9, 20)), ("fossil_claw", (-14, 30)))):
        w.collect(n, X0 + c[0] * 10 + 1.4, y0 + c[1] * 10 - 1.4, z, "geology")
    y1 = PORTALS[1][1] + 5
    for n, c in (("mineral_ruby", (-16, 27)), ("mineral_azurite", (10, 31)), ("mineral_quartz", (12, 18)), ("fossil_ammonite", (-14, 15))):
        w.collect(n, X0 + c[0] * 10 + 1.4, y1 + c[1] * 10 + 1.4, low, "geology")
