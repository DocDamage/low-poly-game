"""The works strip: crushing line, processing, silos, freight loop and its trains."""
from math import atan2, cos, pi, radians, sin
from .land import STRIP, base
from .plantyard_base import *  # noqa: F401,F403


def freight(w):
    for k, x in enumerate((150, 176, 202)):
        w.put("rail_platform", x, -564.6, 0, E)
    w.put("freight_office", 176, -548, 0, pi)
    w.put("weigh_office", 262, -372, 0)
    w.put("truck_weighbridge", 276, -372, 0)
    w.put("truck_weighbridge", -110, -320.5, 0, E)
    w.put("rail_weigh_rail", 250, -570, .02, E)
    w.put("rail_load_bridge", -4, -570, 0, E)
    w.put("silo_gravel", -4, -552, 0)
    w.put("loading_chute_rail", 30, -570, 0, E)
    w.put("silo_ore", 30, -553, 0)
    line(w, "truss_24_up", 10, -522, S)
    w.put("rail_gantry", 120, -556, 0)
    w.put("rail_footbridge", 100, -570, 0, pi / 2)
    w.put("rail_water_crane", 130, -573.5, 0)
    w.put("rail_level_crossing", -34, -340, .02, W)
    w.put("rail_level_crossing", 444 - 9, -459, .02, N)
    w.put("rail_level_crossing", -435, -455, .02, S)
    for x, y, r in ((-26, -346, pi), (-46, -334, 0)):
        w.put("signal_crossing", x, y, 0, r)
    for k, n in enumerate(("signal_three", "signal_semaphore", "signal_dwarf", "signal_three")):
        w.put(n, (-300, -100, 100, 300)[k], -566.4, 0, E)
        w.put(n, (300, 180, -120, -280)[k], -343.6, 0, W)
    for x in range(-340, 360, 50):
        w.put("rail_pole", x, -576, 0, E)
        w.put("rail_milepost", x + 12, -566, 0)
    for n, x, y in (("rail_relay_box", 90, -560), ("rail_switch_stand", -56, -566), ("rail_sleeper_stack", 300, -548), ("rail_rail_stack", 310, -548), ("rail_handcar", 322, -556), ("rail_sleeper_stack", 304, -548)):
        w.put(n, x, y, 0)
    for k in range(10):                                    # container park
        w.put("yard_container", 226 + (k % 5) * 9, -520 + (k // 5) * 6, 0 if k < 8 else 2.6, 0)
    for k in range(6):
        w.put(("pallet_bricks", "pallet_bags", "pallet_core", "pallet_boxes", "parcel_supply", "pallet_bricks")[k], 160 + k * 5, -557, 0)
    for k in range(4):
        w.rig("parcel_supply", 170 + k * 5, -536, 0, role="cargo")
    for k in range(6):                                     # a second layer on the stack
        w.put("yard_container", 230 + (k % 3) * 9, -520 + (k // 3) * 6, 2.62, 0)
    for y, row in ((-541, ("wagon_hopper_grey", "wagon_hopper_red", "wagon_gondola")), (-533, ("wagon_tank", "wagon_box", "wagon_container"))):
        for k in range(4):                                 # storage sidings
            w.put("track_straight_20", 232 + k * 20, y, 0, E)
        w.put("rail_buffer", 313, y, 0, E)
        w.put("rail_buffer", 231, y, 0, W)
        for k, n in enumerate(row):
            w.put(n, 244 + k * 15 + (y == -533) * 14, y, .0, E)
    for k, m in enumerate(("granite", "ironstone", "limestone", "basalt")):  # graded stone waiting for a train
        w.put(f"stockpile_{m}_large", 128 + k * 27, -486, 0, k)
        for j in range(5):
            w.put("jersey", 114.5 + k * 27, -498 + j * 3.2, 0, 0)
    for x, y in ((140, -524), (220, -508), (300, -508), (215, -552)):
        w.put("light_mast", x, y, 0)
    w.rig("forklift", 196, -534, 0, 2, role="drive")
    w.rig("wheel_loader", 168, -506, 0, 1, role="drive")
    w.rig("flatbed_truck", 206, -524, 0, 0, role="drive")
    w.use("freight", 190, -540, 0)
    w.lay["trains"] = [dict(at=430, cars=["locomotive_mainline", "wagon_hopper_grey", "wagon_hopper_red", "wagon_hopper_grey", "wagon_gondola", "wagon_container", "wagon_caboose"], drive=True)]
    w.rig("locomotive_shunter", 330, -548, 0, E, role="static")


def outfield(w, r):
    """Strip edges: lights, barriers and drums."""
    for k in range(40):
        x, y = r.uniform(-330, 330), r.choice((-356, -384, -500, -535))
        if abs(x + 34) > 16:
            w.put(r.choice(("drums_oil_stack", "drums_fuel_stack", "drum_waste", "tyre_stack", "yard_skip", "gear", "pipes", "track_links", "bucket_spare", "tyre_giant", "cone", "jersey", "pallet_empty")), x + 4, y, 0, r.uniform(0, 6))
