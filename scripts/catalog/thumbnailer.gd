class_name Thumbnailer
extends Node
## Renders asset thumbnails offscreen and caches them as PNG in the library
## (autoload: Thumbnails). Visible drawer items are requested with priority;
## work is spread over frames so browsing stays responsive.

signal thumbnail_ready(asset_id: String)

const SIZE := 192
const SLOTS := 3
const MAX_TEXTURES := 900

var _queue: Array = []          # asset ids, front = next
var _queued := {}
var _textures := {}             # asset id -> Texture2D
var _tex_order: Array = []
var _slots: Array = []          # [{vp, cam, holder, id, frames, state}]
var _failed := {}
var enabled := true


func _ready() -> void:
	enabled = DisplayServer.get_name() != "headless"
	if not enabled:
		return
	for i in SLOTS:
		_slots.append(_make_slot())


func _make_slot() -> Dictionary:
	var vp := SubViewport.new()
	vp.size = Vector2i(SIZE, SIZE)
	vp.own_world_3d = true
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_CLEAR_COLOR
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.85, 0.88, 0.95)
	e.ambient_light_energy = 0.55
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.environment = e
	vp.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.light_energy = 1.05
	vp.add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-20, 140, 0)
	fill.light_energy = 0.3
	vp.add_child(fill)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(cam)
	var holder := Node3D.new()
	vp.add_child(holder)
	return {"vp": vp, "cam": cam, "holder": holder, "id": "", "frames": 0, "state": "idle"}


## Returns the cached thumbnail, or null (and queues a render).
func get_thumbnail(asset_id: String, priority: bool = true) -> Texture2D:
	if _textures.has(asset_id):
		return _textures[asset_id]
	var entry := Catalog.get_asset(asset_id)
	if entry.is_empty():
		return null
	var p := Catalog.thumb_path(entry)
	if FileAccess.file_exists(p):
		var img := Image.load_from_file(p)
		if img and not img.is_empty():
			var t := ImageTexture.create_from_image(img)
			_store(asset_id, t)
			return t
	request(asset_id, priority)
	return null


func request(asset_id: String, priority: bool = false) -> void:
	if not enabled or _failed.has(asset_id):
		return
	if _queued.has(asset_id):
		if priority:
			_queue.erase(asset_id)
			_queue.push_front(asset_id)
		return
	_queued[asset_id] = true
	if priority:
		_queue.push_front(asset_id)
	else:
		_queue.append(asset_id)


## Drop stale queued requests (e.g. items scrolled out of view).
func trim_queue(keep: Dictionary) -> void:
	var kept := []
	for id in _queue:
		if keep.has(id):
			kept.append(id)
		else:
			_queued.erase(id)
	_queue = kept


func invalidate(asset_id: String) -> void:
	_textures.erase(asset_id)
	_tex_order.erase(asset_id)
	_failed.erase(asset_id)
	var entry := Catalog.get_asset(asset_id)
	if not entry.is_empty() and FileAccess.file_exists(Catalog.thumb_path(entry)):
		DirAccess.remove_absolute(Catalog.thumb_path(entry))


## Drop in-memory thumbnails of rebuilt assets (their PNGs were removed).
func forget(ids: Dictionary) -> void:
	for id in ids:
		_textures.erase(id)
		_tex_order.erase(id)
		_failed.erase(id)


func clear_memory() -> void:
	_textures.clear()
	_tex_order.clear()
	_failed.clear()


## Requests still waiting or being rendered right now.
func pending_count() -> int:
	var n := _queue.size()
	for slot in _slots:
		if slot["state"] != "idle":
			n += 1
	return n


func _store(asset_id: String, t: Texture2D) -> void:
	_textures[asset_id] = t
	_tex_order.append(asset_id)
	while _tex_order.size() > MAX_TEXTURES:
		_textures.erase(_tex_order.pop_front())


func _process(_delta: float) -> void:
	if not enabled:
		return
	for slot in _slots:
		match slot["state"]:
			"idle":
				_start_next(slot)
			"loading":
				if AssetCache.is_loaded(slot["id"]):
					_stage(slot)
				elif not AssetCache.is_loading(slot["id"]):
					_failed[slot["id"]] = true
					slot["state"] = "idle"
			"rendering":
				slot["frames"] += 1
				if slot["frames"] >= 3:
					_capture(slot)


func _start_next(slot: Dictionary) -> void:
	while not _queue.is_empty():
		var id: String = _queue.pop_front()
		_queued.erase(id)
		var entry := Catalog.get_asset(id)
		if entry.is_empty():
			continue
		if FileAccess.file_exists(Catalog.thumb_path(entry)):
			if not _textures.has(id):
				get_thumbnail(id, false)
				thumbnail_ready.emit(id)
			continue
		slot["id"] = id
		slot["state"] = "loading"
		AssetCache.request(id)
		return


func _stage(slot: Dictionary) -> void:
	var inst := AssetCache.instantiate(slot["id"])
	if inst == null:
		_failed[slot["id"]] = true
		slot["state"] = "idle"
		return
	var holder: Node3D = slot["holder"]
	holder.add_child(inst)
	var aabb := WBUtil.tree_aabb(inst, holder)
	if aabb.size == Vector3.ZERO:
		aabb = AABB(Vector3(-0.5, 0, -0.5), Vector3.ONE)
	var cam: Camera3D = slot["cam"]
	frame_camera(cam, aabb)
	var vp: SubViewport = slot["vp"]
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	slot["frames"] = 0
	slot["state"] = "rendering"


## Orthographic 3/4 view that fits the bounds; shared with the drawer preview.
static func frame_camera(cam: Camera3D, aabb: AABB, yaw_deg: float = 35.0, pitch_deg: float = -28.0) -> void:
	var center := aabb.get_center()
	var basis := Basis.from_euler(Vector3(deg_to_rad(pitch_deg), deg_to_rad(yaw_deg), 0))
	# Size the view from the bounds' corners projected onto the camera plane.
	var right := basis.x
	var up := basis.y
	var max_extent := 0.01
	for i in 8:
		var c := aabb.get_endpoint(i) - center
		max_extent = maxf(max_extent, maxf(absf(c.dot(right)), absf(c.dot(up))))
	var radius := aabb.size.length() * 0.5 + 0.01
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = max_extent * 2.0 * 1.08
	cam.near = 0.01
	cam.far = radius * 4.0 + 10.0
	cam.global_transform = Transform3D(basis, center + basis.z * (radius * 2.0 + 1.0))


func _capture(slot: Dictionary) -> void:
	var vp: SubViewport = slot["vp"]
	var id: String = slot["id"]
	var img := vp.get_texture().get_image()
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	for c in (slot["holder"] as Node3D).get_children():
		c.queue_free()
	slot["state"] = "idle"
	if img == null or img.is_empty():
		_failed[id] = true
		return
	var entry := Catalog.get_asset(id)
	if not entry.is_empty():
		var p := Catalog.thumb_path(entry)
		WBUtil.ensure_dir(p.get_base_dir())
		img.save_png(p)
	_store(id, ImageTexture.create_from_image(img))
	thumbnail_ready.emit(id)
