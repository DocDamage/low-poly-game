"""Places Titan Dam in its valley and checks the published dimensions."""
import random
from math import pi, radians, sin, cos
from kit.ground import far_ring
from kit.layout import World
from . import body, land, valley
from .land import PADS, VILLAGE
from .shape import *  # noqa: F401,F403


def waters(w):
    lake = [polar(R - .1, a)[:2] for a in range(-50, 51, 4)]
    lake = [(-1100, -70)] + lake + [(1100, -70), (1100, 3150), (-1100, 3150)]
    w.lay["waters"] += [dict(name="Titan reservoir", kind="poly", points=[[round(x, 2), round(y, 2)] for x, y in lake], level=WATER, depth=80, colour="2c8fa6", current=[0, -.15]),
                        dict(name="Tailrace", kind="poly", points=[[-113, -149.9], [12.8, -149.9], [12.8, -56], [112, -56], [150, -262], [150, -600], [110, -2600], [-110, -2600], [-150, -600], [-150, -262]], level=TAIL, depth=14, colour="49b0ad", current=[0, -1.6])]


def climbs(w):
    """Faces for ladders, ropes and bolts. Each climb has a foot, a top and an outward direction."""
    out = w.lay.setdefault("climbs", [])
    for a in (-34, -14, 33):
        x, y, _ = polar(R - thick(CREST) - 7.6, a)
        w.use("rappel", *polar(R - 18.4, a)[:2], CREST + .2, drop=152 if a == -14 else 60, rz=pi / 2 - radians(a) + pi)
    for a in (-25.2 + 2.4, 28.2):
        x, y, _ = polar(R + .8, a)
        out.append(dict(at=[round(x, 2), round(y, 2), WATER - .5], top=CREST + .1, rz=round(pi / 2 - radians(a), 3)))
    for a, z0, z1 in ((-7, 15, 180.2),):
        x, y, _ = polar(R - thick(z0) - .6, a)
        tx, ty, _ = polar(R - 19, a)
        out.append(dict(at=[round(x, 2), round(y, 2), z0], top=z1, rz=round(pi / 2 - radians(a) + pi, 3), lean=[round(tx, 2), round(ty, 2)]))
        for k in range(30):
            z = z0 + 5 * k
            x, y, _ = polar(R - thick(z) - .3, a)
            w.put("via_ferrata_5", x, y, z, -radians(a))


def people(w):
    P = w.person
    P("engineer", -186, -193, DECK, pi, "Chief Engineer Amara", ["Six units, one river, and a city that likes toast at seven.", "Open a gate slowly. The valley remembers."])
    P("operator", -192, -186, DECK + 3.82, 0, "Teo, shift controller", ["Green is good. Amber is a conversation. Red is a run.", "Match frequency, then close the breaker. Never the other way round."])
    P("worker_a", body.PX - 20, body.PY - 11, body.PZ + 7.1, 0, "Halvorsen, turbine fitter", ["Unit four hums in D. It is the only one with taste."], [(body.PX - 20, body.PY - 11, 15.1), (body.PX + 20, body.PY - 11, 15.1)])
    P("worker_b", body.PX + 24, body.PY + 11, body.PZ + .1, pi, "Yusra, hydraulics", ["Oil, water, concrete. Keep them in that order."])
    P("guide", -262, -44, None, pi, "Coralie, dam guide", ["One hundred and eighty metres high. Please do not spit off it. People ask.", "There was a village. On a still day you can hear the bell. That is not in the brochure."])
    P("rescuer", 300, -44, None, pi, "Captain Ibarra", ["Two hikers overdue, weather coming in. Are you any good with a helicopter?"])
    P("ranger", PADS["camp"][0] - 5, PADS["camp"][1] + 4, None, pi, "Ranger Solveig", ["Follow the cairns. If you meet a goat, the goat has priority."])
    P("diver", PADS["marina"][0] + 18, PADS["marina"][1] - 2, None, pi, "Kaia, dive master", ["Eighty metres is the limit. The village is at forty. The steamer is near seventy.", "If you find a hatch, you did not hear about it from me."])
    P("visitor_b", PADS["marina"][0] - 28, PADS["marina"][1] - 18, None, pi, "Old Piet, angler", ["There is a carp in here called Mister Henderson. He has beaten me nine times."])
    P("cook", -330, -42, None, pi, "Bastian, the Spillway", ["The soup overflows at noon. It is a theme."])
    P("scientist", -140, -198, DECK, pi, "Professor Nkemelu", ["The old survey lists thirteen levels. We have twelve. I have asked. Nobody answers."])
    P("mechanic", -184, -234, DECK, 0, "Dagny, workshop", ["A runner blade weighs more than my car and has better balance."])
    for k in range(14):
        a = radians(-40 + k * 2.4)
        x, y, r = 248 * sin(a), -R + 241.8 * cos(a), a
        P(("visitor_a", "visitor_c", "child", "visitor_b", "visitor_d")[k % 5], *polar(241.8, -40 + k * 2.4)[:2], CREST + .22, k, "", [], [polar(241.8, -40 + k * 2.4, CREST + .22), polar(241.8, -34 + k * 2.4, CREST + .22)])
    for k in range(6):
        P(("visitor_a", "child", "visitor_d")[k % 3], -290 + k * 8, -52, None, k, "", [], [(-290 + k * 8, -52, CREST), (-282 + k * 5, -70, CREST)])


def build():
    g, roads = land.build()
    w = World("dam", g)
    r = random.Random(3)
    for k, pts in roads.items():
        w.lay["routes"][k] = [[round(float(q), 2) for q in p] for p in pts]
    body.arch(w)
    body.galleries(w)
    body.works(w)
    valley.plateaus(w)
    valley.cable(w)
    valley.switchyard(w)
    valley.lakeside(w, r)
    valley.village(w, r)
    valley.laboratory(w)
    climbs(w)
    waters(w)
    people(w)
    valley.wild(w, r)
    w.put("river_bridge", 0, -330, 14.6, 0)
    w.put("river_bridge", 40, -330, 14.6, 0)
    w.put("river_bridge", -40, -330, 14.6, 0)
    w.put("fish_ladder", 104, -160, 2, 0)
    w.put("fish_counter", 108, -172, 15, 0)
    for k, gap in (("pass", 70), ("west_gate", 110), ("east_gate", 110)):
        w.along("light_street", roads[k], gap, 6, pi / 2)
    w.along("barrier", roads["pass"], 22, -5.4, pi / 2)
    w.lay["races"] = [dict(name="Reservoir Regatta", vehicle="boat_race_red", route="regatta", gap=0, par=150), dict(name="Titan Pass Climb", vehicle="mountain_bike", route="pass", gap=120, par=190)]
    zones = dict(West_plateau=PADS["west"], East_plateau=PADS["east"], Works_terrace=PADS["terrace"], Switchyard=PADS["switch"], Marina=PADS["marina"], Ranger_camp=PADS["camp"], Summit_lookout=PADS["look"], St_Alder=(*VILLAGE[:2], 230, 180), Powerhouse=(-50, -100, 126, 34), Spillway=(62, -70, 110, 140), The_crest=(0, -20, 380, 80))
    w.lay["zones"] = [dict(name=k.replace("_", " "), at=v[:2], size=v[2:4]) for k, v in zones.items()]
    w.lay["spawn"] = [-246, -70, CREST + .3]
    lab = sum(1 for t in w.lay["tunnels"]) * 10
    support = sum(1 for i in w.items if w.assets[i[0]] in SUPPORT)
    w.lay["info"].update(height_m=CREST, crest_m=420, lake_m=[3000, 1800], units=6, levels=12, gates=BAYS, tunnel_m=lab, buildings=support, dive_m=80)
    i = w.lay["info"]
    assert i["gallery_m"] >= 2500 and support >= 16 and i["gates"] == 8, i
    print("DONE", i)
    g.export(w.out, land.paint)
    far_ring(w.out, land.base, land.paint, land.BOX, 2400, 80)
    return w.save()


SUPPORT = {"dam_visitor_centre", "spillway_restaurant", "gift_shop", "control_centre", "emergency_operations", "rescue_garage", "staff_quarters", "staff_canteen", "stores_warehouse", "turbine_workshop", "relay_house", "boathouse", "dive_centre", "ranger_hut", "cablecar_station", "lift_tower", "powerhouse"}
