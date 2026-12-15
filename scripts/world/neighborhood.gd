extends Node
## Plan against the existing streets. The preview and the undo step share the same records.
const STYLES := ["Suburban", "Downtown", "Commercial", "Industrial", "Coastal", "Rural"]
const PROFILES := [
	"suburban|family house|roof house|townhouse|bungalow|villa",
	"skyscraper|apartment|office building|office tower|high rise",
	"restaurant|shop|store(?!y)|bakery|supermarket|diner|cafe|burger|market building",
	"warehouse|factory|industrial building|hangar",
	"beach house|beach hut|bungalow|villa|wooden cabin|roof house",
	"barn|farmhouse|farm house|windmill|wooden cabin|country house"
]
const DETAILS := {
	"car": "sedan|hatchback|compact car",
	"garbage": "garbage truck",
	"van": "delivery van",
	"truck": "box truck|cargo truck|delivery truck|delivery van",
	"bus": "city bus",
	"tractor": "tractor",
	"tree": "oak tree|pine tree|round tree|maple tree|green tree|birch tree",
	"palm": "palm tree",
	"sign": "shop sign|store sign|advertising board|billboard",
	"container": "shipping container|cargo container",
	"boat": "sailboat|rowboat|motorboat|speedboat|fishing boat",
	"lamp": "street lamp|streetlight|street light",
	"bench": "park bench|wooden bench"
}
var editor: WorldEditor
var style := 0
var main_street := true
var density := 90.0
var variety := 100.0
var setback := 2.0
var greenery := 70.0
var seed_value := 42
var stroking := false
var start: Vector2
var area: Rect2
var lots := []
var pending := []
var pools := {}
var rng := RandomNumberGenerator.new()
var world: BuilderWorld
var origin: Vector2
var outward: Vector2
var along: Vector2
var lot_id := ""
var replacing := {}
var rotation_y := 0.0


func _ready() -> void:
	world = editor.world
	Catalog.catalog_changed.connect(func(): pools.clear())
	Catalog.asset_changed.connect(func(_id): pools.clear())


func build_pools() -> void:
	if not pools.is_empty():
		return
	var rules := {}
	for key in STYLES + DETAILS.keys():
		rules[key] = RegEx.create_from_string(PROFILES[STYLES.find(key)] if STYLES.has(key) else DETAILS[key])
		pools[key] = []
	var exclude := (
		RegEx
		. create_from_string(
			"ruin|broken|wreck|damaged|destroy|abandoned|collapsed|burnt|debris|trunk|dead |part |crash|sign post|snowy|fallen|frame|sci-fi|ruined"
		)
	)
	var ids := Catalog.assets.keys()
	ids.sort()
	for id in ids:
		var e := Catalog.get_asset(id)
		var label := String(e.name).to_lower()
		if e.get("unavailable", false) or exclude.search(label) or e.get("kind") == "prefab":
			continue
		var size := WBUtil.arr_to_vec3(e.size)
		if size.x <= 0.01 or size.y <= 0.01 or size.z <= 0.01:
			continue
		for role in STYLES if e.layer == "structure" else DETAILS.keys():
			if rules[role].search(label):
				if e.layer == "structure" and (minf(size.x, size.z) < size.y * 0.08 or size.y < 0.2 * size.x):
					continue
				pools[role].append(e)


func _point(p: Vector2) -> Variant:
	var hit := PlacementTool.cursor_point(world, editor.rig, p, "ground")
	if hit.is_empty():
		return null
	var v: Vector3 = hit.point
	return Vector2(v.x, v.z)


func begin(p: Vector2) -> void:
	var hit: Variant = _point(p)
	if hit == null:
		return
	start = hit
	stroking = true
	update(p)


func update(p: Vector2) -> void:
	if not stroking:
		return
	var hit: Variant = _point(p)
	if hit != null:
		plan(Rect2(start, hit - start).abs().grow(1.0))


func cancel() -> void:
	stroking = false
	pending.clear()
	lots.clear()


func finish() -> String:
	if not stroking:
		return ""
	var n := lots.size()
	if n:
		assign_ids()
		editor.history.commit("Build %s neighborhood" % STYLES[style], [], pending)
	cancel()
	if n:
		return "%d lots built. Select any object to edit it." % n
	return "No free lots. Drag along a street or across a block and check the building library."


func _pick(role: String) -> Dictionary:
	var pool: Array = pools[role]
	if pool.is_empty():
		return {}
	var count := maxi(1, ceili(pool.size() * variety / 100.0))
	return pool[(rng.randi_range(0, count - 1) + seed_value) % pool.size()]


func _box(p: Vector2, size: Vector2) -> Rect2:
	return Rect2(p - size * 0.5, size)


func _near(rect: Rect2) -> Array:
	return world.query_aabb(
		AABB(Vector3(rect.position.x, -10000, rect.position.y), Vector3(rect.size.x, 20000, rect.size.y))
	)


func _free(rect: Rect2) -> bool:
	if not world.world_rect().encloses(rect):
		return false
	for other in lots:
		if rect.intersects(other):
			return false
	for o in _near(rect.grow(40)):
		if replacing.has(o.uid):
			continue
		if o.extra.has("parcel"):
			var bounds: Array = o.extra.parcel
			var local := AABB(Vector3(bounds[0], 0, bounds[1]), Vector3(bounds[2], 1, bounds[3]))
			var reserved: AABB = o.transform * local
			if rect.intersects(
				Rect2(reserved.position.x, reserved.position.z, reserved.size.x, reserved.size.z).grow(-0.005)
			):
				return false
		var a: AABB = o.world_aabb()
		if rect.intersects(Rect2(a.position.x, a.position.z, a.size.x, a.size.z)):
			return false
	for v in [
		rect.position,
		rect.end,
		rect.get_center(),
		Vector2(rect.end.x, rect.position.y),
		Vector2(rect.position.x, rect.end.y)
	]:
		if world.water.is_water(v, 0.05):
			return false
	return true


func plan(rect: Rect2) -> void:
	build_pools()
	area = rect
	lots.clear()
	pending.clear()
	for route in editor.avenues.routes:
		if int(route.options.kind) != 0:
			continue
		var line: PackedVector3Array = route.line
		var last_point := Vector2.INF
		for i in line.size():
			if route.wet.has(i) or route.bore.has(i):
				continue
			var c := Vector2(line[i].x, line[i].z)
			if not area.grow(25).has_point(c) or c.distance_to(last_point) < 9:
				continue
			last_point = c
			var side := editor.avenues._side(line, i)
			for sign_dir in [1.0, -1.0]:
				outward = Vector2(side.x, side.z) * sign_dir
				along = Vector2(outward.y, -outward.x)
				origin = c + outward * (route.width * 0.5 + (2.3 if route.options.walks else 0.75))
				if not area.has_point(c) and not area.has_point(origin + outward * 8):
					continue
				rng.seed = hash([seed_value, c, outward, style])
				if rng.randf() * 100 >= density:
					continue
				rotation_y = rad_to_deg(atan2(-outward.x, -outward.y))
				_plan_lot()
				if lots.size() >= 300:
					return
	var streets := {}
	for o in _near(area.grow(26)):
		if o.layer != "road":
			continue
		var a: AABB = o.world_aabb()
		var c := Vector2(a.get_center().x, a.get_center().z).snapped(Vector2.ONE * 0.1)
		var extent := Vector2(a.size.x, a.size.z)
		if extent.x <= 26 and extent.y <= 26:
			streets[c] = extent
	var keys := streets.keys()
	keys.sort()
	for c in keys:
		var extent: Vector2 = streets[c]
		for normal in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
			outward = normal
			along = Vector2(normal.y, -normal.x)
			origin = c + normal * (absf(extent.dot(normal)) * 0.5 + 0.2)
			if not area.has_point(c) and not area.has_point(origin + normal * 8):
				continue
			# Use only the long sides when a neighboring street tile establishes direction.
			var step := absf(extent.dot(normal))
			if (
				streets.has((c + normal * step).snapped(Vector2.ONE * 0.1))
				or streets.has((c - normal * step).snapped(Vector2.ONE * 0.1))
			):
				continue
			rng.seed = hash([seed_value, c, normal, style])
			if rng.randf() * 100 >= density:
				continue
			rotation_y = rad_to_deg(atan2(-normal.x, -normal.y))
			_plan_lot(absf(extent.dot(along)))
			if lots.size() >= 300:
				return


func _plan_lot(tile_width := 0.0) -> void:
	var b := _pick(STYLES[style])
	if style in [3, 5] and hash([origin, seed_value]) % 3 != 0:
		var preferred := "barn" if style == 5 else "warehouse"
		for candidate in pools[STYLES[style]]:
			if preferred in String(candidate.name).to_lower():
				b = candidate
				break
	if b.is_empty():
		return
	var target := float([11, 17, 13, 21, 9, 13][style])
	var raw := WBUtil.arr_to_vec3(b.size)
	var s := target / maxf(raw.x, raw.z) * rng.randf_range(0.85, 1.05)
	var size := raw * s
	var side := float([4, 1, 2, 6, 3, 6][style])
	var front := setback + float([1, 1, 6, 3, 2, 3][style])
	var width := size.x + side + 2
	# A shop occupies one frontage, independent of the source pack's scale.
	var connected := main_street and style in [1, 2] and (tile_width == 0 or tile_width >= 9)
	if connected:
		width = tile_width if tile_width > 0 else 10.0
		side = 0
		front = setback + (4.3 if style == 2 else 1.8)
		s = minf((width - 0.55) / raw.x, 16.0 / raw.z)
		size = raw * s
	var depth := front + size.z + float([3, 1, 2, 4, 3, 9][style])
	var rect := _box(origin + outward * depth * 0.5, along.abs() * width + outward.abs() * depth)
	for route in editor.avenues.routes:
		for v in route.line:
			var offset := Vector2(v.x, v.z) - origin
			var x := absf(offset.dot(along))
			var z := offset.dot(outward)
			if Vector2(maxf(x - width * 0.5, 0), maxf(-z, maxf(z - depth, 0))).length() < route.width * 0.5:
				return
	if not _free(rect):
		return
	lots.append(rect)
	lot_id = "%s/%s/%s" % [STYLES[style], origin, outward]
	_add(b, -side * 0.5, front + size.z * 0.5, Vector3.ONE * s)
	var lane := (width - side) * 0.5 - 0.8
	# Parcel corners in building-local space keep the reservation attached when moving.
	pending.back()["parcel"] = [
		(-width - side) * 0.5 / s, (front + size.z * 0.5 - depth) / s, width / s, depth / s
	]
	if connected:
		_shopping_front(width, front)
		return
	match style:
		0:
			_slab("Lawn", 0, depth * 0.5, width - 0.04, depth - 0.04, 0.025)
			_slab("Driveway", lane, depth * 0.4, 3.2, depth * 0.8)
			_detail("car", lane, depth * 0.44, 4.3, 0.06)
			_slab("Fence", 0, depth - 0.2, width - 0.4, 0.12, 1.1)
			_slab("Fence", -width * 0.5 + 0.2, depth * 0.59, 0.12, depth * 0.8, 1.1)
			_slab("Sidewalk",0,0.52,width,1.04,0.08)
			var back := depth-1.58
			match hash(lot_id)%3:
				0:
					_slab("Stone",0,back,5.6,2.45,0.095)
					_slab("Pool",0,back,5.3,2.1,0.025,0.096)
				1:
					_slab("Shed",0,back,2.55,1.8,2.1)
					_slab("Roof",0,back,2.85,2.1,0.21,2.1)
				_:
					for i in 3:
						_slab("Field",i*1.6-1.6,back,1.25,2,0.14)
						_slab("Plant",i*1.6-1.6,back,0.86,1.7,0.48,0.14)
			_slab("Post", lane - 1.9, 0.7, 0.14, 0.14, 0.92)
			_slab("Letterbox", lane - 1.9, 0.7, 0.36, 0.55, 0.28, 0.92)
		1:
			_slab("Sidewalk", 0, front * 0.5, width, front)
			_detail("lamp", lane, 0.6, 4.5, 0.06)
			_detail("bench", 0, front * 0.5, 2.0, 0.06)
		2:
			_slab("Parking", 0, 2.8, width, 5.6)
			for i in range(floori((width - 2) / 3)):
				var x := -width * 0.5 + 0.5 + 3 * i
				_slab("Stripe", x, 2.8, 0.1, 5.4, 0.015, 0.06)
				if rng.randf() < 0.65:
					_detail("car", x + 1.5, 2.8, 4.3, 0.06)
			_detail("sign", lane, front - 0.5, 2.2)
		3:
			_detail("truck", lane, 5, 7)
			_detail("container", lane, depth - 4, 5.5)
			_slab("Fence", 0, depth - 0.12, width - 0.3, 0.16, 1.75)
			_slab("Fence", -width * 0.5 + 0.1, depth * 0.5, 0.14, depth - 0.3, 1.75)
		4:
			_detail("palm", lane, depth * 0.45, 5)
			_slab("Dock",0,depth-1.15,width,2.25,0.12)
			_slab("Sidewalk",0,0.8,width,1.6,0.12)
			_dock(depth)
		5:
			_slab("Access road", lane, (depth - 7.5) * 0.5, 3.8, depth - 7.5, 0.07)
			_detail("tractor", lane, 4, 3.6, 0.07)
			_slab("Field", 0, depth - 4, width - 1, 7)
			for i in 6:
				_slab("Crops", 0, depth - 6.6 + i, width - 2, 0.45, 0.42, 0.06)
	if rng.randf() * 100 < greenery:
		_detail(
			"palm" if style == 4 else "tree",
			-width * 0.5 + 1.4,
			minf(front * 0.5, 2.2) if style != 2 else front - 1.2,
			clampf(front * 1.25, 2.2, 5.5)
		)


func _shopping_front(width: float, front: float) -> void:
	var curb := 2.6 if style == 2 else 0.0
	_slab("Sidewalk", 0, (curb + front) * 0.5, width, front - curb, 0.15)
	if curb > 0:
		_slab("Parking", 0, curb * 0.5, width, curb, 0.08)
		var bays := maxi(1, floori(width / 5.8))
		var span := width / bays
		for i in bays:
			var x := -width * 0.5 + span * i
			_slab("Stripe", x + 0.06, curb * 0.5, 0.1, curb - 0.3, 0.015, 0.08)
			if rng.randf() < 0.68:
				var car := _pick("car")
				if not car.is_empty():
					var box := WBUtil.arr_to_vec3(car.size)
					_add(car, x + span * 0.5, curb * 0.5, Vector3.ONE * 4.25 / maxf(box.x, box.z), 90 if box.z > box.x else 0, 0.09)
	if style==2:
		for i in 5:
			_slab("Canvas" if i%2==0 else "Stone",(i-2)*0.98,front-0.7,0.98,1.48,0.18,3.0)
		_slab("Display",width*0.32,front-0.46,1.3,0.8,0.9,0.15)
		for side in [-1,1]:
			var pot:=float(side)*(width*0.5-0.55)
			_slab("Shed",pot,front-0.56,0.54,0.54,0.6,0.15)
			_slab("Plant",pot,front-0.56,0.68,0.66,0.44,0.75)
			_slab("Petals",pot,front-0.56,0.48,0.5,0.16,1.19)
	var edge := width * 0.5 - 1.2
	if rng.randf() * 100 < greenery:
		_slab("Lawn", -edge, curb + 0.85, 1.45, 1.45, 0.04, 0.15)
		_detail("tree", -edge, curb + 0.85, 4.6, 0.19)
	_detail("lamp", edge, curb + 0.55, 4.25, 0.15)
	if front - curb > 2.4:
		_detail("bench", edge - 2, curb + 0.72, 1.9, 0.15)


func _dock(depth: float) -> void:
	var length := 5.0
	while length < 31 and not world.water.is_water(origin + outward * (depth + length), 0.4):
		length += 1
	length += 3
	var end := origin + outward * (depth + length)
	if length > 33 or not world.water.is_water(end, 0.2) or not _free_dock(end):
		return
	if rng.randf() > 0.56:
		return
	var surface := world.water.level_at(end)
	var dock_y := maxf(surface + 0.45, world.ground_y(origin + outward * depth) + 0.07)
	for i in ceili(length / 3.0):
		var step := length / ceili(length / 3.0)
		var z := depth + (i + 0.5) * step
		var lift := dock_y - world.ground_y(origin + outward * z)
		_slab("Dock", 0, z, 2.3, step - 0.04, 0.18, lift)
		for side in [-1.0, 1.0]:
			_slab("Post", side, z, 0.16, 0.16, 2.9, lift - 2.4)
	var boat := _pick("boat")
	if not boat.is_empty():
		var size := WBUtil.arr_to_vec3(boat.size)
		var p := end + along * 3
		if world.water.is_water(p, 0.3):
			_add(
				boat,
				3,
				depth + length,
				Vector3.ONE * 4 / maxf(size.x, size.z),
				0,
				world.water.level_at(p) - world.ground_y(p) - 0.15
			)


func _free_dock(end: Vector2) -> bool:
	var rect := _box(end - outward * 2, Vector2(10, 10))
	if not world.world_rect().encloses(rect) or not _near(rect).is_empty():
		return false
	for rec in pending:
		if rec.asset.id == "@site/Dock" and rect.has_point(Vector2(rec.position[0], rec.position[2])):
			return false
	return true


func _detail(role: String, x: float, z: float, length: float, lift := 0.0) -> void:
	var e := _pick(role)
	if e.is_empty():
		return
	var size := WBUtil.arr_to_vec3(e.size)
	var turn := 90.0 if size.x > size.z and role in ["truck", "car", "tractor", "container"] else 0.0
	_add(e, x, z, Vector3.ONE * length / size[size.max_axis_index()], turn, lift)


func _slab(label: String, x: float, z: float, w: float, d: float, h := 0.06, lift := 0.0) -> void:
	_add(Catalog.get_asset("@site/" + label), x, z, Vector3(w, h, d), 0, lift)


func _add(e: Dictionary, x: float, z: float, scale3: Vector3, turn := 0.0, lift := 0.0) -> void:
	var p := origin + along * x + outward * z
	var footprint := WBUtil.arr_to_vec3(e.size) * scale3
	var rect := _box(p, along.abs() * footprint.x + outward.abs() * footprint.z)
	var y := world.support_y(rect, e.layer) if e.layer == "structure" else world.ground_y(p)
	pending.append(
		{
			"asset": {"id": e.id},
			"position": [p.x, y + lift, p.y],
			"rotation_deg": [0, rotation_y + turn, 0],
			"scale": WBUtil.vec3_to_arr(scale3),
			"layer": e.layer,
			"district": STYLES[style],
			"lot": lot_id
		}
	)

# Recover the curb from the saved local parcel so moved and rotated lots
# can be redeveloped even in worlds saved before this tool existed.
func rebuild_selected() -> String:
	cancel()
	build_pools()
	var targets := {}
	for uid in editor.selection.selected:
		var item := world.get_object(uid)
		if item and item.extra.has("lot"):
			targets[item.extra.lot] = []
	for item in world.objects.values():
		var key = item.extra.get("lot")
		if targets.has(key):
			targets[key].append(item.uid)
	var old := []
	for ids in targets.values():
		if not ids.all(editor.selection.editable):
			continue
		var buildings: Array = ids.filter(func(uid): return world.get_object(uid).extra.has("parcel"))
		if buildings.size() != 1:
			continue
		var house := world.get_object(buildings[0])
		var p: Array = house.extra.parcel
		var edge := house.transform * Vector3(p[0] + p[2] * 0.5, 0, p[1] + p[3])
		origin = Vector2(edge.x, edge.z)
		rotation_y = house.rotation_degrees.y
		outward = Vector2(-house.basis.z.x, -house.basis.z.z).normalized()
		along = Vector2(outward.y, -outward.x)
		var start := pending.size()
		for id in ids:
			replacing[id] = true
		rng.seed = hash([seed_value, origin, style])
		_plan_lot(clampf(p[2] * house.scale.x, 9.0, 18.0))
		replacing.clear()
		if pending.size() == start:
			continue
		if house.extra.has("use"):
			pending[start].use = house.extra.use
			preload("res://scripts/world/civic.gd").fit(pending[start], house.extra.use)
		old.append_array(world.get_records(ids))
	if old.is_empty():
		return "Select an unlocked lot and choose a style that fits."
	assign_ids()
	var total := lots.size()
	var uids := pending.map(func(r): return r.uid)
	editor.selection.clear()
	editor.history.commit("Rebuild lots", old, pending)
	editor.selection.set_selection(uids)
	cancel()
	return "Rebuilt %d of %d lots. Ctrl+Z to undo." % [total, targets.size()]


func assign_ids() -> void:
	var ids := {}
	for record in pending:
		record.uid = world.new_uid()
		if not ids.has(record.lot):
			ids[record.lot] = record.uid
		record.lot = ids[record.lot]
