extends RefCounted
const Sites=preload("res://scripts/quad/sites.gd")
## Walk collisions from nearby placed objects, story scenery or the active room.
## This helper only keeps the nearby objects for the duration of one frame.
const RADIUS := .29
const HEIGHT := 1.82
const STEP := .32
const WADE := 1.05

class Solid:
	var id: String
	var center: Vector3
	var half: Vector3
	var axes: Basis
	var bottom: float
	var top: float
	var mesh := false
	var climb := true
	var radius := RADIUS

	func _init(uid: String, base: Vector3, size: Vector3, rotation: Basis):
		id = uid
		center = base
		half = size * .5
		axes = rotation
		bottom = base.y
		top = bottom + size.y

	func contains(p: Vector3, margin: float) -> bool:
		var q := (p - center) * axes
		return absf(q.x) <= half.x + margin and absf(q.z) <= half.z + margin

	func normal(p: Vector3) -> Vector3:
		var q := (p - center) * axes
		if absf(q.x) - half.x > absf(q.z) - half.z:
			return axes.x * signf(q.x)
		return axes.z * signf(q.z)

	func width(n: Vector3) -> float:
		return 2. * (half.x if absf(n.dot(axes.x)) > .5 else half.z)

var solids: Array[Solid] = []
var roads: Array[AABB] = []
var docks: Array[Solid] = []
var world
var streets
var ops
var area: Rect2
var road := false
var samples := {}
var indoor_floor := -INF
# Only a Walk controller with a swimming motor may leave dry ground.
var swim_enabled := false
var in_avalon := false

func scan(cam, feet: Vector3):
	world = cam.ed.world
	in_avalon = world.get("city") is Dictionary and world.city.get("avalon",false)
	streets = cam.ed.avenues
	ops = cam.main.ops
	area = world.world_rect().grow(-.12)
	solids.clear()
	roads.clear()
	docks.clear()
	samples.clear()
	indoor_floor = -INF
	road = false
	if cam.room:
		_scan_room(cam.room.position, cam.fitout)
		return
	# Include the street below a roof and the full reach of a vault.
	var terrain: float = world.terrain.height_at(Vector2(feet.x, feet.z))
	var low := minf(feet.y, terrain) - 2.
	var high := maxf(feet.y, terrain) + 5.
	var box := AABB(Vector3(feet.x - 4., low, feet.z - 4.), Vector3(8., high - low, 8.))
	if in_avalon:
		var xy=Vector2(feet.x,feet.z)
		for zone in ["jungle","reserve","zoo"]:
			var relative=xy-Sites.ORIGIN[zone]
			if absf(relative.x)>Sites.BOUNDS[zone].x+12 or absf(relative.y)>Sites.BOUNDS[zone].y+12:continue
			for entry in Sites.obstacles(zone,relative):
				var at=Sites.ORIGIN[zone]+entry[0]
				var width=entry[1]*1.66
				solids.append(Solid.new("grove",Vector3(at.x,0,at.y),Vector3(width,entry[2],width),Basis.IDENTITY))
		if xy.distance_squared_to(Sites.ORIGIN.zoo)<50000:
			for edge in preload("res://scripts/quad/wildlife/animal.gd").library().walls:
				var q=Sites.ORIGIN.zoo+Vector2(edge[0],edge[1])
				if absf(q.x-xy.x)<edge[2]*.5+4 and absf(q.y-xy.y)<edge[3]*.5+4:
					var barrier=Solid.new("habitat",Vector3(q.x,0,q.y),Vector3(edge[2],3.44,edge[3]),Basis.IDENTITY)
					barrier.climb=false
					solids.append(barrier)
		if xy.distance_squared_to(Sites.ORIGIN.billa)<102400:
			for item in Sites.island(xy,"solid"):
				solids.append(Solid.new("resort",Vector3(item[0].x,1.,item[0].y),Vector3(item[1].x*2,3,item[1].y*2),Basis(Vector3.UP,item[2])))
		if Sites.isle_ground(xy)!=null or (xy-Sites.ORIGIN.isle).abs().x<640 and (xy-Sites.ORIGIN.isle).abs().y<460:
			var isle=preload("res://scripts/quad/wildlife/animal.gd").library().isle
			for seg in isle.fences:
				var a=Sites.ORIGIN.isle+Vector2(seg[0],seg[1])
				var b=Sites.ORIGIN.isle+Vector2(seg[2],seg[3])
				var mid=(a+b)*.5
				if mid.distance_to(xy)>14:continue
				var along=b-a
				var floor_y=Sites.isle_ground(mid)
				var wire=Solid.new("fence",Vector3(mid.x,(floor_y if floor_y!=null else 0.)-1.,mid.y),Vector3(along.length()+.3,9.,.5),Basis(Vector3.UP,atan2(-along.y,along.x)))
				wire.climb=false
				solids.append(wire)
			for key in ["lodge","station"]:
				var at=Sites.ORIGIN.isle+Vector2(isle.places[key][0],isle.places[key][2])
				if at.distance_to(xy)>40:continue
				var size=Vector3(30,14,16) if key=="lodge" else Vector3(9,7,7)
				var hall=Solid.new("isle_"+key,Vector3(at.x,float(isle.places[key][1]),at.y),size,Basis.IDENTITY)
				hall.climb=false
				solids.append(hall)
		# Little Elsewhere and Channel 3½: building footprints from their Blender layouts.
		var Animal=preload("res://scripts/quad/wildlife/animal.gd")
		for venue in ["elsewhere","tv","haunt"]:
			if xy.distance_to(Sites.ORIGIN[venue])>{"elsewhere":200.,"tv":60.,"haunt":220.}[venue]:continue
			for f in Animal.venue_layout(venue).footprints:
				if f[0] in ["gate","signpost","bumper_roof"]:continue
				var at=Sites.ORIGIN[venue]+Vector2(f[1],f[2])
				if at.distance_to(xy)>maxf(f[3],f[4])*.75+6.:continue
				solids.append(Solid.new(venue+"_"+str(f[0]),Vector3(at.x,0.,at.y),Vector3(f[3],f[5],f[4]),Basis(Vector3.UP,float(f[6]) if f.size()>6 else 0.)))
		for row in Sites.barriers():
			var center=Vector3(row[0].x,0.,row[0].y)
			if box.intersects(AABB(center-Vector3(row[1].x,0,row[1].z)*.5,row[1])):
				solids.append(Solid.new("venue",center,row[1],Basis.IDENTITY))
	for obj in world.query_aabb(box):
		if not obj.visible: continue
		if obj.layer == "road":
			roads.append(obj.world_aabb())
			continue
		if obj.layer not in ["structure", "prop", "vehicle", "furniture"]: continue
		var size: Vector3 = obj.size * obj.scale.abs()
		var base: Vector3 = obj.position
		var axes: Basis = obj.basis.orthonormalized()
		var upright := axes.y.dot(Vector3.UP) > .999
		if not upright:
			var bounds: AABB = obj.world_aabb()
			size = bounds.size
			base = bounds.get_center() - Vector3.UP * size.y * .5
			axes = Basis.IDENTITY
		var item := Solid.new(obj.uid, base, size, axes)
		if obj.layer == "prop" and "dock" in obj.display_name.to_lower():
			docks.append(item)
			continue
		# Paint, fields, street lights and narrow posts aren't platforms.
		if size.y < .26: continue
		if obj.layer in ["prop", "furniture"]:
			if maxf(size.x, size.z) < .65: continue
			var label: String = obj.display_name.to_lower()
			if "lamp" in label or "sign" in label or "light" in label or "billboard" in label: continue
		item.climb = upright and maxf(size.x, size.z) >= .65
		item.mesh = obj.loaded and obj.layer in ["structure", "vehicle"]
		solids.append(item)
	if cam is Object and cam.get("arcade_pulse"):
		for job in cam.arcade_pulse.jobs:
			if not job.site or not job.bounds.grow(6.).has_point(feet):continue
			var base=job.bounds.get_center()-Vector3.UP*job.bounds.size.y*.5
			var shell=Solid.new("construction",base,job.bounds.size+Vector3(1.3,0,1.3),Basis.IDENTITY)
			shell.climb=false
			solids.append(shell)
			for deck in job.decks:
				solids.append(Solid.new("workdeck",deck[0],deck[1],deck[2]))
			for worker in job.crew.values():
				var work=Solid.new("bench",worker.global_position,Vector3(1.4,2.,1.5),worker.global_basis)
				work.climb=false
				solids.append(work)
	if cam is Object and cam.get("posts"):
		for node in cam.get_tree().get_nodes_in_group("breakable_sites"):
			if not node.is_visible_in_tree() or node.get_parent().get_parent() not in [cam.posts.base,cam.posts.port]:continue
			var bounds:AABB=node.world_aabb()
			if bounds.grow(5.).has_point(feet):
				var at=bounds.get_center()-Vector3.UP*bounds.size.y*.5
				solids.append(Solid.new(node.uid,at,bounds.size,Basis.IDENTITY))
		for pair in cam.posts.barriers:
			if pair[0].distance_squared_to(feet)<1600:
				solids.append(Solid.new("post/"+str(pair[0]),pair[0],pair[1],Basis.IDENTITY))
	# The six temporary 1928 facades are generated outside BuilderWorld.
	var stage = cam.main.hud.phone.tale.stage
	if stage and feet.z < -2250 and stage is Node:
		for chunk in stage.county.solids.values():
			for item in chunk:
				if item.size()>2 and not item[2].visible:continue
				var rect:Rect2=item[0]
				var at=rect.get_center()
				if rect.grow(5.).has_point(Vector2(feet.x,feet.z)):
					solids.append(Solid.new("county/"+str(at),Vector3(at.x,0,at.y),Vector3(rect.size.x,item[1],rect.size.y),Basis.IDENTITY))
	if stage and stage.vintage:
		for rect in stage.occupied:
			var at: Vector2 = rect.get_center()
			if rect.grow(4.).has_point(Vector2(feet.x, feet.z)):
				solids.append(Solid.new("1928/" + str(at), Vector3(at.x, 0., at.y),
					Vector3(rect.size.x + .25, stage.ROOF_HEIGHT, rect.size.y + .38), Basis.IDENTITY))
	if cam is Object and cam.get("expedition") and cam.expedition.enabled():
		cam.expedition.add_collisions(self, feet)

func _scan_room(base: Vector3, fit):
	if fit is Object:base.y+=fit.floor_offset
	indoor_floor = base.y
	var extent: Vector2 = Vector2.ONE * fit.LIMIT
	area = Rect2(Vector2(base.x, base.z) - extent, extent * 2.)
	var ceiling := Solid.new("ceiling", base + Vector3.UP * fit.CEILING, Vector3(2.*fit.LIMIT+1., .2, 2.*fit.LIMIT+1.), Basis.IDENTITY)
	ceiling.climb = false
	solids.append(ceiling)
	for rect in fit.obstacles:
		var pos: Vector2 = rect.get_center()
		var size: Vector2 = rect.grow(-fit.PADDING).size
		var item := Solid.new("room/" + str(solids.size()), base + Vector3(pos.x, 0., pos.y),
			Vector3(size.x, fit.tops.get(rect, fit.CEILING), size.y), Basis.IDENTITY)
		item.climb = fit.tops.has(rect) and maxf(size.x, size.y) >= .6
		item.radius = fit.PADDING
		solids.append(item)

func surface(item: Solid, p: Vector3) -> float:
	if not item.mesh: return item.top
	# Probe inside the lip, even when only the runner's toes overlap it.
	# Stacked assets, unloaded models and thin trim can obscure a ray.
	var q := (p - item.center) * item.axes
	q = q.clamp(-item.half * .98, item.half * .98)
	q.y = 0.
	var at := item.center + item.axes * q
	var key := Vector3(at.x, item.top, at.z)
	if samples.has(key): return samples[key]
	var hit: Dictionary = world.raycast(Vector3(at.x, item.top + .12, at.z),
		Vector3(at.x, item.bottom + .05, at.z))
	var y := item.top
	if hit.get("uid", "") == item.id and hit.normal.y >= .58:
		y = hit.position.y
	samples[key] = y
	return y

func ground(p: Vector3) -> float:
	var point := Vector2(p.x, p.z)
	if not area.has_point(point): return -INF
	if is_finite(indoor_floor): return indoor_floor
	if samples.has(point):
		road = samples[point][1]
		return samples[point][0]
	if in_avalon:
		var surface_y=Sites.surface(point)
		if surface_y!=null:
			road=false
			samples[point]=[surface_y,false,0.]
			return surface_y
	var y: float = world.terrain.height_at(point)
	road = false
	for tile in roads:
		if Rect2(tile.position.x, tile.position.z, tile.size.x, tile.size.z).grow(.4).has_point(point):
			y = maxf(y, tile.position.y + .24)
			road = true
	var deck = streets.height_at(point)
	if deck != null:
		y = deck
		road = true
	if preload("res://scripts/leisure/heron.gd").deck(point) and preload("res://scripts/leisure/heron.gd").enabled(world):
		samples[point]=[.116,false,0.]
		return .116
	var dry: bool = road or not world.water.has_water_cell(point)
	for dock in docks:
		if dock.contains(p, .04):
			dry = true
			y = maxf(y, dock.top)
	var depth := 0.
	if not dry and swim_enabled:
		# Feet follow the bank through the shallows. Deeper water hands off
		# to swimming instead of dropping the walker all the way to the bed.
		depth = world.water.water_depth(point)
		y = world.water.level_at(point) - minf(depth, WADE) if depth > 0. else world.water.bed_y(point)
		dry = true
	var at := Vector3(p.x, y, p.z)
	y = ops.rail_floor(at) if dry and ops.walkable(at) else -INF
	samples[point] = [y, road, depth]
	return y

func open_depth(p: Vector3) -> float:
	if not swim_enabled or is_finite(indoor_floor) or not is_finite(ground(p)): return 0.
	return samples[Vector2(p.x, p.z)][2]

func blocker(p: Vector3, skip := "") -> Solid:
	for item in solids:
		if item.id == skip or item.bottom >= p.y + HEIGHT or item.top <= p.y + .012: continue
		if item.contains(p, item.radius) and surface(item, p) > p.y + .012: return item
	return null

func floor_at(p: Vector3, limit: float, base: float) -> float:
	var y := base
	for item in solids:
		if item.bottom > limit or item.top <= y or not item.contains(p, item.radius): continue
		var top := surface(item, p)
		if top <= limit + .012: y = maxf(y, top)
	return y

func clear_arc(a: Vector3, b: Vector3, skip: String) -> bool:
	var steps := maxi(1, ceili(a.distance_to(b) / .16))
	for i in range(1, steps + 1):
		var p := a.lerp(b, float(i) / steps)
		if blocker(p, skip) or not area.has_point(Vector2(p.x, p.z)): return false
		if not is_finite(indoor_floor) and not ops.walkable(p): return false
		if not is_finite(indoor_floor) and world.water.has_water_cell(Vector2(p.x, p.z)) and not is_finite(ground(p)): return false
	return true
