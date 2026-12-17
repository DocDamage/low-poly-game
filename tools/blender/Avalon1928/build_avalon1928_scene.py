"""1928 Avalon, 7 July, seven in the morning: the whole pack placed as one street and waterfront.

A composed diorama for review. It does not follow the game's map coordinates.
The yellow cab (Hack), family car (Vintage), trolley (Carriage) and flower cart are the project's own
heritage.py models, appended read-only from Locations/AvalonLocations.blend.
Run: blender --background --factory-startup --python-exit-code 1 --python tools/blender/Avalon1928/build_avalon1928_scene.py
"""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from avalon1928_kit import *
import build_avalon1928_buildings as buildings
import build_avalon1928_vehicles as vehicles
import build_avalon1928_cast as people
import build_avalon1928_street as street

WALK, ROAD, SEA = .15, .0, -1.7
stock, used = {}, set()


def clone(o, coll):
    n = o.copy()
    coll.objects.link(n)
    for ch in list(o.children):
        clone(ch, coll).parent = n
    return n


def put(name, x, y, turn=0, z=WALK):
    o = stock[name]
    if name in used:
        o = clone(o, SET)
    used.add(name)
    base = .798 * o.scale.z if name in people.CAST else 0
    o.location = (x, y, z + base)
    o.rotation_euler.z = radians(turn)
    return o


def heritage(names):
    lib = HERE.parent / "Locations" / "AvalonLocations.blend"
    with bpy.data.libraries.load(str(lib), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    got = {o.name: o for o in dst.objects}
    for o in got.values():
        SET.objects.link(o)
        o.location = (0, 0, 0)
    for body, spread in (("Hack", 0), ("Vintage", 0)):
        for s in (-1, 1):
            for y in (1.32, -1.35):
                w = bpy.data.objects.new(f"{body}_Wheel", got["Wirewheel"].data)
                SET.objects.link(w)
                w.parent, w.location = got[body], (s * .887, y, .48)
    bpy.data.objects.remove(got.pop("Wirewheel"))
    stock.update(got)


def ground():
    m = Builder()
    m.box(0, 10, -.1, 150, 10, .2, "4b4e57")                       # Bell Street
    for x in range(-74, 75, 2):                                   # granite setts between the rails
        m.box(x, 10, .005, 1.9, 2.3, .02, "686a70" if x % 4 else "5e6067")
    for y in (9.15, 10.85):
        m.box(0, y, .02, 150, .12, .04, CHROME)
    for y0 in (0, 15):                                            # pavements
        for k in range(60):
            for j in range(2):
                x = -73.75 + k * 2.5
                if y0 == 0 and abs(x) < 6:
                    continue
                m.box(x, y0 + 1.25 + j * 2.5, WALK - .1, 2.46, 2.46, .2, ("aaa59c", "b6b1a8", "a39e95")[(k * 3 + j * 2) % 3])
    for s in (-1, 1):
        m.box(s * 40.5, 5.0, .06, 67, .22, .2, STONE)
        m.box(s * 40.5, -17, -.13, 67, 34, .2, "7f8a5e")           # yards behind the row
    m.box(0, 15.0, .06, 150, .22, .2, STONE)
    m.box(0, -15, -.12, 14, 40, .24, "4b4e57")                     # street up to the station
    m.box(0, -26, -.09, 34, 26, .24, "a39e95")                     # station square
    m.lathe([(.03, 6.4, 6.4, -20), (.1, 6.2, 6.2, -20)], OLIVE, 20)
    m.box(0, -62, -.06, 150, 56, .1, "7f8a5e")
    for y in (-46.85, -45.15):                                     # railway behind Union
        m.box(0, y, .22, 150, .13, .16, STEEL)
    for k in range(100):
        m.box(-74 + k * 1.5, -46, .1, .3, 2.8, .14, CLAY)
    m.box(0, 20.1, -1.9, 150, .5, 4.1, STONE)                      # sea wall
    for k in range(60):
        m.box(-73.75 + k * 2.5, 20.32, -1.0, 2.2, .14, 1.5, "a39e95" if k % 2 else "aaa59c")
    m.box(-27, 27, -1.95, 20, 14, 4.2, "9c978e")                   # customs quay
    for k in range(5):
        m.box(-35 + k * 4, 34.05, -1.0, .3, .2, 2.4, CLAY)
    for k in range(24):                                            # kitchen wharf
        m.box(14, 20.55 + k * .5, WALK - .08, 11, .46, .16, TEAK if k % 2 else "a8713d")
    for x in (9, 14, 19):
        for y in (22, 27, 32):
            m.rod((x, y, -4), (x, y, WALK - .1), .2, CLAY, 8)
    g = m.build_mesh("A28_Ground", SET)
    w = Builder()
    w.box(0, 320, SEA - .05, 900, 600, .1, "3d8196")
    sea = w.build_mesh("A28_Harbor", SET)
    paint([g, sea], tag="Ground")


def wires():
    m = Builder()
    m.rod((-74, 10, 5.45), (74, 10, 5.45), .015, INK, 4)
    for k in (-3, -1, 1, 3):
        for a, b in ((-70, -42), (-42, -14), (14, 42), (42, 70)):
            pts = [(a + (b - a) * t / 8, -.6, 8.1 - 1.1 * sin(t / 8 * pi) + k * .03, .012) for t in range(9)]
            m.strand(pts, INK, 3)
    paint([m.build_mesh("A28_Wires", SET)], tag="Wire")


def place():
    # fronts line up on y = 0
    depth = {n: 2.5 for n in stock}
    depth.update({"A28_LyricTheatre": 3.5, "A28_MotorRowGarage": 3.5, "A28_FairhavenRowHouse": 3.5})
    east = ["A28_BellHotel", "A28_BakeryTeaRoom", "A28_Grocer", "A28_FairhavenRowHouse", "A28_FairhavenRowHouse", "A28_FairhavenRowHouse"]
    west = ["A28_AvalonRecord", "A28_PennyPost", "A28_LyricTheatre", "A28_Florist", "A28_BarberTailor", "A28_DrugStore", "A28_MotorRowGarage"]
    for side, names in ((1, east), (-1, west)):
        x = 7.6
        for n in names:
            w = {"A28_LyricTheatre": 10, "A28_MotorRowGarage": 10, "A28_Florist": 6, "A28_FairhavenRowHouse": 6}.get(n, 8)
            back = 2.2 if n == "A28_FairhavenRowHouse" else 0
            put(n, side * (x + w / 2), -depth[n] - back)
            x += w + .35
    for k in range(5):
        put("A28_FairhavenRowHouse", 30 + k * 6.3, -24)
        put("A28_FairhavenRowHouse", -32 - k * 6.3, -24)
    put("A28_UnionStation", 0, -38.5, z=.03)
    put("A28_Bandstand", 0, -20, z=.1)
    put("A28_Exchange", 20, -25, 90, .03)
    put("A28_ExpressMail", -20.5, -25, -90, .03)
    put("A28_SignalBox", 15, -42.4, 0, 0)
    put("A28_PierSeven", -4, 20.3)
    put("A28_PierKitchen", 14, 23.2)
    put("A28_CustomsHouse", -28, 24)

    # street furniture
    for x in (-50, -36, -22, 22, 36, 50):
        put("A28_Lamp_FiveGlobe", x, 4.3)
        put("A28_Lamp_FiveGlobe", x + 3, 15.8)
    for x in (-42, 14, 42):
        put("A28_TramPole", x, 4.4)
    for x in (-70, -42, -14.2, 14.2, 42, 70):
        put("A28_TelegraphPole", x, -.75 if abs(x) > 20 else -9, z=0)
    for x in (-36.5, -53, 26.6, 45):
        put("A28_StreetTree", x, 4.0)
    for x in (-46, -14, 26, 40):
        put("A28_StreetTree", x, 17.4)
    for x, y in ((8.6, -16), (-8.6, -16), (8.6, -26), (-8.6, -26)):
        put("A28_StreetTree", x, y, z=.04)
    put("A28_TrafficSignal", 6.6, 4.4)
    put("A28_StopSign", -6.6, 4.4, 180)
    for x, y in ((9.4, 31), (18.6, 31), (12.5, -12), (-12.5, -12)):
        put("A28_Lamp_Single", x, y)
    put("A28_StreetSign", 7.3, 1.4)
    put("A28_StreetClock", -18.5, 4.2)
    put("A28_LetterBox", -14.8, 4.2, 180)
    put("A28_FireAlarm", 16, 4.3)
    put("A28_PoliceBox", -8.2, 16)
    put("A28_Hydrant", 18.2, 4.3)
    put("A28_HorseTrough", 29.5, 16.4)
    for x in (31.4, 33.2):
        put("A28_HitchingPost", x, 15.8)
    for x in (4, -18, 33):
        put("A28_Bench", x, 18.4)
    put("A28_WasteBasket", 5.6, 18.2)
    put("A28_WasteBasket", -20.5, 4.2)
    for x in (-57.4, -59.2):
        put("A28_GasPump", x, 3.9)
    for k in range(9):
        put("A28_IronRailing", 22 + k * 2, 19.7)
        put("A28_IronRailing", -39 - k * 2, 19.7)
    for k in range(3):
        put("A28_IronRailing", -9.3 - k * 2, 19.7)
        put("A28_IronRailing", 1.5 + k * 2, 19.7)
    put("A28_SandwichBoard", 20.4, 3.0, -18)
    put("A28_Newsstand", -9.4, 2.4)
    put("A28_PosterColumn", -20.6, 3.7)
    put("A28_ShoeshineStand", 10.2, 1.2)
    put("A28_BaggageTruck", 9.2, -30.5, 40, .03)
    put("A28_FruitCart", 30, 2.8)
    put("A28_DockCargo", -23.5, 30.5)
    put("A28_DockCargo", -33.5, 31.2, 70)
    put("A28_DockCargo", -2.2, 34.5, 120)
    put("A28_RailwayNotice", -1.5, 17.0)
    put("Flowercart", -33.2, 2.4, 20)

    # traffic
    put("Carriage", -13, 10, 90, .04)
    put("Hack", 10.5, 6.3, -90, 0)
    put("Vintage", -33.5, 6.2, -90, 0)
    put("A28_Tudor", 24, 6.2, -90, 0)
    put("A28_Roadster", 3, 13.4, 90, 0)
    put("A28_RumbleCoupe", -23, 13.4, 90, 0)
    put("A28_BakeryVan", 17.8, 6.2, -90, 0)
    put("A28_Pickup", -62.5, 7.0, -90, 0)
    put("A28_MailTruck", -10.4, -25, 0, .03)
    put("A28_StakeTruck", -33.5, 26.5, 0)
    put("A28_MotorBus", 37, 13.2, 90, 0)
    put("A28_FireEngine", -47, 13.2, 90, 0)
    put("A28_IceWagon", 33, 6.4, -90, 0)
    put("A28_DeliveryBicycle", -15.5, 1.2, 75)
    put("A28_HarborLaunch", 2.2, 35.3, 0, SEA + .55)

    # people
    for n, x, y, t in (("Ruth", -5.2, 41.4, 10), ("KitchenOwner", 12.2, 26.4, 0), ("NightEngineer", 3.2, -31.5, 10), ("Bellhop", 13.6, 1.4, -15),
                       ("Flapper", -25.5, 2.6, 15), ("Boater", -24.4, 2.9, -25), ("Banker", 12.0, -21.5, 60), ("Newsboy", -6.8, 2.5, 5),
                       ("Constable", 5.0, 5.8, 10), ("Iceman", 28.6, 4.0, -30), ("Dockhand", -25.6, 30.8, -10), ("FlowerSeller", -32.0, 1.9, 5),
                       ("Postman", -13.4, 3.2, 30), ("Mechanic", -60.4, 2.8, 0), ("Traveler", -3.4, 23.4, 25), ("Typesetter", -10.8, 1.2, -20),
                       ("Schoolgirl", 15.0, 18.0, 0), ("Cabbie", 11.6, 4.3, 0)):
        put("A28_" + n, x, y, t)


def main():
    global SET
    SET = fresh("Avalon1928_Scene")
    for mod in (buildings, vehicles, street):
        made = mod.build(SET)
        paint([k for o in made.values() for k in family(o)], tag=mod.__name__[-6:])
        stock.update(made)
    cast, pals = people.build(SET)
    people.tint(cast, pals)
    stock.update(cast)
    heritage({"Hack", "Vintage", "Carriage", "Flowercart", "Wirewheel"})
    ground()
    place()
    wires()
    left = set(stock) - used
    assert not left, f"not placed: {sorted(left)}"
    stage(sun=(-52, 0, 38), strength=3.0, sky="bccad0", sky_strength=.8, warm="ffe3bd")
    bpy.context.scene.eevee.taa_render_samples = 64
    big = (1920, 1080)
    shoot("1928_scene_waterfront.png", (30, 72, 22), (-3, 5, 2.5), 32, big)
    shoot("1928_scene_bell_street.png", (21.5, 12.2, 3.0), (-12, 2.0, 3.5), 26, big)
    shoot("1928_scene_pier_seven.png", (-3.4, 50.5, 3.6), (-1.4, 24, 1.7), 27, big)
    shoot("1928_scene_union_square.png", (9.5, -5, 7.2), (-1, -32, 3.4), 27, big)
    shoot("1928_scene_lyric.png", (-19.5, 12.5, 2.4), (-33, 0, 3.7), 24, big)
    save("Avalon1928_Scene")


if __name__ == "__main__":
    main()
