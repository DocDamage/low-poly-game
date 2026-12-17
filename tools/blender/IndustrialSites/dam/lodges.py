"""16 support buildings, each enterable and furnished through `spot` hooks."""
from kit.assets import asset
from kit.house import hook, house
from kit.running import *  # noqa: F401,F403
from quarry.buildings import E, N, W, put, room
from .furnishings import C


def visitors(b):
    house(b, 30, 16, 1, 5, out="efe6d0", trim=TEA, fm="wood", fc="b98a58", title="TITAN DAM VISITOR CENTRE", roof="shed", rc=NAV, win=(3, 2.4, .5, 3.8), rooms=((0, "y", 7, -8, 8, (-4,)),), doors=(("S", 0, 2.2, 2.5), ("N", -8, 1.4, 2.4)))
    put(b, .02, ("dam_model", -3, 1), ("timeline_wall", -2, 7.75), ("diver_suit", -13, -5), ("fish_tank", -14.2, 1, W), ("photo_wall", 4.4, 7.8), ("water_wheel_toy", -8.5, -2), ("ticket_booth", 4.4, -3), ("turnstile", 2.4, -4.6), ("leaflet_rack", 5.8, -7.3, N),
        ("runner_kaplan_on_stand", -9.4, 3), ("desk_meeting", 11, 2), ("armchair", 9, -6, N), ("floor_lamp", 14, -7), ("office_bookshelf", 11, 7.6), ("office_bookshelf", 13.4, 7.6), ("rug_waves", 11, -3), ("armchair", 12.4, -5, N), ("office_coffee_table", 10.6, -4.4), ("office_plant", 7.8, -7.2), ("photo_wall", 7.2, 3.6, W))
    room(b, 0, Dam_museum=(-5, -4), Reading_room=(10, -2.5))


def restaurant(b):
    house(b, 20, 14, 1, 4.4, m="wood", out="a9744a", trim=CRM, fm="wood", fc="8a6242", title="THE SPILLWAY RESTAURANT", roof="gable", rc=TEA, win=(2.6, 2, .6, 3.2), rooms=((0, "x", 3, -10, 10, (-7, 8)),))
    put(b, .02, *(("window_table", x, -4.6) for x in (-7, -3.4, 4, 7.4)), ("bistro_table", -6.6, -.6), ("bistro_table", 6, -.8), ("bar_counter", 0, 1.2), ("bar_shelf", 0, 2.8), ("office_plant", -9.3, -6.2), ("office_plant", 9.3, -6.2), ("photo_wall", -4.6, 2.8), ("jukebox", 9.5, 1.6, E),
        ("kitchen_island", 1, 5), ("food_stove", -2, 6.5), ("food_fridge", 4, 6.5), ("food_sink", -5, 6.5), ("buffet", -9.2, -1.6, W))
    room(b, 0, Dining_room=(0, -2.4), Kitchen=(-7, 4.8))


def gift(b):
    house(b, 10, 8, 1, 3.6, out="f2c96a", trim=RED, fm="wood", fc=WOD, title="DAM GOOD GIFTS", roof="gable", rc=RED)
    put(b, .02, ("show_till", 3, 1.5), ("show_gift_shelf", -2, 3.6), ("show_gift_shelf", .2, 3.6), ("show_gift_shelf", -4.6, 1, W), ("leaflet_rack", -3, -3.4, N), ("rug_waves", -.6, -.4))
    room(b, 0, Gift_shop=(0, -1.4))


def control(b):
    house(b, 20, 12, 2, 3.8, out="dfe6e4", trim=NAV, fc="c9d2d2", title="CONTROL CENTRE", win=(2.5, 1.9, .8, 2.8), stair=(9, -4, 5.2, 0), rooms=((0, "y", -3, -6, 6, (-2,)),))
    put(b, .02, ("server_row", -6.5, 5.4), ("server_row", -6.5, 2.4), ("relay_panel", -8.4, -5.3, N), ("desk_reception", 2, 2.6), ("office_sofa", 4, 5.2), ("office_plant", 6, 5.4), ("photo_wall", 2, 5.85), ("rug_waves", 2, -2.4), ("office_notice_board", -2.84, 2, W))
    put(b, 3.82, ("console_mimic_wall", -2, 5.8), ("console_curved", -2, -.4), ("console_lever_desk", -9.3, 1, W), ("console_double", 4.4, 2.6), ("desk_meeting", -6.6, -3.8), ("food_coffee", 2.6, -5.5, N), ("office_clock", 6, 5.9))
    room(b, 0, Server_hall=(-6.5, -2), Foyer=(2, -2))
    room(b, 3.8, Main_control_room=(1.4, -2))


def ops(b):
    house(b, 16, 12, 2, 3.8, m="brick", out="b5503f", trim=WHT, fc="d8d2c4", title="EMERGENCY OPERATIONS", stair=(6.8, -4, 5.2, 0), rooms=((0, "y", -1.4, -6, 6, (-3,)),))
    put(b, .02, ("triage_bed", -6.4, 3.4), ("triage_bed", -4, 3.4), ("kit_shelf", -4.4, -5.6, N), ("wash_basins", -6.2, 5.5), ("kit_shelf", 3, 5.6), ("stretcher_basket", 2.4, 2), ("vest_rack", -.6, 4, W), ("desk_meeting", 2.4, -3.6), ("office_shift_board", 5, 5.85), ("rescue_bag", .4, 5.3), ("wash_locker_bench", .6, 0, E), ("kit_shelf", 1.2, 5.6))
    put(b, 3.82, ("map_table", -2, 0), ("radio_desk", -5, 4.6), ("office_cctv", 1, 5.85), ("desk_dispatch", 1, 4.3), ("office_shift_board", -5, -5.8, N), ("food_coffee", 2, -5.5, N))
    room(b, 0, Treatment_room=(-5, 0), Ready_room=(3.2, -2))
    room(b, 3.8, Operations_room=(2, 1))


def engine_bay(b):
    house(b, 18, 12, 1, 5.4, m="brick", out="a9483a", trim=WHT, fm="concrete", fc="a9a69c", title="RESCUE GARAGE", win=(3, 2, 2.6, 4.2), doors=(("S", -4.4, 4.6, 4.2), ("S", 4.4, 4.6, 4.2), ("N", 7.6, 1.2, 2.3)))
    put(b, .02, ("pole_slide", 0, 4), ("vest_rack", -5, 5.6), ("ppe_shelf", -2.6, 5.6), ("kit_shelf", 3.4, 5.6), ("hose_reel", 8, 2), ("tool_chest", -8.2, 2, W), ("extinguisher", 0, -5.6), ("rescue_bag", 1.4, 5.4))
    room(b, 0, Engine_bay=(0, 0))


def quarters(b):
    house(b, 22, 10, 2, 3.2, out="dcc9a2", trim=GRN, fm="wood", fc="a8794c", title="STAFF QUARTERS", win=(2.6, 1.4, .9, 2.3), stair=(0, -2, 4.6, 0), doors=(("S", 3, 1.4, 2.3),),
          rooms=((0, "y", -3, -5, 5, (-3,)), (0, "y", 5, -5, 5, (-2,)), (1, "y", -3, -5, 5, (-3.4,)), (1, "y", 3, -5, 5, (-3.4,))))
    put(b, .02, ("pool_table", -7, 0), ("jukebox", -10.5, 2, W), ("office_sofa", -7, 4.3), ("wash_shower", 8, 4.2), ("wash_shower", 9.6, 4.2), ("wash_toilet", 10.1, -3, E), ("wash_basins", 10.6, 0, E), ("armchair", -9.4, -3.6, N))
    put(b, 3.22, *(("bed_single", x, 3.6) for x in (-10, -7.6, -5.2, 5, 7.4, 9.8)), ("wardrobe", -10, -4.6, N), ("wardrobe", 9.6, -4.6, N), ("floor_lamp", -3.8, 3.8), ("rug_waves", -7, 0), ("rug_waves", 7, 0))
    room(b, 0, Games_room=(-5, -3), Hall=(3.4, -2.4), Wash_rooms=(7.6, 0))
    room(b, 3.2, West_dormitory=(-6.4, -2), East_dormitory=(6, -2))


def canteen(b):
    house(b, 16, 11, 1, 3.8, out="9fc1b2", trim=WHT, fc="e8dcc0", title="THE HUNGRY TURBINE", roof="gable", rc=ORG, rooms=((0, "x", 2, -8, 8, (6.4,)),))
    put(b, .02, ("food_canteen_table", -5, -3.4), ("food_canteen_table", 5, -3.4), ("booth_seat", -6, -.2), ("food_servery", .4, .7), ("food_vending", 7.4, -1, E), ("food_stove", -3, 4.9), ("food_fridge", -6.6, 4.9), ("food_sink", 1, 5), ("kitchen_island", 4, 4.4))
    room(b, 0, Staff_canteen=(.5, -2), Kitchen=(-1, 3.4))


def warehouse(b):
    house(b, 24, 14, 1, 7, m="paint", out="c9b48a", inn=LGR, trim=BLU, fm="concrete", fc="aaa79d", title="STORES", roof="gable", rc=BLU, win=(5, 2.4, 4, 5.8), doors=(("S", -5, 5, 4.6), ("S", 6, 1.3, 2.3)))
    put(b, .02, *(("archive_shelf", -10 + k * 3, 5.8) for k in range(7)), ("pallet_boxes", -9, -2), ("pallet_bags", -9, .6), ("cable_drum", 4, 1), ("cable_drum", 7, 1.6), ("spare_blade", 9.6, -2), ("parcel_supply", 0, 1.8), ("drums_oil_stack", 10.6, 3.4), ("pallet_core", -6, .6))
    room(b, 0, Stores=(1.5, -3))


def workshop(b):
    house(b, 18, 11, 1, 5, m="brick", out="8e6a58", trim=YEL, fm="concrete", fc="a5a197", title="TURBINE WORKSHOP", roof="shed", rc=DGR, doors=(("S", -4.6, 4.4, 3.8), ("S", 5, 1.3, 2.3)))
    put(b, .02, ("runner_francis_on_stand", -4, 1.4), ("workshop_lathe", 2, 4.7), ("workshop_drill", 4.6, 4.7), ("workshop_press", 6.6, 4.7), ("workshop_welder", -7.6, 4.6), ("coupling", 2, .6), ("bearing", 4.8, .6), ("tool_chest", 8.4, 1, E), ("spare_blade", -7.4, -1.6), ("jack", .6, -2))
    room(b, 0, Turbine_workshop=(2, -1.6))


def relay(b):
    house(b, 12, 8, 1, 3.6, m="concrete", out="b9c1bd", trim=YEL, fm="concrete", fc="9ea39c", title="SWITCHYARD RELAYS", win=(3, 1.2, 1.2, 2.2))
    put(b, .02, ("switchgear_4", -3.6, 3.4), ("metering_panel", 1.6, 3.4), ("battery_rack", -5.4, 0, W), ("drive_cabinet", 5.4, 1, E), ("desk_office", 3.4, -1.6), ("extinguisher", 1.4, -3.6))
    room(b, 0, Relay_house=(0, 0))


def boathouse(b):
    house(b, 16, 12, 1, 4.6, m="wood", out="5f8fa3", trim=WHT, fm="wood", fc="a8794c", title="BOATHOUSE", roof="gable", rc=RED, doors=(("S", 0, 2, 2.5), ("N", 0, 5, 3.6)))
    put(b, .02, ("lifejacket_rack", -5, -5.6, N), ("oars", -7.2, 0), ("rowboat", 4.8, 1.4), ("kayak", -4.6, 2), ("anchor", 7, -4), ("rod_rack", -7.4, 4, W), ("show_till", 4, -3.4), ("rope_coil", 6.8, 4.8), ("scales", 2.3, -5.4, N))
    room(b, 0, Boathouse=(0, 0))


def divers(b):
    house(b, 14, 10, 1, 3.6, out="2f8f94", inn="e6f0ee", trim=YEL, fc="b8cfd0", title="DEEP END DIVE CENTRE", roof="shed", rc=YEL, rooms=((0, "y", 2.6, -5, 5, (-1,)),))
    put(b, .02, ("wetsuit_rail", -4, 4.2), ("tank_rack", -1, 4.6), ("helmet_brass", -6.4, -3), ("rov_console", -6.4, 1, W), ("diver_suit", 1.6, -4.2), ("wash_lockers", 5, 4.6), ("wash_locker_bench", 5, 2.4), ("wash_shower", 6.2, -3.4, E), ("show_till", -1.6, 1))
    room(b, 0, Dive_shop=(0, -2.4), Changing_room=(4.6, 0))


def ranger(b):
    house(b, 7, 6, 1, 3, m="wood", out="8a6242", trim=GRN, fm="wood", fc=WOD, title="RANGER", roof="gable", rc=GRN, win=(2, 1.2, .9, 2.2))
    put(b, .02, ("fireplace", -2, 2.5), ("radio_desk", 2, 1.8), ("armchair", -2.2, -.4, N), ("rug_waves", -1, .8), ("food_coffee", 3, -2, E))
    room(b, 0, Ranger_hut=(.8, -1))


def station(b):
    """Cable-car station: the cabin docks on the open north side."""
    house(b, 12, 9, 1, 5, out="e8e2d2", trim=RED, fm="concrete", fc="b5b1a7", title="CABLE CAR", roof="shed", rc=RED, doors=(("S", 0, 2, 2.5), ("N", 0, 6, 4.4)))
    put(b, .02, ("cablecar_wheel", 4, 1), ("ticket_booth", -4.4, 2.6, W), ("turnstile", 0, -1), ("office_notice_board", -4, -4.3, N))
    room(b, 0, Cable_car_station=(0, 1))


def tower(b):
    """Shell around a lift head on the crest. The shaft itself is `lift_shaft_head`."""
    for s in (-1, 1):
        b.box(s * 2.1, 0, 0, .5, 4.2, 8, "concrete", "e2dccb", bev=0)
        b.box(s * 1.75, -2, 0, .9, .3, 8, "concrete", "e2dccb", bev=0)
    for s in (-1, 1):
        b.box(s * 3.9, -.1, -.3, 4.5, 4, .33, "concrete", "b7b0a1", bev=0)
    b.box(0, 2.1, 0, 4.6, .3, 8, "concrete", "e2dccb", bev=0)
    b.box(0, -2, 2.7, 2.8, .3, 5.3, "glass", GLS, bev=0)
    b.box(0, 0, 8, 5.6, 5.4, .4, "paint", TEA)
    b.lathe([(0, 2), (1.4, .1)], (0, 0, 8.4), (0, 0, 99), "paint", TEA, 4)
    sign(b, "LIFT", 0, -2.3, 2.75, 1.9, .6)
    hook(b, "light", 0, -3, 2.6)
    hook(b, "room", 0, -3.4, 0, name="lift tower")


for n, f in (("dam_visitor_centre", visitors), ("spillway_restaurant", restaurant), ("gift_shop", gift), ("control_centre", control), ("emergency_operations", ops), ("rescue_garage", engine_bay), ("staff_quarters", quarters), ("staff_canteen", canteen),
             ("stores_warehouse", warehouse), ("turbine_workshop", workshop), ("relay_house", relay), ("boathouse", boathouse), ("dive_centre", divers), ("ranger_hut", ranger), ("cablecar_station", station), ("lift_tower", tower)):
    asset(C, n, f)
