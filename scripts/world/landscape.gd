extends Node
## Hand-painted cover uses a separate world-space texture, so changing a global
## ground texture or expanding the map leaves brush strokes in place.
const SIZE := 512
const COVER := {"Grass": "7faa52", "Sand": "e4c98c", "Rock": "87868a", "Dirt": "996b4b", "Snow": "edf6fc"}
const MODES := ["Grass", "Sand", "Rock", "Dirt", "Snow", "Downhill river", "Forest"]
var editor: WorldEditor
var world: BuilderWorld
var canvas := Image.create(SIZE, SIZE, false, Image.FORMAT_RGBA8)
var texture: ImageTexture
var span := 0.0
var mode := 0
var radius := 12.0
var stroking := false
var erase := false
var last: Vector2
var snapshot: Image
var dirty := Rect2i()
var forest_seed := 72
var trace := PackedVector2Array()


func _ready() -> void:
	world = editor.world
	reset()
	world.settings_changed.connect(_resize)


func _resize() -> void:
	var next := world.terrain.span
	if is_equal_approx(next, span):
		return
	var w := maxi(1, roundi(SIZE * minf(next / span, 1.0)))
	var old := canvas.get_region(Rect2i((SIZE - w) >> 1, (SIZE - w) >> 1, w, w))
	var dst := maxi(1, roundi(SIZE * minf(span / next, 1.0)))
	old.resize(dst, dst)
	canvas.fill(Color.TRANSPARENT)
	canvas.blit_rect(old, Rect2i(0, 0, dst, dst), Vector2i((SIZE - dst) >> 1, (SIZE - dst) >> 1))
	span = next
	_sync()


func reset(encoded: String = "") -> void:
	span = world.terrain.span
	canvas.fill(Color.TRANSPARENT)
	if not encoded.is_empty():
		var img := Image.new()
		if (
			img.load_png_from_buffer(Marshalls.base64_to_raw(encoded)) == OK
			and img.get_size() == canvas.get_size()
		):
			img.convert(Image.FORMAT_RGBA8)
			canvas = img
	_sync()


func _sync() -> void:
	if not texture:
		texture = ImageTexture.create_from_image(canvas)
	else:
		texture.update(canvas)
	var mat := world.grid_view._ground_mat
	mat.set_shader_parameter("cover", texture)
	mat.set_shader_parameter("cover_span", span)
	world.cover_png = (
		""
		if canvas.get_used_rect().size == Vector2i.ZERO
		else Marshalls.raw_to_base64(canvas.save_png_to_buffer())
	)


func point(screen: Vector2) -> Variant:
	var hit := PlacementTool.cursor_point(world, editor.rig, screen, "ground")
	if hit.is_empty():
		return null
	return Vector2(hit.point.x, hit.point.z)


func begin(screen: Vector2, ctrl: bool) -> void:
	var p: Variant = point(screen)
	if p == null:
		return
	if mode == 5:
		river(p)
		return
	if mode == 6:
		forest(p, radius, forest_seed)
		return
	stroking = true
	erase = ctrl
	snapshot = canvas.duplicate()
	dirty = Rect2i()
	last = p
	update(screen)


func update(screen: Vector2) -> void:
	if not stroking:
		return
	var p: Variant = point(screen)
	if p == null:
		return
	var steps := clampi(ceili(last.distance_to(p) / radius * 3), 1, 500)
	for i in steps:
		dab(last.lerp(p, (i + 1.0) / steps))
	last = p
	texture.update(canvas)


func dab(p: Vector2) -> void:
	var center := (p / span + Vector2.ONE * 0.5) * SIZE
	var r := maxf(radius * SIZE / span, 1.0)
	var box := Rect2i(Vector2i((center - Vector2.ONE * r).floor()), Vector2i.ONE * ceili(r * 2 + 2)).intersection(
		Rect2i(0, 0, SIZE, SIZE)
	)
	if not box.has_area():
		return
	dirty = box if not dirty.has_area() else dirty.merge(box)
	var ink := Color.TRANSPARENT if erase else Color(COVER[MODES[mode]])
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			var dist := center.distance_to(Vector2(x + 0.5, y + 0.5))
			if dist < r:
				canvas.set_pixel(x, y, canvas.get_pixel(x, y).lerp(ink, 1.0 - smoothstep(0.72, 1.0, dist / r)))


func _apply_patch(img: Image, at: Vector2i) -> void:
	canvas.blit_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), at)
	_sync()


func finish() -> String:
	if not stroking:
		return ""
	stroking = false
	if dirty.has_area():
		editor.history.commit_custom(
			"Paint terrain",
			[_apply_patch.bind(canvas.get_region(dirty), dirty.position)],
			[_apply_patch.bind(snapshot.get_region(dirty), dirty.position)]
		)
	snapshot = null
	return "Ground cover updated."


func cancel() -> void:
	if stroking:
		canvas = snapshot
		snapshot = null
		stroking = false
		_sync()


func river(source: Vector2) -> void:
	var t := world.terrain
	var w := world.water
	var rect := world.world_rect()
	var step := maxf(t.cell_size(), radius * 0.45)
	var p := source
	trace.clear()
	for i in 1200:
		if w.has_water_cell(p):
			break
		trace.append(p)
		var best := t.height_at(p) - 0.002
		var next := p
		for j in 24:
			var q := p + Vector2.RIGHT.rotated(j * TAU / 24) * step
			if not rect.has_point(q):
				continue
			var h := t.height_at(q)
			if h < best:
				best = h
				next = q
		if next == p:
			break
		p = next
	if trace.size() < 2:
		editor.message.emit("Start on a hillside with lower ground nearby.", "warn")
		return
	var old_mask := w.mask.duplicate() as Image
	var old_base := w.base.duplicate()
	var cells := Rect2i()
	var area := Rect2(source, Vector2.ZERO)
	for q in trace:
		var region := w.paint(q, radius, true, rect, t.height_at)
		cells = cells.merge(region) if cells.has_area() else region
		area = area.expand(q)
	editor.commit_water_region(
		"Downhill river", WaterMap.region_of(old_mask, old_base, cells), w.region(cells), area.grow(radius)
	)
	editor.message.emit("River traced %.0f m downhill." % ((trace.size() - 1) * step), "info")


func forest(center: Vector2, rad: float, seed_value: int) -> void:
	editor.district.build_pools()
	var trees: Array = editor.district.pools.tree.filter(
		func(e):
			return not (
				"snow" in String(e.name).to_lower()
				or "fallen" in String(e.name).to_lower()
				or "orange" in String(e.name).to_lower()
			)
	)
	if trees.is_empty():
		editor.message.emit("No tree models available.", "warn")
		return
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value
	var recs: Array = []
	var step := maxf(6, rad / 30)
	var cells := ceili(rad / step)
	for i in range(-cells, cells + 1):
		for j in range(-cells, cells + 1):
			var p := center + (Vector2(i, j) + Vector2(rng.randf(), rng.randf()) * 0.45) * step
			if p.distance_to(center) > rad or not world.world_rect().grow(-4).has_point(p):
				continue
			var h := world.terrain.height_at(p)
			if world.water.has_water_cell(p) or world.terrain.normal_at(p).y < 0.78:
				continue
			var moisture := 0.0
			for n in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				if world.water.has_water_cell(p + n * 10):
					moisture += 0.16
			var chance := clampf(0.68 + moisture - h / 100, 0, 0.95)
			if rng.randf() > chance:
				continue
			if not world.query_aabb(AABB(Vector3(p.x - 3, -500, p.y - 3), Vector3(6, 1000, 6))).is_empty():
				continue
			var e: Dictionary = trees[rng.randi() % trees.size()]
			var size := WBUtil.arr_to_vec3(e.size)
			var s := minf(rng.randf_range(4, 9) / size.y, step * 0.62 / maxf(size.x, size.z))
			recs.append(
				{
					"uid": world.new_uid(),
					"asset": {"id": e.id},
					"position": [p.x, world.ground_y(p), p.y],
					"scale": [s, s, s],
					"rotation_deg": [0, rng.randf() * 360, 0],
					"layer": "nature"
				}
			)
	editor.history.commit("Plant forest", [], recs)
	editor.message.emit("Planted %d trees." % recs.size(), "info")


func _restore(state: Dictionary) -> void:
	world.terrain.data = state.heights.duplicate()
	world.terrain.rebuild()
	world.water.restore(state.mask.duplicate(), state.base.duplicate())
	reset(state.cover)


func _state() -> Dictionary:
	return {
		"heights": world.terrain.data.duplicate(),
		"mask": world.water.mask.duplicate(),
		"base": world.water.base.duplicate(),
		"cover": world.cover_png
	}


func generate(island: bool, seed_value: int, relief: float) -> void:
	var before := _state()
	var noise := FastNoiseLite.new()
	noise.seed = seed_value
	noise.frequency = 2.4 if island else 3.8
	noise.fractal_octaves = 5
	var t := world.terrain
	var w := world.water
	var heights := PackedFloat32Array()
	heights.resize(t.N * t.N)
	canvas.fill(Color.TRANSPARENT)
	for y in t.N:
		for x in t.N:
			var uv := (Vector2(x, y) + Vector2.ONE * 0.5) / t.N - Vector2.ONE * 0.5
			var v := noise.get_noise_2dv(uv)
			# Reserve a continuous water margin even on narrow rectangular islands.
			var radial:=uv*t.span/world.world_size
			var a := 0.35 - radial.length() + 0.18 * v if island else v * 0.47 + 0.035
			var h := pow(maxf(a, 0.0) * 2.0, 1.6) * relief
			heights[y * t.N + x] = minf(h, 350)
			var key := "Grass"
			if a <= 0.045:
				key = "Sand"
			elif h > relief * 0.52:
				key = "Snow"
			elif h > relief * 0.32:
				key = "Rock"
			canvas.set_pixel(x, y, Color(COVER[key]).darkened(clampf(v * 0.14 + 0.08, 0, 0.3)))
	var mask: Image
	var bytes := PackedByteArray()
	bytes.resize(t.N * t.N)
	for i in heights.size():
		bytes[i] = 255 if heights[i] == 0 else 0
	mask = Image.create_from_data(t.N, t.N, false, Image.FORMAT_L8, bytes)
	mask.resize(w.N, w.N, Image.INTERPOLATE_NEAREST)
	var bases := PackedFloat32Array()
	bases.resize(w.N * w.N)
	var after := {
		"heights": heights,
		"base": bases,
		"mask": mask,
		"cover": Marshalls.raw_to_base64(canvas.save_png_to_buffer())
	}
	var changes := editor.rest_changes(world.world_rect(), _restore.bind(before), _restore.bind(after))
	editor.history.commit(
		"Generate landscape", changes[0], changes[1], [_restore.bind(after)], [_restore.bind(before)]
	)
	editor.message.emit("Landscape created from seed %d. Undo restores the previous terrain." % seed_value, "info")
