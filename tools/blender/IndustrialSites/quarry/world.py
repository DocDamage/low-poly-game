"""Places Ironridge Quarry: terrain, plant, pit, mines, buildings, people and jobs."""
import random
from math import cos, pi, sin
from kit.ground import far_ring
from kit.layout import World
from . import land, mine, pit, plantyard
from .land import PADS


def block(w, rows):
    for n, x, y, t in rows:
        w.put(n, x, y, None, t)


def grounds(w):
    x, y, *_ = PADS["admin"]
    block(w, (("admin_office", x, y + 34, 0), ("cafeteria", x - 62, y + 34, 0), ("locker_house", x + 60, y + 34, 0), ("security_gatehouse", -668, -330, pi / 2), ("assay_lab", x - 60, y - 10, pi / 2), ("show_first_aid_bed", x + 62, y - 6, 0),
              ("yard_flag", x - 12, y + 22, 0), ("yard_flag", x + 12, y + 22, 0), ("yard_map_board", x + 6, y + 22, 0), ("yard_bike_rack", x - 18, y + 24, 0), ("sign_visitors", x + 16, y + 22, 0), ("light_street", x - 30, y + 18, 0), ("light_street", x + 30, y + 18, 0), ("light_street", x, y - 24, 0)))
    w.rig("yard_boom_gate", -676, -318, None, pi / 2, role="barrier")
    for k in range(6):
        w.put("yard_picnic" if k % 2 else "yard_bench", x - 76 + k * 6, y + 20)
        w.put("yard_bin", x - 73 + k * 6, y + 18)
    for k, n in enumerate(("quarry_pickup", "quarry_pickup", "crew_bus", "ambulance", "flatbed_truck", "fuel_truck", "low_loader")):
        w.rig(n, x - 34 + k * 9, y - 4, None, 0, role="drive")
    for k in range(8):                                     # bays, hedges and a tree line round the car park
        w.put("jersey", x - 38.5 + k * 9, y - 7, None, 0)
    for k in range(17):
        w.put(("bush_2", "tree_2", "bush_3", "tree_4")[k % 4], x - 80 + k * 10, y - 17 + (k % 2), None, k, 1.1)
        if abs(k - 8) > 1:
            w.put(("bush_1", "bush_4")[k % 2], x - 80 + k * 10, y + 13, None, k, 1)
            w.put("wild_poppies" if k % 2 else "wild_daisies", x - 77 + k * 10, y + 13, None, k, 1.3)
    for k, n in enumerate(("sign_20_kmh", "sign_hard_hats_on")):
        w.put(n, x - 42 + k * 72, y + 10, None, 0)
    gx, gy, *_ = PADS["garage"]
    block(w, (("maintenance_garage", gx, gy + 14, 0), ("tool_workshop", gx - 38, gy + 18, 0), ("fuel_tank", gx + 30, gy + 22, 0), ("water_tank", gx + 40, gy + 22, 0), ("tyre_giant", gx + 24, gy - 4, 0), ("tyre_giant", gx + 24.3, gy - 3.6, .5), ("engine_block", gx + 30, gy - 6, 0), ("bucket_spare", gx + 34, gy - 2, 0), ("track_links", gx + 38, gy - 6, 0), ("lift_two_post", gx - 30, gy - 2, 0), ("tool_chest", gx - 24, gy - 2, 0), ("light_mast", gx + 18, gy - 24, 0)))
    for k, n in enumerate(("haul_truck_240t", "telehandler", "forklift", "excavator_mini", "scissor_lift")):
        w.rig(n, gx - 40 + k * 14, gy - 22, None, pi, role="drive" if k in (1, 2) else "repair" if k == 0 else "static")
    w.use("repair", gx - 40, gy - 13, None, label="Haul truck engine")
    vx, vy, *_ = PADS["visitor"]
    block(w, (("visitor_centre", vx - 4, vy, pi / 2), ("yard_telescope", vx + 18, vy + 8, pi / 2), ("yard_telescope", vx + 18, vy - 8, pi / 2), ("yard_map_board", vx + 12, vy - 18, pi / 2), ("yard_flag", vx + 12, vy + 18, 0), ("sign_mind_the_edge", vx + 17, vy + 14, pi / 2), ("yard_bench", vx + 16, vy + 2, pi / 2), ("yard_bench", vx + 16, vy - 3, pi / 2)))
    for k in range(-5, 6):
        w.put("yard_fence", vx + 20.5, vy + k * 3, None, pi / 2)
    ex, ey, *_ = PADS["explosives"]
    block(w, (("explosives_store", ex, ey + 16, 0), ("explosives_checkpoint", ex - 8, ey - 42, 0), ("yard_gate", ex, ey - 47, 0), ("sign_explosives", ex + 8, ey - 49, 0), ("sign_blast_zone", ex - 14, ey - 49, 0), ("yard_wind_sock", ex + 30, ey - 30, 0), ("light_mast", ex - 34, ey + 30, 0), ("light_mast", ex + 34, ey + 30, 0)))
    for k in range(-13, 14):
        w.put("yard_fence", ex + k * 3, ey + 45, None, 0)
        if abs(k) > 1:
            w.put("yard_fence", ex + k * 3, ey - 47, None, 0)
    for k in range(-15, 15):
        for s in (-1, 1):
            w.put("yard_fence", ex + s * 40.5, ey - 1 + k * 3.07, None, pi / 2)
    w.rig("explosives_van", ex + 14, ey - 26, None, 0, role="drive")
    w.use("charge", ex, ey + 4, None, label="Sign out blasting charges")
    w.use("blast", 205, 66, None, label="Fire the blast pattern")
    bx, by, *_ = PADS["race"]
    block(w, (("yard_race_arch", bx, by - 30, .9), ("yard_picnic", bx - 20, by + 6, 0), ("yard_bike_rack", bx - 14, by, 0), ("yard_map_board", bx - 8, by + 4, 0), ("yard_bin", bx - 24, by + 4, 0), ("yard_container", bx + 24, by + 14, .3), ("light_string", bx - 18, by + 8, 0)))
    for k in range(6):
        w.rig("mountain_bike" if k < 3 else "quad_bike" if k < 5 else "offroad_buggy", bx - 14 + k * 4, by - 12, None, pi, role="drive")
    sx, sy, *_ = PADS["east"]
    block(w, (("stockpile_basalt_large", sx + 10, sy + 20, 0), ("stockpile_limestone_large", sx + 12, sy - 20, 0), ("surge_bin", sx - 20, sy + 30, 0), ("fine_cone_crusher", sx - 18, sy, 0), ("cone_crusher", sx - 26, sy - 12, 0), ("vibrating_screen_triple", sx - 18, sy - 30, 0), ("water_tank", sx + 38, sy + 46, 0), ("ball_mill", sx - 30, sy + 14, 0)))
    w.rig("wheel_loader", sx - 4, sy + 4, None, 1, role="drive")


def racing(w):
    for name, gap in (("bike", 90), ("north", 130)):
        pts = w.lay["routes"][name]
        w.along("yard_checkpoint", pts, gap, 0, 0, None, 20, 20)
    w.lay["races"] = [dict(name="Ironridge Descent", vehicle="mountain_bike", route="bike", gap=90, par=170), dict(name="Rim Road Rally", vehicle="offroad_buggy", route="north", gap=130, par=75)]


def people(w):
    P = w.person
    x, y, *_ = PADS["admin"]
    P("foreman", x - 3, y + 22, None, pi, "Foreman Adaeze", ["The hopper is hungry. Feed it and the city gets its concrete.", "Keep left, keep your lights on, and keep the mountain off my road."])
    P("clerk", x + 4, y + 23, None, pi, "Pim, scheduler", ["Every train on that board is a street in New Avalon.", "I have a colour for late. It is not a nice colour."])
    P("worker_a", 135, 47, None, 2, "Sable, excavator driver", ["Boom, stick, bucket. Then do it four hundred times.", "She moves like a cat if the cat weighed a hundred tonnes."])
    P("worker_b", -246, -420, 0, 0, "Ruben, crusher hand", ["Big rocks in, small rocks out. I find it relaxing."], [(-246, -420, 0), (-232, -418, 0), (-214, -420, 0)])
    P("worker_c", -84, -446, 0, 0, "Ilse, plant operator", ["The sorter looks at every stone. It has better eyesight than me."])
    P("worker_d", 182, -540, 0, pi, "Big Tomas, yard boss", ["Four hoppers, one caboose, no scratches."], [(182, -540, 0), (214, -540, 0), (150, -540, 0)])
    P("worker_e", 126, land.PORTALS[0][1] - 10, land.PORTALS[0][2], -pi / 2, "Juno, mine captain", ["The old level has a fall at the east end. There is something behind it.", "If the lamps go out, stand still. If they come back on, run."])
    P("scientist", -322 + 10, 52, None, -pi / 2, "Dr Fennimore", ["This hill was a sea floor. The ammonites are still annoyed about it.", "Bring me one of everything. Label it. Please label it."])
    P("diver", -455, 95, None, 1, "Marisol, dive guide", ["It is forty-five metres at the blue end. The old digger is at thirty.", "Nobody drained it because somebody forgot to turn the pumps on. In 1974."])
    P("rescuer", 158, 512, None, pi, "Okoro, mine rescue", ["Cage is ready. Two levels. Bring everyone back up."])
    P("guard", PADS["explosives"][0] - 4, PADS["explosives"][1] - 50, None, pi, "Officer Quill", ["Sign the book. Then sign the book that says you signed the book."])
    P("mechanic", PADS["garage"][0] - 34, PADS["garage"][1] - 14, None, 2, "Wren, fitter", ["Eighteen cylinders. Seventeen are happy."])
    P("cook", x - 62, y + 30, None, pi, "Odile, canteen", ["Gravel pie. It is chocolate. Relax."])
    for k in range(10):
        a = k * .9
        P(("visitor_a", "visitor_b", "child", "worker_a", "worker_c")[k % 5], x - 40 + k * 8, y + 12 + 4 * sin(a), None, a, "", [], [(x - 40 + k * 8, y + 12, 0), (x - 30 + k * 6, y + 2, 0)])


def build():
    g, haul, roads = land.build()
    w = World("quarry", g)
    r = random.Random(7)
    for k, pts in {**roads, "haul": haul}.items():
        w.lay["routes"][k] = [[round(float(q), 2) for q in p] for p in pts]
    mine.dig(w)
    plantyard.rails(w)
    plantyard.crushing(w)
    plantyard.freight(w)
    plantyard.outfield(w, r)
    grounds(w)
    pit.working(w, r)
    pit.western(w, r)
    racing(w)
    people(w)
    for k, gap in (("works", 60), ("east", 90), ("west", 70)):
        w.along("light_street", roads[k], gap, 6.5, pi / 2)
    pit.wild(w, r)
    zones = dict(Offices=PADS["admin"], Garage=PADS["garage"], Observation_point=PADS["visitor"], Explosives_store=PADS["explosives"], Mine_head=PADS["mine"], Bike_park=PADS["race"], Crushing_plant=(-200, -430, 120, 120), Processing_plant=(-60, -450, 150, 140), Freight_terminal=(190, -520, 260, 140), Flooded_quarry=(-500, 180, 250, 180), The_Pit=(120, 40, 800, 660))
    w.lay["zones"] = [dict(name=k.replace("_", " "), at=v[:2], size=v[2:]) for k, v in zones.items()]
    w.lay["spawn"] = [-600, -372, w.z(-600, -372) + .2]
    w.lay["info"].update(site_m=[1400, 1200], depth_m=150, terraces=8, buildings=sum(1 for i in w.items if w.assets[i[0]] in ENTER), lake_m=[250, 180], dive_m=45)
    i = w.lay["info"]
    assert i["tunnel_m"] >= 3000 and i["rail_m"] >= 2000 and i["buildings"] >= 14, i
    print("DONE", i)
    g.export(w.out, land.paint)
    far_ring(w.out, land.base, land.paint, land.BOX, 2000, 50)
    return w.save()


ENTER = {"admin_office", "security_gatehouse", "cafeteria", "locker_house", "maintenance_garage", "tool_workshop", "crusher_control", "processing_hall", "assay_lab", "freight_office", "weigh_office", "explosives_store", "explosives_checkpoint", "visitor_centre", "winding_house", "pump_house"}
