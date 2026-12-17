extends RefCounted
# Origins are Blender pivots. Gates are walking destinations in local X/Z.
const WILD=["jungle","zoo","reserve","gardens","coast"]
const EXTRA_BIRDS=[["gardens",-940,-770],["gardens",810,-820],["coast",870,1010],["coast",-1500,1154],["coast",-1890,1226]]
const BOUNDS={"jungle":Vector2(490,300),"zoo":Vector2(150,139),"reserve":Vector2(410,300),"gardens":Vector2(14,9),"coast":Vector2(14,9)}
const ORIGIN={"jungle":Vector2(-865,-1910),"zoo":Vector2(-1695,685),"reserve":Vector2(885,-1910),"gardens":Vector2(-600,-380),"coast":Vector2(480,921),"campus":Vector2(-860,115),"skate":Vector2(850,-404),"dizzy":Vector2(960,-118),"hoops":Vector2(574,-352),"golf":Vector2(-1100,870),"billa":Vector2(-995,1125),"isle":Vector2(400,2180),"elsewhere":Vector2(-620,620),"tv":Vector2(-230,420),"haunt":Vector2(-1040,-950)}
const GATE={"jungle":Vector2(0,299),"zoo":Vector2(144,27),"reserve":Vector2(0,299),"gardens":Vector2(1,7),"coast":Vector2(0,-7),"campus":Vector2(0,214),"skate":Vector2(-57,94),"dizzy":Vector2(0,121),"hoops":Vector2(0,17),"golf":Vector2(0,21),"billa":Vector2(0,82),"isle":Vector2(60,-118),"elsewhere":Vector2(0,-158),"tv":Vector2(0,-17),"haunt":Vector2(150,0)}
const TITLE={"jungle":"Emerald Basin Jungle","zoo":"Canopy City Zoo","reserve":"Stillwater Sanctuary","gardens":"Juniper Bird Garden","coast":"Tern Point Seabird Watch","campus":"Fail University","skate":"Kickturn Skatepark","dizzy":"Dizzy World","hoops":"Harbor Park","golf":"Nine Bells","billa":"Four Surcharges • Billa Billa","isle":"Overdue Island • Extinction Pending Safari","elsewhere":"Little Elsewhere • Resettlement Quarter","tv":"Channel 3½ • Public Access","haunt":"Happy Returns • Amusement Park (closed)"}
const TAGS={"jungle":"rainforest wildlife animals macaw","zoo":"wildlife animals exhibits keeper feeding","reserve":"wildlife endangered sanctuary elephant tiger","gardens":"wildlife birds feeders nests","coast":"wildlife sea birds pelicans gulls shore","campus":"students lectures library","skate":"skateboard pool bowl deck lab halfpipe","dizzy":"theme park rides coaster amusement mascots","hoops":"basketball court horse","golf":"golf links tee","billa":"resort beach kayak spa","isle":"dinosaurs safari tour truck observation tower expedition prehistoric island","elsewhere":"aliens alien refugee settlement resettlement quarter bakery cafe weather fortune translation","tv":"television tv station public access studio talk show commercials news broadcast","haunt":"haunted amusement park abandoned rides ghosts paranormal investigation carousel ferris wheel ghost train animatronics"}
## Walkable venues with their own scripts: E is handled by the venue, not the trip launcher.
const VENUES={"isle":"Isle","elsewhere":"Elsewhere","tv":"Channel","haunt":"Haunt"}
const FLIPPED=["campus","dizzy","billa"]
const HALLS=[
 ["Sterling Silver Memorial Library",1,0,-66,"Library","Seminar","Library"],
 ["Blank Check Rare Books",3,68,-66,"Library","Studio"],
 ["Barkness Tower",2,-70,34,"Commons","Seminar","Studio"],
 ["Connect Four Hall",0,26,120,"Dorm","Seminar","Dorm"],
 ["Phelps Yourself Gate Lodge",1,-28,174,"Commons","Studio"],
 ["Battell of the Bands Chapel",5,68,121,"Chapel","Seminar"],
 ["Durfee Late Hall",1,-67,120,"Dorm","Dorm","Commons"],
 ["Old Campus East",0,114,120,"Seminar","Dorm"],
 ["Old Campus West",0,-114,120,"Dorm","Seminar"],
 ["Woolsey Mammoth",1,64,35,"Chapel","Commons"],
 ["Trumbull Market College",1,-117,34,"Commons","Dorm","Dorm"],
 ["Bran Flakes College",1,-67,-64,"Commons","Seminar","Dorm"],
 ["Morse Code College",6,-119,-65,"Studio","Dorm"],
 ["Silliman Questions",1,118,-66,"Dorm","Commons"],
 ["The Whale Field House",6,117,-146,"Commons","Studio"],
 ["Kline of Inquiry",4,0,-188,"Laboratory","Laboratory","Seminar"],
 ["Peabody & Mind Museum",0,67,-147,"Laboratory","Studio"],
 ["Hillhouse Observatory",5,-66,-147,"Laboratory","Seminar"],
 ["School of Artful Excuses",6,-119,-148,"Studio","Seminar"],
 ["Law & Disorder",1,-117,-16,"Seminar","Library","Seminar"],
 ["Divinely Late School",5,68,-188,"Chapel","Library"],
 ["Bio Fees Pavilion",3,-66,-188,"Laboratory","Laboratory"],
 ["Faculty Uncommons",0,116,35,"Administration","Seminar"],
 ["Degree Mill Press",6,28,174,"Studio","Library"]]
static var habitat_grid={}
static func obstacles(id,point):
	if not habitat_grid.has(id):
		var grid={}
		for item in preload("res://scripts/quad/wildlife/animal.gd").library().lots[id]:
			if not item[0].begins_with("Crown") and item[0]!="Basalt":continue
			var center=Vector2(item[1],item[2])
			var radius=item[3]*(1.76 if item[0]=="Basalt" else .64)
			var lo=((center-Vector2.ONE*(radius+5))/12.).floor()
			var hi=((center+Vector2.ONE*(radius+5))/12.).floor()
			for x in range(lo.x,hi.x+1):
				for z in range(lo.y,hi.y+1):
					grid.get_or_add(Vector2i(x,z),[]).append([center,radius,3.*item[3] if item[0]=="Basalt" else 9.*item[3]])
		habitat_grid[id]=grid
	return habitat_grid[id].get(Vector2i((point/12.).floor()),[])

static var resort={}
static var plan
static var walls=[]
static func gate(id):
	return ORIGIN[id]+GATE[id]*(-1 if id in FLIPPED else 1)
static func pose(id):
	var c=ORIGIN[id]
	return Transform3D(Basis(Vector3.UP,PI if id in FLIPPED else 0.),Vector3(c.x,.065,c.y))
static func protected_area(point):
	for id in ["reserve","zoo"]:
		var q=(point-ORIGIN[id]).abs()
		if q.x<BOUNDS[id].x+2 and q.y<BOUNDS[id].y+2:return true
	return false

static func nearby(point):
	for id in ORIGIN:
		if id in VENUES:continue
		if gate(id).distance_to(point)<9.:return id
		var q=(point-ORIGIN[id])*(-1 if id in FLIPPED else 1)
		if id in WILD and absf(q.x)<BOUNDS[id].x and absf(q.y)<BOUNDS[id].y:return id
		if id=="dizzy" and absf(q.x)<136 and q.y>=-244 and q.y<=126:return id
		if id=="campus" and absf(q.x)<155 and absf(q.y)<221:return id
		if id=="skate" and absf(q.x)<89 and absf(q.y)<89:return id
		if id=="hoops" and q.length()<18:return id
		if id=="golf" and q.length()<23:return id
		if id=="billa" and absf(q.x)<183 and (absf(q.y)<81 or on_deck(point)):return id
	return ""
static func park():
	if not plan:
		plan=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Kickturn.json"))
		plan.samples=PackedFloat32Array(plan.samples)
	return plan
# Same two triangles as the exported concrete, including below-grade surfaces.
static func height(q):
	var data=park()
	var size=int(data.size)
	var samples=data.samples
	var v=(q+Vector2(90,90))*2.
	var x=clampi(floori(v.x),0,size-2)
	var z=clampi(floori(v.y),0,size-2)
	var i=z*size+x
	var u=clampf(v.x-x,0.,1.)
	var w=clampf(v.y-z,0.,1.)
	var h=samples[i]
	if u>w:return h+(samples[i+1]-h)*u+(samples[i+size+1]-samples[i+1])*w
	return h+(samples[i+size]-h)*w+(samples[i+size+1]-samples[i+size])*u

static func island(point,kind):
	if resort.is_empty():
		var layout=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Billa.json"))
		for group in ["floor","solid"]:
			for row in layout[group]:
				var c=Vector2(-row[0],row[1])+ORIGIN.billa
				var extent=Vector2(row[2],row[3]).length()+6
				var lo=((c-Vector2.ONE*extent)/16).floor()
				var hi=((c+Vector2.ONE*extent)/16).floor()
				for x in range(lo.x,hi.x+1):
					for z in range(lo.y,hi.y+1):
						resort.get_or_add(Vector2i(x,z),{"floor":[],"solid":[]})[group].append([c,Vector2(row[2],row[3]),row[4]])
	return resort.get(Vector2i((point/16).floor()),{}).get(kind,[])

static func on_deck(point):
	if point.distance_squared_to(ORIGIN.billa)>102400:return false
	for row in island(point,"floor"):
		var local=(point-row[0]).rotated(row[2]).abs()
		if local.x<=row[1].x+.04 and local.y<=row[1].y+.04:return true
	return false

static var isle_script
## Overdue Island's ground (null in the water round it, where swimming and wading take over).
static func isle_ground(point):
	var q=point-ORIGIN.isle
	if absf(q.x)>638 or absf(q.y)>458:return null
	if not isle_script:isle_script=load("res://scripts/quad/parks/isle.gd")
	var h=isle_script.height(q)
	if h<-.2:return null
	return h+.065
static func surface(point):
	var ground=isle_ground(point)
	if ground!=null:return ground
	var q=point-ORIGIN.skate
	if absf(q.x)<90 and absf(q.y)<90:return .065+height(Vector2(q.x,-q.y))
	q=point-ORIGIN.billa
	if on_deck(point):return 1.365
	if absf(q.x)<183 and q.y>=-80 and q.y<=2:return minf(1.,(80+q.y)*.3)
	return null

static func barriers():
	if walls:return walls
	for r in [[0,-89,179,.35,2.2],[-89,0,.35,179,2.2],[89,0,.35,179,2.2],[-76.25,89,26.5,.35,2.2],[19.25,89,140.5,.35,2.2],[0,82,19,12,5]]:
		walls.append([ORIGIN.skate+Vector2(r[0],r[1]),Vector3(r[2],r[4],r[3])])
	for d in HALLS:
		walls.append([ORIGIN.campus-Vector2(d[2],d[3]),Vector3(33,18,21.4)])
	for side in [-1,1]:walls.append([ORIGIN.campus-Vector2(side*77,203),Vector3(144,2.2,1.)])
	for r in JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Dizzy.json")).walls:
		walls.append([ORIGIN.dizzy+Vector2(-r[0],r[1]),Vector3(r[2]*2,6,r[3]*2)])
	walls.append([ORIGIN.golf+Vector2(-19,8),Vector3(17,5,12)])
	return walls
