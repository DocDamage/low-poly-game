"""The works strip: crushing line, processing, silos, freight loop and its trains: part 1 of 2."""
from math import atan2, cos, pi, radians, sin
from .land import STRIP, base

E, N, W = -pi / 2, 0.0, pi / 2                             # heading of a +y asset: east, north, west
S = pi


def rails(w):
    """Two kilometres of loop: straights and six 15 degree curves to each corner."""
    x, y, a, pts, total = -355.0, -570.0, 0.0, [], 0.0
    for straight in (710, 70, 710, 70):
        left = straight
        while left > 0:
            L = 20 if left >= 20 else 10
            for k in range(L // 5):
                pts.append((x + cos(a) * k * 5, y + sin(a) * k * 5, .0))
            w.put(f"track_straight_{L}", x, y, 0, a - pi / 2)
            x, y, left, total = x + cos(a) * L, y + sin(a) * L, left - L, total + L
        for _ in range(6):
            w.put("track_curve_left", x, y, 0, a - pi / 2)
            cx, cy = x - sin(a) * 80, y + cos(a) * 80
            for k in range(3):
                b = a + radians(5 * k)
                pts.append((cx + 80 * sin(b), cy - 80 * cos(b), 0.0))
            a += radians(15)
            x, y, total = cx + 80 * sin(a), cy - 80 * cos(a), total + 80 * radians(15)
    assert abs(x + 355) < .01 and abs(y + 570) < .01, (x, y)
    w.lay["routes"]["rail"] = [[round(q, 2) for q in p] for p in pts] + [[-355.0, -570.0, 0.0]]
    w.lay["info"]["rail_m"] = round(total)
    for x0, y0, h in ((-60, -570, 0), (120, -340, pi)):    # sidings
        a = h
        w.put("track_points_left", x0, y0, 0, a - pi / 2)
        a += radians(19)
        x, y = x0 + (60 * sin(radians(19))) * cos(h) - 60 * (1 - cos(radians(19))) * sin(h), y0 + 60 * sin(radians(19)) * sin(h) + 60 * (1 - cos(radians(19))) * cos(h)
        w.put("track_curve_right", x, y, 0, a - pi / 2)
        b = a - radians(15)
        x, y = x + 80 * (-sin(b) + sin(a)), y + 80 * (cos(b) - cos(a))
        for k in range(5):
            w.put("track_straight_20", x, y, 0, b - pi / 2)
            if k in (1, 2, 3):
                w.put(("wagon_box", "wagon_tank", "wagon_caboose", "wagon_gondola")[(k + int(h)) % 4], x + cos(b) * 8, y + sin(b) * 8, .0, b - pi / 2)
            x, y = x + cos(b) * 20, y + sin(b) * 20
        w.put("rail_buffer", x, y, 0, b - pi / 2)


def line(w, kind, x, y, heading, z=0.0):
    """A conveyor starting at x, y."""
    w.put("conveyor_" + kind, x, y, z, heading)


def crushing(w):
    y = -430
    w.put("feed_hopper_truck", -250, y, 0, E)
    w.put("apron_feeder", -241, y, 0, E)
    w.put("jaw_crusher", -233, y, 0)
    line(w, "ground_24_up", -229, y, E)
    w.put("crusher_tower", -199, y, 0)
    w.put("gyratory_crusher", -212, y + 14, 0)
    w.put("crusher_control", -228, y + 16, 0)
    line(w, "truss_24_up", -193, y, E)
    w.put("secondary_tower", -162, y, 0)
    w.put("transfer_tower_8", -168.5, y, 0, E)
    w.put("grizzly_feeder", -162, y - 12, 0)
    line(w, "ground_24_up", -156, y, E)
    w.put("transfer_tower_12", -129, y, 0)
    line(w, "covered_24", -126, y, E, 7)
    for x in (-120, -108):
        w.put("trestle_8", x, y, 0, E)
    w.put("processing_hall", -82, y, 0)
    for k, (x, h) in enumerate(((-110, S), (-82, S), (-54, S))):                # three products leave southward
        line(w, ("ground_24_up", "truss_24_up", "covered_24_up")[k], x, y - 13, h)
        w.put("transfer_tower_8", x, y - 40, 0)
        w.put("radial_stacker_long" if k % 2 else "radial_stacker_short", x, y - 44, 0, S)
        w.put(("stockpile_granite_large", "stockpile_ironstone_large", "stockpile_limestone_large")[k], x, y - (82 if k % 2 else 72), -.2)
    w.put("stockpile_dome", -10, y - 60, 0)
    w.put("reclaim_hopper", -10, y - 40, 0)
    line(w, "truss_24", -62, y + 4, E)
    line(w, "truss_24_up", -38, y + 4, E)
    w.put("transfer_tower_12", -11, y + 4, 0)
    line(w, "covered_24", -8, y + 4, E, 7)
    line(w, "covered_24", 16, y + 4, E, 7)
    for x in (2, 14, 26, 38):
        w.put("trestle_8", x, y + 4, 0, E)
    for k, n in enumerate(("silo_gravel", "silo_sand", "silo_cement", "silo_lime", "silo_ore")):
        w.put(n, 12 + k * 11, y - 5, 0)
        w.put("loading_chute_truck", 12 + k * 11, y - 15, 0)
    for x, n in ((-176, "pump_highlift"), (-184, "generator_container"), (-140, "dust_collector_4"), (-136, "dust_collector_2"), (-148, "transformer_site"), (-120, "compressor"), (-114, "air_receiver"), (-126, "cyclone_separator")):
        w.put(n, x, y + 22, 0)
    w.put("conveyor_overland_48", -300, -362, 0, E)
    w.put("conveyor_overland_48", -252, -362, 0, E)
    w.put("pulley_tail", -301, -362, 0, E)
    w.put("pulley_drive", -203, -362, 0, E)
    w.put("surge_bin", -196, -362, 0)
    w.put("roll_crusher_toothed", -262, -470, 0)
    w.put("trommel", -240, -475, 0)
    w.put("sag_mill", -216, -476, 0)
    w.put("rock_elevator", -198, -474, 0)
    w.put("rock_elevator_tall", -186, -474, 0)
    w.put("water_tank", -176, -476, 0)
    for k, n in enumerate(("stockpile_basalt_small", "stockpile_granite_small", "stockpile_ironstone_small", "stockpile_limestone_small")):
        w.put(n, -330 + k * 16, -500, -.1)
    for x in (-230, -160, -95, -30, 60, 150, 260):
        w.put("light_mast", x, -395, 0)
    w.use("dump", -258, y, 0, unit="crusher", r=12)
    w.use("sorting", -82, y - 12, 0, unit="plant")
