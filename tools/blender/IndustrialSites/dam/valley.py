"""Everything away from the dam itself: plateaus, switchyard, marina, village, laboratory and mountain trails."""
from math import atan2, cos, hypot, pi, sin, tau
from .land import PADS, VILLAGE, shore, bend
from .shape import CREST, DECK, TAIL, WATER
from .valley_base import *  # noqa: F401,F403


def village(w, r):
    """St Alder: drowned in 1961, still mostly upright."""
    vx, vy, vz = VILLAGE
    for k in range(-9, 10):
        w.put("sunken_lane_straight", vx + k * 10, vy, None, pi / 2)
        if k % 3 == 0:
            w.put("sunken_lamp_post", vx + k * 10 + 3, vy + 3)
    for k in range(16):
        s = 1 if k % 2 else -1
        w.put(f"sunken_cottage_{k % 5 + 1}", vx - 84 + (k // 2) * 22 + r.uniform(-2, 2), vy + s * 11, None, 0 if s > 0 else pi)
        w.put("sunken_stone_wall", vx - 74 + (k // 2) * 22, vy + s * 8, None, 0)
    rows(w, None, ("sunken_church", vx + 20, vy + 44, 0), ("sunken_school", vx - 40, vy + 40, 0), ("sunken_inn", vx + 60, vy + 34, 0), ("sunken_mill", vx + 96, vy - 34, 0), ("sunken_barn", vx - 80, vy - 44, 1), ("sunken_station_halt", vx - 20, vy - 50, 0), ("sunken_bridge", vx + 98, vy, 0), ("sunken_well", vx + 4, vy + 20, 0), ("sunken_phone_box", vx - 12, vy + 5, 0), ("sunken_cart", vx + 30, vy - 4, 1), ("sunken_old_car", vx - 44, vy + 3, .3), ("sunken_statue", vx + 20, vy + 24, 0), ("sunken_table", vx - 60, vy + 14, 0), ("sunken_bedframe", vx + 40, vy - 18, .6), ("sunken_bench_iron", vx + 12, vy + 24, 0), ("wreck_crane", vx - 10, vy - 60, .5))
    for k in range(8):
        w.put("sunken_gravestones", vx + 34 + (k % 4) * 5, vy + 40 + (k // 4) * 6)
        w.put("track_straight_20", vx - 100 + k * 20, vy - 56, None, -pi / 2, 1, -.2)
    finds = (("record_parish", 20, 40), ("record_photo", -40, 38), ("record_gramophone", 60, 32), ("record_map", -20, -48), ("record_diary", -84, 12), ("record_teapot", 4, -12), ("record_watch", 96, -30), ("record_medal", 20, 26))
    for n, x, y in finds:
        w.collect(n, vx + x + 2.4, vy + y - 2, None, "records", dive=True)
    for k, (x, y) in enumerate(((-96, -60), (90, 50), (0, 70))):
        w.put("treasure_chest", vx + x, vy + y, None, k)
    w.put("wreck_steamer", -150, 520, None, .6, 1, -.6)
    w.put("diving_bell", -330, 560, None, 0)
    w.put("wreck_rowboat", -420, 480, None, 1)
    for k in range(22):
        w.put("seabed_pipe", -300 + k * 9.4, 470 - k * 14.5, None, atan2(-14.5, 9.4) - pi / 2)
    for k in range(14):
        w.put("seabed_lamp", vx - 90 + k * 14, vy - 5)
        w.put("bubbles", vx + r.uniform(-90, 90), vy + r.uniform(-60, 60))
    deep = lambda x, y, z, s: z < WATER - 4 and s < .6
    w.scatter(["kelp_1", "kelp_2", "weed_carpet", "algae_rock", "mussels"], 420, (vx - 170, vx + 260, vy - 260, vy + 160), deep, 21, (.8, 1.5), .05, 6, 9)
    w.scatter(["drowned_tree_1", "drowned_tree_2"], 70, (-700, 600, 250, 1200), deep, 22, (.9, 1.6))
    for k in range(40):
        w.rig(("fish_trout", "fish_perch", "fish_pike", "fish_eel", "fish_carp")[k % 5], vx + r.uniform(-120, 160), vy + r.uniform(-80, 80), vz + r.uniform(3, 22), r.uniform(0, 6), role="fish")


def laboratory(w):
    """Two halves of one secret: a bunker behind the switchyard and a chamber below the drowned village."""
    x0, y0 = PADS["switch"][0] + 72, PADS["switch"][1]
    cells = {(i, 0) for i in range(13)} | {(4, j) for j in range(-4, 5)} | {(8, j) for j in range(-5, 1)} | {(i, 4) for i in range(4, 10)} | {(i, -5) for i in range(8, 13)}
    w.put("tunnel_mouth", x0 - 5, y0, DECK, -pi / 2)
    w.g.cut_hole(x0 - 8, x0 + 10, y0 - 5, y0 + 5, DECK + .5)
    w.put("gallery_rock_bolt_wall", x0 - 5, y0 + 8, DECK, -pi / 2)
    w.net("service_lab", cells, x0, y0, DECK, extra={(0, 0): "W"})
    at = lambda i, j: (x0 + i * 10, y0 + j * 10)
    rows(w, DECK, ("coil_engine", *at(12, -5), 0), ("specimen_tube", *at(4, 4), 0), ("holo_table", at(9, 4)[0], at(9, 4)[1], 0), ("tape_computer", at(12, 0)[0] + 1.2, at(12, 0)[1], E), ("formula_board", at(4, -4)[0], at(4, -4)[1] - 1.4, pi), ("archive_shelf", at(6, 4)[0], at(6, 4)[1] + 1.5, 0), ("lab_hatch", at(9, 0)[0], at(9, 0)[1] + 1.2, 0))
    w.rig("hydraulic_door", *at(2, 0), DECK, pi / 2, role="barrier", locked=True)
    for n, c in (("file_red", (12, -4.85)), ("file_blue", (4, -3.8)), ("file_black", (10, -4.85))):
        w.collect(n, *at(*c), DECK + .8, "secret")
    w.use("labdoor", *at(2, 0), DECK, label="Keycard door")
    vx, vy, vz = VILLAGE
    hx, hy, z = vx + 70, vy - 70, vz - 22
    w.put("lab_hatch", hx, hy, None)
    under = {(i, 0) for i in range(-3, 5)} | {(0, j) for j in range(1, 4)} | {(4, j) for j in range(-3, 1)} | {(-3, -1), (-3, -2)}
    w.net("service_lab", under, hx, hy, z)
    q = lambda i, j: (hx + i * 10, hy + j * 10)
    rows(w, z, ("specimen_tube", q(-3, -2)[0], q(-3, -2)[1], 0), ("holo_table", *q(0, 3), 0), ("tape_computer", q(4, -3)[0], q(4, -3)[1] - .9, pi), ("archive_shelf", q(2, 0)[0], q(2, 0)[1] + 1.5, 0))
    w.collect("strange_core", *q(4, -2), z, "secret")
    w.collect("rubber_duck", *q(0, 2.7), z, "secret")
    w.lay["links"] = [dict(a=[hx, hy, w.z(hx, hy) + 1.4], b=[hx, hy, z + .2], label="Laboratory hatch", need="keycard")]
    for k, (x, y, zz) in enumerate(((vx + 20, vy + 38, None), (-188, -222, DECK + 1), (-640, -322, None))):
        w.collect("keycard_yellow", x, y, zz, "keycard", dive=k == 0)


def wild(w, r):
    g = w.g

    def clear(x, y):
        i, j = int((x - g.x0) / g.cell), int((y - g.y0) / g.cell)
        return not g.paved[max(0, j - 1):j + 3, max(0, i - 1):i + 3].any()
    land = lambda x, y, z, s: z > WATER + 3 and s < .95 and clear(x, y) and not (abs(x) < 215 and -90 < y < 5)
    low = lambda x, y, z, s: TAIL + 4 < z < WATER and y < -160 and s < 1.1 and clear(x, y)
    box = (-1090, 1090, -590, 3190)
    w.scatter([f"spruce_{k}" for k in range(1, 7)], 2300, box, land, 31, (.8, 1.5), .2, 9, 24)
    w.scatter(["larch_1", "larch_2", "larch_3", "birch_1", "birch_2", "birch_3", "maple_1", "maple_2", "maple_3"], 800, box, land, 32, (.8, 1.3), .2, 6, 18)
    w.scatter(["spruce_1", "spruce_2", "spruce_5", "birch_2", "cypress_tall", "cypress_short"], 420, (-420, 420, -590, -165), low, 33, (.7, 1.1), .3, 5, 12)
    w.scatter([f"mossy_boulder_{k}" for k in range(1, 5)] + ["juniper_1", "juniper_2", "juniper_3", "log_bridge", "stump"][:3], 500, box, land, 34, (.8, 1.6), .3, 4, 14)
    near = (-560, 720, -380, 700)
    w.scatter(["meadow_edelweiss", "meadow_gentian", "meadow_alpenrose", "meadow_arnica", "meadow_fireweed", "meadow_fern", "grass_tuft_2", "grass_tuft_3"], 1100, near, land, 35, (.9, 1.8), .02, 10, 6)
    crag = lambda x, y, z, s: s > .8 and (z > WATER + 2 or y < -160) and clear(x, y)
    k = 0
    import random
    q = random.Random(36)
    while k < 130:                                         # crags face down the slope
        x, y = q.uniform(-1000, 1000), q.uniform(-580, 1600)
        z, e = w.z(x, y), 4
        dx, dy = w.z(x + e, y) - w.z(x - e, y), w.z(x, y + e) - w.z(x, y - e)
        if crag(x, y, z, hypot(dx, dy) / (2 * e)):
            w.put(f"crag_{k % 4 + 1}", x, y, z - 1.5, atan2(dy, dx) - pi / 2, q.uniform(1, 1.7))
            k += 1
    bank = lambda x, y, z, s: WATER - .7 < z < WATER + .5 and s < .4
    w.scatter(["bulrush", "shore_driftwood", "pebble_beach", "lily_pads"], 260, box, bank, 37, (.9, 1.5), 0, 5, 7)
    for x, y, n in ((-232, 62, "waterfall_tall"), (420, 230, "waterfall_small"), (-700, 820, "waterfall_tall")):
        w.put(n, x, y, None, atan2(w.z(x, y + 4) - w.z(x, y - 4), w.z(x + 4, y) - w.z(x - 4, y)) - pi / 2, 1.4)
    for k, (x, y) in enumerate(((-250, 120), (236, 96))):
        w.put("footbridge_rope", x, y, None, .3)
    for k in range(14):
        w.put("split_fence", -360 + k * 4, 4)
    w.put("log_bridge", -520, -238, None, .4)
