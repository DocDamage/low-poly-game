extends Node
## Runtime asset loading (autoload: AssetCache).
## Loads extracted asset scenes on demand in worker threads, binds their PNG
## textures from a shared cache (one GPU texture per image, reused by every asset
## and instance), and prepares triangle data for precise picking.

signal asset_loaded(asset_id: String, ok: bool)

const MAX_CACHED := 400

var _tasks:Dictionary={}
var _requests:Dictionary={}
var _scenes := {}          # asset id -> PackedScene (textures bound)
var _pending := {}         # asset id -> Array[Callable]
var _order: Array = []     # LRU order of _scenes keys
var _pinned := {}          # asset id -> use count (instances in the world)
var _tex := {}             # png path -> Texture2D
var _tex_lock := Mutex.new()
var _faces := {}           # Mesh -> PackedVector3Array
var _faces_lock := Mutex.new()
var _shapes := {}          # Mesh -> ConcavePolygonShape3D (main thread)
var _stale := {}           # asset id -> true: file was rebuilt while a load was in flight


func is_loaded(asset_id: String) -> bool:
	return _scenes.has(asset_id)


func is_loading(asset_id: String) -> bool:
	return _pending.has(asset_id)


## Calls cb(asset_id: String, ok: bool) once the asset can be instantiated.
func request(asset_id: String, cb: Callable = Callable()) -> void:
	if asset_id.begins_with("@site/") and not _scenes.has(asset_id):
		load_now(asset_id)
	if _scenes.has(asset_id):
		_touch(asset_id)
		if cb.is_valid():
			cb.call_deferred(asset_id, true)
		return
	if _pending.has(asset_id):
		if cb.is_valid():
			_pending[asset_id].append(cb)
		return
	var entry := Catalog.get_asset(asset_id)
	if entry.is_empty() or not FileAccess.file_exists(Catalog.scene_path(entry)):
		if cb.is_valid():
			cb.call_deferred(asset_id, false)
		return
	_pending[asset_id] = [cb] if cb.is_valid() else []
	var path := Catalog.scene_path(entry)
	var tex_dir := Catalog.tex_dir(entry)
	# Godot owns the asynchronous resource load. Calling the synchronous
	# ResourceLoader from a worker leaked a RefCounted per scene in 4.7.2.
	if ResourceLoader.load_threaded_request(path,"PackedScene",false,ResourceLoader.CACHE_MODE_IGNORE)!=OK:
		_on_loaded.call_deferred(asset_id,null)
		return
	_requests[asset_id]=[path,tex_dir]


func _process(_dt:float) -> void:
	if _requests.is_empty():return
	for id in _requests.keys():
		var req:Array=_requests[id]
		if ResourceLoader.load_threaded_get_status(req[0])==ResourceLoader.THREAD_LOAD_IN_PROGRESS:continue
		var ps:=ResourceLoader.load_threaded_get(req[0]) as PackedScene
		_requests.erase(id)
		_tasks[id]=WorkerThreadPool.add_task(_load_task.bind(id,ps,req[1]),false,"bind model textures")


func _load_task(asset_id: String, ps: PackedScene, tex_dir: String) -> void:
	if ps == null:
		call_deferred("_on_loaded", asset_id, null)
		return
	var inst := ps.instantiate()
	if inst:
		_bind_tree(inst, tex_dir)
		inst.free()
	call_deferred("_on_loaded", asset_id, ps)


func _on_loaded(asset_id: String, ps: PackedScene) -> void:
	if _tasks.has(asset_id):
		WorkerThreadPool.wait_for_task_completion(_tasks[asset_id])
		_tasks.erase(asset_id)
	var cbs: Array = _pending.get(asset_id, [])
	_pending.erase(asset_id)
	if _stale.has(asset_id):
		# The asset was re-extracted while this load ran: load the new file instead.
		_stale.erase(asset_id)
		for cb in cbs:
			request(asset_id, cb)
		if cbs.is_empty() and ps != null:
			request(asset_id)
		return
	if ps != null:
		_scenes[asset_id] = ps
		_touch(asset_id)
		_evict()
	for cb in cbs:
		if cb.is_valid():
			cb.call(asset_id, ps != null)
	asset_loaded.emit(asset_id, ps != null)


## Synchronous load (used rarely, e.g. by tests). Returns false if unavailable.
func load_now(asset_id: String) -> bool:
	if _scenes.has(asset_id):
		return true
	var entry := Catalog.get_asset(asset_id)
	if not entry.is_empty() and asset_id.begins_with("@site/"):
		var landmarks=Catalog.CityParts.Landmarks
		_scenes[asset_id] = landmarks.scene(asset_id.trim_prefix(landmarks.PREFIX)) if asset_id.begins_with(landmarks.PREFIX) else Catalog.CityParts.scene(entry.name)
		_touch(asset_id)
		return true
	if entry.is_empty() or not FileAccess.file_exists(Catalog.scene_path(entry)):
		return false
	var ps: PackedScene = ResourceLoader.load(Catalog.scene_path(entry), "PackedScene", ResourceLoader.CACHE_MODE_IGNORE)
	if ps == null:
		return false
	var inst := ps.instantiate()
	_bind_tree(inst, Catalog.tex_dir(entry))
	inst.free()
	_scenes[asset_id] = ps
	_touch(asset_id)
	return true


## New instance of a loaded asset (null if not loaded).
func instantiate(asset_id: String) -> Node3D:
	var ps: PackedScene = _scenes.get(asset_id)
	if ps == null:
		return null
	_touch(asset_id)
	return ps.instantiate() as Node3D


func pin(asset_id: String) -> void:
	_pinned[asset_id] = int(_pinned.get(asset_id, 0)) + 1


func unpin(asset_id: String) -> void:
	var n := int(_pinned.get(asset_id, 0)) - 1
	if n <= 0:
		_pinned.erase(asset_id)
	else:
		_pinned[asset_id] = n


func _touch(asset_id: String) -> void:
	_order.erase(asset_id)
	_order.append(asset_id)


func _evict() -> void:
	var i := 0
	while _scenes.size() > MAX_CACHED and i < _order.size():
		var id: String = _order[i]
		if _pinned.has(id):
			i += 1
			continue
		_order.remove_at(i)
		_scenes.erase(id)


## Forget specific assets (their files were rebuilt).
func forget(ids: Dictionary) -> void:
	for id in ids:
		_scenes.erase(id)
		_order.erase(id)
		if _pending.has(id):
			_stale[id] = true


## Forget everything (after a re-index, so new scenes are loaded from disk).
func clear() -> void:
	_scenes.clear()
	_order.clear()
	_faces_lock.lock()
	_faces.clear()
	_faces_lock.unlock()
	_shapes.clear()


# --- textures --------------------------------------------------------------

func _bind_tree(root: Node, tex_dir: String) -> void:
	var nodes: Array = root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		nodes.append(root)
	for mi in nodes:
		var mesh: Mesh = mi.mesh
		if mesh == null:
			continue
		for s in mesh.get_surface_count():
			_bind_material(mesh.surface_get_material(s), tex_dir)
			_bind_material(mi.get_surface_override_material(s), tex_dir)
		_bind_material(mi.material_override, tex_dir)
		_faces_lock.lock()
		var has := _faces.has(mesh)
		_faces_lock.unlock()
		if not has:
			var f := mesh.get_faces()
			_faces_lock.lock()
			_faces[mesh] = f
			_faces_lock.unlock()


func _bind_material(m: Material, tex_dir: String) -> void:
	if m == null or not (m is BaseMaterial3D) or not m.has_meta("wb_tex") or m.has_meta("wb_bound"):
		return
	var meta: Dictionary = m.get_meta("wb_tex")
	for k in meta:
		var t := get_texture(tex_dir.path_join(String(meta[k])))
		if t:
			(m as BaseMaterial3D).set_texture(int(k), t)
	m.set_meta("wb_bound", true)


func get_texture(png_path: String) -> Texture2D:
	_tex_lock.lock()
	var t: Texture2D = _tex.get(png_path)
	_tex_lock.unlock()
	if t:
		return t
	var img := Image.load_from_file(png_path)
	if img == null or img.is_empty():
		push_warning("Missing texture %s" % png_path)
		return null
	img.generate_mipmaps()
	t = ImageTexture.create_from_image(img)
	_tex_lock.lock()
	if _tex.has(png_path):
		t = _tex[png_path]
	else:
		_tex[png_path] = t
	_tex_lock.unlock()
	return t


# --- picking geometry ------------------------------------------------------

## Shared collision shape for a mesh (created on the main thread, cached).
func shape_for(mesh: Mesh) -> Shape3D:
	if _shapes.has(mesh):
		return _shapes[mesh]
	_faces_lock.lock()
	var faces: PackedVector3Array = _faces.get(mesh, PackedVector3Array())
	_faces_lock.unlock()
	if faces.is_empty():
		faces = mesh.get_faces()
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	_shapes[mesh] = shape
	return shape

func _exit_tree() -> void:
	for req in _requests.values():ResourceLoader.load_threaded_get(req[0])
	_requests.clear()
	for task in _tasks.values():WorkerThreadPool.wait_for_task_completion(task)
	_tasks.clear()
