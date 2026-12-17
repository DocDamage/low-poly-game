extends Node3D
const Motor=preload("res://scripts/world/avalon_motor.gd")
## Nodes at tile centers and sampled avenue points share a graph. An agent
## tracks progress along an edge, keeping its lane and obeying the approach light.
var ed: WorldEditor
var w: BuilderWorld
var graph := AStar3D.new()
var walk := AStar3D.new()
var agents: Array = []
var lights: Dictionary = {}
var widths: Dictionary = {}
var cars: Array = []
var vessels: Array = []
var birds: Array = []
var trees: Array = []
const Landmarks=preload("res://scripts/world/landmarks.gd")
var attractions:=[]
var event_signs:={}
var event_period:=-1
var doors:={}
var landscaping:={}
var leaves:=[]
var ground_roads:=[]
var weather_key:=-1
var snow_depth:=0.
var weather_mat:=ShaderMaterial.new()
var foliage_mat:=ShaderMaterial.new()
var snow_tracks := preload("res://scripts/world/snow_tracks.gd").new()
var lamps: Array = []
var windows: Array = []
var phase := 0.0
var elapsed := 0.0
var started := false
var calls
var running := false
var dirty := true
var night := false
var rng := RandomNumberGenerator.new()
var detail := Node3D.new()
var pavement=preload("res://scripts/world/pavement_life.gd").new()
var blocked := 0
var average_queue := 0.0
var journeys := 0
var deliveries := 0
var bus_routes := 0
var arrivals := 0
var day_hour := 13.0
var car_limit := 48
var census_version := 0
var night_mat := ShaderMaterial.new()
var rng_seed := 314
const LIT := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;
varying vec3 p;
varying vec3 norm;
void vertex(){
	p=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	norm=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment(){
	vec2 panel=vec2(abs(norm.x)>abs(norm.z)?p.z:p.x,p.y)/vec2(2.9,3.1);
	vec2 uv=fract(panel);
	float lit=fract(sin(dot(floor(panel),vec2(71.47,29.71)))*2815.0);
	if(abs(norm.y)>0.1 || lit<0.38 || uv.x<0.25 || uv.x>0.71 || uv.y<0.32 || uv.y>0.79) discard;
	ALBEDO=vec3(1.0,0.58,0.17);
	ALPHA=0.6;
}
"""


func setup(editor: WorldEditor) -> void:
	trade.setup(self)
	ed = editor
	w = ed.world
	ed.add_child(self)
	add_child(detail)
	pavement.life=self
	add_child(pavement)
	night_mat.shader = Shader.new()
	night_mat.shader.code = LIT
	for event in [w.objects_changed, w.terrain_changed, w.water_changed, ed.avenues.network_changed]:
		event.connect(invalidate)
	w.object_transformed.connect(func(_id): invalidate())


func invalidate() -> void:
	dirty = true


func set_running(on: bool) -> void:
	running = on
	if running and not started:
		started = true
		dirty = true
	if running and dirty:
		rebuild()


func _link(a: int, b: int, sidewalk: bool = true) -> void:
	if a == b:
		return
	if not graph.are_points_connected(a, b):
		graph.connect_points(a, b)
	if sidewalk and not walk.are_points_connected(a, b):
		walk.connect_points(a, b)


func _node(v: Vector3, width: float) -> int:
	var id := graph.get_point_count()
	graph.add_point(id, v)
	walk.add_point(id, v)
	widths[id] = width
	return id


func _roads() -> void:
	graph.clear()
	walk.clear()
	widths.clear()
	var tiles := {}
	var sizes := {}
	var curves := []
	for o in w.objects.values():
		if not o.visible or o.layer != "road":
			continue
		var r := BuilderWorld.footprint_rect(o)
		var center := r.get_center().snapped(Vector2.ONE * 0.01)
		var size := minf(r.size.x, r.size.y)
		var curve := {}
		for kit in ed.roads.kits:
			if kit.id != o.extra.get("road_kit", ""):
				continue
			size = kit.tile
			if o.extra.has("road_tile"):
				var c: Array = o.extra.road_tile
				center = RoadKits.cell_center(Vector2i(c[0], c[1]), size, w.grid_origin)
			else:
				for shape in kit.curves:
					if shape.parts[0].asset == o.asset_id:
						curve = RoadKits.curve_at(shape, center, o.rotation_degrees.y, size, w.grid_origin)
		if not curve.is_empty():
			curve.tile = size
			curves.append(curve)
			continue
		if tiles.has(center) or size > 26:
			continue
		var h: float = o.position.y + 0.23
		sizes[center] = snappedf(size, 0.01)
		tiles[center] = _node(Vector3(center.x, h, center.y), maxf(2.5, size * 0.42))
	for center in tiles:
		var a: int = tiles[center]
		var reach: float = sizes[center]
		for dir in [Vector2.RIGHT, Vector2.DOWN]:
			var adjacent: Vector2 = center + dir * reach
			var b: int = tiles.get(adjacent, -1)
			if b >= 0:
				_link(a, b, reach < 18)
			else:
				for tile in [6, 12, 24]:
					var q: Vector2 = center + dir * (tile + reach) * 0.5
					if tiles.has(q):
						_link(a, tiles[q], tile <= 12 and reach < 18)
	for cv in curves:
		var sides := RoadKits.sides_of(cv.mask)
		var a := Vector2(RoadKits.STEP[sides[0]])
		var b := Vector2(RoadKits.STEP[sides[1]])
		var corner := RoadKits.cell_center(cv.corner, cv.tile, w.grid_origin)
		var radius: float = (cv.n - 0.5) * cv.tile
		var center := corner + (a + b) * radius
		var prev: int = tiles.get(corner + a * cv.n * cv.tile, -1)
		var count := ceili(radius * PI / 8)
		for i in count + 1:
			var angle := PI * 0.5 * i / count
			var q := center - (a * sin(angle) + b * cos(angle)) * radius
			var v := _node(Vector3(q.x, w.ground_y(q) + 0.22, q.y), cv.tile * 0.42)
			if prev >= 0:
				_link(prev, v, cv.tile <= 12)
			prev = v
		var end: int = tiles.get(corner + b * cv.n * cv.tile, -1)
		if end >= 0:
			_link(prev, end, cv.tile <= 12)
	var groups := {}
	var joined:bool=w.city.get("grid_junctions",false) and w.terrain.flat
	var shared:=tiles.duplicate()
	for route in ed.avenues.routes:
		var prev := -1
		var first := -1
		var line: PackedVector3Array = route.line
		for i in line.size():
			var p := line[i]
			var xy:=Vector2(p.x,p.z).snapped(Vector2.ONE*.01)
			var endpoint:=joined and (i==0 or i==line.size()-1)
			var id:int=shared[xy] if endpoint and shared.has(xy) else _node(p + Vector3.UP * 0.035, route.width * 0.5 + 0.9)
			if endpoint:shared[xy]=id
			if i == 0:
				first = id
			if prev >= 0:
				_link(prev, id, route.options.walks)
			if i == line.size() - 1 and int(route.options.kind) == 3:
				_link(first, id, route.options.walks)
			prev = id
			if joined:continue
			var key := Vector2i((Vector2(p.x, p.z) / 5).floor())
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for pair in groups.get(key + Vector2i(dx, dz), []):
						if first == pair[0]:
							continue
						var gap := p.distance_to(graph.get_point_position(pair[1]))
						if gap < 1.8:
							_link(id, pair[1], route.options.walks and pair[2])
			if not groups.has(key):
				groups[key] = []
			groups[key].append([first, id, route.options.walks])
			for tile in w.query_aabb(AABB(p - Vector3.ONE * 1.9, Vector3.ONE * 3.8)):
				if tile.layer == "road":
					var c := BuilderWorld.footprint_rect(tile).get_center().snapped(Vector2.ONE * 0.01)
					if tile.extra.get("road_kit", "") == "lpr_highway24" and tile.extra.has("road_tile"):
						var at: Array = tile.extra.road_tile
						c = RoadKits.cell_center(Vector2i(at[0], at[1]), 24, w.grid_origin)
					if tiles.has(c) and Vector2(p.x, p.z).distance_to(c) < 1.9:
						_link(id, tiles[c], route.options.walks)
	census_version += 1


func _box(parent: Node3D, size: Vector3, pos: Vector3, col: Color, glow := false) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh=preload("res://scenes/street/Panel.res")
	mi.scale=size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	if glow:
		mat.emission_enabled = true
		mat.emission = col
		mat.emission_energy_multiplier = 2.5
	mi.material_override = mat
	mi.position = pos
	parent.add_child(mi)
	return mi


const Resident=preload("res://scripts/world/resident.gd")

func _person(index:=0,child:=false,player:Dictionary={},job:="") -> Node3D:
	var body:=Resident.new()
	body.build(index,child,player,job)
	return body

func decorate(parent:Node3D,id:String,at:Vector3,length:float) -> void:
	var e:=Catalog.get_asset(id)
	if e.is_empty() or not AssetCache.load_now(id):
		return
	var prop:=AssetCache.instantiate(id)
	var size:=WBUtil.arr_to_vec3(e.size)
	prop.scale=Vector3.ONE*length/size[size.max_axis_index()]
	prop.position=at
	parent.add_child(prop)

func _model(role: String, length: float) -> Node3D:
	if role!="boat":
		if role=="patrol":return Motor.new().build("Patrol",Color(Motor.SPECS["Patrol"][6]),length)
		if role in ["bus","garbage"]:
			var service="Metro" if role=="bus" else "Foundry"
			return Motor.new().build(service,Color(Motor.SPECS[service][6]),length)
		var choices=["Courier","Parcel","Frost"] if role=="van" else ["Ranch","Summit","Hauler","Canyon","Granite","Cascade"] if role=="truck" else ["Saloon","Touring","Sprint","Pip","Estate","Harrier","Solstice","Belmont","Vertex","Comet","Rally","Mesa","Ridgeline","Shuttle","Flare","Ion","Surf","Marshal","Taxi"]
		var style=choices[rng.randi()%choices.size()]
		var tint=Motor.SPECS[style][6] if role=="van" or style in ["Patrol","Taxi","Marshal","Interceptor"] else Motor.PAINTS.values()[rng.randi()%Motor.PAINTS.size()]
		return Motor.new().build(style,Color(tint),length)
	var node := Node3D.new()
	var pool: Array = ed.district.pools[role]
	if not pool.is_empty():
		var e: Dictionary = pool[rng.randi() % mini(pool.size(), 6)]
		if AssetCache.load_now(e.id):
			var model := AssetCache.instantiate(e.id)
			node.add_child(model)
			var size := WBUtil.arr_to_vec3(e.size)
			model.scale = Vector3.ONE * length / maxf(size.x, size.z)
			model.rotation.y = PI if size.z > size.x else PI * 0.5
	if node.get_child_count() == 0:
		var boat=preload("res://scripts/story/location_art.gd").place(node,"Launch")
		boat.scale=Vector3.ONE*length/6.
	return node


func _signal(id: int) -> void:
	var p := graph.get_point_position(id)
	for j in lights:
		if graph.get_point_position(j).distance_to(p) < 6:
			return
	var arr := []
	var offset:=Vector2(3.8,3.8)
	if w.city.get("grid_junctions",false):
		# Use the widths of both intersecting streets, not a fixed median offset.
		offset=Vector2(5.8,5.8)
		for neighbor in graph.get_point_connections(id):
			var delta:=graph.get_point_position(neighbor)-p
			if absf(delta.z)>absf(delta.x):offset.x=maxf(offset.x,widths[neighbor])
			else:offset.y=maxf(offset.y,widths[neighbor])
		offset+=Vector2.ONE*.54
	for axis in 2:
		var pole := Node3D.new()
		detail.add_child(pole)
		pole.position = p + Vector3(offset.x, 0, offset.y if axis == 0 else -offset.y)
		pole.rotation.y = axis * PI * 0.5
		Street.part(pole,"Signal",Vector3.ZERO)
		var bulbs := []
		for i in 3:
			bulbs.append(
				_box(
					pole,
					Vector3(0.38, 0.37, 0.44),
					Vector3.UP * (3.97 - i * 0.49),
					[Color.RED, Color.ORANGE, Color.GREEN][i],
					true
				)
			)
		for bulb in bulbs:bulb.mesh=preload("res://scenes/street/Lens.res")
		arr.append(bulbs)
	lights[id] = arr


const Street=preload("res://scripts/world/high_street.gd")
var commute:=preload("res://scripts/world/commute.gd").new()
var trade := preload("res://scripts/world/local_trade.gd").new()
var tourists:=[]
var population_changed := false
var locations := {}
var residents := []
var routing := {}
var active_world:Dictionary={}
var service_rounds := {"collected":0,"delivered":0}
var occupancy := {}
var business := []
var dining := []
var parks := []
var schools := []
var population := 0
var street_load := {}
const NAMES := ["Noa","Leo","Ivy","Mia","Kai","Sam","Ada","Theo","Luis","Nina","Hana","Ben","Omar","Zoe","Lin","Ravi"]
const FAMILY := ["Rivera","Kim","Novak","Walker","Chen","Jones","Davis","Ito","Singh","Diaz","Ali","Bell","Ng","Park","Costa","Silva"]

func venue(o:PlacedObject) -> String:
	return get_tree().current_scene.management.venue(o)

func title(o:PlacedObject) -> String:
	return get_tree().current_scene.management.title(o)

func is_food(o: PlacedObject) -> bool:
	if o.extra.has("venue"):return venue(o) in preload("res://scripts/world/venues.gd").FOOD
	if o.extra.get("trade")=="Restaurant":
		return true
	if o.extra.get("trade")=="Shop":
		return false
	var label := o.display_name.to_lower()
	for word in ["restaurant","burger","bakery","sushi","noodle","coffee","diner","cafe","donut","ice cream","pizza"]:
		if word in label:
			return true
	return false

func waterfront(o: PlacedObject) -> bool:
	var p := Vector2(o.position.x,o.position.z)
	for i in 12:
		for r in [8,16,24,32]:
			if w.water.is_water(p + Vector2.RIGHT.rotated(i*TAU/12)*r,0.2):
				return true
	return false

func freight_route(source:int,target:int) -> PackedInt64Array:
	# Two addresses on the same road node still need a curbside round trip.
	if source==target and graph.get_point_connections(source).size()>0:
		return PackedInt64Array([source,graph.get_point_connections(source)[0],source])
	return graph.get_id_path(source,target)

func _commuters(keep_trips:=false) -> void:
	for list in [attractions,locations,business,dining,parks,schools,residents]:
		list.clear()
	var homes := []
	var jobs := []
	var services := []
	var city = get_tree().current_scene.management
	var s: Dictionary = city.state()
	var beds := 0
	for o in w.objects.values():
		if not o.visible:
			continue
		var role: String = city.role(o)
		if role == "":
			continue
		var landmark:bool=o.asset_id.begins_with(Landmarks.PREFIX)
		var access:Vector3=Landmarks.entrance(o) if landmark else o.position
		var id := graph.get_closest_point(access)
		if id < 0 or graph.get_point_position(id).distance_to(access) > (65 if o.extra.get("fishery",false) else 40):
			continue
		locations[o.uid] = id
		if role == "Homes":
			homes.append(o.uid)
			beds += capacity(o,45)
			continue
		jobs.append(o.uid)
		if landmark:
			attractions.append(o.uid)
			match Landmarks.service(o.asset_id):
				"School":schools.append(o.uid)
				"Transit":services.append([o.uid,"bus"])
		elif role == "School":
			schools.append(o.uid)
		elif role == "Park":
			parks.append(o.uid)
		elif role in ["Transit","Waste"]:
			services.append([o.uid,"bus" if role=="Transit" else "garbage"])
		elif role=="Business":
			if not keep_trips:
				trade.register(o)
			if trade.book(o.uid).get("closed",false):
				jobs.erase(o.uid)
				continue
			if o.uid in trade.sources or o.uid in trade.depots or o.uid in trade.processors:
				services.append([o.uid,"van"])
			else:
				business.append(o.uid)
				if is_food(o):
					dining.append(o.uid)
	population = mini(beds,int(s.people) if s.get("active",false) else ceili(beds*0.7))
	if population <= 0:
		return
	services.sort_custom(func(a,b):return int(a[0] in trade.sources)>int(b[0] in trade.sources))
	for pair in services:
		if keep_trips or cars.size() >= car_limit:
			break
		var source: int = locations[pair[0]]
		var targets: Array = trade.destinations(pair[0]) if pair[1]=="van" else homes.slice(0,population)
		for uid in targets:
			var route := freight_route(source,locations[uid]) if pair[1]=="van" else graph.get_id_path(source,locations[uid])
			if route.size()<2:
				continue
			_spawn(source,false,route,pair[1])
			var a: Dictionary = agents.back()
			a.origin = pair[0]
			a.depot = pair[0]
			a.stops=targets
			a.stop_index=targets.find(uid)
			a.destination = uid
			a.title = {"bus":"City bus","van":"Delivery van","garbage":"Waste collection"}[pair[1]]
			a.activity = "In service"
			if pair[1]=="bus":
				bus_routes += 1
			else:
				deliveries += 1
			break
	var available := {}
	for uid in jobs:
		var o := w.get_object(uid)
		available[uid] = capacity(o,26)+trade.hires(uid) if city.role(o)=="Business" else 4
		if uid in attractions:available[uid]=10+Landmarks.cost(o.asset_id)/13000
	var slots := {}
	for uid in homes:
		slots[uid] = capacity(w.get_object(uid),45)
	var starts := {}
	var duration_cache := {}
	if keep_trips:
		for a in agents:
			if a.has("home") and not a.ped:
				starts[a.home]=true
	var profiles:Dictionary=trade.ledger.get_or_add("profiles",{})
	var cursor := 0
	var family:={}
	var priority:=trade.sources+trade.coast.filter(func(id):return id in jobs)+trade.processors+trade.depots+attractions
	for uid in trade.shops:
		if uid in jobs and uid not in trade.dry_goods:priority.append(uid)
	for uid in dining:
		for extra in trade.hires(uid):
			priority.append(uid)
	var hire:=0
	for i in population:
		while slots[homes[cursor % homes.size()]] == 0:
			cursor += 1
		var home: String = homes[cursor % homes.size()]
		var profile:Dictionary=profiles.get_or_add(str(i),{"hunger":i%45,"energy":85,"social":55,"friend":i^1})
		trade.initialize_person(profile,i)
		if slots.get(profile.get("home",""),0)>0:
			home=profile.home
		profile.home=home
		if not family.has(home) or family[home].size()>=4:
			family[home]=[]
		profile.family=family[home]
		profile.family.append(i)
		if profile.family.size()>=4:
			cursor+=1
		slots[home] -= 1
		var child:bool=profile.age<18
		var work := ""
		var pool: Array = (schools if profile.age>=5 else []) if child else jobs
		for j in pool.size() if child or i%5!=4 or profile.has("parents") else 0:
			var uid: String = pool[(i+j)%pool.size()]
			if j==0 and not child and hire<priority.size():
				uid=priority[hire]
				hire+=1
			elif j==0 and profile.get("work","") in pool:
				uid=profile.work
			if profile.age<21 and w.get_object(uid).extra.get("venue")=="Dispensary":continue
			if not child and available[uid] <= 0:
				continue
			var link:=Vector2i(locations[home],locations[uid])
			if not duration_cache.has(link):
				duration_cache[link]=not graph.get_id_path(link.x,link.y).is_empty()
			if not duration_cache[link]:
				continue
			work = uid
			if not child:
				available[uid] -= 1
			break
		if work!=profile.get("work","") and work!="":
			profile.tenure=0
			trade.remember(profile,"Started at "+title(w.get_object(work)))
		profile.work=work
		if profile.has("parents") and not profile.has("title"):
			profile.title=NAMES[i%16]+" "+profiles[str(profile.parents[0])].title.get_slice(" ",1)+" "+str(i+1)
		if not profile.has("title"):
			profile.title=NAMES[(i+i/64*4)%16]+" "+FAMILY[(int(profile.family[0])/4)%16]+(" "+str(1+i/256) if i>=256 else "")
		var person := {"profile":profile,"home":home,"work":work,"child":child,"index":i,"title":profile.title,"job":"Student" if child else ("Resident" if work=="" else title(w.get_object(work))+" staff")}
		residents.append(person)
		if routing.has(i):
			routing[i].merge(person,true)
			continue
		if i>=120:
			continue
		var ped := child or i%3!=0 or cars.size()>=car_limit or starts.has(home) or not commute.drive(home,work)
		var target := _destination(person,day_hour)
		var sleeping:=target==home
		if sleeping:
			target=_destination(person,8.0)
		if target=="" or target==home:
			continue
		var net := walk if ped else graph
		var route := net.get_id_path(locations[home],locations[target])
		if route.size()<2:
			continue
		_spawn(route[0],ped,route,"car",i,child)
		var a: Dictionary = agents.back()
		a.merge(person,true)
		a.origin=home
		a.destination=target
		a.activity=_activity(a)
		routing[i]=a
		if sleeping:
			a.origin=target
			a.destination=home
			a.activity="At home"
			a.dwell=1.0
			a.node.hide()
		elif target in dining and target!=work and i%4==0 and occupancy.get(target,{}).size()<2:
			# Midday loads include early arrivals, so patios do not start empty.
			a.a=route[-1]
			_arrive(a)
		if ped and not sleeping:commute.plan(a)
		if not ped:
			starts[home]=true
		journeys+=1

	trade.produce(day_hour)
	if not keep_trips:
		for driver in cars:
			if driver.vehicle=="van":
				trade.load_van(driver)

func capacity(o: PlacedObject, divisor: int) -> int:
	var size := o.size*o.scale
	return clampi(roundi(size.x*size.z*maxi(1,roundi(size.y/3.2))*(1+0.5*(int(o.extra.get("level",1))-1))/divisor),2,500 if divisor==45 else 700)

# Local residents visit through the Quad and resume their usual itinerary afterwards.
func campus_visit(a,hour):
	if a.child or not locations.has("avalon_Quad") or a.work=="avalon_Quad":return false
	var group=posmod(a.index+int(w.city.get("day",0)),12)
	if group>=3:return false
	var start=[7.,11.,16.][group]
	return hour>=start and hour<start+4.

func _destination(a: Dictionary, hour: float) -> String:
	# Residents shelter from severe weather rather than travelling to optional
	# festivals or entertainment. Essential appointments/work retain routes.
	if w.city.get("avalon",false) and trade.storm:
		if hour>=7. and hour<17. and a.work!="" and not a.child and w.get_object(a.work) and venue(w.get_object(a.work)) in ["Hospital","Police","Fire station"]:return a.work
		return a.home
	if w.city.get("avalon",false) and int(w.city.get("day",0))%7==6 and hour>=12 and hour<16 and not a.child and a.index%5==0 and a.profile.cash>=8:
		for id in attractions:
			var stadium=w.get_object(id)
			if stadium and stadium.visible and stadium.asset_id=="@site/Landmark/Bowl":return id
	if campus_visit(a,hour):return "avalon_Quad"
	if calls and a.has("profile"):
		var service=calls.appointment(a,hour)
		if service!="":return service
	var list := []
	if w.city.get("avalon",false) and hour>=20 and hour<23.5 and not a.child and a.index%4==0:
		var venues=attractions.filter(func(id):return trade.district(id)=="Neon Mile" or id=="avalon_Lyric")
		if not venues.is_empty():return venues[a.index/4%venues.size()]
	if hour < 6.5 or hour >= 20 or (hour>=18 and a.profile.energy<20):
		return a.home
	if hour>=15 and hour<19 and not attractions.is_empty():
		var site:String=attractions[(a.index+Landmarks.month(w.city))%attractions.size()]
		var event:=Landmarks.active(w.city,site,str(w.get_object(site).asset_id).trim_prefix(Landmarks.PREFIX))
		if site!=a.work and a.profile.cash>=(8 if event else 4) and a.index%(3 if event else 12)==0:return site
	if hour>=17 and hour<20 and not parks.is_empty() and a.profile.get("invited","-")==get_tree().current_scene.hud.season_event:return parks[0]
	if a.child and hour < 15 and a.work!="":
		return a.work
	if hour>=17 and hour<19 and not a.child and not trade.coast.is_empty() and (a.index%5==1 or a.profile.hunger>=75):
		return trade.choose(a,trade.coast)
	if hour >= 11.4 and hour < 14 and not dining.is_empty() and a.index%4!=1:
		list=trade.coast if not trade.coast.is_empty() and (a.index%3==0 or trade.visitors>0 or trade.hires(trade.coast[0])>0) else dining
	elif hour < 17 and a.work!="" and not a.child:
		return a.work
	elif hour<19 and not parks.is_empty() and (a.child or a.index%2==0):
		list=parks
		if a.profile.social<45:
			return parks[mini(a.index,a.profile.friend)%parks.size()]
	elif not trade.shops.is_empty():
		list=trade.shops
		if a.profile.age>=21 and (a.profile.get("favorite","")=="Dispensary" or a.index%11==3):
			var rivals:=list.filter(func(uid):return w.get_object(uid) and venue(w.get_object(uid))=="Dispensary" and trade.book(uid).goods>0)
			if not rivals.is_empty():list=rivals
	elif not business.is_empty():
		list=business
	if list.is_empty():
		return a.home
	if list[0] in dining or list[0] in trade.shops:return trade.choose(a,list)
	var dest:String=list[a.index%list.size()]
	if dest==a.work and dest in dining and dining.size()>1:
		dest=dining[(dining.find(dest)+1)%dining.size()]
	return dest

func _activity(a: Dictionary) -> String:
	if a.destination=="avalon_Quad" and campus_visit(a,day_hour):
		a.campus_trip=true
		return "Going to Fail University"
	if a.destination==a.home:
		return "Going home"
	if a.destination==a.work:
		return "Walking to school" if a.child else "Going to work"
	if a.destination in parks:
		return "Visiting the park"
	return ("Dinner" if day_hour>=17 else "Lunch") if a.destination in dining else "Shopping"

func _arrive(a: Dictionary) -> void:
	var o := w.get_object(a.destination)
	if not o:
		return
	if a.has("passenger"):
		get_tree().current_scene.soundscape.play("Bus_Door_Open",a.node.global_position)
		cars.erase(a)
		a.node.queue_free()
		a.node=a.passenger
		a.erase("passenger")
		a.vehicle="car"
		a.ped=true
		a.route=walk.get_id_path(locations[a.origin],locations[a.destination])
		trade.log_event(a.title+" arrived by bus",a.destination)
		if a.route.size()<2:a.route=PackedInt64Array([a.a,a.a])
	a.speed=0
	a.dwell=2.0
	a.route.reverse()
	a.step=0
	a.b=a.route[1]
	if a.get("tourist",false):
		if a.destination!=a.depot:
			a.activity="At the festival" if a.destination in parks else "Buying lunch"
			if a.destination in attractions:
				a.activity="Sightseeing"
				Landmarks.ticket(self,a.destination,{"cash":20})
			if a.destination in dining:
				trade.sale(a.destination,a.title)
			a.dwell=6
		else:
			a.activity="Sightseeing"
		return
	if not a.has("home"):
		if a.vehicle=="bus":get_tree().current_scene.soundscape.play("Bus_Door_Cycle",a.node.global_position)
		a.activity={"van":"Unloading","garbage":"Collecting bins","bus":"Boarding"}[a.vehicle]
		if a.vehicle!="bus" and a.destination!=a.get("depot",""):
			if a.vehicle=="van" and not trade.unload(a):
				a.activity="Awaiting stock"
				return
			get_tree().current_scene.soundscape.play("Services_Garbage_Pickup" if a.vehicle=="garbage" else "Interiors_Parcel",a.node.global_position)
			service_rounds["collected" if a.vehicle=="garbage" else "delivered"]+=1
			var cargo:MeshInstance3D
			if a.vehicle=="van":
				cargo=MeshInstance3D.new()
				cargo.mesh=preload("res://scenes/street/Parcel.res")
				detail.add_child(cargo)
			else:
				cargo=preload("res://scripts/world/city_details.gd").place(detail,"Wheelie",Vector3.ZERO)
			cargo.position=a.node.position+a.node.basis.z*3.4+Vector3.UP
			a.cargo=cargo
		return
	a.node.visible=false
	if a.destination=="avalon_Quad" and (a.get("campus_trip",false) or campus_visit(a,day_hour)):
		a.erase("campus_trip")
		a.dwell=45.
		a.activity="Visiting Fail University"
		trade.remember(a.profile,a.activity)
		a.profile.campus_day=int(w.city.get("day",0))
		return
	a.activity="At home" if a.destination==a.home else ("At school" if a.child else "Working")
	if a.destination==a.home or a.destination==a.work:
		return
	if calls and a.has("profile") and calls.visit(a,o):return
	if a.destination in attractions:
		var paid:=Landmarks.ticket(self,a.destination,a.profile)
		if paid:
			a.activity="At "+Landmarks.spec(o.asset_id).event if Landmarks.active(w.city,o.uid,str(o.asset_id).trim_prefix(Landmarks.PREFIX)) else "Visiting "+title(o)
			trade.remember(a.profile,a.activity)
		else:a.activity="Outside "+title(o)
		if a.ped:
			a.node.show()
			a.node.position=Landmarks.entrance(o)+o.basis.x*(a.index%7-3)*.72
			a.node.pose(0,0)
		a.dwell=5
		return
	if a.destination not in dining and a.destination not in parks:
		a.activity="Shopping"
		var purchased:bool=a.get("traveled",false) and trade.sale(a.destination,a.title,false,a.index%3,a.profile)
		if purchased and a.destination not in trade.dry_goods:
			a.profile.hunger=0
		a.dwell=4.0
		if a.ped:
			a.node.visible=true
			a.node.position=o.position+Basis(Vector3.UP,o.rotation.y)*Vector3((a.index%5-2)*0.72,0.12,o.size.z*o.scale.z*0.5+0.65)
			a.node.rotation=Vector3(0,o.rotation.y,0)
			a.node.pose(0,0)
			a.bag=Street.part(a.node,"Bag",Vector3(.34,.62,0))
			if not purchased:
				a.bag.scale.z=.18
				a.activity="Browsing"
		return
	a.activity="Dining inside" if a.destination in dining else "Visiting the park"
	var seats: Dictionary=occupancy.get_or_add(a.destination,{})
	# Two indoor booths are reserved for passengers on the dinner express.
	for i in range(4,8) if a.get("bus_trip",false) else range(4):
		if seats.has(i):
			continue
		seats[i]=a.index
		a.seat=i
		a.activity="Dining" if a.destination in dining else "Resting in the park"
		var sitter: Node3D = a.node if a.ped else _person(a.index,a.child)
		if not a.ped:
			detail.add_child(sitter)
			a.sitter=sitter
		sitter.visible=i<4
		sitter.position=seat_position(o,i) if i<4 else o.position
		sitter.rotation.y=o.rotation.y+(-PI/2 if i%2==0 else PI/2)
		sitter.sit(a.destination in dining)
		if a.destination in dining and a.get("traveled",false):
			if trade.sale(a.destination,a.title,a.get("bus_trip",false),a.index%3,a.profile):
				a.profile.hunger=0
				a.activity="Eating local food"
				a.dwell=8 if a.get("bus_trip",false) else 5
			elif a.destination in trade.coast:
				a.activity="Waiting for delivery"
		for other in seats.values():
			if other!=a.index and routing.has(other):
				a.profile.social=100
				routing[other].profile.social=100
				a.profile.friend=other
				routing[other].profile.friend=a.index
		break

func seat_position(o: PlacedObject,i:int) -> Vector3:
	var z := o.size.z*o.scale.z*0.5+1.3 if o.uid in dining else 0.0
	return o.position+Basis(Vector3.UP,o.rotation.y)*Vector3((i/2)*3.2-1.6+(-0.84 if i%2==0 else 0.84),0,z)

func _wait(a: Dictionary,dt:float) -> void:
	a.dwell-=dt
	if a.has("cargo"):
		var t := clampf(1-a.dwell/2,0,1)
		if a.vehicle=="garbage":
			t=1-t
		a.cargo.position=a.node.position+a.node.basis.z*3.4+a.node.basis.x*2.7*t+Vector3.UP*(1.2-0.75*t)
	if a.dwell>0:
		return
	var next: String = _destination(a,day_hour) if a.has("home") else a.origin
	if not a.has("home") and not a.has("tourist") and a.destination==a.depot:
		if a.vehicle=="van":next=a.depot
		for i in a.stops.size():
			a.stop_index=(a.stop_index+1)%a.stops.size()
			var candidate:String=a.stops[a.stop_index]
			if a.vehicle=="van":
				var supply:=trade.book(a.depot)
				var demand:=trade.book(candidate)
				if demand.get("closed",false):continue
				if candidate in trade.dry_goods:
					if supply.goods<=0 or demand.goods>=12:continue
				elif supply.produce+supply.fish<=0 or demand.produce+demand.fish>=24:continue
			if (a.vehicle=="van" and locations[candidate]==a.a) or graph.get_id_path(a.a,locations[candidate]).size()>=2:
				next=candidate
				break
	if a.vehicle=="van" and a.destination==a.depot:
		var stock:=trade.book(a.depot)
		if stock.fish+stock.produce+stock.goods==0:
			a.activity="Waiting for stock"
			a.dwell=2
			return
		if a.depot in trade.depots and stock.produce>0:
			for uid in trade.shops:
				if uid not in trade.dry_goods and not trade.book(uid).get("closed",false) and trade.book(uid).produce<6 and not graph.get_id_path(a.a,locations[uid]).is_empty():
					next=uid
					break
		if stock.fish>0 and a.depot in trade.sources:
			for uid in trade.coast:
				if not trade.book(uid).get("closed",false) and trade.book(uid).fish<6 and not graph.get_id_path(a.a,locations[uid]).is_empty():
					next=uid
					break
	if next==a.destination:
		if a.activity=="Dining inside" and occupancy.get(a.destination,{}).size()<(8 if a.get("bus_trip",false) else 4):
			a.route.reverse()
			_arrive(a)
			return
		if a.activity=="Waiting for delivery" and trade.sale(a.destination,a.title,a.get("bus_trip",false),a.index%3,a.profile):
			a.activity="Eating local food"
			a.profile.hunger=0
		a.dwell=0.8
		return
	var net := walk if a.ped else graph
	var path := freight_route(a.a,locations[next]) if a.vehicle=="van" else net.get_id_path(a.a,locations[next])
	if path.size()<2:
		next=a.origin
		path=a.route
	if a.has("bag"):
		a.bag.queue_free()
		a.erase("bag")
	if a.has("seat"):
		if a.ped:
			a.node.seated=false
			a.node.eating=false
		occupancy[a.destination].erase(a.seat)
		a.erase("seat")
		if a.has("sitter"):
			a.sitter.queue_free()
			a.erase("sitter")
	if a.has("cargo"):
		a.cargo.queue_free()
		a.erase("cargo")
	a.origin=a.destination
	a.destination=next
	a.activity=_activity(a) if a.has("home") else "In service"
	if a.vehicle=="bus":get_tree().current_scene.soundscape.play("Bus_Departure",a.node.global_position)
	if a.vehicle=="van":
		trade.load_van(a)
	a.erase("bus_trip")
	var dinner:bool=a.has("work") and a.origin==a.work and next in trade.coast and a.index%5==1 and day_hour>=17
	var commuter:bool=a.has("work") and next==a.work and path.size()>16 and a.index%4==1 and commute.stops.is_empty()
	if a.ped and bus_routes>0 and (dinner or commuter) and not cars.any(func(c):return c.has("passenger") and c.origin==a.origin):
		var express:=graph.get_id_path(a.a,locations[next])
		if express.size()>1 and cars.size()<car_limit+3:
			a.passenger=a.node
			a.passenger.hide()
			a.node=_model("bus",8.5)
			detail.add_child(a.node)
			a.vehicle="bus"
			a.length=8.5
			a.ped=false
			a.activity="On the waterfront bus" if dinner else "On the commuter bus"
			a.bus_trip=true
			cars.append(a)
			net=graph
			path=express
	a.node.visible=true
	a.route=path
	a.b=path[1]
	commute.plan(a)
	_position(a,net.get_point_position(a.a),net.get_point_position(a.b),0)
func patrol_units()->void:
	if not w.city.get("avalon",false) or not w.city.get("citizen",false) or graph.get_point_count()<2:return
	if not w.city.get("story_enabled",true):return
	var Book=preload("res://scripts/story/avalon_book.gd")
	var scrutiny:int=w.city.get("meridian_city",{}).get("career_paths",{}).get("scrutiny",0)
	var points:Array=[Book.MAP.Council,Book.MAP.Union]
	if scrutiny>=4:points.append(Book.MAP.Wharf)
	for at in points:
		var id:=graph.get_closest_point(at)
		if id<0 or graph.get_point_connections(id).is_empty():continue
		var old:=agents.size()
		_spawn(id,false,PackedInt64Array(),"patrol")
		if agents.size()>old:
			agents.back().title="Avalon Police • patrol"
			agents.back().activity="Routine patrol"

func _spawn(id: int, ped: bool, route := PackedInt64Array(), vehicle := "car",index:=0,child:=false) -> void:
	var net := walk if ped else graph
	var options := net.get_point_connections(id)
	if options.is_empty():
		return
	var dest := options[rng.randi() % options.size()] if route.is_empty() else route[1]
	var length := 8.5 if vehicle == "bus" else (5.8 if vehicle in ["truck","garbage","van"] else 4.1)
	var node := _person(index,child) if ped else _model(vehicle, length)
	detail.add_child(node)
	var agent := {
		"node": node, "a": id, "b": dest, "ped": ped, "progress": 0.0, "speed": 0.0, "wait": 0.0, "stride": 0.0
	}
	agent.vehicle = vehicle
	agent.length = length
	agent.route = route
	agent.step = 0
	agent.dwell = 0.0
	agents.append(agent)
	if not ped:
		cars.append(agent)
	_position(agent, net.get_point_position(id), net.get_point_position(dest), 0)


func _position(agent: Dictionary, a: Vector3, b: Vector3, dt: float) -> void:
	var node: Node3D = agent.node
	var dir := (b - a).normalized()
	if dir.length_squared() < 0.5:
		return
	var offset := Vector3(-dir.z, 0, dir.x).normalized()
	var lane := (
		lerpf(widths[agent.a], widths[agent.b], agent.progress) if agent.ped else minf(1.7, widths[agent.a] * 0.45)
	)
	# Move through traffic out of the inner turn pocket on broad approaches.
	if not agent.ped and widths[agent.a]>=5.8:
		for ahead in range(agent.step+1,mini(agent.step+7,agent.route.size()-1)):
			var junction:int=agent.route[ahead]
			if graph.get_point_connections(junction).size()<3:
				continue
			var exit:Vector3=graph.get_point_position(agent.route[ahead+1])-graph.get_point_position(junction)
			if exit.normalized().dot(offset)>-0.4:
				lane=minf(3.45,widths[agent.a]-2.25)
			break
	var target := a.lerp(b, agent.progress) + offset * lane
	if agent.ped:
		target.y += 0.16
	if dt == 0:
		node.position = target
		node.rotation.y = atan2(-dir.x, -dir.z)
	else:
		node.position = node.position.lerp(target, 1.0 - exp(-dt * 12))
		node.rotation.y = lerp_angle(node.rotation.y, atan2(-dir.x, -dir.z), 1.0 - exp(-dt * 8))
	node.rotation.x = asin(clampf(dir.y, -0.6, 0.6))
	if node is Motor:node.advance(night)
	if agent.ped:
		var contact:=floori(agent.stride/PI+0.5)
		agent.stride += agent.speed * dt * 5.7
		if contact!=floori(agent.stride/PI+0.5):
			get_tree().current_scene.soundscape.foot(node.global_position,false,true)
		node.pose(agent.stride,minf(1,agent.speed/1.35))


func light_state(axis: int) -> int:
	var t := fmod(phase + axis * 8.0, 16.0)
	return 2 if t < 6.4 else (1 if t < 7.6 else 0)


func summer_walks() -> void:
	if trade.visitors==0 or population<=0 or not tourists.is_empty() or bus_routes==0:
		return
	var sites:Array=attractions+trade.coast+parks+dining
	if sites.is_empty():
		return
	for bus in cars:
		if bus.vehicle!="bus" or not bus.has("depot"):
			continue
		for i in mini(4,sites.size()):
			var route:=walk.get_id_path(locations[bus.depot],locations[sites[i]])
			if route.size()<2:
				continue
			_spawn(route[0],true,route,"car",200+i)
			var guest:Dictionary=agents.back()
			guest.merge({"tourist":true,"title":NAMES[15-i]+" • Visitor","activity":"Summer outing","origin":bus.depot,"destination":sites[i],"depot":bus.depot},true)
			tourists.append(guest)
		break

func _advance(agent: Dictionary, dt: float) -> void:
	if agent.get("street_chat",false):return
	if agent.has("rail"):
		commute.step(agent,dt)
		return
	if agent.get("tourist",false) and trade.visitors==0:
		agent.node.hide()
		return
	var net := walk if agent.ped else graph
	if agent.dwell > 0:
		_wait(agent, dt)
		return
	var a := net.get_point_position(agent.a)
	var b := net.get_point_position(agent.b)
	var length := maxf(0.01, a.distance_to(b))
	var dir := (b - a).normalized()
	var stop := false
	if not agent.ped:
		var axis := int(absf(dir.x) > absf(dir.z))
		var distance: float = length * (1 - agent.progress)
		if lights.has(agent.b) and light_state(axis) != 2 and distance < 6.5:
			stop = true
		for other in cars:
			if other.node == agent.node or not other.node.visible:
				continue
			var rel: Vector3 = other.node.position - agent.node.position
			if (
				rel.length_squared() < pow((agent.length + other.length) * 0.5 + 1.6, 2)
				and rel.dot(dir) > 0.15
				and absf(rel.dot(Vector3(-dir.z, 0, dir.x))) < 1.5
			):
				stop = true
				break
		if get_tree().current_scene.ops.crossing_stop(agent.node.global_position,dir):stop=true
		if stop:
			street_load[agent.a]=agent
	agent.wait = agent.wait + dt if stop else 0.0
	var rush:bool=(day_hour>=7 and day_hour<9) or (day_hour>=16 and day_hour<19)
	var desired := 1.45 if agent.ped else (6.2 if rush else 8.5)
	if not agent.ped:
		desired*=0.25 if agent.b==trade.incident or get_tree().current_scene.ops.delay_at(a) else (0.62 if trade.storm else 1.0)
	if stop:
		desired = 0
	if agent.ped and not stop and agent.has("destination"):
		# Compress long walks to match the calendar while keeping local walks at human pace.
		desired=minf(4.5,1.45+0.035*maxi(0,agent.route.size()-12))
	agent.speed = move_toward(agent.speed, desired, (14 if stop else 3.5) * dt)
	agent.progress += dt * agent.speed / length
	if stop:
		agent.progress = minf(agent.progress, 0.999)
	if agent.progress >= 1:
		if not agent.route.is_empty():
			agent.step += 1
			agent.a = agent.b
			agent.progress = 0.0
			if agent.step == agent.route.size() - 1:
				arrivals += 1
				agent.traveled=true
				_arrive(agent)
			agent.b = agent.route[agent.step + 1]
			return
		var options := Array(net.get_point_connections(agent.b))
		if options.size() > 1:
			options.erase(agent.a)
		if options.is_empty():
			return
		agent.a = agent.b
		agent.b = options[rng.randi() % options.size()]
		agent.progress = 0.0
		return
	_position(agent, a, b, dt)


func _wildlife() -> void:
	for i in (0 if w.city.get("avalon",false) else 8):
		var bird := Node3D.new()
		detail.add_child(bird)
		Street.part(bird,"Gull",Vector3.ZERO)
		for side in [-1, 1]:
			var wing := Node3D.new()
			bird.add_child(wing)
			Street.part(wing,"Wing",Vector3.ZERO).scale.x=side
		birds.append(bird)
	if w.water.empty:
		return
	var wet := w.water.occupied(64).keys()
	var span := w.water.span
	for cell in wet:
		var a := ((Vector2(cell) + Vector2.ONE * 0.5) / 64 - Vector2.ONE * 0.5) * span
		if not w.water.is_water(a, 0.65):
			continue
		var path := [a]
		var heading := rng.randf() * TAU
		for i in 28:
			var best := -1.0
			var next := a
			var turn := heading
			for angle in [0, 0.35, -0.35, 0.8, -0.8, 1.35, -1.35]:
				var q: Vector2 = a + Vector2.RIGHT.rotated(heading + angle) * 3
				if not w.world_rect().has_point(q):
					continue
				var score: float = w.water.water_depth(q) - absf(angle) * 0.5
				if score > best and score > 0.6:
					best = score
					next = q
					turn = heading + angle
			if best < 0:
				break
			a = next
			path.append(a)
			heading = turn
		if path.size() < 5:
			continue
		var vessel := _model("boat", 4.5)
		detail.add_child(vessel)
		vessels.append({"node": vessel, "points": path, "time": 0.0})
		if vessels.size() >= 6:
			break


func _animate(dt: float) -> void:
	var camera=get_tree().current_scene.cinema
	for uid in doors:
		var open:bool=camera.mode=="Walk" and (camera.door_uid==uid or camera.room_uid==uid) and not trade.book(uid).get("closed",false)
		var door:Node3D=doors[uid]
		door.rotation.y=move_toward(door.rotation.y,-1.5 if open else 0.,dt*3.5)
	for i in leaves.size():
		var leaf:Node3D=leaves[i]
		leaf.visible=camera.season==2
		if leaf.visible:
			var tree:PlacedObject=trees[i%trees.size()]
			var phase_leaf:=elapsed*.72+i*1.83
			leaf.position=tree.position+Vector3(sin(phase_leaf)*1.45,fposmod(-phase_leaf,4.5),cos(phase_leaf*.62)*1.5)
			leaf.rotation=Vector3(phase_leaf,phase_leaf*2,0)
	for i in birds.size():
		var bird: Node3D = birds[i]
		var a := elapsed * 0.23 + i * 0.53
		var p := ed.rig.target + Vector3(cos(a) * (33 + i), 24 + i * 1.5, sin(a) * 40)
		p.y = maxf(p.y, w.terrain.height_at(Vector2(p.x, p.z)) + 8)
		bird.position = p
		bird.rotation.y = PI - a
		bird.get_child(1).rotation.z = sin(elapsed * 7 + i) * 0.65
		bird.get_child(2).rotation.z = -bird.get_child(1).rotation.z
	for vessel in vessels:
		var path: Array = vessel.points
		vessel.time += dt * 0.75
		var t := pingpong(vessel.time, path.size() - 1)
		var i := mini(floori(t), path.size() - 2)
		var p: Vector2 = path[i].lerp(path[i + 1], t - i)
		var dir: Vector2 = (path[i + 1] - path[i]).normalized()
		if fmod(vessel.time, 2 * (path.size() - 1)) >= path.size() - 1:
			dir = -dir
		vessel.node.position = Vector3(p.x, w.water.level_at(p) - 0.12 + sin(elapsed * 2) * 0.08, p.y)
		vessel.node.rotation.y = lerp_angle(vessel.node.rotation.y, atan2(-dir.x, -dir.y), dt * 5)
	var strength := float(w.water.setting("wind")) * 0.048
	for tree in trees:
		if is_instance_valid(tree) and tree._model:
			tree._model.rotation.z = strength * sin(elapsed * 2.5 + tree.position.x * 0.18 + sin(tree.position.z))


func lighting(on: bool) -> void:
	if night != on and "batching" in get_tree().current_scene:
		get_tree().current_scene.batching.invalidate()
	night = on
	for o in windows:
		if is_instance_valid(o):
			o.city_glow = night_mat if on else null
			o._update_overlays()
	for lamp in lamps:
		lamp.visible = on


func rebuild() -> void:
	snow_tracks.clear(weather_mat)
	if not is_same(w.city,active_world):
		if calls:calls.reset()
		service_rounds={"collected":0,"delivered":0}
		active_world=w.city
		average_queue=0.0
	dirty = false
	for node in detail.get_children():
		detail.remove_child(node)
		node.queue_free()
	blocked=0
	journeys = 0
	deliveries = 0
	bus_routes = 0
	population_changed=false
	population=0
	for list in [routing,locations,occupancy,business,dining,parks,schools,street_load,residents]:
		list.clear()
	agents.clear()
	tourists.clear()
	cars.clear()
	lights.clear()
	trees.clear()
	doors.clear()
	event_signs.clear()
	event_period=Landmarks.month(w.city)
	landscaping.clear()
	leaves.clear()
	ground_roads.clear()
	weather_key=-1
	lamps.clear()
	windows.clear()
	vessels.clear()
	birds.clear()
	ed.district.build_pools()
	rng.seed = rng_seed
	_roads()
	trade.reset()
	commute.reset(self)
	for o in w.objects.values():
		if not o.visible:
			continue
		if o.layer=="road":ground_roads.append(o)
		if o.layer == "nature" and o.display_name.to_lower().contains("tree"):
			trees.append(o)
		if o.layer == "structure":
			if o.asset_id not in ["@site/Landmark/Pearl","@site/Landmark/Mile","@site/Landmark/Dice","@site/Landmark/Cactus","@site/Landmark/Flush"]:windows.append(o)
			var category:=venue(o)
			if o.extra.get("district","")=="Neon Mile" and category!="Landmark":
				var edge=o.size*o.scale
				var glow=Color("f34697") if o.position.x<1470 else Color("3ed4ff")
				var strip=_box(detail,Vector3(edge.x,.26,.18),o.position+o.basis.orthonormalized()*Vector3(0,edge.y*.76,edge.z*.5+.09),glow,true)
				strip.rotation.y=o.rotation.y
				lamps.append(strip)
			if category=="Homes" and o.size.x*o.scale.x>=6:
				var facing:Basis=o.basis.orthonormalized()
				Street.part(detail,"Driveway",o.position+facing*Vector3(1.5,0,o.size.z*o.scale.z*.5+1.5),o.rotation.y)
			if category=="Landmark":event_signs[o.uid]=Landmarks.sign(self,o)
			elif category!="":
				preload("res://scripts/world/venues.gd").sign(self,o,category,title(o))
		var label: String = o.display_name.to_lower().replace(" ", "")
		if label.contains("streetlight") or label.contains("streetlamp") or label.contains("lamppost"):
			var v: Vector3 = o.position + Vector3.UP * o.size.y * o.scale.y * 0.93
			lamps.append(_box(detail, Vector3(0.42, 0.26, 0.42), v, Color("ffd890"), true))
			if lamps.size() < 48:
				var light := OmniLight3D.new()
				light.position = v - Vector3.UP * 0.3
				light.light_color = Color("ffd598")
				light.light_energy = 3.1
				light.omni_range = 10
				detail.add_child(light)
				lamps.append(light)
	for i in mini(120,trees.size()*2):leaves.append(Street.part(detail,"Leaf",Vector3.ZERO))
	if not started:
		lighting(night)
		return
	day_hour = get_tree().current_scene.cinema.hour
	_commuters()
	patrol_units()
	for uid in dining+parks:
		var o := w.get_object(uid)
		var garden:=Node3D.new()
		detail.add_child(garden)
		garden.position=o.position
		garden.rotation.y=o.rotation.y
		var front:=o.size.z*o.scale.z*0.5 if uid in dining else 0.0
		if uid in parks and o.extra.get("district")=="Coastal":
			decorate(garden,"@local/HanX Park::Park_Gate",Vector3(0,0,3.64),3.46)
			decorate(garden,"@local/HanX Park::Notice_Board",Vector3(2.68,0,3.38),1.88)
			decorate(garden,"@local/HanX Park::Bush_Flowering",Vector3(-2.45,0,3.35),1.98)
			for edge in [-1,1]:
				decorate(garden,"@local/HanX Park::Flower_Bed",Vector3(edge*2.65,0,-2),2.55)
			preload("res://scripts/world/city_details.gd").place(garden,"GardenWalk",Vector3.ZERO)
		for side in [-1,1]:
			var planter:=Street.part(garden,"Planter",Vector3(side*3.65,0,front+1.15))
			var area:=trade.district(uid)
			landscaping.get_or_add(area,[]).append(planter)
			var wealth:String=trade.ledger.get("streets",{}).get(area,{}).get("status","")
			planter.visible=wealth!="Neglected"
			planter.scale.y=1.3 if wealth=="Wealthy" else 1.
		for i in 4:
			var p := seat_position(o,i)
			Street.part(detail,"Chair",p,o.rotation.y+(-PI/2 if i%2==0 else PI/2))
			if uid in dining and i%2==0:
				Street.part(detail,"CafeTable",(p+seat_position(o,i+1))*.5)
	for id in graph.get_point_ids():
		if graph.get_point_connections(id).size() >= 3:
			_signal(id)
	_wildlife()
	lighting(night)
	_animate(0)


func _process(dt: float) -> void:
	if not ed or not get_tree().current_scene or not "cinema" in get_tree().current_scene:
		return
	var camera=get_tree().current_scene.cinema
	var dark: bool = camera.night
	if (
		dirty
		and (started or dark or camera.season == 3)
		and not ed.selection.is_moving()
		and not ed.sculpt_tool.stroking
		and not ed.water_tool.stroking
	):
		rebuild()
	var wet:bool=trade.storm or float(w.water.setting("rain"))>.05 or camera.cloud>.7
	var status:int=camera.season*2+int(wet)
	if not event_signs.is_empty() and event_period!=Landmarks.month(w.city):
		event_period=Landmarks.month(w.city)
		for uid in event_signs:
			var site:=w.get_object(uid)
			if not site:continue
			event_signs[uid].queue_free()
			event_signs[uid]=Landmarks.sign(self,site)
	var weather_changed := status != weather_key
	if weather_changed:
		weather_key=status
		update_season(camera.season,wet)
	var depth := 1.0 if camera.season == 3 else 0.0
	if w.city.has("life_version"):
		depth = float(w.city.get("snow_depth", 0.0))
		if running:
			depth = move_toward(depth, 1.0 if wet and camera.season == 3 else 0.0,
				dt * (0.006 if camera.season == 3 else 0.04))
			w.city.snow_depth = depth
	if weather_changed or depth != snow_depth:
		snow_depth = depth
		for mat in [weather_mat, foliage_mat]:
			mat.set_shader_parameter("depth_factor", snow_depth)
	if camera.season != 3 or snow_depth <= 0.01:
		snow_tracks.clear(weather_mat)
	elif running or camera.mode == "Drive":
		snow_tracks.update(dt, ed.rig.target, camera, cars, weather_mat)
	if dark != night:
		lighting(dark)
	if running and w.city.get("avalon",false):
		if not calls:
			calls=preload("res://scripts/quad/community/house_calls.gd").new()
			calls.start(self,camera)
		calls.tick(dt)
	if running:pavement.tick(dt,camera,wet)
	else:pavement.hide()
	if not running:
		return
	day_hour = get_tree().current_scene.cinema.hour
	dt *= get_tree().current_scene.management.speed
	phase = fmod(phase + dt, 16.0)
	elapsed += dt
	for id in lights:
		for axis in 2:
			for i in 3:
				lights[id][axis][i].visible = i == light_state(axis)
	if population_changed:
		var count:int=get_tree().current_scene.management.state().get("people",0)
		if count<population or population==0:
			rebuild()
		else:
			_commuters(true)
			population_changed=false
	trade.produce(day_hour)
	summer_walks()
	for a in routing.values():
		var p:Dictionary=a.profile
		p.hunger=minf(100,p.hunger+dt*0.55)
		p.social=maxf(0,p.social-dt*0.4)
		p.energy=clampf(p.energy+dt*(1.8 if a.activity=="At home" else -0.45),0,100)
	blocked = 0
	street_load.clear()
	var steps:=maxi(1,ceili(dt/0.06))
	for agent in agents:
		if agent.ped and w.city.has("life_version"):
			var canopy=agent.node.get_node_or_null("Umbrella")
			if wet and not canopy:
				canopy=MeshInstance3D.new()
				canopy.name="Umbrella"
				canopy.mesh=preload("res://scripts/story/location_art.gd").mesh("Umbrella")
				var cloth=StandardMaterial3D.new()
				cloth.albedo_color=Color.from_hsv(float(agent.get("index",0)%11)/11.,.68,.87)
				canopy.material_override=cloth
				agent.node.add_child(canopy)
				canopy.position=Vector3(0,1.98,0)
				preload("res://scripts/world/city_details.gd").place(canopy,"Handle",Vector3(.22,-.41,0))
			if canopy:canopy.visible=wet
		for i in steps:
			_advance(agent,dt/steps)
		if not agent.ped and agent.wait>1.0 and agent.dwell<=0:
			blocked+=1
	# Monthly budgets use sustained queues, never a single signal change.
	var ratio:=float(blocked)/maxi(1,cars.size())
	average_queue=lerpf(average_queue,ratio,1-exp(-dt/12.0))
	_animate(dt)
func update_season(season:int,wet:bool) -> void:
	for mat in [weather_mat,foliage_mat]:
		mat.shader=preload("res://scripts/world/season.gdshader")
		mat.set_shader_parameter("winter",season==3)
		mat.set_shader_parameter("wet",wet)
		mat.set_shader_parameter("foliage",mat==foliage_mat)
	for o in trees+ground_roads:
		if not is_instance_valid(o):continue
		if o.layer=="nature":o.city_glow=foliage_mat if season>=2 else null
		else:o.city_glow=weather_mat if wet or season==3 else null
		o._update_overlays()
	ed.avenues.surface.material_overlay=weather_mat if wet or season==3 else null
	get_tree().current_scene.batching.invalidate()

