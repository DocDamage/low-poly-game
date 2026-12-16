"""Run with Python 3.13 and Pillow from the project root."""
from pathlib import Path
import base64, io, json, random, copy, math
from itertools import pairwise
from PIL import Image, ImageDraw
from avalon_layout import connect_grid, validate
from avalon_expansion import expand, validate_expansion

root = Path("build/Examples")
world = json.loads((root/"PierDistrict.world.json").read_text())
world["name"] = "New Avalon"
world["world"]["size"] = [4000,4000]
world["terrain"] = {"span":4000}
water = world["water"]
mask = Image.open(io.BytesIO(base64.b64decode(water["mask"]))).convert("L")
coast = Image.new("L",(1024,1024))
draw = ImageDraw.Draw(coast)
draw.polygon([(0,831),(266,782),(427,807),(485,731),(511,530),(552,721),(719,774),(880,742),(1024,781),(1024,1024),(0,1024)],255)
draw.ellipse((430,14,600,93),255)
coast.paste(mask.resize((256,256),Image.Resampling.NEAREST),(384,384))
buf = io.BytesIO()
coast.save(buf,format="PNG")
water.update(span=4000,mask=base64.b64encode(buf.getvalue()).decode())
city = world["city"]
city["economy"].pop("scenario",None)
city.update(hour=7,avalon=True,district_centers={"Harbor District":[0,0]})
rng = random.Random(817)
objects = world["objects"]
models = {o["asset"].get("name"):o for o in objects if o["layer"]=="structure"}
trees = [o for o in objects if o["layer"]=="nature" and "Tree" in o["asset"].get("name","")]
def place(src,x,z,yaw,district):
    o = copy.deepcopy(src)
    for key in ("lot","parcel","road_decor","road_kit","brand","trade","shop_name"):
        o.pop(key,None)
    o.update(uid=f"avalon_{len(objects)}",position=[x,0,z],rotation_deg=[0,yaw,0],district=district)
    objects.append(o)
def road(a,b,main=False):
    city["paths"].append(dict(points=[a,b],bike=True,grade=.12,kind=1 if main else 0,median=main,parking=False,walks=True))
styles = {
"Pinewood Hills":"Wooden Cabin|Green Roof House",
"Lake Sterling":"White Beach House|Wooden Cabin",
"Northfield":"Farmhouse|Wooden Barn|Yellow Bungalow",
"Westbrook":"Blue Family House|Townhouse|School Building",
"University":"School Building|Historic Building|Cafe Small",
"East Ridge":"Blue Suburban House|White Red Roof House",
"Old Town":"Historic Building|Shop Florist|Shop Bakery",
"Downtown":"Glass Office Building|Office Building|Brick Apartment Building",
"Neon Mile":"Hotel|Pink Shop Building|Shop Ice Cream|Glass Office Building",
"Fairhaven":"Brick Apartment Building|Shop Grocery|Row Houses A",
"Union Station":"Bus Stop|Apartment 4F B|Cafe Small",
"Motor Row":"Gas Station Store|Repair Garage",
"Silver Beach":"Beach Hut|Pink Stilt Beach Hut|White Beach House",
"Ironworks":"Blue Warehouse|Orange Roof Warehouse"}
rows = [[-1500,-1500,-1500],[-1000]*3,[-530]*3,[-10,-300,-10],[910,700]]
xs = [[-1470,0,1470]]*3+[[-1470,-690,1470],[-1470,1470]]
centers = [list(p) for xx,zz in zip(xs,rows) for p in zip(xx,zz)]
for i,((district,names),(x,z)) in enumerate(zip(styles.items(),centers)):
    city["district_centers"][district]=[x,z]
    names=names.split("|")
    for side in (-1,1):
        corner=[x+side*192,z]
        road([x,z],corner)
        road(corner,[corner[0],z+128])
        road([corner[0],z+128],[x,z+128])
        for j in range(6):
            for offset in (19,109):
                model=models[rng.choice(names)]
                half_width=model["asset"]["size"][0]*model["scale"][0]/2
                setback=max(20+29*j,math.ceil(half_width+13))
                place(model,x+side*setback,z+offset,0 if offset==109 else 180,district)
            place(rng.choice(trees),x+side*(17+29*j),z+52,0,district)
    road([x,z],[x,z+128])
    if i<9 and i%3!=2:road([x+192,z],[centers[i+1][0]-192,z],True)
    if i<9 and i!=7:road([x,z+128],centers[i+3],True)
    if i in (9,11):road([x,z+128],centers[12 if i==9 else 13],True)
# Keep divided approaches out of the street grid. Connect at right angles
# without running a second road over the same centerline or the harbor tiles.
city["paths"][0]["points"]=[[138,-42],[251,-42]]
city["paths"][1]["points"]=[[271,-42],[291,-42]]
city["paths"][2]["points"][0]=[138,-102]
city["paths"][8]["points"][1]=[138,-284]
city["paths"][9]["points"][1]=[138,-228]
city["paths"][13]["points"][0]=[-498,0]
city["paths"][14]["points"][1]=[-365,-402]
# Leave room for the response depot, park, stadium and reserve.
for site in city["operations"]["sites"]:
    if site["kind"]=="Response":site["at"][0]=-181
    if site["kind"]=="Reserve":site["at"][0]=-410
for path in city["paths"]:
    for point in path["points"]:
        if point[0]==-194:point[0]=-212
        if point[0]==488:point[0]=495
        if point[1]==-78:point[1]=-72
city["paths"][15]["points"][1]=[-365,82]
city["paths"][16]["points"][1]=[-212,82]
for points in [
    [(-192,-402),(-498,-402),(-498,-300)],
    [(-882,-300),(-1278,-300),(-1278,-10)],
    [(495,-284),(1278,-284),(1278,-10)],
    [(-498,-172),(-498,-72),(-284,-72)],
    [(-340,-780),(1050,-780)],
]:
    for a,b in pairwise(points):road(list(a),list(b),True)
for a,b in [((-6,-102),(0,-402)),((-498,0),(-498,-72)),((-365,82),(-212,82)),((138,-102),(138,-284))]:
    road(list(a),list(b))
# Open all four exits on tile / avenue interfaces.
cross=next(o for o in objects if o["layer"]=="road" and o["asset"]["id"].endswith("::Road2_X"))
for o in objects:
    if o["layer"]=="road" and tuple(o["position"][::2]) in [(-6,-102),(138,-102),(-150,-42),(138,-42)]:
        o["asset"]=copy.deepcopy(cross["asset"])
        o["rotation_deg"]=[0,0,0]
sites = json.loads((root/"WorldExhibition.world.json").read_text())["objects"]
landmarks = {o["asset"]["id"].split("/")[-1]:o for o in sites if o["asset"]["id"].startswith("@site/Landmark/")}
for district,offset,key in [
    ("University",-107,"Quad"),("University",88,"Stacks"),
    ("Downtown",-85,"Capitol"),("Downtown",85,"Lyric"),
    ("Old Town",99,"Market"),("Union Station",-96,"GrandTerminal"),
    ("Neon Mile",-104,"Pearl"),("Neon Mile",73,"Regent"),
    ("Neon Mile",190,"Beacon"),("Ironworks",103,"Works"),
    ("Westbrook",123,"Bowl")]:
    x,z=city["district_centers"][district]
    site=landmarks[key]
    place(site,x+offset,z-12-site["asset"]["size"][2]/2,0,district)
    objects[-1]["uid"]="avalon_"+key
    if key=="GrandTerminal":
        # The terminal sits between two parallel streets 230 metres apart.
        objects[-1]["scale"]=[1,.94,.94]
        objects[-1]["position"][2]=-415
for i,key in enumerate(["Flush","Cactus","Dice"]):
    place(landmarks[key],1550+106*i,-334,180,"Neon Mile")
    objects[-1]["uid"]="avalon_"+key
road([1662,-402],[1820,-402])
road([1820,-402],[1820,-284])
road([1820,-284],[1278,-284])
# Fill the approaches to the Green and the entertainment strip.
for key,lo,hi in [("Old Town",-1250,-250),("Downtown",246,752),("Neon Mile",800,1248)]:
    for x in range(lo,hi,32):
        if min(abs(x-node) for node in [-340,340,1050])<27:continue
        for side in (-1,1):
            kind=rng.choice(styles[key].split("|"))
            # Keep the station block clear. Preserve lot IDs on the north side.
            behind_station=side>0 and -860<=x<=-720
            place(models[kind],x,-585 if behind_station else -530+side*22,180 if side>0 else 0,key)
            place(rng.choice(trees),x+14,-573 if side>0 and -865<=x+14<=-710 else -530+side*15,0,key)
for x in (-340,340,1050):
    road([x,-530],[x,-780])
    for j in range(7):
        for side in (-1,1):
            key="Neon Mile" if x>700 else "Downtown"
            place(models[rng.choice(styles[key].split("|"))],x+side*21,-580-j*30,-90*side,key)
for i in range(1250):
    x,z=rng.randrange(-1980,1980),rng.randrange(-1980,1180)
    if (abs(x)>1840 or (280<abs(x)<1200 and -930<z<-805) or (580<abs(x)<1150 and 205<z<800) or z < -1660 or 900<abs(x)<1190 and -920<z<-570) and not coast.getpixel((int(512+x*.256),int(512+z*.256))):
        if -783<=z<=-530 and min(abs(x-node) for node in (-340,340,1050))<12:
            x+=17
        place(rng.choice(trees),x,z,rng.randrange(360),"Woodland")
# Face the apartment with a second frontage. Keep the central avenue clear.
for side in [-1,1]:
    row=["Historic Building","Shop Florist","Row Houses A","Shop Bakery","Brick Apartment Building","Cafe Small"]
    for i,name in enumerate(row):
        x=-1470+side*(24+i*27)
        place(models[name],x,-31,0,"Fairhaven")
        place(trees[(i+3)%len(trees)],x+side*11,-22,0,"Fairhaven")
# Split exact junctions once, so lane geometry and routing use the same nodes.
city["paths"]=connect_grid(city["paths"])
city["layout_revision"]=3
city["grid_junctions"]=True
expand(world, coast, models, trees, place, road)
validate(world)
validate_expansion(world)
(root/"NewAvalon.world.json").write_text(json.dumps(world,separators=(",",":")))
print(len(objects),"objects",len(city["paths"]),"routes")
