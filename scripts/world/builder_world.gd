class_name BuilderWorld
extends Node3D
## The editable world: placed objects, grid settings, world bounds, a spatial
## hash for overlap checks, and ray picking. All edits go through apply_records()
## so undo/redo and loading share one code path.

signal objects_changed
signal object_transformed(uid: String)
signal settings_changed
signal ground_changed
signal water_changed               # painted water or its settings
signal terrain_changed             # the ground's heights

const HASH_CELL := 8.0
const BLOCKING_LAYERS := ["terrain", "road", "structure", "vehicle", "furniture", "prefab"]
## Layers that stand on the ground under their middle; the rest (buildings, terrain
## pieces) on the lowest ground under them, so no corner floats on a slope. Road
## tiles stand on their middle and bend over the ground around it (BendKeeper).
const CENTRE_LAYERS := ["nature", "prop", "vehicle", "furniture", "road"]

var world_name := "Untitled world"
var spacing := 1.0
var grid_origin := Vector2.ZERO
var snap := true
var grid_visible := true
var place_height := 0.0
## A new world's size: 1 km a side.
const DEFAULT_SIZE := Vector2(1000, 1000)

var world_size := DEFAULT_SIZE
var overlap_mode := "same_layer"   # off | same_layer | all
var city: Dictionary={}
var cover_png := ""
var ground := {}                   # ground colour and texture ({} = the default colour); see SurfaceFinish

var water := WaterMap.new(1000.0) # where the water is, and the lake bed (see WaterMap)
var water_view: WaterView
var terrain := TerrainMap.new(1000.0)   # the ground's heights (see TerrainMap)

var objects: Dictionary = {}       # uid -> PlacedObject
var bends: BendKeeper              # keeps road tiles bent over the ground
var _hash: Dictionary = {}         # Vector2i -> {uid: true}
var _obj_cells: Dictionary = {}    # uid -> Array[Vector2i]
var _objects_root: Node3D
var grid_view: GridView
var _uid_counter := 0
var _issued_uids: Dictionary = {}  # every uid handed out this session


func _ready() -> void:
	_objects_root = Node3D.new()
	_objects_root.name = "Objects"
	add_child(_objects_root)
	bends = BendKeeper.new()
	bends.name = "Bends"
	bends.world = self
	add_child(bends)
	water.terrain = terrain
	grid_view = GridView.new()
	grid_view.name = "Grid"
	grid_view.terrain = terrain
	add_child(grid_view)
	_update_grid()
	grid_view.set_ground(ground)
	water_view = WaterView.new()
	water_view.name = "Water"
	water_view.setup(water, self)
	add_child(water_view)
	grid_view.water_view = water_view
	object_transformed.connect(update_foundation)
	water.changed.connect(_on_water_changed)
	terrain.changed.connect(_on_terrain_changed)
	_on_water_changed()
	_on_terrain_changed()


func clear_world() -> void:
	city={}
	for uid in objects.keys():
		_remove(uid)
	objects_changed.emit()


## A uid used by no object in the world and not handed out before this session.
## Checking both matters: a batch (duplicate, paste) asks for all its uids
## before any of them is added to the world.
func new_uid() -> String:
	var uid := _make_uid()
	while objects.has(uid) or _issued_uids.has(uid):
		uid = _make_uid()
	_issued_uids[uid] = true
	return uid


func _make_uid() -> String:
	_uid_counter += 1
	return "%x%04x" % [int(Time.get_unix_time_from_system()) & 0xffffff, (_uid_counter + randi() % 4096) & 0xffff] + "%03x" % (randi() % 4096)


# --- settings --------------------------------------------------------------

func set_grid(p_spacing: float, p_origin: Vector2, p_snap: bool, p_visible: bool) -> void:
	spacing = p_spacing
	grid_origin = p_origin
	snap = p_snap
	grid_visible = p_visible
	_update_grid()
	settings_changed.emit()


func set_world_size(s: Vector2) -> void:
	world_size = Vector2(maxf(10.0, s.x), maxf(10.0, s.y))
	water.set_span(maxf(world_size.x, world_size.y))
	terrain.set_span(maxf(world_size.x, world_size.y))
	_update_grid()
	settings_changed.emit()


## Ground colour and texture: {color: [r, g, b], tex, name, strength, tile}.
func set_ground(g: Dictionary) -> void:
	ground = g.duplicate(true)
	if grid_view:
		grid_view.set_ground(ground)
	ground_changed.emit()


func _on_water_changed() -> void:
	if grid_view and water_view:
		grid_view.refresh_water()
	water_changed.emit()


## Water settings (WaterMap.DEFAULTS keys); missing keys take their defaults.
func set_water_settings(s: Dictionary) -> void:
	var full := WaterMap.DEFAULTS.duplicate(true)
	for k in s:
		if full.has(k):
			full[k] = s[k]
	water.settings = full
	if water_view:
		water_view.settings_changed()
	_on_water_changed()


## Where an object of this asset comes to rest at p because of water (on the bed,
## or afloat), or null where the water does not change its height.
func water_rest_y(p: Vector2, entry: Dictionary, p_layer: String, s: float) -> Variant:
	return water.rest_y(p, entry, p_layer, s)


func _on_terrain_changed() -> void:
	if bends:
		var r := terrain.changed_rect
		var cs := terrain.cell_size()
		bends.mark_area(Rect2(terrain.world_of(Vector2(r.position)), Vector2(r.size) * cs).grow(cs))
	if grid_view:
		grid_view.refresh_terrain()
	if water_view:
		water_view.terrain_changed()
	for obj in objects.values():
		if obj.layer=="structure": update_foundation(obj.uid)
	terrain_changed.emit()


## Height of the ground at p, plus the placement height.
func ground_y(p: Vector2) -> float:
	return terrain.height_at(p) + place_height


## Where something of `p_layer` with footprint `rect` stands on the ground (see CENTRE_LAYERS).
func support_y(rect: Rect2, p_layer: String) -> float:
	if terrain.flat:
		return place_height
	if CENTRE_LAYERS.has(p_layer):
		return terrain.height_at(rect.get_center()) + place_height
	if p_layer=="structure": return terrain.highest_in(rect)+place_height
	return terrain.lowest_in(rect) + place_height


## Where an object comes to rest: on the bed or afloat in water, else on the ground.
func rest_y_at(rect: Rect2, entry: Dictionary, p_layer: String, s: float) -> float:
	var w: Variant = water.rest_y(rect.get_center(), entry, p_layer, s)
	return float(w) if w != null else support_y(rect, p_layer)


## The ground an object stands on: its outline's size around its footprint centre.
## Placing (PlacementTool) and settling (object_rest_y) use the same rectangle.
static func rest_rect(center: Vector2, xf: Transform3D, size: Vector3) -> Rect2:
	var b := xf * GridMath.natural_aabb(size)
	return Rect2(center - Vector2(b.size.x, b.size.z) * 0.5, Vector2(b.size.x, b.size.z))


## The footprint of a placed object on the ground (world XZ).
static func footprint_rect(o: PlacedObject) -> Rect2:
	var fc := o.footprint_center()
	return rest_rect(Vector2(fc.x, fc.z), o.transform, o.size)


## Where a placed object would rest now (see rest_y_at).
func object_rest_y(o: PlacedObject) -> float:
	return rest_y_at(footprint_rect(o), Catalog.get_asset(o.asset_id), o.layer, o.scale.x)


## Where a ray meets the ground (lifted by the placement height), or null.
func ray_ground(from: Vector3, dir: Vector3) -> Variant:
	return terrain.ray_hit(from, dir, place_height)


func set_place_height(h: float) -> void:
	place_height = h
	_update_grid()
	settings_changed.emit()


func _update_grid() -> void:
	if grid_view:
		grid_view.configure(spacing, grid_origin, world_size, place_height, grid_visible)


func world_rect() -> Rect2:
	return Rect2(-world_size * 0.5, world_size)


## Smallest world size (multiple of 10 m) that contains every object.
func required_size() -> Vector2:
	var need := Vector2.ZERO
	for o in objects.values():
		var b: AABB = o.world_aabb()
		need.x = maxf(need.x, maxf(absf(b.position.x), absf(b.end.x)) * 2.0)
		need.y = maxf(need.y, maxf(absf(b.position.z), absf(b.end.z)) * 2.0)
	return Vector2(ceilf(need.x / 10.0) * 10.0, ceilf(need.y / 10.0) * 10.0)


# --- records ---------------------------------------------------------------

func get_object(uid: String) -> PlacedObject:
	return objects.get(uid)


func get_records(uids: Array) -> Array:
	var out := []
	for uid in uids:
		if objects.has(uid):
			out.append(objects[uid].to_record())
	return out


func all_records() -> Array:
	var out := []
	for o in _objects_root.get_children():
		if o is PlacedObject:
			out.append(o.to_record())
	return out


## Adds or updates the given records and removes the given uids.
func apply_records(upsert: Array, remove: Array = []) -> void:
	for uid in remove:
		_remove(uid)
	for r in upsert:
		var uid := String(r.get("uid", ""))
		if uid == "":
			continue
		if objects.has(uid):
			var o: PlacedObject = objects[uid]
			o.apply_record(r)
			_reindex(o)
			bends.mark(o)
			object_transformed.emit(uid)
		else:
			var o := PlacedObject.create(r)
			objects[uid] = o
			o.model_loaded.connect(bends.mark.bind(o))
			_objects_root.add_child(o)
			_reindex(o)
			update_foundation(uid)
	objects_changed.emit()


func _remove(uid: String) -> void:
	var o: PlacedObject = objects.get(uid)
	if o == null:
		return
	_unindex(uid)
	objects.erase(uid)
	_objects_root.remove_child(o)
	o.queue_free()


## Live transform update during a drag (no undo entry, no records).
func set_object_transform(uid: String, xf: Transform3D) -> void:
	var o: PlacedObject = objects.get(uid)
	if o == null:
		return
	o.transform = xf
	_reindex(o)
	bends.mark(o)
	object_transformed.emit(uid)


func refresh_assets(asset_ids: Dictionary = {}) -> void:
	for o in objects.values():
		if asset_ids.is_empty() or asset_ids.has(o.asset_id):
			o.reload_asset()
			_reindex(o)


func missing_objects() -> Array:
	return objects.values().filter(func(o): return o.missing)


# --- spatial hash ----------------------------------------------------------

func _cells_for(b: AABB) -> Array:
	var out := []
	var x0 := floori(b.position.x / HASH_CELL)
	var x1 := floori(b.end.x / HASH_CELL)
	var z0 := floori(b.position.z / HASH_CELL)
	var z1 := floori(b.end.z / HASH_CELL)
	if (x1 - x0 + 1) * (z1 - z0 + 1) > 4096:   # giant prefab: one coarse bucket
		return [Vector2i(2147483647, 0)]
	for x in range(x0, x1 + 1):
		for z in range(z0, z1 + 1):
			out.append(Vector2i(x, z))
	return out


func _reindex(o: PlacedObject) -> void:
	_unindex(o.uid)
	var cells := _cells_for(o.world_aabb())
	_obj_cells[o.uid] = cells
	for c in cells:
		if not _hash.has(c):
			_hash[c] = {}
		_hash[c][o.uid] = true


func _unindex(uid: String) -> void:
	for c in _obj_cells.get(uid, []):
		if _hash.has(c):
			_hash[c].erase(uid)
			if _hash[c].is_empty():
				_hash.erase(c)
	_obj_cells.erase(uid)


func query_aabb(b: AABB) -> Array:
	var found := {}
	var cells := _cells_for(b)
	if cells.has(Vector2i(2147483647,0)):
		return objects.values().filter(func(obj):return obj.world_aabb().intersects(b))
	cells.append(Vector2i(2147483647, 0))
	for c in cells:
		for uid in _hash.get(c, {}):
			found[uid] = true
	var out := []
	for uid in found:
		var o: PlacedObject = objects.get(uid)
		if o and o.world_aabb().intersects(b):
			out.append(o)
	return out


## Objects that block a placement with these bounds on this layer.
func conflicts(b: AABB, p_layer: String, exclude: Dictionary = {}) -> Array:
	if overlap_mode == "off":
		return []
	var shrunk := b.grow(-0.01)
	if shrunk.size.x <= 0 or shrunk.size.z <= 0:
		return []
	var out := []
	for o in query_aabb(shrunk):
		if exclude.has(o.uid):
			continue
		if overlap_mode == "all":
			out.append(o)
		elif o.layer == p_layer and BLOCKING_LAYERS.has(p_layer):
			out.append(o)
	return out


## Checks a candidate placement. Returns {ok, reason}.
func validate(aabb: AABB, rect: Rect2, p_layer: String, exclude: Dictionary = {}) -> Dictionary:
	var wr := world_rect().grow(0.001)
	if not wr.encloses(rect):
		return {"ok": false, "reason": "outside the world area (%s × %s)" % [WBUtil.fmt_m(world_size.x), WBUtil.fmt_m(world_size.y)]}
	var c := conflicts(aabb, p_layer, exclude)
	if not c.is_empty():
		return {"ok": false, "reason": "overlaps %s (%s layer)" % [c[0].display_name, c[0].layer]}
	return {"ok": true, "reason": ""}


# --- picking ---------------------------------------------------------------

## Raycast against placed objects. Returns {uid, position, normal} or {}.
func raycast(from: Vector3, to: Vector3, exclude: Dictionary = {}) -> Dictionary:
	var space := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(from, to, 1 << (PlacedObject.PICK_LAYER - 1))
	q.hit_back_faces = true
	var excl_rids := []
	for _i in 16:
		q.exclude = excl_rids
		var hit := space.intersect_ray(q)
		if hit.is_empty():
			return {}
		var body: Object = hit["collider"]
		var uid := String(body.get_meta("placed_uid", "")) if body else ""
		if uid != "" and not exclude.has(uid):
			return {"uid": uid, "position": hit["position"], "normal": hit["normal"]}
		excl_rids.append(hit["rid"])
	return {}


## Intersection of a ray with the horizontal plane y = height.
static func ray_plane(from: Vector3, dir: Vector3, height: float) -> Variant:
	if absf(dir.y) < 0.00001:
		return null
	var t := (height - from.y) / dir.y
	if t < 0:
		return null
	return from + dir * t

func update_foundation(uid: String) -> void:
	var o:=get_object(uid)
	if not o: return
	var slab:=o.get_node_or_null("Foundation") as MeshInstance3D
	if slab: slab.hide()
	if o.layer!="structure" or terrain.flat or o.placement_mode!="ground": return
	var r:=footprint_rect(o)
	var depth:=o.position.y-terrain.lowest_in(r)
	if depth<0.05 or absf(o.position.y-support_y(r,"structure"))>0.05: return
	if not slab:
		slab=MeshInstance3D.new()
		slab.name="Foundation"
		slab.mesh=preload("res://scenes/street/Panel.res")
		slab.layers=3
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=Color("867f75")
		slab.material_override=mat
		o.add_child(slab)
	var h:=(depth+0.17)/maxf(o.scale.y,0.001)
	slab.scale=Vector3(o.size.x*0.985,h,o.size.z*0.985)
	slab.position.y=-h*0.5
	slab.show()
