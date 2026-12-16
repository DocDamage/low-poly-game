extends Node3D
## Editable roads use world-space control points. A shared sampled centerline
## drives geometry, grade, intersections, navigation and vehicle height.
const KINDS := ["Street", "Highway", "Ramp", "Roundabout", "Tunnel"]
const STEP := 2.5
const ASPHALT := Color("414854")
const CONCRETE := Color("b3b4af")
const GOLD := Color("ebb856")
var editor: WorldEditor
var w: BuilderWorld
var kind := 0
var walks := true
var median := false
var cycle_lane := false
var parking := false
var grade := 0.12
var stroking := false
var active_path := -1
var handle := -1
var draft: Array = []
var routes: Array = []
var deck_index := preload("res://scripts/world/road_height_index.gd").new()
var junctions: Array = []
var surface := MeshInstance3D.new()
var preview := MeshInstance3D.new()
var cutting := Image.create(1024, 1024, false, Image.FORMAT_L8)
var cut_texture: ImageTexture
var builder: SurfaceTool
var dirty := false
signal network_changed
var version := 0
var bridge_count := 0
var tunnel_count := 0
var path_options: Dictionary = {}


func _ready() -> void:
	w = editor.world
	surface.name = "Avenues"
	surface.layers = 3
	add_child(surface)
	add_child(preview)
	for event in [w.terrain_changed, w.water_changed, w.objects_changed]:
		event.connect(invalidate)
	editor.tool_changed.connect(func(_tool): cancel())


func invalidate() -> void:
	if not paths().is_empty() or not routes.is_empty():
		dirty = true


func _process(_dt: float) -> void:
	if dirty:
		rebuild()


func paths() -> Array:
	return w.city.get("paths", [])


func set_paths(value: Array) -> void:
	w.city.paths = value.duplicate(true)
	if w.city.has("grid_junctions"):w.city.grid_junctions=false
	rebuild()


func commit(value: Array) -> void:
	editor.history.commit_setting("Edit avenue", set_paths, paths().duplicate(true), value.duplicate(true))


func _hit(at: Vector2) -> Variant:
	var pos: Variant = editor.landscape.point(at)
	if pos == null:
		return null
	if w.snap:
		pos = pos.snapped(Vector2.ONE * w.spacing)
	return pos


static func unpack(a: Array) -> Vector2:
	return Vector2(a[0], a[1])


func controls() -> Array:
	var list := []
	for i in paths().size():
		var path: Dictionary = paths()[i]
		for j in path.points.size():
			var p := unpack(path.points[j])
			var v := Vector3(p.x, w.ground_y(p) + 0.45, p.y)
			if not editor.rig.camera.is_position_behind(v):
				list.append([editor.rig.camera.unproject_position(v), i, j])
	return list


func _snap(p: Vector2) -> Vector2:
	var best := 4.0
	var result := p
	for route in routes:
		for v in route.line:
			var q := Vector2(v.x, v.z)
			var d := q.distance_to(p)
			if d < best:
				result = q
				best = d
	for o in w.query_aabb(AABB(Vector3(p.x - 4, -500, p.y - 4), Vector3(8, 1000, 8))):
		if o.layer != "road":
			continue
		var center := BuilderWorld.footprint_rect(o).get_center()
		if o.extra.get("road_kit", "") == "lpr_highway24" and o.extra.has("road_tile"):
			var at: Array = o.extra.road_tile
			return RoadKits.cell_center(Vector2i(at[0], at[1]), 24, w.grid_origin)
		if center.distance_to(p) < 8:
			return center
	return result


func options() -> Dictionary:
	return {"kind": kind, "walks": walks, "median": median, "bike": cycle_lane, "parking": parking, "grade": grade}


func upgrade(at: Vector2) -> String:
	var hit: Variant = _hit(at)
	if hit == null:
		return "Pick an avenue."
	var best := INF
	var index := -1
	for i in routes.size():
		var route: Dictionary = routes[i]
		for v in route.line:
			var dist: float = hit.distance_to(Vector2(v.x, v.z))
			if dist < best and dist <= route.width * 0.5 + 1.5:
				best = dist
				index = paths().find(route.options)
	if index < 0:
		return "Click directly on an avenue to upgrade it."
	var list := paths().duplicate(true)
	var replacement := options()
	if (kind == 3) != (int(list[index].kind) == 3):
		return "Roundabouts use a center and radius. Draw a new ring with the Roundabout tool."
	replacement.points = list[index].points
	var proposed := sample(replacement)
	var radius: float = proposed.width * 0.5 + (2.2 if walks else 0.0)
	for v in proposed.line:
		for obj in w.query_aabb(AABB(v - Vector3(radius, 1, radius), Vector3(radius * 2, 3, radius * 2))):
			if obj.layer == "structure" and BuilderWorld.footprint_rect(obj).grow(radius).has_point(Vector2(v.x, v.z)):
				return "Widening blocked by " + obj.display_name
	list[index] = replacement
	commit(list)
	return "Avenue upgraded. Ctrl+Z to undo."


func begin(at: Vector2, erase: bool, shift: bool) -> void:
	var p: Variant = _hit(at)
	if p == null:
		return
	cancel()
	var list := paths().duplicate(true)
	for c in controls():
		if c[0].distance_to(at) > 11:
			continue
		if erase:
			var path: Dictionary = list[c[1]]
			if path.points.size() > 2 and int(path.kind) != 3:
				path.points.remove_at(c[2])
			else:
				list.remove_at(c[1])
			commit(list)
			return
		if shift:
			break
		active_path = c[1]
		handle = c[2]
		path_options = list[active_path]
		draft = path_options.points
		stroking = true
		return
	if erase:
		return
	var q := _snap(p)
	path_options = options()
	draft = [[q.x, q.y], [q.x, q.y]]
	stroking = true


func update(at: Vector2, straight: bool) -> void:
	if not stroking:
		return
	var hit: Variant = _hit(at)
	if hit == null:
		return
	var p: Vector2 = hit
	if handle >= 0:
		draft[handle] = [p.x, p.y]
	elif kind == 3 or straight:
		draft = [draft.front(), [p.x, p.y]]
	else:
		if unpack(draft[-2]).distance_to(p) > 24 and draft.size() < 160:
			var prev := unpack(draft[-2])
			draft[-1] = [lerpf(prev.x, p.x, 0.8), lerpf(prev.y, p.y, 0.8)]
			draft.append([p.x, p.y])
		draft[-1] = [p.x, p.y]
	var config := path_options.duplicate()
	config.points = draft
	var route := sample(config)
	if route.line.size() > 1:
		_start_mesh()
		_ribbon(route, 0, route.width, 0.24, Color("4be5ce"))
		preview.mesh = _mesh()


func cancel() -> void:
	draft = []
	active_path = -1
	handle = -1
	stroking = false
	preview.mesh = null


func finish() -> String:
	if not stroking:
		return ""
	var list := paths().duplicate(true)
	if handle < 0:
		var p := _snap(unpack(draft.back()))
		draft[-1] = [p.x, p.y]
		if draft.size() > 2 and unpack(draft[-2]).distance_to(p) < 5:
			draft.remove_at(draft.size() - 2)
		if draft.size() == 2 and unpack(draft[0]).distance_to(p) < 4:
			cancel()
			return "Drag at least 4 m to draw a road."
		path_options.points = draft
		list.append(path_options)
	else:
		list[active_path].points = draft
	commit(list)
	cancel()
	return "Drag a handle to reshape. Shift starts a branch. Ctrl-click removes a point or the last segment."


func sample(opts: Dictionary) -> Dictionary:
	var points: Array = opts.points
	var k := int(opts.kind)
	var curve := Curve3D.new()
	curve.bake_interval = STEP
	if k == 3:
		var center := unpack(points[0])
		var r := clampf(center.distance_to(unpack(points[1])), 12, 150)
		for i in 65:
			var p := center + Vector2.RIGHT.rotated(i * TAU / 64) * r
			curve.add_point(Vector3(p.x, 0, p.y))
	else:
		for i in points.size():
			var p := unpack(points[i])
			var tangent := (unpack(points[mini(i + 1, points.size() - 1)]) - unpack(points[maxi(0, i - 1)])) / 6.0
			var v := Vector3(tangent.x, 0, tangent.y)
			curve.add_point(Vector3(p.x, 0, p.y), -v, v)
	var line := curve.get_baked_points()
	var width := 14.0 if k == 1 else (5.0 if k == 2 else 7.0)
	if opts.bike:
		width += 3.0
	if opts.parking:
		width += 4.4
	var wet := {}
	var bore := {}
	var terrain := PackedFloat32Array()
	for i in line.size():
		var p := Vector2(line[i].x, line[i].z)
		var h := w.terrain.height_at(p)
		terrain.append(h)
		line[i].y = h + 0.16
		if w.water.has_water_cell(p):
			wet[i] = true
			line[i].y = maxf(line[i].y, w.water.level_at(p) + 3.5)
	if line.size() > 1:
		for i in line.size():
			var t := float(i) / (line.size() - 1)
			if k == 4:
				line[i].y = lerpf(line[0].y, line[-1].y, t)
			if k == 2:
				line[i].y += sin(t * PI) * minf(curve.get_baked_length() * 0.032, 6)
		# Limit grades from both directions. Raise the approach for bridges,
		# lower crests on land. Tunnels keep a straight profile.
		for pass_id in 2:
			for j in range(1, line.size()):
				var i := j if pass_id == 0 else line.size() - 1 - j
				var prev := i - 1 if pass_id == 0 else i + 1
				var delta := (
					Vector2(line[i].x - line[prev].x, line[i].z - line[prev].z).length() * float(opts.grade)
				)
				if not wet.is_empty() or k == 2:
					line[i].y = maxf(line[i].y, line[prev].y - delta)
				elif k != 4:
					line[i].y = minf(line[i].y, line[prev].y + delta)
		for i in line.size():
			if terrain[i] - line[i].y > 4.3:
				bore[i] = true
			if line[i].y - terrain[i] > 1.3:
				wet[i] = true
	return {"line": line, "width": width, "options": opts, "wet": wet, "bore": bore, "terrain": terrain}


func _start_mesh() -> void:
	builder = SurfaceTool.new()
	builder.begin(Mesh.PRIMITIVE_TRIANGLES)


func _mesh() -> ArrayMesh:
	builder.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	builder.set_material(mat)
	return builder.commit()


func _quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	builder.set_color(col)
	for v in [a, b, c, a, c, d]:
		builder.add_vertex(v)


func _side(line: PackedVector3Array, i: int) -> Vector3:
	var dir := line[mini(i + 1, line.size() - 1)] - line[maxi(i - 1, 0)]
	return Vector3(-dir.z, 0, dir.x).normalized()


func _ribbon(r: Dictionary, shift: float, width: float, h: float, col: Color, dash := false) -> void:
	var line: PackedVector3Array = r.line
	var prev := _side(line, 0)
	for i in range(1, line.size()):
		var next := _side(line, i)
		var a := line[i - 1] + Vector3.UP * h
		var b := line[i] + Vector3.UP * h
		if not dash or i % 4 < 2:
			_quad(
				a + prev * (shift - width / 2),
				b + next * (shift - width / 2),
				b + next * (shift + width / 2),
				a + prev * (shift + width / 2),
				col
			)
		prev = next


func _wall(r: Dictionary, offset: float, bottom: float, top: float, col: Color, mask: Dictionary = {}) -> void:
	var line: PackedVector3Array = r.line
	for i in range(1, line.size()):
		if not mask.is_empty() and not mask.has(i):
			continue
		var a := line[i - 1] + _side(line, i - 1) * offset
		var b := line[i] + _side(line, i) * offset
		_quad(a + Vector3.UP * bottom, b + Vector3.UP * bottom, b + Vector3.UP * top, a + Vector3.UP * top, col)


func _build(r: Dictionary) -> void:
	var opts: Dictionary = r.options
	var line: PackedVector3Array = r.line
	var edge: float = r.width / 2
	_ribbon(r, 0, r.width, 0, ASPHALT)
	if opts.median:
		_ribbon(r, 0, 0.85, 0.08, Color("8da266"))
	elif int(opts.kind) != 2:
		_ribbon(r, 0, 0.14, 0.035, GOLD)
	for side in [-1.0, 1.0]:
		var margin := edge
		if opts.parking:
			margin -= 2.2
			_ribbon(r, (margin + 1.1) * side, 2.2, 0.025, Color("59616a"))
			_ribbon(r, margin * side, 0.1, 0.04, Color.WHITE, true)
			for i in range(0, line.size(), 4):
				var dir := _side(line, i)
				var a: Vector3 = line[i] + dir * side * margin + Vector3.UP * 0.045
				var b: Vector3 = a + dir * side * 2.2
				var t := dir.cross(Vector3.UP) * 0.13
				_quad(a, b, b + t, a + t, Color.WHITE)
		if opts.bike:
			margin -= 1.5
			_ribbon(r, side * (margin + 0.75), 1.5, 0.04, Color("47a49a"))
		_ribbon(r, side * (margin - 0.25), 0.1, 0.055, Color.WHITE)
		if int(opts.kind) == 1:
			_ribbon(r, side * 3.5, 0.12, 0.045, Color.WHITE, true)
		if opts.walks:
			_ribbon(r, side * (edge + 0.9), 1.8, 0.18, CONCRETE)
			_wall(r, edge * side, 0, 0.18, CONCRETE)
			_ribbon(r,side*(edge+0.095),0.19,0.193,Color("e3dbcb"))
			for i in range(1,line.size()-1):
				var normal:=_side(line,i)
				var seam:=normal.cross(Vector3.UP)*0.024
				var start:Vector3=line[i]+normal*side*(edge+0.2)+Vector3.UP*0.19
				var end:Vector3=start+normal*side*1.56
				_quad(start,start+seam,end+seam,end,Color("98958c"))
		var outside: float = side * (edge + (1.8 if opts.walks else 0.0))
		_wall(r, outside, -0.5, 0.19, CONCRETE)
		if not r.wet.is_empty():
			_wall(r, outside, -0.6, 0.85, Color("77818a"), r.wet)
		if not r.bore.is_empty():
			_wall(r, outside, -0.4, 4.6, Color("73777c"), r.bore)
		for i in range(1, line.size()):
			var a := line[i - 1] + _side(line, i - 1) * float(side) * outside
			var b := line[i] + _side(line, i) * float(side) * outside
			if r.bore.has(i) or r.wet.has(i):
				continue
			var a2: Vector3 = a + _side(line, i - 1) * side * 1.25
			var b2: Vector3 = b + _side(line, i) * side * 1.25
			a2.y = w.terrain.height_at(Vector2(a2.x, a2.z)) - 0.07
			b2.y = w.terrain.height_at(Vector2(b2.x, b2.z)) - 0.07
			_quad(a, b, b2, a2, Color("858778"))
	for i in line.size():
		var v := line[i]
		var d := _side(line, i) * (edge + 2)
		if r.wet.has(i):
			bridge_count += 1
			if i % 8 == 0:
				var base := Vector3(v.x, w.water.bed_y(Vector2(v.x, v.z)) - 1, v.z)
				for axis in [Vector3.RIGHT, Vector3.BACK]:
					_quad(v - axis, v + axis, base + axis, base - axis, CONCRETE)
		if r.bore.has(i) and i > 0:
			tunnel_count += 1
			var prev := line[i - 1] + Vector3.UP * 4.5
			var top := v + Vector3.UP * 4.5
			_quad(prev - d, prev + d, top + d, top - d, Color("575c62"))
		elif not w.terrain.flat and i > 0 and not r.wet.has(i):
			_cut(line[i - 1], v, edge + (1.8 if opts.walks else 0.0))


func _cut(a: Vector3, b: Vector3, half: float) -> void:
	var scale_px := 1024.0 / w.terrain.span
	var p := Vector2(a.x, a.z) * scale_px + Vector2.ONE * 512
	var q := Vector2(b.x, b.z) * scale_px + Vector2.ONE * 512
	var delta := q - p
	if delta.length_squared() < 0.00001:
		return
	var radius := half * scale_px
	var box := Rect2(p, q - p).abs().grow(radius + 1)
	for y in range(maxi(0, floori(box.position.y)), mini(1024, ceili(box.end.y))):
		for x in range(maxi(0, floori(box.position.x)), mini(1024, ceili(box.end.x))):
			var offset := Vector2(x + 0.5, y + 0.5) - p
			var t := offset.dot(delta) / delta.length_squared()
			if t < 0 or t > 1 or (offset - delta * t).length() > radius:
				continue
			var wp := (p + offset - Vector2.ONE * 512) / scale_px
			if w.terrain.height_at(wp) > lerpf(a.y, b.y, t) - 0.25:
				cutting.set_pixel(x, y, Color.WHITE)


func _junction(point: Vector3, radius: float) -> void:
	for j in junctions:
		if j.distance_to(point) < radius:
			return
	junctions.append(point)
	var c := point + Vector3.UP * 0.22
	for i in 24:
		var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * i / 24) * radius
		var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (i + 1) / 24) * radius
		builder.set_color(ASPHALT)
		for v in [c, c + b, c + a]:
			builder.add_vertex(v)


const Survey=preload("res://scripts/world/avenue_signature.gd")
const STOCK="res://data/locations/Avenues.glb"
var stock_mesh:Mesh

func stock_surface()->Mesh:
	if not w.city.get("avalon",false) or w.water.has_base or OS.get_cmdline_user_args().has("--survey-roads"):return null
	if survey_key()!=Survey.KEY or not ResourceLoader.exists(STOCK):return null
	if not stock_mesh:
		var scene=load(STOCK).instantiate()
		var part=scene.find_child("Avenues",true,false)
		if part is MeshInstance3D:stock_mesh=part.mesh
		scene.free()
	return stock_mesh

func survey_key()->String:
	var tiles=PackedStringArray()
	for o in w.objects.values():
		if o.layer=="road":tiles.append(str(_snap_tile(o)))
	tiles.sort()
	var hash_state=HashingContext.new()
	hash_state.start(HashingContext.HASH_SHA256)
	hash_state.update(JSON.stringify([paths(),tiles,w.water.level(),w.terrain.span], "",true,true).to_utf8_buffer())
	hash_state.update(w.water.mask.get_data())
	return hash_state.finish().hex_encode()

func rebuild() -> void:
	dirty = false
	version += 1
	routes.clear()
	junctions.clear()
	bridge_count = 0
	tunnel_count = 0
	cutting.fill(Color.BLACK)
	for opts in paths():
		var r := sample(opts)
		if r.line.size() < 2:
			continue
		routes.append(r)
	var grid=w.city.get("grid_junctions",false) and w.terrain.flat and not routes.is_empty()
	var fixed=stock_surface() if grid else null
	if not fixed:_start_mesh()
	if grid:
		preload("res://scripts/world/street_junctions.gd").new().build(self,fixed==null)
		if fixed:bridge_count=Survey.BRIDGES
	else:
		_build_freeform()
	deck_index.rebuild(routes)
	surface.mesh = fixed if fixed else (_mesh() if not routes.is_empty() else null)
	if not cut_texture:
		cut_texture = ImageTexture.create_from_image(cutting)
	else:
		cut_texture.update(cutting)
	w.grid_view._ground_mat.set_shader_parameter("road_cuts", cut_texture)
	network_changed.emit()


func _build_freeform():
	for r in routes:
		_build(r)
		if r.options.get("bulb",false):
			_junction(r.line[-1],8.0)
	var buckets := {}
	for i in routes.size():
		var route: Dictionary = routes[i]
		for a in route.line:
			var cell := Vector2i((Vector2(a.x, a.z) / 6).floor())
			for dx in range(-1, 2):
				for dz in range(-1, 2):
					for pair in buckets.get(cell + Vector2i(dx, dz), []):
						if pair[0] != i and a.distance_to(pair[1]) < 2.4:
							_junction((a + pair[1]) * 0.5, maxf(route.width, routes[pair[0]].width) * 0.68)
			if not buckets.has(cell):
				buckets[cell] = []
			buckets[cell].append([i, a])
			for o in w.query_aabb(AABB(a - Vector3(1.8, 1, 1.8), Vector3(3.6, 2, 3.6))):
				if o.layer == "road" and (_snap_tile(o).distance_to(Vector2(a.x, a.z)) < 2.8):
					_junction(a, route.width * 0.68)
	for center in junctions:
		for r in routes:
			if not r.options.walks:
				continue
			var best := 9.0
			var index := -1
			for i in r.line.size():
				var dist:float=center.distance_squared_to(r.line[i])
				if dist<best:
					best=dist
					index=i
			if index<0:
				continue
			var right:=_side(r.line,index)
			var dir:=right.cross(Vector3.UP)
			for signum in [-1,1]:
				if index+signum*4<0 or index+signum*4>=r.line.size():
					continue
				var at:Vector3=r.line[index+signum*3]+Vector3.UP*0.25
				for stripe in range(-4,5):
					var p:=at+right*(stripe*0.72-0.2)
					_quad(p,p+dir*1.6,p+dir*1.6+right*0.4,p+right*0.4,Color("fff4db"))
				if r.width>=10:
					var edge:Vector3=at+right*signum*2.55+dir*signum*2
					for dash in 3:
						var p:Vector3=edge+dir*signum*dash*3
						_quad(p,p+dir*1.4,p+dir*1.4+right*0.15,p+right*0.15,Color.WHITE)


func _snap_tile(o: PlacedObject) -> Vector2:
	if o.extra.get("road_kit", "") == "lpr_highway24" and o.extra.has("road_tile"):
		var at: Array = o.extra.road_tile
		return RoadKits.cell_center(Vector2i(at[0], at[1]), 24, w.grid_origin)
	return Vector2(o.position.x, o.position.z)


func height_at(p: Vector2) -> Variant:
	return deck_index.height_at(p)
