"""16 enterable buildings. Furniture is placed through `spot` hooks so each piece stays a shared instance."""
from math import pi
from kit.assets import asset
from kit.house import hook, house
from kit.running import *  # noqa: F401,F403
from kit.house import wall  # noqa: F401

C = "quarry_interiors"
N, E, W = pi, -pi / 2, pi / 2                              # which way a piece is turned: S (0) faces -y


def put(b, z, *items):
    """items: (asset, x, y[, turn])."""
    for it in items:
        hook(b, "spot", it[1], it[2], z, it[3] if len(it) > 3 else 0, asset=it[0])


def room(b, z, **names):
    for n, (x, y) in names.items():
        hook(b, "room", x, y, z, name=n.replace("_", " "))


def admin(b):
    house(b, 22, 12, 2, out="e6cfa0", trim=NAV, fc="d8c8a6", doors=(("S", 0, 1.6, 2.4), ("N", -8, 1.2, 2.3)), title="IRONRIDGE QUARRY OFFICE", stair=(9.4, -3.6, 5, 0),
          rooms=((0, "y", -5, -6, 6, (-2,)), (0, "y", 6.5, -6, -4.2, ()), (1, "y", -4, -6, 6, (1,)), (1, "y", 4, -6, 6, (1,))))
    put(b, .02, ("desk_reception", 0, 2.5), ("office_sofa", 3.6, -4.6, N), ("office_coffee_table", 3.6, -3.2), ("office_plant", -4.2, -5.2), ("rug_stripes", 3.4, -3.4), ("office_clock", 0, 5.85), ("office_notice_board", 4.6, 5.85),
        ("desk_office", -8.6, 3.2), ("office_filing", -10.5, -3, W), ("office_bookshelf", -7, 5.7), ("food_cooler", 5.2, 5.4), ("office_shift_board", -4.86, 3, W), ("office_sofa", -3.4, -5, N), ("office_plant", 5.9, 3), ("food_vending", -3.6, 5.4))
    put(b, 3.42, ("desk_meeting", 0, .5), ("office_shift_board", -1.4, 5.85), ("desk_drafting", -8, 2), ("office_plan_chest", -10, -3, W), ("desk_office", 6.4, 3.4), ("office_safe", 5, 5.4), ("office_bookshelf", -7, 5.7), ("office_plant", 3.2, -5.2), ("office_bookshelf", 1.6, 5.7), ("rug_stripes", 0, .5), ("office_notice_board", 3.84, 2.6, E), ("office_sofa", -2.6, -5.2, N), ("food_coffee", 1.2, -5.5, N))
    room(b, 0, Reception=(0, 0), Pay_office=(-8, -1))
    room(b, 3.4, Boardroom=(0, -2.5), Survey_office=(-8, -2), Managers_office=(6, -1))


def gatehouse(b):
    house(b, 8, 6, 1, 3.2, out=WHT, trim=ORG, fc=LGR, title="SECURITY", roof="shed", rc=ORG, win=(2, 1.3, .95, 2.3), doors=(("S", 2, 1.2, 2.3),))
    put(b, .02, ("desk_dispatch", -1.6, 1.4), ("office_cctv", -1.8, 2.85), ("wash_lockers", 3.6, 1.6, E), ("food_coffee", 1.5, 2.5))
    room(b, 0, Gatehouse=(1, -.5))


def canteen(b):
    house(b, 18, 12, 1, 3.8, m="brick", out="c06a4a", trim=CRM, fc="e8dcc0", title="THE ROCK CAKE CANTEEN", roof="gable", rc=TEA, rooms=((0, "x", 2, -9, 9, (7,)),))
    put(b, .02, ("food_servery", -1.5, .6), *(("food_canteen_table", x, y) for x in (-6, -1.5, 5) for y in (-3.6,)), ("food_canteen_table", -6.4, -.8), ("food_vending", 8.2, -2, E), ("office_notice_board", 4.5, 1.85), ("office_plant", -8.4, 1.4), ("office_plant", 8.4, 1.2), ("rug_stripes", 2, -2),
        ("food_stove", -4, 5.2), ("food_fridge", -7.5, 5.3), ("food_sink", 0, 5.4), ("food_coffee", 3, 5.4), ("chair_orange", 8.2, -4.6, E))
    room(b, 0, Canteen=(1.8, -2), Kitchen=(2, 3.5))


def lockers(b):
    house(b, 16, 10, 1, 3.4, out="c9d8d3", trim=TEA, fc="b8cfc9", title="LOCKERS & LAMPS", doors=(("S", -4, 1.4, 2.3), ("N", 5, 1.2, 2.3)), rooms=((0, "y", 2, -5, 5, (-1.5,)), (0, "y", -7.9, -5, -4.9, ())))
    put(b, .02, *(("wash_lockers", -6.6 + k * 2.1, 4.6) for k in range(4)), ("wash_locker_bench", -5, 2.6), ("wash_locker_bench", -1.6, 2.6), ("mine_lamp_rack", -7.7, 0, W), ("vest_rack", 1.7, 2, E), ("ppe_shelf", 1.6, -3.6, E),
        ("wash_shower", 7.2, 1.2, E), ("wash_shower", 7.2, -.1, E), ("wash_toilet", 7, -2, E), ("wash_toilet", 7, -3.2, E), ("wash_basins", 2.35, 3, W), ("wash_locker_bench", 4.6, 2.4), ("hose_reel", 7.6, 4.2))
    room(b, 0, Locker_room=(-3, .5), Wash_room=(4.6, 0))


def garage(b):
    house(b, 30, 20, 1, 9, m="paint", out="d7dbd6", inn=LGR, trim=ORG, fm="concrete", fc="b5b1a7", roof="gable", rc=ORG, win=(5, 3, 5, 7.6), lamp=8, title="HEAVY MAINTENANCE",
          doors=(("S", -8.5, 9, 7.4), ("S", 3, 1.3, 2.3), ("S", 10, 6, 5), ("N", 12, 1.3, 2.3)), rooms=())
    for s in (-1, 1):
        b.box(0, s * 9.5, 7.6, 29, .4, .5, "paint", YEL)
    b.part("slidex_crane", (-6, 0, 8)).box(-6, 0, 7.9, 1.2, 19, .7, "paint", YEL)
    b.box(-6, 2, 7.3, 1.4, 1.6, .6, "paint", RED)
    b.cyl((-6, 2, 4.5), (-6, 2, 7.4), .05, "steel", BLK, n=6)
    b.box(-6, 2, 4, .4, .3, .5, "paint", YEL)
    b.part("base")
    put(b, .02, ("lift_four_post", 10, 2), ("lift_two_post", 10, -5.5), ("tool_chest", 2, 8.6), ("workshop_grinder", 4.5, 9), ("workshop_welder", 6.5, 9), ("tyre_giant", -1, 7), ("engine_block", 1.6, 4), ("compressor", -13.6, 4, W), ("drums_oil_stack", -13.6, 7.6), ("extinguisher", 1.4, -9.5), ("toolbox_red", 8, 5), ("bucket_spare", -13, -2, W), ("office_shift_board", 1.2, -9.7, N), ("hydraulic_powerpack", 13.8, 6, E))
    room(b, 0, Truck_bay=(-5, -2), Lift_bay=(6.5, -1))


def workshop(b):
    house(b, 16, 10, 1, 4.6, m="brick", out="a9573f", trim=GRN, fm="concrete", fc="aaa69c", title="TOOL WORKSHOP", roof="shed", rc=GRN, doors=(("S", -4, 3.4, 3.2), ("S", 4, 1.2, 2.3)))
    put(b, .02, ("workshop_lathe", -5.5, 4), ("workshop_press", -2.4, 4.2), ("workshop_drill", 0, 4.2), ("workshop_grinder", 2.2, 4.2), ("workshop_welder", 5, 4.1), ("tool_chest", 7.5, 0, E), ("desk_office", 5.4, -1.2), ("drum_oil", -7.4, -1), ("gear", -6.6, .6), ("ppe_shelf", 7.6, 3, E))
    room(b, 0, Tool_workshop=(0, 1))


def control(b):
    house(b, 9, 8, 2, 3.6, out="dfe3dd", trim=YEL, fc=DGR, title="CRUSHER CONTROL", win=(2.2, 1.8, .8, 2.7), stair=(3.6, -2.6, 4.6, 0), doors=(("S", -1, 1.3, 2.3),))
    put(b, .02, ("office_server", -3.9, 2, W), ("office_server", -3.9, .9, W), ("wash_lockers", -1, 3.6), ("food_coffee", 1.2, 3.6))
    put(b, 3.62, ("desk_dispatch", -2.2, -2.4, N), ("desk_dispatch", 1, -2.4, N), ("office_cctv", -1, 3.85), ("office_plant", -3.9, 3.3))
    room(b, 0, Relay_room=(-1, 0))
    room(b, 3.6, Crusher_control_room=(-1, .6))


def processing(b):
    house(b, 36, 20, 1, 12, m="paint", out="6f9aa8", inn=LGR, trim=NAV, fm="concrete", fc="a8a49a", roof="gable", rc=NAV, win=(6, 3.4, 7, 10.4), lamp=9, title="PROCESSING PLANT",
          doors=(("S", 0, 6, 5), ("N", 0, 6, 5), ("E", 0, 4, 6), ("W", 0, 4, 6)))
    for s in (-1, 1):
        b.box(s * 11, 8.8, 4.4, 12, 2, .15, "steel", GRY, bev=0)
        rail(b, [(s * 11 - 6, 7.8, 4.5), (s * 11 + 6, 7.8, 4.5)])
    put(b, .02, ("ball_mill", -11, -4), ("vibrating_screen_double", -4.5, 3), ("optical_sorter", 4.5, 4), ("xray_sorter", 8.5, 4), ("roll_crusher_toothed", 12.5, -5), ("magnetic_separator", 13.5, 4), ("trommel", -14, 5), ("pallet_bags", 6, -8), ("pallet_core", 8, -8), ("fire_point", 5, 9.6), ("extinguisher", -5, -9.5), ("cone", 3.6, -6), ("belt_estop", 2.6, 2))
    room(b, 0, Processing_hall=(0, -3))


def lab(b):
    house(b, 14, 9, 1, 3.4, out=WHT, trim=BLU, fc="dfe8ea", title="ASSAY LAB", rooms=((0, "y", 2.5, -4.5, 4.5, (0,)),))
    put(b, .02, ("lab_bench", -4.6, 3.9), ("lab_bench", -1.4, 3.9), ("lab_microscope", -5.6, -.6, E), ("lab_sample_rack", -6.7, -2.6, W), ("lab_sample_rack", 6.7, 1, E), ("desk_office", 4.8, 3), ("office_filing", 4, -4.1, N))
    room(b, 0, Assay_lab=(-2, 1), Core_library=(4.4, -.6))


def freight(b):
    house(b, 12, 8, 1, 3.6, m="brick", out="b4674b", trim=GRN, fm="wood", fc=WOD, title="FREIGHT OFFICE", roof="gable", rc=DGR, rooms=((0, "y", 1.5, -4, 4, (1,)),))
    put(b, .02, ("desk_reception", -2.6, 1.4), ("office_clock", -2.6, 3.85), ("chair_teal", -5.4, -1.4, W), ("chair_teal", -5.4, -2.2, W), ("office_notice_board", -5.85, 1.2, W), ("desk_dispatch", 3.8, 2.6), ("office_filing", 5.6, -1, E))
    room(b, 0, Freight_counter=(-1.6, -1.4), Signal_room=(3.6, -.6))


def weigh(b):
    house(b, 6, 5, 1, 3.2, out="f0dfb4", trim=BLU, fc=LGR, title="WEIGH OFFICE", roof="shed", rc=BLU, win=(1.8, 1.2, .95, 2.3))
    put(b, .02, ("desk_office", -1.2, 1.5), ("office_shift_board", 1.6, 2.35), ("food_cooler", 2.6, -1.6))
    room(b, 0, Weigh_office=(.5, -.6))


def magazine(b):
    house(b, 12, 10, 1, 4, m="concrete", out="b7b0a2", inn="c9c4b8", trim=ORG, fm="concrete", fc="9f9b92", base="8d887d", win=None, title="EXPLOSIVES STORE", doors=(("S", 0, 2.2, 2.5),), rooms=((0, "x", 1, -6, 6, (-3, 3)), (0, "y", 0, 1, 5, ())))
    for s in (-1, 1):
        b.prism([(s * 6.2, 0), (s * 9.5, 0), (s * 6.2, 3)], -5.5, 5.5, "grass", "7fae5a", "y")
    put(b, .02, ("mine_crate", -4, 3.8), ("mine_crate", -1.6, 3.8), ("mine_crate", 1.8, 3.8), ("mine_crate", 4.2, 3.8), ("desk_office", -4, -1.4), ("extinguisher", 5.6, -4.4), ("ppe_shelf", 5.6, -1.5, E))
    room(b, 0, Magazine_lobby=(0, -2), Store_A=(-3, 2.4), Store_B=(3, 2.4))


def checkpoint(b):
    house(b, 6, 5, 1, 3.1, m="concrete", out="cfc7b5", trim=RED, fc=GRY, title="CHECKPOINT", win=(1.8, 1.2, .95, 2.2), doors=(("S", 1, 1.2, 2.3),))
    put(b, .02, ("desk_dispatch", -1.1, 1.2), ("office_safe", 2.4, 1.6), ("wash_locker_bench", 2.5, -1, E))
    room(b, 0, Checkpoint=(.8, -.8))


def visitors(b):
    house(b, 24, 14, 1, 4.6, out="f3ead2", trim=TIM, fm="wood", fc="b98a58", title="ROCK ON VISITOR CENTRE", roof="shed", rc=TEA, win=(3, 2.4, .5, 3.6), rooms=((0, "y", 5, -7, 7, (-3,)),))
    put(b, .02, ("show_quarry_model", -1, .6), ("show_case_fossil", -9, 5.6), ("show_case_mineral", -6, 5.6), ("show_case_fossil", -3, 5.6), ("show_case_mineral", 0, 5.6), ("desk_reception", -9, -1, E), ("show_gift_shelf", 8, 6.5), ("show_gift_shelf", 10.5, 6.5), ("show_till", 8.5, 2), ("office_sofa", 2.6, -5.8, N), ("office_plant", 4.2, -6.2), ("show_gift_shelf", 11.6, -1.4, E))
    room(b, 0, Exhibition=(-3, -3), Gift_shop=(8.6, -1.5))


def hoist(b):
    house(b, 14, 12, 1, 7, m="brick", out="96523c", trim=CRM, fm="concrete", fc="a5a197", title="WINDING HOUSE", roof="gable", rc=DGR, win=(3, 1.6, 2.4, 5.4), doors=(("S", -4, 1.6, 2.5), ("N", 2, 3, 4)))
    put(b, .02, ("hoist_drum", 2.5, 0), ("office_server", -6.4, 3, W), ("toolbox_blue", -5, -4), ("drum_oil", 6, -5))
    room(b, 0, Winding_house=(-3, -1))


def pumps(b):
    house(b, 10, 8, 1, 4.2, m="brick", out="5e8796", trim=WHT, fm="concrete", fc="9fa5a3", title="PUMP HOUSE", roof="gable", rc=BLU)
    put(b, .02, ("pump_centrifugal", -2.6, 1.6), ("pump_dewatering", 2, 1.6), ("drum_waste", 4.4, -3), ("toolbox_green", -4.2, -2.6))
    pipe(b, [(-4.8, 3.5, 1), (4.8, 3.5, 1)], .3, c=BLU)
    room(b, 0, Pump_house=(0, -1.5))


for n, f in (("admin_office", admin), ("security_gatehouse", gatehouse), ("cafeteria", canteen), ("locker_house", lockers), ("maintenance_garage", garage), ("tool_workshop", workshop), ("crusher_control", control), ("processing_hall", processing),
             ("assay_lab", lab), ("freight_office", freight), ("weigh_office", weigh), ("explosives_store", magazine), ("explosives_checkpoint", checkpoint), ("visitor_centre", visitors), ("winding_house", hoist), ("pump_house", pumps)):
    asset(C, n, f)
