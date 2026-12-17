"""New Haven districts and waterways added around the revision 3 street grid."""
import base64
import io
import math
import random
from itertools import pairwise

from PIL import Image, ImageDraw

from avalon_layout import conflicts, connect_grid, footprint, overlaps, streets


SPAN = 5680
CAVES = {"West Rock": [-2240, -1810], "East Rock": [2240, -1810], "Old Quarry": [2540, 560]}
DIVES = {
    "Lake Sterling Shore": [0, -1615], "Lake Sterling Deep": [0, -1730],
    "Lake Wintergreen Shore": [-2270, -2090], "Lake Wintergreen Deep": [-2270, -2200],
    "East Shore": [2240, 1030], "East Shore Deep": [2240, 1140],
    "West River Shore": [-2600, -390], "West River Deep": [-2708, -390],
}
SQUARES = {
    "New Haven Green": [-724, -1250], "Wooster Square": [724, -1250],
    "Prospect Hill": [-1470, -2290], "Whitneyville": [1470, -2290],
    "Beaver Hills": [-2240, -1500], "East Rock Heights": [2240, -1500],
    "Westville": [-2240, -1000], "Quinnipiac Meadows": [2240, -1000],
    "Dixwell": [-2240, -530], "Grand Avenue": [2240, -530],
    "Dwight": [-2240, -10], "Mill River": [2240, -10],
    "The Hill": [-2240, 770], "Long Wharf": [2240, 700],
}


def pixel(value):
    return math.floor(512 + value * 1024 / SPAN)


def waterways(world, original):
    """Keep the pier, beach, and lake in world metres as the map grows."""
    world["world"]["size"] = [SPAN, SPAN]
    world["terrain"]["span"] = SPAN
    mask = Image.new("L", (1024, 1024))
    draw = ImageDraw.Draw(mask)

    def xy(x, z):
        return pixel(x), pixel(z)

    def lake(x, z, a, b):
        draw.ellipse([xy(x-a, z-b), xy(x+a, z+b)], 255)

    def channel(points):
        # Interpolate banks as a chain of overlapping discs of varying radii.
        for (x, z, r), (u, v, s) in pairwise(points):
            steps = math.ceil(math.hypot(u-x, v-z) / 4)
            for i in range(steps + 1):
                t = i / steps
                width = r + (s-r)*t
                lake(x+(u-x)*t, z+(v-z)*t, width, width)

    draw.polygon([xy(x, z) for x, z in [
        (-2840, 1100), (-2480, 1220), (-2200, 1180), (-2000, 1246),
        (2000, 1050), (2150, 1070), (2240, 1048), (2340, 1070), (2580, 975),
        (2840, 880), (2840, 2840), (-2840, 2840)]], 255)
    width = round(1024 * 4000 / SPAN)
    mask.paste(original.resize((width, width), Image.Resampling.NEAREST), ((1024-width)//2,)*2)

    # Lake Wintergreen drains into the West River. A wide oxbow creates a
    # second, current-sheltered dive site on the way down to the Sound.
    lake(-2270, -2380, 306, 270)
    lake(-2450, -2480, 235, 149)
    lake(-2140, -2300, 186, 145)
    channel([(-2470,-2290,68), (-2670,-2050,49), (-2600,-1810,36),
             (-2670,-1590,50), (-2540,-1320,41), (-2650,-1100,32),
             (-2540,-880,38), (-2660,-715,43), (-2710,-570,74),
             (-2720,-390,102), (-2720,-245,93), (-2580,-30,41),
             (-2660,170,45), (-2560,490,60), (-2670,790,54), (-2570,1200,110)])
    lake(-2720, -390, 100, 194)
    # Beaver ponds and the old reservoir upstream of Lake Sterling.
    lake(-1880, -795, 111, 74)
    lake(-1835, -740, 75, 53)
    lake(-1880, 335, 110, 174)
    lake(-1825, 240, 88, 58)
    lake(45, -1930, 205, 147)
    channel([(730,-2840,38), (520,-2700,45), (525,-2530,29), (346,-2460,33),
             (293,-2260,33), (196,-2150,22), (100,-1960,51)])
    # The Quinnipiac skirts the quarry. Mill River runs through the city
    # between the old and new avenues, with bridges at the cross streets.
    lake(2170, -2440, 290, 175)
    lake(2050, -2360, 127, 131)
    channel([(2190,-2440,54), (2520,-2280,41), (2620,-2060,50),
             (2550,-1850,37), (2670,-1560,47), (2580,-1400,41),
             (2670,-1090,54), (2550,-790,35), (2670,-580,57),
             (2620,-315,35), (2740,40,51), (2650,270,38),
             (2730,570,62), (2660,810,50), (2700,1030,118)])
    lake(1830, -1210, 104, 102)
    channel([(1850,-1210,35), (1890,-1040,22), (1850,-895,29), (1920,-690,42),
             (1880,-550,30), (1950,-400,26), (1900,-245,32), (1930,-10,22),
             (1850,150,33), (1910,360,51), (1850,550,34), (1940,800,49),
             (1870,1070,79)])
    stream = io.BytesIO()
    mask.save(stream, format="PNG")
    world["water"].update(span=SPAN, depth=52, mask=base64.b64encode(stream.getvalue()).decode())
    # The charted seabed follows the mask: run tools/bathymetry/avalon_bathymetry.py afterwards.
    world["water"].pop("bathymetry", None)
    world["water"].pop("bed_max", None)
    return mask


def avenues(city, road):
    """Closed loops tied into both ends of the existing cross-town streets."""
    for name, (x, z) in SQUARES.items():
        # Place the navigation pin on the curb so it is reachable by car.
        city["district_centers"][name] = [x, z+45]
        for s in (-1, 1):
            road([x-45, z+s*45], [x+45, z+s*45])
            road([x+s*45, z-45], [x+s*45, z+45])
    for s in (-1, 1):
        # Create the nine-square plan west of campus and smaller restaurant
        # blocks east of campus. Both cross-connect the two existing avenues.
        x, z = s*724, -1250
        for d in (-1, 1):
            road([x+d*45, -1500], [x+d*45, z-45])
            road([x+d*45, z+45], [x+d*45, -1000])
            road([x+d*135, z-135], [x+d*135, z+135])
            road([x-135, z+d*135], [x+135, z+d*135])
            road([x-135, z+d*45], [x-45, z+d*45])
            road([x+45, z+d*45], [x+135, z+d*45])

        # Two access routes to the lake road, plus a northern river crossing.
        x, z = s*1470, -2290
        road([x, -1500], [x, z+45], True)
        road([s*1750, -1500], [s*1750, z])
        road([s*1750, z], [x+s*45, z])
        road([x-s*45, z], [x-s*260, z])
        road([x-s*260, z], [x-s*260, z+205])
        road([x-s*260, z+205], [x, z+205])

        # The inner boulevard and outer residential lanes wrap around five
        # commons. Rejoin the old coast road one block south of The Hill.
        south = 770 if s < 0 else 700
        road([s*2080, -1500], [s*2080, south], True)
        road([s*2400, -1500], [s*2400, -530])
        road([s*2440, -530], [s*2440, south])
        for z in (-1500, -1000, -530, -10, south):
            start = 2080 if z == 770 else 1662
            road([s*start, z], [s*2195, z], z in (-1000, -10))
            road([s*2285, z], [s*(2400 if z < -530 else 2440), z])
        if s < 0:
            road([-1662, 910], [-2080, 910])
            road([-2080, 910], [-2080, south])
        # A tree-lined access loop for the rock trailheads.
        road([s*2080, -1500], [s*2080, -1730])
        road([s*2080, -1730], [s*2400, -1730])
        road([s*2400, -1730], [s*2400, -1500])
    road([-1210, -2290], [1210, -2290], True)
    city["paths"] = connect_grid(city["paths"])


# Home types and commercial uses are independent of the imported model.
# Some of the original brownstones were shops, so explicitly assign land use.
HOMES = {
    "estate": ("Historic Building", "Blue Family House", "White Red Roof House"),
    "garden": ("Blue Suburban House", "Yellow Bungalow", "Green Roof House", "Red Roof House"),
    "brick": ("Row Houses A", "Townhouse", "Apartment 4F B", "Apartment 4F A"),
    "mill": ("Row Houses A", "Row Houses A", "Apartment 4F B", "Brick Apartment Building"),
    "shore": ("White Beach House", "Wooden Cabin", "Pink Stilt Beach Hut"),
}
SHOPS = {
    "Art gallery":"Historic Building", "Bookshop":"Brick Shop Building", "Photo studio":"Teal Shop",
    "Record shop":"Pink Shop Building", "Design studio":"Glass Office Building",
    "Bakery":"Shop Bakery", "Coffee":"Shop Cafe", "Florist":"Shop Florist",
    "Market":"Shop Grocery", "Pizza":"Striped Awning Shop", "Laundry":"Blue Laundry Shop",
    "Fishery":"Blue Warehouse", "Workshop":"Repair Garage", "Warehouse":"Orange Roof Warehouse",
    "Bank":"Historic Building", "Office":"Office Building", "Boutique":"Shop Boutique",
    "Pharmacy":"Shop Pharmacy", "Salon":"Teal Shop", "Noodles":"Noodle Shop Stall",
    "Vintage":"Brick Shop Building", "Hotel":"Hotel", "Sushi":"Sushi Restaurant",
}
# Named businesses use the same registry as the ordinary city shops.
FRONTS = {
    "New Haven Green": ("brick", "Bookshop|Coffee|Bank|Office|Art gallery|Hotel", "Bookshop", "Nine Squares Books"),
    "Wooster Square": ("brick", "Pizza|Bakery|Coffee|Florist|Market", "Pizza", "Wooster Street Apizza"),
    "Prospect Hill": ("estate", "Boutique|Bank|Florist", "Boutique", "Prospect House"),
    "Whitneyville": ("garden", "Bakery|Coffee|Market|Bookshop", "Bakery", "Whitney Bread Co."),
    "Beaver Hills": ("garden", "Market|Coffee|Florist|Pharmacy", "Florist", "Beaver Brook Nursery"),
    "East Rock Heights": ("estate", "Boutique|Design studio|Coffee", "Design studio", "Cliffside Architects"),
    "Westville": ("brick", "Art gallery|Vintage|Record shop|Photo studio|Design studio|Coffee", "Art gallery", "Westville Open Studios"),
    "Quinnipiac Meadows": ("garden", "Bakery|Market|Workshop", "Coffee", "The Heron"),
    "Dixwell": ("brick", "Laundry|Record shop|Market|Salon", "Record shop", "Dixwell Wax"),
    "Grand Avenue": ("brick", "Office|Bank|Boutique|Noodles|Hotel|Salon", "Noodles", "Grand Noodle House"),
    "Dwight": ("brick", "Market|Bakery|Pharmacy|Laundry|Coffee", "Market", "Dwight Co-op"),
    "Mill River": ("mill", "Warehouse|Workshop|Laundry|Market", "Workshop", "Mill River Repair"),
    "The Hill": ("mill", "Laundry|Market|Pharmacy|Workshop", "Laundry", "Hill Wash House"),
    "Long Wharf": ("shore", "Warehouse|Fishery|Sushi|Market", "Fishery", "Sound Oyster Company"),
}


def expand(world, original, models, trees, place, road):
    city, objects = world["city"], world["objects"]
    old_count = len(objects)
    mask = waterways(world, original)
    city.update(layout_revision=4, expedition_sites={**CAVES, **DIVES, **SQUARES})
    avenues(city, road)
    roads = list(streets(world))
    rng = random.Random(3281)
    clearings = [(x, z, 30, 30) for x, z in SQUARES.values()]
    clearings.extend((x, z+12, 32, 44) for x, z in CAVES.values())
    clearings.extend((x, z, 25, 25) for x, z in DIVES.values())
    occupied = clearings + [footprint(o) for o in objects if o["layer"] in ("structure", "nature")
                            and o.get("district") != "Woodland"]

    def safe(box):
        x, z, w, h = box
        pixels = pixel(x-w-3), pixel(z-h-3), pixel(x+w+3)+1, pixel(z+h+3)+1
        return (not mask.crop(pixels).getbbox() and not next(conflicts(box, roads, 1), None)
                and not any(overlaps(box, other, .8) for other in occupied))

    # Preserve original tree IDs. Move only the woodland trees displaced by a
    # road, a trailhead or a new watercourse to the nearest safe forest edge.
    for tree in objects:
        if tree.get("district") != "Woodland":
            continue
        x, z, w, h = footprint(tree)
        for r in range(0, 360, 10):
            okay = False
            for a in range(0, 360, 30):
                u, v = x+round(math.cos(math.radians(a))*r), z+round(math.sin(math.radians(a))*r)
                if safe((u, v, w, h)):
                    tree["position"] = [u, 0, v]
                    occupied.append((u, v, w, h))
                    okay = True
                    break
            if okay:
                break
        else:
            raise ValueError("No safe ground for " + tree["uid"])

    def lot(src, x, z, yaw, district, scale=1, venue=None, title=""):
        place(src, x, z, yaw, district)
        obj = objects[-1]
        obj["scale"] = [round(a*scale, 5) for a in obj["scale"]]
        box = footprint(obj)
        if not safe(box):
            objects.pop()
            if title:
                raise ValueError("Blocked address for " + title)
            return
        occupied.append(box)
        obj["uid"] = f"avalon_ext_{len(objects)-old_count:04}"
        if obj["layer"] == "structure":
            obj["use"] = "Business" if venue else "Homes"
            obj.pop("venue", None)
            if venue:
                obj["venue"] = venue
            if title:
                city.setdefault("business_names", {})[obj["uid"]] = {"kind":venue, "title":title}

    def tree(x, z, district, scale=1):
        lot(rng.choice(trees), x, z, rng.randrange(360), district, scale)

    for name, (x, z) in SQUARES.items():
        kind, retail, signature, title = FRONTS[name]
        shops = retail.split("|")
        homes = HOMES[kind]
        estate = kind == "estate"
        pitch = 42 if estate else 14 if kind in ("brick", "mill") else 24
        scale = 1.78 if estate else 1.0
        setback = 28 if estate else 17

        # The main entrance faces the green. Keep the four axes clear for
        # people walking from the cross streets to the central monument.
        lot(models[SHOPS[signature]], x-22, z-67, 0, name, 1.14, signature, title)
        for d in (-1, 1):
            for q in (-1, 1):
                for t in (18, 30):
                    tree(x+d*33, z+q*t, name, 1.35)
                    tree(x+d*t, z+q*33, name, 1.35)
                v = rng.choice(shops)
                lot(models[SHOPS[v]], x+d*66, z+q*22, -90*d, name, 1, v)
                if (d, q) != (-1, -1):
                    lot(models[rng.choice(homes)], x+d*22, z+q*(45+setback), 90+q*90, name, scale)

        if name in ("New Haven Green", "Wooster Square"):
            # Line all eight blocks facing the Green and the two campus roads.
            for d in (-1, 1):
                for q in (-1, 1):
                    for u in range(-108, 109, 24):
                        v = rng.choice(shops) if abs(u) <= 54 or rng.random() < .26 else None
                        src = SHOPS[v] if v else rng.choice(homes)
                        lot(models[src], x+u, z+d*(135+q*18), 90+d*q*90, name, 1, v)
                    for u in (-106, -86, -66, 66, 86, 106):
                        lot(models[rng.choice(homes)], x+d*(135+q*18), z+u, -90*d*q, name)
                    for u in range(165, 234, 18):
                        tree(x+d*23, z+q*u, name, 1.6)
            continue

        if name in ("Whitneyville", "Prospect Hill"):
            for d in (-1, 1):
                for u in range(100, 760, pitch+14):
                    lot(models[rng.choice(homes)], x+d*setback, z+u, -90*d, name, scale)
                    tree(x+d*15, z+u+10, name, 1.65)
                for u in range(-216, 217, pitch):
                    if abs(u) > 67:
                        lot(models[rng.choice(homes)], x+u, z+d*setback, 90+d*90, name, scale)
            continue

        # Vary the street frontages by land use. Narrow rowhouses alternate
        # with corner shops. Large lots on the ridge sit behind deeper lawns.
        side = 1 if x > 0 else -1
        for d in (-1, 1):
            for u in range(86, 353, pitch+5):
                v = rng.choice(shops) if not estate and rng.random() < .28 else None
                src = SHOPS[v] if v else rng.choice(homes)
                lot(models[src], x-side*u, z+d*(23 if v else setback+3), 90+d*90, name, scale, v)
            for u in range(-144, 145, pitch):
                if abs(u) < 30 or (d < 0 and u < 0) or (d > 0 and u > 0):
                    continue
                v = None
                if kind in ("mill", "shore") and u > 55 and name != "The Hill":
                    v = "Warehouse" if u > 110 else "Workshop"
                src = SHOPS[v] if v else rng.choice(homes)
                lot(models[src], side*(2080+d*(29 if v else setback+3)), z+u, -90*d*side, name, scale, v)
            for u in range(88, 156, pitch+8):
                lot(models[rng.choice(homes)], x+side*u, z+d*setback, 90+d*90, name, scale)
            for u in range(84, 350, 20):
                tree(x-side*u, z+d*14, name, 1.5)
            for u in range(-150, 156, 27):
                tree(x+side*89, z+u, name, 1.4)

    # Windbreaks above the headwaters and shade along the approaches to the
    # trailheads. Reserve the full approach in front of each cave mouth.
    for x, z in list(CAVES.values()) + [(-2220, -2270), (2080, -2350), (0, -2150)]:
        for _ in range(55):
            tree(x+rng.randrange(-215, 215), z+rng.randrange(-200, 200), "Woodland", rng.uniform(1.2, 2.3))
    counts = {layer:sum(o["layer"] == layer for o in objects[old_count:]) for layer in ("nature", "structure")}
    if counts["structure"] < 635 or len({o["uid"] for o in objects}) != len(objects):
        raise ValueError("Expansion lost lots or reused a stable ID")
    print("New districts", len(SQUARES), "additional objects", counts)


def validate_expansion(world):
    """Check the saved pixel grid, clearances and road topology independently."""
    city = world["city"]
    mask = Image.open(io.BytesIO(base64.b64decode(world["water"]["mask"])))
    roads = list(streets(world))
    boxes = [footprint(o) for o in world["objects"]]
    for name, (x, z) in city["expedition_sites"].items():
        if bool(mask.getpixel((pixel(x), pixel(z)))) != name.endswith(" Deep"):
            raise ValueError("Wrong shore or dive cell at " + name)
        radius = 30 if name in SQUARES else 25
        area = x, z, radius, radius
        if next(conflicts(area, roads), None) or any(overlaps(area, b) for b in boxes):
            raise ValueError("Obstruction at " + name)
    for obj in world["objects"]:
        if obj["layer"] != "structure" or obj["uid"] == "pier_fishing":
            continue
        x, _, z = obj["position"]
        if mask.getpixel((pixel(x), pixel(z))):
            raise ValueError("Submerged building " + obj["uid"])

    # The harbor uses 12 m road tiles. The ring's two control points specify
    # center and radius, and its actual approach is from the west.
    graph = {}
    tiles = {tuple(o["position"][::2]) for o in world["objects"] if o["layer"] == "road"}
    for x, z in tiles:
        graph[x,z] = {(x-12,z), (x+12,z), (x,z-12), (x,z+12)} & tiles
    for path in city["paths"]:
        a, b = map(tuple, path["points"])
        if path["kind"] == 3:
            a = b = (a[0]-math.dist(a, b), a[1])
        if b in graph.get(a, ()):
            raise ValueError(f"Duplicate street from {a} to {b}")
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)
    seen, stack = set(), [(-1470, -10)]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(graph[node]-seen)
    missing = set(graph)-seen
    ends = [p for p, neighbors in graph.items() if len(neighbors) < 2]
    if missing or ends:
        raise ValueError(f"Unreachable junctions {missing}, open ends {ends}")
    print(f"Verified {len(seen)} street nodes, {len(city['expedition_sites'])} clear locations and all shorelines")
