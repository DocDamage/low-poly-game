extends Node3D
## Chunk repeated geometry while retaining the authoritative PlacedObjects,
## including physics and per-instance undo. Screen-size thresholds work in
## both orthographic and perspective views.
const SPAN := 80.0
const MIN_COUNT := 4
const WORLD_THRESHOLD := 100
var ed: WorldEditor
var w: BuilderWorld
var chunks: Dictionary = {}
var batched: Dictionary = {}
var pending := false
var delay := 0.0
var timer := 0.0
var enabled := true
var stats := {}
var proxy_meshes := {}
var selected := {}
var active := false


func setup(editor: WorldEditor) -> void:
	ed = editor
	w = ed.world
	ed.add_child(self)
	w.objects_changed.connect(invalidate)
	w.object_transformed.connect(func(_id): invalidate())
	AssetCache.asset_loaded.connect(
		func(_id, _ok):
			if w.objects.size() >= WORLD_THRESHOLD:
				invalidate()
	)
	ed.selection.selection_changed.connect(func(_ids): invalidate())


func invalidate() -> void:
	if active:
		clear_batches()
	pending = true
	delay = 0.22


func clear_batches() -> void:
	for id in batched:
		var obj := w.get_object(id)
		if obj and obj._model:
			obj._model.show()
	for child in get_children():
		remove_child(child)
		child.queue_free()
	chunks.clear()
	batched.clear()
	active = false


func _process(dt: float) -> void:
	if pending:
		delay -= dt
		if delay <= 0 and not ed.selection.is_moving():
			rebuild()
	timer -= dt
	if active and timer <= 0:
		timer = 0.18
		update_lods()


func rebuild() -> void:
	var started := Time.get_ticks_usec()
	clear_batches()
	pending = false
	stats = {"instances": 0, "batches": 0, "chunks": 0, "rebuild_ms": 0.0, "original_draws": 0}
	if not enabled or w.objects.size() < WORLD_THRESHOLD:
		return
	var groups := {}
	selected.clear()
	for id in ed.selection.selected:
		selected[id] = true
	for o in w.objects.values():
		if o.asset_id.begins_with("@site/Landmark/") or o.has_meta("period_car") or (o._model and o._model.has_node("AvalonMotor")):continue
		if not o.loaded or not o.visible or selected.has(o.uid) or o.bent:
			continue
		if o.layer not in ["nature", "prop", "structure", "vehicle"]:
			continue
		if o._variant or o._finish_mat or o.city_glow or o._overlay:
			continue
		if w.water.has_water_cell(Vector2(o.position.x, o.position.z)):
			continue
		var coord := Vector2i((Vector2(o.position.x, o.position.z) / SPAN).floor())
		var key: String = str(coord) + "/" + o.asset_id
		if o.asset_id=="@site/Fence" and o.scale.z>o.scale.x:key+="/depth"
		if not groups.has(key):
			groups[key] = []
		groups[key].append(o)
	for key in groups:
		var objects: Array = groups[key]
		if objects.size() < MIN_COUNT:
			continue
		var first: PlacedObject = objects[0]
		var meshes := first._model.find_children("*", "MeshInstance3D", true, false)
		if meshes.is_empty():
			continue
		if meshes.any(
			func(mi):
				return (
					mi.mesh == null
					or mi.skin != null
					or mi.material_override != null
					or mi.get_surface_override_material_count() > 0 and _overridden(mi)
				)
		):
			continue
		var center := Vector3.ZERO
		var extent := 0.0
		for obj in objects:
			center += obj.position
			extent = maxf(extent, (obj.size * obj.scale).length())
		center /= objects.size()
		var group := Node3D.new()
		add_child(group)
		group.position = center
		var detail := Node3D.new()
		group.add_child(detail)
		for mi in meshes:
			var local := WBUtil.xform_to(mi, first._model)
			var transforms: Array = []
			for obj in objects:
				var xf: Transform3D = obj.transform * Transform3D(Basis.IDENTITY, obj.anchor_offset) * local
				xf.origin -= center
				transforms.append(xf)
			_batch(detail, mi.mesh, transforms)
		var proxy := Node3D.new()
		group.add_child(proxy)
		var xforms := []
		for obj in objects:
			var xf: Transform3D = (
				obj.transform
				* Transform3D(Basis.from_scale(obj.size), obj.anchor_offset + Vector3.UP * obj.size.y * 0.5)
			)
			xf.origin -= center
			xforms.append(xf)
			obj._model.hide()
			batched[obj.uid] = true
		_batch(proxy, _proxy(first.layer), xforms)
		chunks[key] = {
			"detail": detail,
			"proxy": proxy,
			"root": group,
			"center": center,
			"extent": extent,
			"objects": objects,
			"trees": first.layer == "nature"
		}
		stats.instances += objects.size()
		stats.batches += meshes.size()
		stats.original_draws += objects.size() * meshes.size()
	stats.chunks = chunks.size()
	stats.rebuild_ms = (Time.get_ticks_usec() - started) / 1000.0
	active = not chunks.is_empty()
	update_lods()


func _overridden(mi: MeshInstance3D) -> bool:
	for i in mi.get_surface_override_material_count():
		if mi.get_surface_override_material(i):
			return true
	return false


func _proxy(layer: String) -> Mesh:
	if proxy_meshes.has(layer):
		return proxy_meshes[layer]
	var m:ArrayMesh=preload("res://scenes/street/Facet.res").duplicate() if layer=="nature" else preload("res://scenes/street/Panel.res").duplicate()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(
		{"nature": "518753", "prop": "948779", "structure": "c2b4a8", "vehicle": "85909e"}.get(layer, "aaaaaa")
	)
	m.surface_set_material(0,mat)
	proxy_meshes[layer] = m
	return m


func _batch(parent: Node3D, mesh: Mesh, transforms: Array) -> void:
	var node := MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = transforms.size()
	for i in transforms.size():
		mm.set_instance_transform(i, transforms[i])
	node.multimesh = mm
	node.layers = 3
	parent.add_child(node)


func update_lods() -> void:
	var cam := ed.rig.camera
	var res := float(get_viewport().size.y)
	var coarse := 0
	for item in chunks.values():
		var distance := maxf(1.0, cam.global_position.distance_to(item.center) - SPAN * 0.7)
		var pixels: float = (
			res * item.extent / (cam.size if ed.rig.ortho else distance * 2.0 * tan(deg_to_rad(cam.fov * 0.5)))
		)
		var sway: bool = item.trees and pixels > 54
		var low: bool = pixels < 8
		if low:
			coarse += 1
		item.root.visible = not sway and pixels > 0.75
		item.detail.visible = not low
		item.proxy.visible = low
		if item.get("sway", false) != sway:
			item.sway = sway
			for obj in item.objects:
				if is_instance_valid(obj) and obj._model:
					obj._model.visible = sway
	stats.coarse = coarse
