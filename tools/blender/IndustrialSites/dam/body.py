"""Assembles the arch: blocks, spillway, crest, galleries, lifts and the powerhouse end."""
from math import cos, pi, radians, sin
from .blocks import BLOCKS
from .powerhouse import UNITS
from .shape import *  # noqa: F401,F403

PX, PY, PZ = -50, -100, 8
STAIRS = (-3, -1)                                          # flights alternate so headroom stays clear


def ring(w, asset, r, deg, z, turn=0.0, **kw):
    x, y, _ = polar(r, deg)
    w.put(asset, x, y, z, -radians(deg) + turn, **kw)
    return x, y


def arch(w):
    for n, a in BLOCKS:
        x, y, _ = polar(R, a)
        w.put(n, x, y, 0)
    for k in range(BAYS):
        a = BAY0 + BAY * (k + .5)
        ring(w, "spillway_bay", R, a, 0)
        x, y, _ = polar(R - 4, a)
        w.rig("spillway_gate", x, y, SILL + .9, -radians(a), role="gate", unit=k + 1)
        x, y, _ = polar(R, a)
        w.rig("spill_sheet", x, y, 0, -radians(a), role="spill", unit=k + 1)
    for k in range(BAYS + 1):
        ring(w, "gate_hoist_open" if k % 2 else "gate_hoist_covered", R - 2.6, BAY0 + BAY * k, 178.6)
    n = 42
    for k in range(n):
        a = -HALF + (k + .5) * 2 * HALF / n
        ring(w, "crest_bridge" if BAY0 < a < BAY0 + BAY * BAYS else "crest_road_lift" if any(abs(a - c * STEP) < HALF / n for c in LIFTS) else "crest_road", R, a, CREST)
        if k % 3 == 1:
            ring(w, "crest_lamp", R - 7.9, a, CREST + .2)
        if k % 9 == 4 and not BAY0 < a < 26:
            ring(w, "crest_viewpoint", R - 19.4, a, CREST)
            ring(w, "yard_telescope", R - 18.4, a, CREST + .2, pi)
    for s, n in ((-1, "west"), (1, "east")):
        ring(w, f"crest_abutment_{n}", R, s * (HALF + 1.9), CREST)
    for a, t in ((-30, "crest_plaque"), (-38, "crest_plaque")):
        ring(w, t, R - 7.2, a, CREST + .2)
    for a in (-24, 27):
        ring(w, "crest_gauge_board", R + .2, a, 160, pi)
        for k in range(4):
            ring(w, "crest_ladder_face", R + .1, a + 1.2, 124 + 14 * k, pi)
    for a in (-34, -14, 33):
        ring(w, "crest_rappel_frame", R - 18.6, a, CREST + .2)
        x, y, _ = polar(R - 13, a)
    x, y, _ = polar(R - 3, -35)
    w.rig("crest_gantry", x, y, CREST, radians(35), role="crane", reach=12, unit="Crest gantry")
    for a in (-31, -24.5, -13):                            # intake towers
        for z in (101, 140.4):
            ring(w, "intake_tower", R + 14, a, z)
        x, y, _ = polar(R + 6.4, a)
        w.rig("intake_gate", x, y, 150, -radians(a), role="intake")
        ring(w, "trash_rack", R + 21, a, 128)
        ring(w, "catwalk_10", R + 4.5, a, CREST - .3, pi / 2)
    ring(w, "trash_rake", R + 20, -24.5, 179.9)
    for k in range(4):
        ring(w, "sluice_jet", R - thick(40) - .5, -17 + k * 4.5, 40) if k in (3,) else None


def galleries(w):
    """Twelve inspection levels. Level 12 is cut by the spillway, so each lift serves its own half."""
    total, seen = 0, 0
    for n, z in enumerate(LEVELS):
        lo, hi = span(n)
        style = "wet" if n < 3 else "power" if n in (5, 10, 11) else "dry"
        for c in range(lo, hi + 1):
            if n == 11 and 1 <= c <= 11:
                continue
            stair = c == STAIRS[n % 2] and n < 10 or c == STAIRS[(n + 1) % 2] and 0 < n < 11
            end = c in (lo, hi) or n == 11 and c in (0, 12)
            form = "lift" if c in LIFTS else "adit" if stair or (n == 0 and c == ADIT) else "end" if end else "niche" if c % 5 == 2 else "door" if c % 7 == 3 else "straight"
            turn = pi if form == "end" and (c == lo or n == 11 and c == 12) else 0
            x, y = ring(w, f"gallery_{style}_{form}", GR, c * STEP, z, turn)
            w.lay["tunnels"].append([round(x, 2), round(y, 2), z])
            total += 10
            if form == "niche":
                ring(w, ("gallery_instrument_niche", "gallery_pendulum", "relay_panel", "drainage_pump", "crest_plaque")[seen % 4], GR - 2.6, c * STEP, z)
                seen += 1
            elif form == "straight" and c % 3 == 0:
                ring(w, ("sensor_seismic", "junction_box", "gallery_seep_wall", "emergency_light", "vent_fan", "cctv_camera", "speaker", "extinguisher")[(c + n) % 8], GR + 1.15, c * STEP + .6, z + (0 if (c + n) % 8 in (2, 4, 7) else 1.5), 0)
        if n < 10:
            ring(w, "stairwell_14", GR - 4, STAIRS[n % 2] * STEP, z, pi)
    for c, name in zip(LIFTS, ("West lift", "East lift")):
        a = c * STEP
        for z in LEVELS:
            ring(w, "lift_shaft_14", GR + 3.6, a, z)
        ring(w, "lift_shaft_head", GR + 3.6, a, CREST)
        x, y = ring(w, "lift_tower", GR + 3.6, a, CREST)
        w.lay["lifts"].append(dict(name=name, car="lift_car", at=[round(x, 3), round(y, 3)], rz=-radians(a), stops=[[z, f"Level {k + 1}"] for k, z in enumerate(LEVELS)] + [[CREST, "Crest"]]))
    a, r = ADIT * STEP, GR - 1.55                          # tunnel to the powerhouse
    while r > 178.6 + .1:
        L = min(10, r - 178.6)
        x, y, _ = polar(r - 5 if L == 10 else 178.6 + 5, a)
        w.put("service_brick_straight", x, y, LEVELS[0], -radians(a))
        w.lay["tunnels"].append([round(x, 2), round(y, 2), LEVELS[0]])
        r -= 10
        total += L
    x, y, _ = polar(GR - 6, a)
    w.put("bulkhead_door", x, y, LEVELS[0], -radians(a))
    w.lay["info"]["gallery_m"] = round(total)
    return total


def works(w):
    """Powerhouse, its cranes and outlets, and the transformer deck."""
    w.put("powerhouse", PX, PY, PZ)
    for k, (x, n) in enumerate(((-30, "bridge_crane_160"), (38, "bridge_crane_40"))):
        w.rig(n, PX + x, PY, PZ + 22, 0, role="crane", axis="x", reach=26, unit=("Main hall crane", "Service crane")[k], load="rotor" if k == 0 else "spare_shaft")
    for k, u in enumerate(UNITS):
        x = PX + u
        w.put("draft_outlet", x, -151.2, 0, 0)
        w.rig("tailrace_gate", x, -153, 0, 0, role="static")
        w.put("transformer_main", x, -70, DECK, 0)
        w.put("penstock_straight", x, -57, 22.5, 0)
        w.put("penstock_bend", x, -62, 22.5, pi)
        w.put("penstock_anchor", x, -60, DECK + 3.4, 0)
        w.put("bus_support", x + 5, -76, DECK)
        w.put("surge_arrester", x, -77.5, DECK)
        w.use("flow", x, -165, TAIL, unit=k + 1)
    for k in range(5):
        w.put("transformer_aux" if k % 2 else "transformer_spare", PX + UNITS[k] + 9, -63, DECK) if k in (1, 3) else None
    for x in range(-107, 13, 10):
        if min(abs(x - PX - u) for u in UNITS) > 12.9:
            w.put("quay_wall", x, -150, 8)
    for y in range(-60, -152, -10):
        w.put("retaining_wall", 12.6, y, 5.2, pi / 2)
    for x, y, a in ((20, -152, 0), (110, -90, pi / 2), (110, -110, pi / 2)):
        w.put("groyne", x, y, -3, a)
    for x in range(-110, 12, 4):
        w.put("guard_rail", x, -149, DECK)
    for x, y, n in ((-100, -142, "fire_point"), (-82, -140, "cable_drum"), (-76, -140, "cable_drum"), (-60, -141, "scaffold_low"), (8, -141, "light_mast"), (-108, -141, "light_mast"), (-30, -142, "pipe_bundle"), (-20, -142, "spare_blade"), (-5, -142, "yard_container"), (-70, -127, "steps_spiral")):
        w.put(n, x, y, DECK)
