class_name WorldEditor
extends Node3D
## Owns the 3D world, camera, tools and history, and implements every editing
## command the UI exposes (toolbar, menus, shortcuts, properties panel).

signal message(text: String, level: String)
signal state_changed               # dirty flag, file path, undo availability
signal tool_changed(tool: String)
signal brush_changed               # the drawer selection the scatter brush and line tool use

var world: BuilderWorld
var rig: CameraRig
var placement: PlacementTool
var selection: SelectionTool
var avenues := preload("res://scripts/world/avenues.gd").new()
var landscape := preload("res://scripts/world/landscape.gd").new()
var district := preload("res://scripts/world/neighborhood.gd").new()
var roads: RoadTool
var scatter: ScatterTool
var lines: LineTool
var water_tool: WaterTool
var sculpt_tool: SculptTool
var history: History
var sun: DirectionalLight3D
var env: WorldEnvironment

var tool := "select"               # select | stamp | road | scatter | line | water | sculpt
var brush: Array = []              # asset ids picked in the drawer
var current_path := ""
var _autosave_timer: Timer


func _ready() -> void:
	env = WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.16, 0.18, 0.21)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.78, 0.82, 0.9)
	e.ambient_light_energy = 0.6
	e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.environment = e
	add_child(env)
	sun = DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-52, -38, 0)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	add_child(sun)
	world = BuilderWorld.new()
	world.name = "World"
	add_child(world)
	rig = CameraRig.new()
	rig.name = "CameraRig"
	add_child(rig)
	history = History.new(world)
	history.changed.connect(func(): state_changed.emit())
	placement = PlacementTool.new()
	placement.world = world
	placement.rig = rig
	add_child(placement)
	selection = SelectionTool.new()
	selection.world = world
	selection.rig = rig
	selection.history = history
	add_child(selection)
	selection.selection_changed.connect(world.water_view.hold)    # selected fish hold still
	avenues.editor=self
	add_child(avenues)
	landscape.editor=self
	add_child(landscape)
	district.editor = self
	add_child(district)
	roads = RoadTool.new()
	roads.name = "RoadTool"
	roads.world = world
	roads.rig = rig
	roads.history = history
	roads.editor = self
	add_child(roads)
	scatter = ScatterTool.new()
	scatter.name = "ScatterTool"
	scatter.world = world
	scatter.rig = rig
	scatter.history = history
	scatter.placement = placement
	add_child(scatter)
	lines = LineTool.new()
	lines.name = "LineTool"
	lines.world = world
	lines.rig = rig
	lines.history = history
	lines.placement = placement
	add_child(lines)
	water_tool = WaterTool.new()
	water_tool.name = "WaterTool"
	water_tool.world = world
	water_tool.rig = rig
	water_tool.editor = self
	add_child(water_tool)
	sculpt_tool = SculptTool.new()
	sculpt_tool.name = "SculptTool"
	sculpt_tool.world = world
	sculpt_tool.rig = rig
	sculpt_tool.editor = self
	add_child(sculpt_tool)
	world.water_changed.connect(_apply_weather)
	placement.face_street = bool(Settings.get_value("face_street", true))
	world.settings_changed.connect(_sync_camera_limit)
	_sync_camera_limit()
	world.spacing = float(Settings.get_value("grid_spacing", 1.0))
	world.overlap_mode = String(Settings.get_value("overlap_mode", "same_layer"))
	world.set_grid(world.spacing, Vector2.ZERO, true, true)
	rig.reset_view(world.world_size)
	rig.snap_to_target()
	apply_quality(String(Settings.get_value("quality", "medium")))
	_autosave_timer = Timer.new()
	_autosave_timer.wait_time = maxf(0.5, float(Settings.get_value("autosave_minutes", 3.0))) * 60.0
	_autosave_timer.autostart = true
	_autosave_timer.timeout.connect(_autosave)
	add_child(_autosave_timer)
	Catalog.catalog_changed.connect(_on_catalog_changed)
	Indexer.finished.connect(_on_index_finished)
	TextureLibrary.shared().scanned.connect(_on_textures_scanned)


## Keeps how far the camera may pan in step with the world size, however the
## size changed (World settings, opening a file, New). Never below 500 m, so a
## small world still has room around it.
func _sync_camera_limit() -> void:
	rig.world_limit = maxf(500.0, maxf(world.world_size.x, world.world_size.y))


## After indexing, re-resolve every object that is not showing its model
## (a load can fail while its file is being rebuilt).
func _on_index_finished(_summary: Dictionary) -> void:
	var ids := {}
	for o in world.objects.values():
		if (o.missing or not o.loaded) and Catalog.has_asset(o.asset_id):
			ids[o.asset_id] = true
	if not ids.is_empty():
		world.refresh_assets(ids)


## Texture folders were rescanned: show finishes whose texture set has turned up.
func _on_textures_scanned() -> void:
	for o in world.objects.values():
		if not (o as PlacedObject).finish().is_empty():
			(o as PlacedObject).refresh_finish()
	world.grid_view.set_ground(world.ground)


## Ground colour and texture (from the properties panel). Not an undo step, like
## the other world settings; it marks the world as changed.
## Changes the world's ground (colour, texture) as one undo step. `before`:
## the ground before a preview began (see preview_ground); `merge`: join the
## step to the last one if it has the same name.
func set_ground(g: Dictionary, action := "Ground texture", before: Variant = null, merge := false) -> void:
	var b: Dictionary = before if before is Dictionary else world.ground.duplicate(true)
	history.commit_setting(action, world.set_ground, b, g.duplicate(true), merge)


## Shows a ground while a slider is dragged, without an undo step.
func preview_ground(g: Dictionary) -> void:
	world.set_ground(g)


# --- water -------------------------------------------------------------------------------

## A Water tool stroke as one undo step: the painted cells, the ground dug out or
## banked up for a lake (`t_before` / `t_after`, may be empty), and the rocks,
## plants and boats in `area` that settle onto the new bed, float, or stand on dry
## land again.
func commit_water_region(action: String, before: Dictionary, after: Dictionary, area: Rect2,
		t_before: Dictionary = {}, t_after: Dictionary = {}) -> void:
	var set_state := func(w: Dictionary, t: Dictionary) -> void:
		if not t.is_empty():
			world.terrain.set_region(t)
		world.water.set_region(w)
	var ch := rest_changes(area, set_state.bind(before, t_before), set_state.bind(after, t_after))
	history.commit_custom(action,
		[set_state.bind(after, t_after), world.apply_records.bind(ch[1], [])],
		[set_state.bind(before, t_before), world.apply_records.bind(ch[0], [])])


## A Sculpt stroke as one undo step: the heights, and what stands on the ground
## there moving up or down with it.
func commit_terrain(action: String, before: Dictionary, after: Dictionary, area: Rect2) -> void:
	var ch := rest_changes(area, world.terrain.set_region.bind(before), world.terrain.set_region.bind(after))
	history.commit_custom(action,
		[world.terrain.set_region.bind(after), world.apply_records.bind(ch[1], [])],
		[world.terrain.set_region.bind(before), world.apply_records.bind(ch[0], [])])
	var center:=area.get_center()
	var sound=get_tree().current_scene.soundscape
	var event:="Actions_Raise_Ground" if "raise" in action else ("Actions_Lower_Ground" if "lower" in action else "Actions_Flatten_Ground")
	sound.play(event,Vector3(center.x,world.ground_y(center),center.y),"tools")


## Water settings from the properties panel, as one undo step (like the ground).
## A new depth or level moves what rests on the bed or floats along with it.
func set_water_settings(s: Dictionary, action := "Water", before: Variant = null, merge := false) -> void:
	var b: Dictionary = before if before is Dictionary else world.water.settings.duplicate(true)
	var a := s.duplicate(true)
	if a == b:
		return
	var ch := [[], []]
	if a.get("depth") != b.get("depth") or a.get("level") != b.get("level"):
		ch = rest_changes(world.world_rect(), world.set_water_settings.bind(b), world.set_water_settings.bind(a), "", true)
	history.commit_custom(action,
		[world.set_water_settings.bind(a), world.apply_records.bind(ch[1], [])],
		[world.set_water_settings.bind(b), world.apply_records.bind(ch[0], [])], merge)


## Shows water settings while a slider is dragged, without an undo step.
func preview_water_settings(s: Dictionary) -> void:
	world.set_water_settings(s)


## Objects in `area` that rest where the ground and the water put them (on the
## ground, on the bed, afloat) before `old_state`, and where they rest after
## `new_state`. Returns [records before, records after] for those that move.
## `water_only`: only what water moves (a new depth changes nothing on land).
## `skip`: uids left alone (the caller moves them itself).
func rest_changes(area: Rect2, old_state: Callable, new_state: Callable, only_asset := "", water_only := false, skip: Dictionary = {}) -> Array:
	old_state.call()
	var resting := []
	for o in world.objects.values():
		if only_asset != "" and o.asset_id != only_asset:
			continue
		if skip.has(o.uid):
			continue
		var r := BuilderWorld.footprint_rect(o)
		if not area.intersects(r, true):
			continue
		if water_only and only_asset == "" and WaterMap.behaviour(Catalog.get_asset(o.asset_id), o.layer) == "none":
			continue
		var f := follow_of(o, water_only or only_asset != "")
		if not f.is_empty():
			resting.append([o, f])
	new_state.call()
	var before := []
	var after := []
	for pair in resting:
		var o: PlacedObject = pair[0]
		var y := followed_y(o, pair[1])
		if absf(y - o.position.y) > 0.005:
			var rec: Dictionary = o.to_record()
			before.append(rec.duplicate(true))
			rec["position"] = WBUtil.vec3_to_arr(Vector3(o.position.x, y, o.position.z))
			after.append(rec)
	return [before, after]


## How an object follows the ground when it changes, decided on the ground as it is
## now: {"rest": true} if it stands on the ground (or on the bed, or afloat),
## {"ride": h, "y": y} if it stands on a road tile that bends with the ground, such as
## a lamp on the pavement (h: the ground under it now, y: its height now; it moves as
## much as that ground does), or {} if it stays where it is. `rest_only`: never "ride".
func follow_of(o: PlacedObject, rest_only := false) -> Dictionary:
	if absf(o.position.y - world.object_rest_y(o)) < 0.03:
		return {"rest": true}
	if rest_only or BendKeeper.LAYERS.has(o.layer):
		return {}
	var fc := o.footprint_center()
	var p := Vector2(fc.x, fc.z)
	var here := world.terrain.height_at(p)
	for t in world.query_aabb(AABB(Vector3(p.x - 0.01, -1.0e6, p.y - 0.01), Vector3(0.02, 2.0e6, 0.02))):
		if t == o or not BendKeeper.LAYERS.has(t.layer) or not BuilderWorld.footprint_rect(t).has_point(p):
			continue
		var base: Variant = world.bends.rest_base(t)
		if base == null:
			continue
		var above: float = o.position.y - (t.position.y + here - float(base))     # over the tile's bent base
		if above > -0.05 and above < t.size.y * t.scale.y + 0.1:
			return {"ride": here, "y": o.position.y}
	return {}


## Where an object goes once the ground has changed (see follow_of).
func followed_y(o: PlacedObject, f: Dictionary) -> float:
	if f.has("ride"):
		var fc := o.footprint_center()
		return float(f["y"]) + world.terrain.height_at(Vector2(fc.x, fc.z)) - float(f["ride"])
	return world.object_rest_y(o)


## An asset's *On water* setting ("" = automatic): every copy standing in water
## moves to where the new setting puts it, as one undo step.
func set_asset_water(asset_id: String, value: String) -> void:
	var old: Variant = Catalog.get_asset(asset_id).get("water")
	var setter := func(v: Variant): Catalog.set_asset_override(asset_id, "water", v)
	var nv: Variant = value if value != "" else null
	var ch := rest_changes(world.world_rect(), setter.bind(old), setter.bind(nv), asset_id)
	history.commit_custom("On water: %s" % {"": "automatic", "float": "floats", "sink": "sinks", "none": "stays level", "swim": "swims"}.get(value, value),
		[setter.bind(nv), world.apply_records.bind(ch[1], [])],
		[setter.bind(old), world.apply_records.bind(ch[0], [])])


## Spray and rings when an object lands in the water.
func splash_object(uid: String) -> void:
	var o := world.get_object(uid)
	if o == null:
		return
	var fc := o.footprint_center()
	world.water_view.splash(Vector3(fc.x, 0.0, fc.z), maxf(o.size.x, o.size.z) * o.scale.x)


## Rain dims the sun and lifts the ambient light a little (an overcast sky).
func _apply_weather() -> void:
	var rain := clampf(float(world.water.setting("rain")), 0.0, 1.0)
	sun.light_energy = lerpf(1.1, 0.5, rain)
	env.environment.ambient_light_energy = lerpf(0.6, 0.72, rain)


func _on_catalog_changed() -> void:
	# Re-resolve placeholders whose assets have become available (e.g. after
	# indexing or relinking the asset folder).
	var ids := {}
	for o in world.missing_objects():
		if Catalog.has_asset(o.asset_id):
			ids[o.asset_id] = true
	if not ids.is_empty():
		world.refresh_assets(ids)
	# Road kits depend on catalog assets (a kit's pack may just have been indexed).
	if not roads.stroking:
		roads.reload_kits()
		if tool == "road" and roads.kit.is_empty():
			set_tool("select")


# --- quality -----------------------------------------------------------------

func apply_quality(q: String) -> void:
	Settings.set_value("quality", q)
	world.water_view.set_quality(q)
	world.grid_view.set_quality(q)
	var vp := get_viewport()
	match q:
		"low":
			vp.scaling_3d_scale = 0.75
			vp.msaa_3d = Viewport.MSAA_DISABLED
			sun.shadow_enabled = false
		"high":
			vp.scaling_3d_scale = 1.0
			vp.msaa_3d = Viewport.MSAA_4X
			sun.shadow_enabled = true
			sun.directional_shadow_max_distance = 300.0
			RenderingServer.directional_shadow_atlas_set_size(4096, true)
		_:
			vp.scaling_3d_scale = 1.0
			vp.msaa_3d = Viewport.MSAA_2X
			sun.shadow_enabled = true
			sun.directional_shadow_max_distance = 160.0
			RenderingServer.directional_shadow_atlas_set_size(2048, true)


# --- tools -------------------------------------------------------------------

func set_tool(t: String) -> void:
	if t == "stamp" and placement.asset_id == "":
		var last := String(Settings.get_value("stamp_asset", ""))
		if last == "" or not placement.begin(last):
			message.emit("Pick an asset in the drawer first (double-click an item to stamp it).", "warn")
			return
	if t == "road" and not roads.activate():
		message.emit("No road kit can be used: %s" % _road_kit_problems(), "warn")
		tool_changed.emit(tool)
		return
	if (t == "scatter" or t == "line") and not _arm_brush_tool(t):
		tool_changed.emit(tool)
		return
	if t != "landscape": landscape.cancel()
	if t != "district":
		district.cancel()
	if t != "road":
		roads.deactivate()
	if t != "scatter":
		scatter.deactivate()
	if t != "line":
		lines.deactivate()
	if t == "water":
		water_tool.activate()
	else:
		water_tool.deactivate()
	if t == "sculpt":
		sculpt_tool.activate()
	else:
		sculpt_tool.deactivate()
	if t != "stamp":
		placement.end()
	tool = t
	tool_changed.emit(tool)


## The assets the scatter brush and line tool use: the drawer selection, or the
## last stamped asset when nothing is picked.
func brush_ids() -> Array:
	if not brush.is_empty():
		return brush
	var last := placement.asset_id if placement.asset_id != "" else String(Settings.get_value("stamp_asset", ""))
	return [last] if last != "" else []


func _arm_brush_tool(t: String) -> bool:
	var ids := brush_ids()
	var ok := false
	if not ids.is_empty():
		ok = scatter.set_assets(ids) and scatter.activate() if t == "scatter" else lines.set_assets(ids) and lines.activate()
	if not ok:
		message.emit("Pick the asset(s) for the %s in the drawer first (Ctrl+click picks several)." % ("scatter brush" if t == "scatter" else "line tool"), "warn")
	return ok


## The drawer selection changed.
func set_brush(ids: Array) -> void:
	brush = ids.duplicate()
	if tool == "scatter":
		scatter.set_assets(brush_ids())
	elif tool == "line":
		lines.set_assets(brush_ids())
	brush_changed.emit()


func set_face_street(on: bool) -> void:
	placement.face_street = on
	Settings.set_value("face_street", on)


func _road_kit_problems() -> String:
	if roads.kits.is_empty():
		return "data/road_kits.json lists no kits."
	var out := []
	for k in roads.kits:
		out.append("%s: %s" % [k["name"], roads.problem(k)])
	return "; ".join(out)


## Chooses the road kit and switches to the Road tool.
func set_road_kit(id: String) -> void:
	if roads.kits.is_empty():
		roads.reload_kits()
	if roads.set_kit(id):
		set_tool("road")
	else:
		tool_changed.emit(tool)


func arm_stamp(asset_id: String) -> void:
	if placement.begin(asset_id):
		roads.deactivate()
		scatter.deactivate()
		lines.deactivate()
		Settings.set_value("stamp_asset", asset_id)
		tool = "stamp"
		tool_changed.emit(tool)


## Places one instance at the last previewed transform. Returns the uid or "".
const Landmarks=preload("res://scripts/world/landmarks.gd")
func place_from_preview() -> String:
	var rec := placement.make_record()
	if rec.is_empty():
		var why := String(placement.last.get("reason", ""))
		message.emit("Not placed: %s" % (why if why != "" else "no valid position"), "warn")
		return ""
	var main = get_tree().current_scene
	if "hud" in main:
		main.hud.prepare(rec)
		if rec.layer=="structure" and placement.last.has("rect") and main.ops.occupied(placement.last.rect):
			message.emit("Not placed: reserved for a city facility.","warn")
			return ""
		var s: Dictionary = main.management.state()
		if s.get("active",false) and rec.layer=="structure":
			var pending := 0
			var landmark:=Landmarks.spec(rec.asset.id)
			if not landmark.is_empty() and s.people<landmark.pop:
				message.emit("Requires %d residents"%landmark.pop,"warn")
				return ""
			for obj in world.objects.values():
				if obj.layer=="structure" and not s.built.has(obj.uid):
					pending+=Landmarks.cost(obj.asset_id)
			var price:=Landmarks.cost(rec.asset.id)
			if s.cash-pending<price:
				message.emit("Need $%d for construction."%price, "warn")
				return ""
	history.commit("Place %s" % placement.entry.get("name", "object"), [], [rec])
	splash_object(rec["uid"])
	if rec.layer=="structure" and "hud" in main and main.hud.visible:
		var obj:=world.get_object(rec.uid)
		if obj:
			var rise:=func():
				if obj._model:
					obj._model.scale.y=0.015
					obj._model.create_tween().tween_property(obj._model,"scale:y",1.0,2.4).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
			if obj.loaded:
				rise.call()
			else:
				obj.model_loaded.connect(rise,CONNECT_ONE_SHOT)
	Settings.push_recent(placement.entry["id"])
	return rec["uid"]


func rotate_step() -> float:
	return float(Settings.get_value("rotation_step", 90.0))


# --- selection commands ----------------------------------------------------------

func delete_selected() -> void:
	if selection.selected.is_empty():
		return
	var before := world.get_records(selection.selected)
	selection.clear()
	history.commit("Delete %d object(s)" % before.size(), before, [])
	message.emit("Deleted %d object(s). Ctrl+Z to undo." % before.size(), "info")


func duplicate_selected() -> void:
	if selection.selected.is_empty():
		return
	var recs := world.get_records(selection.selected)
	var box := selection.selection_aabb()
	var step := maxf(world.spacing, ceilf(box.size.x / world.spacing) * world.spacing)
	var copies := []
	var lots := {}
	for r in recs:
		var c: Dictionary = r.duplicate(true)
		c["uid"] = world.new_uid()
		if c.has("lot"):
			if not lots.has(c.lot):
				lots[c.lot] = c.uid
			c.lot = lots[c.lot]
		var p := WBUtil.arr_to_vec3(c["position"])
		p.x += step
		c["position"] = WBUtil.vec3_to_arr(p)
		copies.append(c)
	history.commit("Duplicate %d object(s)" % copies.size(), [], copies)
	selection.set_selection(copies.map(func(c): return c["uid"]))
	message.emit("Duplicated %d object(s) next to the original." % copies.size(), "info")


## A complete lot rotates as one rigid group.
func rotate_selected(deg: float) -> void:
	if selection.selected.is_empty():
		return
	var before := world.get_records(selection.selected)
	var after := []
	var lot = before[0].get("lot")
	var grouped := lot != null and before.size() > 1 and before.all(func(item): return item.get("lot") == lot)
	var pivot := selection.selection_aabb().get_center()
	for uid in selection.selected:
		var o := world.get_object(uid)
		var center := o.footprint_center()
		var bottom := o.world_aabb().position.y
		var b := Basis(Vector3.UP, deg_to_rad(deg)) * o.transform.basis
		var r := PlacementTool.solve(world, o.size, o.footprint_override, b, center, bottom, o.layer, {uid: true})
		var rec := o.to_record()
		rec["position"] = WBUtil.vec3_to_arr((r["transform"] as Transform3D).origin)
		if grouped:
			rec.position = WBUtil.vec3_to_arr(pivot + (o.position - pivot).rotated(Vector3.UP, deg_to_rad(deg)))
		var rd := WBUtil.arr_to_vec3(rec["rotation_deg"])
		rd.y = wrapf(rd.y + deg, -180.0, 180.0)
		rec["rotation_deg"] = WBUtil.vec3_to_arr(rd)
		after.append(rec)
	history.commit("Rotate", before, after)


func raise_selected(dy: float) -> void:
	_offset_selected(Vector3(0, dy, 0), "Change height")


func nudge_selected(dx: float, dz: float) -> void:
	# Nudge along the screen axes of the current camera yaw, snapped to 90 deg.
	var yaw := snappedf(rig.yaw, 90.0)
	var v := Basis(Vector3.UP, deg_to_rad(yaw)) * Vector3(dx, 0, dz)
	_offset_selected(Vector3(roundf(v.x * 1000) / 1000, 0, roundf(v.z * 1000) / 1000) * world.spacing, "Nudge")


func _offset_selected(d: Vector3, action: String) -> void:
	if selection.selected.is_empty():
		return
	var before := world.get_records(selection.selected)
	var after := []
	for r in before:
		var c: Dictionary = r.duplicate(true)
		c["position"] = WBUtil.vec3_to_arr(WBUtil.arr_to_vec3(c["position"]) + d)
		after.append(c)
	history.commit(action, before, after)


## Undoable edit of one or more record fields from the properties panel.
## A null value removes the field.
func edit_records(uids: Array, changes: Dictionary, action: String) -> void:
	var before := world.get_records(uids)
	var after := []
	for r in before:
		var c: Dictionary = r.duplicate(true)
		for k in changes:
			if changes[k] == null:
				c.erase(k)
			else:
				c[k] = changes[k]
		after.append(c)
	history.commit(action, before, after)


func focus_selection() -> void:
	if selection.selected.is_empty():
		if world.objects.is_empty():
			rig.reset_view(world.world_size)
			return
		var all := AABB()
		var first := true
		for o in world.objects.values():
			all = o.world_aabb() if first else all.merge(o.world_aabb())
			first = false
		rig.focus_aabb(all)
		return
	rig.focus_aabb(selection.selection_aabb())


func undo() -> void:
	selection.cancel_move()
	var n := history.undo()
	message.emit("Undo: %s" % n if n != "" else "Nothing to undo", "info")


func redo() -> void:
	var n := history.redo()
	message.emit("Redo: %s" % n if n != "" else "Nothing to redo", "info")


# --- files -------------------------------------------------------------------

func is_dirty() -> bool:
	return history.is_dirty()


func new_world() -> void:
	selection.clear()
	placement.end()
	landscape.cancel()
	world.clear_world()
	landscape.reset()
	world.world_name = "Untitled world"
	world.set_world_size(BuilderWorld.DEFAULT_SIZE)
	world.set_grid(float(Settings.get_value("grid_spacing", 1.0)), Vector2.ZERO, true, true)
	world.set_place_height(0.0)
	world.set_ground({})
	world.water.clear()
	world.terrain.clear()
	world.set_water_settings({})
	rig.reset_view(world.world_size)
	current_path = ""
	history.clear()
	set_tool("select")
	message.emit("New empty world.", "info")


func save_world(path: String) -> bool:
	if not path.ends_with(".json"):
		path += "." + WorldIO.EXT
	if world.world_name == "Untitled world" or current_path == "":
		world.world_name = path.get_file().trim_suffix("." + WorldIO.EXT).trim_suffix(".json")
	var err := WorldIO.save(path, world, rig)
	if err != OK:
		message.emit("Could not save %s (error %d)." % [path, err], "error")
		return false
	current_path = path
	history.mark_saved()
	Settings.push_recent_world(path)
	Settings.set_value("last_world", path)
	message.emit("Saved %s (%d objects)." % [path.get_file(), world.objects.size()], "info")
	return true


## Returns missing asset ids (empty when everything resolved), or null on error.
func open_world(path: String) -> Variant:
	var r := WorldIO.read(path)
	if not r["ok"]:
		message.emit(String(r["error"]), "error")
		return null
	selection.clear()
	placement.end()
	set_tool("select")
	var missing := WorldIO.apply(r["data"], world, rig)
	landscape.reset(world.cover_png)
	current_path = path if not path.begins_with(WorldIO.RECOVERY_DIR) else ""
	history.clear()
	if current_path != "":
		Settings.push_recent_world(path)
		Settings.set_value("last_world", path)
	else:
		history.mark_dirty()
	message.emit("Opened %s: %d objects%s." % [path.get_file(), world.objects.size(),
		", %d missing asset(s)" % missing.size() if not missing.is_empty() else ""], "warn" if not missing.is_empty() else "info")
	state_changed.emit()
	return missing


func _autosave() -> void:
	if history.is_dirty():
		var p := WorldIO.write_recovery(world, rig, current_path)
		message.emit("Recovery backup written (%s)." % p.get_file(), "info")
