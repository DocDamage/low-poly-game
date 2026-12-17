"""Everything away from the dam itself: plateaus, switchyard, marina, village, laboratory and mountain trails: part 1 of 2."""
from math import atan2, cos, hypot, pi, sin, tau
from .land import PADS, VILLAGE, shore, bend
from .shape import CREST, DECK, TAIL, WATER

N, E, S, W = 0, -pi / 2, pi, pi / 2


def bend_x(p):
    return p[0] + float(bend(p[1])) * .6


def rows(w, z, *items):
    for n, x, y, t in items:
        w.put(n, x, y, z, t)


def plateaus(w):
    rows(w, None, ("dam_visitor_centre", -262, -28, 0), ("spillway_restaurant", -330, -30, 0), ("gift_shop", -300, -26, 0), ("cablecar_station", -330, -108, pi), ("yard_flag", -282, -44, 0), ("yard_flag", -242, -44, 0), ("yard_map_board", -272, -44, 0), ("yard_race_arch", -232, -70, pi / 2),
         ("rescue_garage", 264, -26, 0), ("emergency_operations", 300, -26, 0), ("staff_quarters", 338, -28, 0), ("helipad", 330, -100, 0), ("radio_mast", 352, -60, 0), ("signpost", 246, -86, 0), ("yard_wind_sock", 344, -88, 0))
    for k in range(8):
        w.put("yard_bench" if k % 2 else "yard_picnic", -318 + k * 5, -48)
        w.put("light_street", (-352, -320, -288, -256, 254, 282, 310, 338)[k], -64 if k < 4 else -62, None, 0)
    for k, n in enumerate(("quarry_pickup", "service_van", "crew_bus", "mountain_bike", "mountain_bike", "boat_trailer")):
        (w.put if n == "boat_trailer" else lambda *a: w.rig(*a, role="drive"))(n, -268 + k * 8, -96, None, 0)
    for k, n in enumerate(("fire_engine", "ambulance", "service_van")):
        w.rig(n, 256 + k * 10, -48, None, pi, role="drive")
    w.rig("rescue_helicopter", 330, -100, CREST + .6, 1, role="fly")
    rows(w, DECK, ("control_centre", -190, -186, 0), ("staff_canteen", -150, -186, 0), ("turbine_workshop", -188, -226, 0), ("stores_warehouse", -146, -232, 0), ("cablecar_station", -196, -258, pi / 2), ("yard_bench", -168, -198, 0), ("yard_picnic", -138, -198, 0), ("light_mast", -168, -210, 0), ("water_filter", -124, -206, pi / 2), ("yard_bike_rack", -172, -180, 0), ("fuel_tank", -122, -262, 0))
    w.rig("forklift", -150, -216, DECK, 0, role="drive")
    w.rig("service_van", -166, -222, DECK, 0, role="drive")


def cable(w):
    """Maintenance cable car from the yard to the crest."""
    a, b = (-200, -258, DECK), (-330, -112, CREST)
    L = hypot(b[0] - a[0], b[1] - a[1])
    h = atan2(b[1] - a[1], b[0] - a[0]) - pi / 2
    pts = []
    for k in range(13):
        t = k / 12
        pts.append([round(a[i] + (b[i] - a[i]) * t, 2) for i in (0, 1)] + [round(a[2] + 4.6 + (b[2] - a[2]) * t - 10 * sin(pi * t), 2)])
    for t in (.34, .72):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        z = a[2] + 4.6 + (b[2] - a[2]) * t - 10 * sin(pi * t)
        g = w.z(x, y)
        w.put("cablecar_pylon", x, y, min(g, z - 17.6), h, 1)
    w.lay["cable"] = dict(car="cablecar_cabin", path=pts, span=round(L))


def switchyard(w):
    x, y, *_ = PADS["switch"]
    for i in range(4):
        for j in range(3):
            px, py = x - 42 + i * 24, y - 36 + j * 30
            rows(w, DECK, ("yard_gantry", px, py, 0), ("breaker_hv", px, py - 6, 0), ("disconnector", px, py - 11, 0), ("current_trafo", px, py + 6, 0))
            if j < 2:
                for dx in (-5, 0, 5):
                    w.put("bus_support", px + dx, py + 15, DECK)
                w.put("busbar_10", px, py + 15, DECK + 4.2)
    for k in range(3):
        w.put("transformer_aux", x + 48, y - 30 + k * 12, DECK, pi / 2)
        w.put("cable_trench", x - 54, y - 20 + k * 5, DECK)
    for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        w.put("lightning_mast", x + i * 58, y + j * 55, DECK)
    for k in range(-20, 21):
        for s in (-1, 1):
            if not (s < 0 and abs(k) < 2):
                w.put("yard_fence", x + k * 3, y + s * 60, DECK, 0)
    rows(w, DECK, ("relay_house", x - 46, y + 48, 0), ("yard_gate", x, y - 60, 0))
    w.use("restore", x - 46, y + 40, DECK, label="Reset the line breakers")
    line = [(x - 54, y + 10, DECK), (88, -440, None), (112, -560, None)]
    for k, (px, py, pz) in enumerate(line):
        w.put(("pylon_corner", "pylon_tall", "pylon_short")[k], px, py, pz, (.35, .15, .1)[k])


def lakeside(w, r):
    mx, my, _, _, mz = PADS["marina"]
    rows(w, None, ("boathouse", mx - 14, my + 14, 0), ("dive_centre", mx + 16, my + 12, 0), ("sign_marina", mx + 2, my - 14, 0), ("fuel_pump", mx + 36, my - 6, 0), ("yard_picnic", mx - 4, my - 10, 0), ("campfire", mx + 4, my - 22, 0), ("lifebuoy", mx + 30, my + 2, 0), ("podium", mx - 30, my - 12, 0), ("scales", mx - 26, my - 13, 0), ("rod_rack", mx + 26, my - 14, 0), ("dive_flag", mx + 24, my + 2, 0), ("boat_trailer", mx - 32, my - 2, 0), ("rowboat", mx - 36, my + 18, 1), ("crash_mat", mx + 2, my + 24, 0))
    x = mx + 46                                            # jetties run east into the lake
    while w.z(x, my) > WATER - .8:
        x += 2
    x0 = x - 3
    for j, dy in enumerate((-16, 6, 28)):
        for k in range(5):
            w.put("jetty_10", x0 + 5 + k * 10, my + dy, WATER + .6, pi / 2)
        w.put("jetty_tee", x0 + 55, my + dy, WATER + .6, -pi / 2)
    w.put("boat_ramp", x0 - 2, my - 32, WATER + 1.4, -pi / 2)
    craft = ("boat_race_red", "boat_race_teal", "boat_race_gold", "jetski_orange", "jetski_blue", "boat_fishing", "boat_patrol", "rowboat", "kayak", "dinghy_sail")
    for k, n in enumerate(craft):
        w.rig(n, x0 + 12 + (k // 2) * 10, my + (-16, 6, 28)[k % 3] + (5 if k % 2 else -5), WATER, pi / 2 if k % 2 else -pi / 2, role="boat")
    w.rig("tour_boat", x0 + 76, my + 8, WATER, 0, role="boat")
    w.rig("work_barge", -60, 60, WATER, 0, role="boat")
    w.put("floating_dock", x0 + 30, my + 44, WATER, pi / 2)
    for k in range(3):
        w.rig("floating_dock", -100 + k * 12, 30, WATER, 0, role="float")
    for k in range(34):                                    # safety boom above the dam
        a = -44 + k * 2.6
        w.rig("boom_float", 300 * sin(a * pi / 180), -260 + 300 * cos(a * pi / 180) + 16, WATER, -a * pi / 180 + pi / 2, role="float") if k % 2 else None
    race = [(x0 + 90, my + 10), (-60, 420), (160, 560), (330, 820), (430, 1180), (300, 1520), (40, 1650), (-230, 1500), (-260, 1120), (-120, 800), (-190, 520)]
    w.lay["routes"]["regatta"] = [[round(bend_x(p), 1), p[1], WATER] for p in race]
    for p in w.lay["routes"]["regatta"]:
        w.rig("buoy_race", *p, 0, role="float")
    for k in range(10):
        s = -1 if k % 2 else 1
        y = 200 + k * 240
        w.rig("buoy_red" if s > 0 else "buoy_green", float(bend(y)) + s * float(shore(y)) * .45, y, WATER, 0, role="float")
    w.use("board", x0 + 50, my + 6, WATER + .6, label="Fishing contest")
    w.use("regatta", x0 + 50, my - 16, WATER + .6, label="Reservoir regatta")
    for k, (fx, fy) in enumerate(((x0 + 58, my + 28), (-250, 330), (250, 620), (500, 1300), (-420, 1500), (60, 2300))):
        w.use("fish", fx, fy, WATER + .6 if k == 0 else WATER, unit=k)
    w.rig("rov", -118, 22, WATER - 1, 0, role="sub")
    w.rig("mini_sub", x0 + 24, my + 48, WATER - .4, -pi / 2, role="sub")
    w.rig("pontoon_raft", -40, 640, WATER, 0, role="boat")
    cx, cy, *_ = PADS["camp"]
    rows(w, None, ("ranger_hut", cx, cy + 12, 0), ("tent", cx - 16, cy - 4, .4), ("tent", cx - 10, cy - 12, 1), ("tent", cx + 14, cy - 8, -.6), ("campfire", cx - 2, cy - 4, 0), ("wood_pile", cx + 7, cy + 6, 0), ("signpost", cx - 24, cy - 18, 0), ("bird_hide", cx - 34, cy - 24, -1), ("yard_map_board", cx - 8, cy + 8, 0))
    lx, ly, *_ = PADS["look"]
    rows(w, None, ("crest_viewpoint", lx + 24, ly, W), ("yard_telescope", lx + 20, ly + 3, 1), ("cairn", lx, ly, 0), ("survey_pillar", lx - 6, ly + 8, 0), ("eagle_nest", lx - 14, ly + 14, 0), ("yard_bench", lx + 12, ly - 4, W))
