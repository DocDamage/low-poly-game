"""The working pit, the flooded western quarry and the wild edges."""
from math import atan2, cos, hypot, pi, sin, tau
from kit.layout import walk
from .land import HAUL, LAKE, LX, LY, PIT, RX, RY, WET


def rim(q, a):
    return PIT[0] + RX * q * cos(a), PIT[1] + RY * q * sin(a)


def working(w, r):
    """Machines at the faces, blast patterns, berms along the haul road."""
    g = w.g
    for k in range(0, 1640, 11):
        x, y, z, a = walk(HAUL, k)
        o = atan2(y - PIT[1], x - PIT[0])
        px, py = x - cos(o) * 9.6, y - sin(o) * 9.6        # the open side faces the pit
        if abs(x - 120) < 22 and y > 200:
            continue
        w.put(f"berm_{k // 11 % 3 * 2 + 2}", px, py, None, a, 1, -.1)
        if k % 88 == 0:
            w.put("yard_marker_post", x + cos(o) * 8.6, y + sin(o) * 8.6)
        if k % 330 == 110:
            w.put("sign_haul_road" if k % 660 == 110 else "sign_keep_left", x + cos(o) * 8.4, y + sin(o) * 8.4, None, a - pi / 2)
    spots = [(150, 60, 2.2), (60, 90, 1.2), (200, 110, 4)]
    for x, y, a in spots:
        w.put("rubble_5", x + 9 * cos(a), y + 9 * sin(a), None, a, 1.4)
        w.put("rubble_4", x + 14 * cos(a + .5), y + 14 * sin(a + .5), None, a, 1.5)
    w.rig("excavator_120t", 150, 60, None, 2.2 - pi / 2, role="excavator")
    w.rig("excavator_120t", 60, 90, None, 1.2 - pi / 2, role="ai_dig")
    w.use("load", 141, 52, None, unit="face", r=14)
    for n, x, y, a in (("wheel_loader", 110, 30, .5), ("bulldozer", 180, 10, 2), ("motor_grader", 90, -10, 1), ("blast_hole_drill", 205, 60, .4), ("water_truck", 80, 20, 2.5), ("articulated_dumper", 170, 90, 3), ("soil_roller", 60, 20, .2)):
        w.rig(n, x, y, None, a, role="drive" if n in ("wheel_loader", "bulldozer", "motor_grader", "water_truck", "articulated_dumper") else "static")
    for k, (x, y) in enumerate(((100, 55), (112, 62), (40, 40))):
        w.rig("haul_truck_240t", x, y, None, .4 * k, role="drive" if k else "ai_haul")
    for n, x, y in (("pump_dewatering", 220, 30), ("light_mast", 130, 20), ("light_mast", 60, 60), ("light_mast", 190, 130), ("generator_trailer", 214, 36), ("puddle_rain", 120, 80), ("puddle_rain", 175, 40), ("puddle_oil", 104, 24), ("crew_bus", 70, -14)):
        if n == "crew_bus":
            w.rig(n, x, y, None, 1, role="drive")
        else:
            w.put(n, x, y, None, r.uniform(0, 6))
    for n, (q, a) in (("crawler_crane", (.86, -.5)), ("mobile_crane", (.9, 2.6))):
        w.rig(n, *rim(q, a), None, a, role="crane" if n[0] == "c" else "static")
    for k in range(80):                                    # cliffs and scree dress the faces
        a, b = r.uniform(0, tau), r.randint(0, 7)
        x, y = rim(1 - (b + .22) * .0875, a)
        if min(hypot(x - p[0], y - p[1]) for p in HAUL) < 24 or (abs(x - 120) < 34 and y > 120):
            continue
        z, e = w.z(x, y), .5
        h = atan2((w.z(x, y + e) - w.z(x, y - e)) / RY * RY, w.z(x + e, y) - w.z(x - e, y))
        if k % 2:                                          # fallen blocks at the foot of the face
            for j in range(3):
                w.put(f"boulder_{('ironstone', 'granite', 'limestone')[(k + j) % 3]}_{j + 1}", x - cos(h) * (7 + j) - sin(h) * (j * 3 - 3), y - sin(h) * (7 + j) + cos(h) * (j * 3 - 3), None, k + j, 1.5 - j * .3, -.3)
        else:
            w.put(f"scree_{k % 8 + 1}", x - cos(h) * 8, y - sin(h) * 8, None, r.uniform(0, 6))
    ok = lambda x, y, z, s: hypot((x - PIT[0]) / RX, (y - PIT[1]) / RY) < .97 and s < .3 and min(hypot(x - p[0], y - p[1]) for p in HAUL[::4]) > 18 and not (abs(x - 120) < 26 and y > 110)
    w.scatter([f"boulder_{m}_{s}" for m in ("granite", "ironstone", "limestone", "basalt") for s in (1, 2, 3)] + ["slabs_ironstone", "slabs_granite", "slabs_ochre", "slabs_limestone", "slabs_basalt", "slabs_slate"], 170, (-280, 520, -290, 370), ok, 4)
    w.scatter(["track_marks_truck", "track_marks_crawler", "mud_patch"], 34, (20, 220, -60, 130), ok, 5, (1, 1), -.04)
    for k, n in enumerate(("fossil_ammonite", "fossil_trilobite", "fossil_fish", "fossil_claw", "mineral_citrine", "mineral_quartz")):
        w.collect(n, *rim(1 - (k + 1.6) * .0875, .9 + k * .55), None, "geology")
    foot, top = rim(.78, 2.2), rim(1.02, 2.2)
    for k, q in enumerate((.915, .8275, .74)):             # roped routes up three benches
        a = 2.9
        x, y = rim(q + .006, a)
        w.lay.setdefault("climbs", []).append(dict(at=[round(v, 2) for v in (x, y, w.z(x, y))], top=round(w.z(*rim(q + .035, a)), 2), rz=round(a, 3)))
        w.put("rope_anchor", *rim(q + .05, a), None, a)
    w.use("rappel", *rim(.975, 2.9), None, drop=18.7, rz=2.9)


def western(w, r):
    """Flooded quarry: cliffs, a diving jetty and sunken machines."""
    cx, cy = LAKE
    edge = lambda q, a: (cx + LX * q * cos(a), cy + LY * q * sin(a))
    for k in range(26):
        a = tau * k / 26
        x, y = edge(.93, a)                                # ledges for divers, all below the surface
        w.put(f"cliff_{('16x12', '10x18', '12x9')[k % 3]}_{('limestone', 'granite')[k % 2]}", x, y, WET - (15, 21, 12)[k % 3], a - pi / 2, 1.1)
    w.lay["waters"].append(dict(name="Flooded quarry", kind="lake", at=[cx, cy], size=[LX * 1.04, LY * 1.04], level=WET, depth=45, colour="2fb5ad", current=[0, 0]))
    for n, x, y, t in (("excavator_120t", -520, 190, 1), ("haul_truck_240t", -480, 165, 2.2), ("jaw_crusher", -465, 205, 0), ("minecart_stone", -530, 160, 1), ("minecart_ore", -527, 163, .6), ("crawler_crane", -545, 200, .3), ("yard_container", -455, 180, 2), ("track_straight_20", -540, 150, .4)):
        (w.rig(n, x, y, None, t, role="wreck") if n in ("excavator_120t", "haul_truck_240t", "crawler_crane") else w.put(n, x, y, None, t, 1, -.5))
    for k, (n, x, y) in enumerate((("mineral_emerald", -510, 175), ("fossil_fish", -488, 188), ("fossil_ammonite", -535, 205), ("mineral_azurite", -470, 160), ("fossil_trilobite", -500, 215))):
        w.collect(n, x, y, None, "geology", dive=True)
    x, y = edge(1.1, 5.2)
    w.use("dive", *edge(1.06, 5.2), None, to=[*edge(.75, 5.2), WET])
    for n, dx, dy in (("sign_deep_water", 4, 0), ("yard_bench", 8, -3), ("yard_picnic", 12, -6), ("mine_crate", -3, -2)):
        w.put(n, x + dx, y + dy, None, .4)
    for a in (2.0, 3.4):
        w.lay.setdefault("climbs", []).append(dict(at=[*edge(.96, a), WET - .5], top=round(w.z(*edge(1.06, a)), 2), rz=round(a, 3)))
        w.use("rappel", *edge(1.06, a), None, drop=27, rz=a)
    w.put("rock_arch", *edge(1.16, .9), None, .9, 1.6)
    w.put("rock_pillar_balanced", *edge(1.25, 2.6), None, 0, 1.4)
    w.put("rock_pillar_tall", *edge(1.3, 4.2), None, 0, 1.2)


def wild(w, r):
    """Trees and flowers keep off roads, pads, cliffs and water."""
    import numpy as np
    g = w.g
    lake = lambda x, y: hypot((x - LAKE[0]) / LX, (y - LAKE[1]) / LY)
    hole = lambda x, y: hypot((x - PIT[0]) / RX, (y - PIT[1]) / RY)

    def clear(x, y):
        i, j = int((x - g.x0) / g.cell), int((y - g.y0) / g.cell)
        return not g.paved[max(0, j - 2):j + 4, max(0, i - 2):i + 4].any()
    ok = lambda x, y, z, s: clear(x, y) and s < .7 and lake(x, y) > 1.12 and hole(x, y) > 1.05 and not (y < -305 and abs(x) < 470)
    box = (-695, 695, -595, 595)
    n = w.scatter([f"pine_{k}" for k in range(1, 7)], 1500, box, ok, 11, (.8, 1.4), .1, 7, 16)
    n += w.scatter([f"tree_{k}" for k in range(1, 6)], 700, box, ok, 12, (.8, 1.3), .1, 5, 14)
    n += w.scatter([f"bush_{k}" for k in range(1, 5)] + ["bush_gorse", "bush_heather", "bush_broom"], 900, box, ok, 13, (.8, 1.6), .05, 6, 8)
    n += w.scatter([f"grass_tuft_{k}" for k in range(1, 5)] + ["wild_poppies", "wild_daisies", "wild_thistles"], 2200, box, ok, 14, (.9, 1.7), .02, 9, 5)
    w.scatter(["stump", "fallen_log", "dead_tree_1", "dead_tree_2", "boulder_limestone_2", "boulder_granite_3"], 90, box, ok, 15)
    ledge = lambda x, y, z, s: s < .35 and .5 < hole(x, y) < .98 and min(hypot(x - p[0], y - p[1]) for p in HAUL[::5]) > 20 and not (abs(x - 120) < 26)
    w.scatter(["bush_broom", "bush_gorse", "pine_5", "grass_tuft_2"], 130, (-280, 520, -290, 370), ledge, 16, (.6, 1))
    print("DONE planted", n)
