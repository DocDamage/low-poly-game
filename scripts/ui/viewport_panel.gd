class_name ViewportPanel
extends Control
## The 3D view. Routes mouse input to the camera and tools, and is the drop
## target for assets dragged from the drawer. Dropping over any other control
## (drawer, panels) never places anything; Escape cancels a drag.

signal cursor_info(info: Dictionary)

var editor: WorldEditor
var container: SubViewportContainer
var subviewport: SubViewport

var _press_pos := Vector2.ZERO
var _press_button := 0
var _dragging_camera := false
var _drag_mode := ""            # "", "move", "marquee"
var _press_uid := ""
var _marquee := Rect2()
var _drag_cancelled := false
var _drag_preview: Control
var _keys_down := {}

const DRAG_THRESHOLD := 6.0


func setup(p_editor: WorldEditor) -> void:
	editor = p_editor
	editor.tool_changed.connect(func(_tool):queue_redraw())
	focus_mode = Control.FOCUS_CLICK
	mouse_filter = Control.MOUSE_FILTER_STOP
	clip_contents = true
	container = SubViewportContainer.new()
	container.stretch = true
	container.mouse_filter = Control.MOUSE_FILTER_IGNORE
	container.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(container)
	subviewport = SubViewport.new()
	subviewport.handle_input_locally = false
	subviewport.audio_listener_enable_3d = true
	subviewport.physics_object_picking = false
	container.add_child(subviewport)
	subviewport.add_child(editor)


func vp_pos(local: Vector2) -> Vector2:
	return local / float(container.stretch_shrink)


var _mouse_pos := Vector2.ZERO     # last cursor position (root viewport coordinates)


func _input(event: InputEvent) -> void:
	if event is InputEventMouse:
		_mouse_pos = event.position


func _process(_delta: float) -> void:
	# While dragging an asset, hide the 3D preview whenever the cursor is not over
	# the 3D view (over the drawer or a panel a release cancels the placement).
	var dragging := get_viewport().gui_is_dragging()
	if dragging and editor.tool != "stamp":
		var inside := get_global_rect().has_point(_mouse_pos)
		if not inside and editor.placement.active and editor.placement._ghost.visible:
			editor.placement.hide_preview()
			cursor_info.emit({"text": "Release over the 3D view to place (over panels = cancel)"})
		if _drag_preview and is_instance_valid(_drag_preview):
			_drag_preview.modulate.a = 0.0 if inside and editor.placement.active else 0.85
	if not dragging:
		_drag_cancelled = false
	if _drag_mode == "marquee" or editor.district.stroking or editor.tool=="avenue":
		queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_DRAG_END:
		if editor and editor.tool != "stamp" and editor.placement.active:
			editor.placement.end()
		_drag_preview = null
	elif what == NOTIFICATION_MOUSE_EXIT:
		if editor and editor.tool == "stamp":
			editor.placement.hide_preview()
		elif editor and editor.tool == "road":
			editor.roads.hide_hover()
		elif editor and editor.tool == "scatter":
			editor.scatter.hide_hover()
		elif editor and editor.tool == "line":
			editor.lines.hide_hover()
		elif editor and editor.tool == "water":
			editor.water_tool.hide_hover()
		elif editor and editor.tool == "sculpt":
			editor.sculpt_tool.hide_hover()


# --- drag and drop from the drawer --------------------------------------------

func _can_drop_data(at: Vector2, data: Variant) -> bool:
	if not (data is Dictionary) or data.get("type", "") != "wb_asset" or _drag_cancelled:
		return false
	_drag_preview = data.get("preview")
	if _drag_preview:
		_drag_preview.modulate.a = 0.0     # the 3D ghost replaces the thumbnail
	if editor.tool != "select":
		editor.set_tool("select")
	if not editor.placement.begin(String(data["id"])):
		return false
	var r := editor.placement.update_at(vp_pos(at))
	_emit_cursor(at)
	return not r.is_empty() and bool(r["ok"])


func _drop_data(at: Vector2, data: Variant) -> void:
	if _drag_cancelled:
		return
	editor.placement.update_at(vp_pos(at))     # same function, same input as the preview
	var uid := editor.place_from_preview()
	editor.placement.end()
	if uid != "":
		editor.selection.set_selection([uid])
		grab_focus()


func cancel_drag() -> bool:
	if get_viewport().gui_is_dragging():
		_drag_cancelled = true
		if get_viewport().has_method("gui_cancel_drag"):
			get_viewport().call("gui_cancel_drag")
		editor.placement.end()
		return true
	return false


# --- mouse -------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		_mouse_button(event)
	elif event is InputEventMouseMotion:
		_mouse_motion(event)
	elif event is InputEventMagnifyGesture:
		editor.rig.zoom_by(1.0 / event.factor)
	elif event is InputEventPanGesture:
		editor.rig.pan_by(event.delta * 20.0)


func _mouse_button(e: InputEventMouseButton) -> void:
	var p := vp_pos(e.position)
	var m = get_tree().current_scene
	if e.pressed and e.button_index==MOUSE_BUTTON_LEFT and "hud" in m and m.hud.visible and not e.shift_pressed and (m.hud.click_problem(e.position) or m.cinema.interact(p)):
		accept_event()
		return
	if e.button_index == MOUSE_BUTTON_WHEEL_UP or e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
		if e.pressed:
			var f := 0.87 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 0.87
			if e.ctrl_pressed and editor.tool == "stamp":
				editor.placement.rotate_by(editor.rotate_step() * (1 if f < 1 else -1))
				editor.placement.update_at(p)
			elif e.ctrl_pressed and editor.tool == "scatter":
				editor.scatter.resize_by(1.0 / f)
				editor.scatter.hover(p)
				editor.brush_changed.emit()
			elif e.ctrl_pressed and editor.tool == "line":
				editor.lines.turn_by(editor.rotate_step() * (1 if f < 1 else -1))
			elif e.ctrl_pressed and editor.tool == "water":
				editor.water_tool.resize_by(1.0 / f)
				editor.water_tool.hover(p)
				editor.brush_changed.emit()
			elif e.ctrl_pressed and editor.tool == "sculpt":
				editor.sculpt_tool.resize_by(1.0 / f)
				editor.sculpt_tool.hover(p)
				editor.brush_changed.emit()
			else:
				var cp := PlacementTool.cursor_point(editor.world, editor.rig, p, "ground")
				editor.rig.zoom_by(f, cp.get("point"))
		accept_event()
		return
	if e.pressed:
		grab_focus()
		_press_pos = e.position
		_press_button = e.button_index
		_dragging_camera = false
		if e.button_index == MOUSE_BUTTON_LEFT and not e.alt_pressed:
			if editor.tool == "stamp":
				editor.placement.update_at(p)
				var uid := editor.place_from_preview()
				if uid != "":
					editor.message.emit("Placed %s. Click again to stamp another; right-click or Esc to stop." % editor.placement.entry.get("name", ""), "info")
			elif editor.tool=="avenue":
				if e.double_click and not e.ctrl_pressed:
					editor.avenues.cancel()
					editor.message.emit(editor.avenues.upgrade(p), "info")
				else:
					editor.avenues.begin(p,e.ctrl_pressed,e.shift_pressed)
			elif editor.tool == "landscape":
				editor.landscape.begin(p,e.ctrl_pressed)
			elif editor.tool == "district":
				editor.district.begin(p)
			elif editor.tool == "road":
				editor.roads.begin(p, e.ctrl_pressed, e.shift_pressed)
			elif editor.tool == "scatter":
				editor.scatter.begin(p, e.ctrl_pressed)
			elif editor.tool == "line":
				editor.lines.begin(p, e.shift_pressed)
			elif editor.tool == "water":
				editor.water_tool.begin(p, e.ctrl_pressed)
			elif editor.tool == "sculpt":
				editor.sculpt_tool.begin(p, e.ctrl_pressed, e.shift_pressed)
			else:
				_press_uid = editor.selection.pick(p)
				_drag_mode = ""
		accept_event()
		return
	# release
	if e.button_index == MOUSE_BUTTON_LEFT and editor.tool == "select" and _press_button == MOUSE_BUTTON_LEFT:
		if _drag_mode == "move":
			var msg := editor.selection.end_move()
			if msg != "":
				editor.message.emit(msg, "warn")
		elif _drag_mode == "marquee":
			var uids := editor.selection.pick_rect(_marquee_vp())
			if e.shift_pressed or e.ctrl_pressed:
				for u in editor.selection.selected:
					if not uids.has(u):
						uids.append(u)
			editor.selection.set_selection(uids)
			queue_redraw()
		elif _press_uid != "":
			if e.ctrl_pressed or e.shift_pressed:
				editor.selection.toggle_group(_press_uid)
			else:
				editor.selection.set_selection(editor.selection.pick_group(_press_uid))
		elif not (e.ctrl_pressed or e.shift_pressed):
			editor.selection.clear()
		_drag_mode = ""
	elif e.button_index == MOUSE_BUTTON_LEFT and editor.tool in ["road", "scatter", "line", "water", "sculpt", "district", "landscape", "avenue"] and _press_button == MOUSE_BUTTON_LEFT:
		var msg: String = {"road": editor.roads, "scatter": editor.scatter, "line": editor.lines, "water": editor.water_tool, "sculpt": editor.sculpt_tool, "district": editor.district, "landscape":editor.landscape,"avenue":editor.avenues}[editor.tool].finish()
		if msg != "":
			editor.message.emit(msg, "info")
	elif e.button_index == MOUSE_BUTTON_RIGHT and not _dragging_camera and editor.tool == "stamp":
		editor.set_tool("select")
		editor.message.emit("Stamp tool off.", "info")
	elif e.button_index == MOUSE_BUTTON_RIGHT and not _dragging_camera and editor.tool in ["road", "scatter", "line", "water", "sculpt", "district", "landscape", "avenue"]:
		var t: Node = {"road": editor.roads, "scatter": editor.scatter, "line": editor.lines, "water": editor.water_tool, "sculpt": editor.sculpt_tool, "district": editor.district, "landscape":editor.landscape,"avenue":editor.avenues}[editor.tool]
		if t.stroking:
			t.cancel()
		else:
			var what: String = {"road": "Road tool", "scatter": "Scatter brush", "line": "Line tool", "water": "Water tool", "sculpt": "Sculpt tool", "district": "District","landscape":"Land","avenue":"Avenue"}[editor.tool]
			editor.set_tool("select")
			editor.message.emit("%s off." % what, "info")
	queue_redraw()
	_press_button = 0
	_dragging_camera = false
	accept_event()


func _mouse_motion(e: InputEventMouseMotion) -> void:
	var p := vp_pos(e.position)
	var moved := e.position.distance_to(_press_pos) > DRAG_THRESHOLD
	var orbit := (_press_button == MOUSE_BUTTON_RIGHT and not e.shift_pressed) or (_press_button == MOUSE_BUTTON_LEFT and e.alt_pressed and not e.shift_pressed)
	var pan := _press_button == MOUSE_BUTTON_MIDDLE or (_press_button == MOUSE_BUTTON_RIGHT and e.shift_pressed) or (_press_button == MOUSE_BUTTON_LEFT and e.alt_pressed and e.shift_pressed)
	if (orbit or pan) and (moved or _dragging_camera):
		_dragging_camera = true
		if orbit:
			editor.rig.orbit_by(e.relative.x, e.relative.y)
		else:
			editor.rig.pan_by(Vector2(-e.relative.x, e.relative.y))
		return
	if editor.tool == "stamp":
		editor.placement.update_at(p)
	elif editor.tool=="avenue":
		editor.avenues.update(p,e.shift_pressed)
	elif editor.tool == "landscape":
		editor.landscape.update(p)
		queue_redraw()
	elif editor.tool == "district":
		editor.district.update(p)
	elif editor.tool == "road":
		if editor.roads.stroking:
			editor.roads.update(p, e.shift_pressed)
		else:
			editor.roads.hover(p)
	elif editor.tool == "scatter":
		if editor.scatter.stroking:
			editor.scatter.update(p)
		else:
			editor.scatter.hover(p)
	elif editor.tool == "line":
		if editor.lines.stroking:
			editor.lines.update(p, e.shift_pressed)
		else:
			editor.lines.hover(p)
	elif editor.tool == "water":
		if editor.water_tool.stroking:
			editor.water_tool.update(p)
		else:
			editor.water_tool.hover(p)
	elif editor.tool == "sculpt":
		if editor.sculpt_tool.stroking:
			editor.sculpt_tool.update(p)
		else:
			editor.sculpt_tool.hover(p)
	elif _press_button == MOUSE_BUTTON_LEFT and editor.tool == "select":
		if _drag_mode == "" and moved:
			if _press_uid != "" and not (e.ctrl_pressed or e.shift_pressed):
				if not editor.selection.selected.has(_press_uid):
					editor.selection.set_selection(editor.selection.pick_group(_press_uid))
				editor.selection.move_mode = editor.placement.mode
				_drag_mode = "move" if editor.selection.begin_move(vp_pos(_press_pos), _press_uid) else "none"
			else:
				_drag_mode = "marquee"
		if _drag_mode == "move":
			editor.selection.update_move(p)
		elif _drag_mode == "marquee":
			_marquee = Rect2(_press_pos, e.position - _press_pos).abs()
			queue_redraw()
	_emit_cursor(e.position)


func _marquee_vp() -> Rect2:
	return Rect2(_marquee.position / float(container.stretch_shrink), _marquee.size / float(container.stretch_shrink))


func _emit_cursor(local: Vector2) -> void:
	var cp := PlacementTool.cursor_point(editor.world, editor.rig, vp_pos(local), "ground")
	if cp.is_empty():
		cursor_info.emit({})
		return
	var pt: Vector3 = cp["point"]
	cursor_info.emit({"point": pt, "cell": GridMath.cell_of(pt, editor.world.spacing, editor.world.grid_origin)})


func _lot_outline(rect: Rect2,color: Color) -> void:
	var vertices := PackedVector2Array()
	for p in [rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y),rect.position]:
		var v := Vector3(p.x,editor.world.ground_y(p)+0.3,p.y)
		if editor.rig.camera.is_position_behind(v):
			return
		vertices.append(editor.rig.camera.unproject_position(v)*container.stretch_shrink)
	draw_polyline(vertices,color,2.0,true)

func _draw() -> void:
	if editor and editor.tool=="avenue":
		for control in editor.avenues.controls():
			draw_circle(control[0]*container.stretch_shrink,6,Color.AQUAMARINE)
	if editor and editor.tool=="landscape":
		var land:=editor.landscape
		var p:Variant=land.point(vp_pos(get_local_mouse_position()))
		if p!=null:
			var ring:=PackedVector2Array()
			for i in 49:
				var q:Vector2=p+Vector2.RIGHT.rotated(i*TAU/48)*land.radius
				ring.append(editor.rig.camera.unproject_position(Vector3(q.x,editor.world.ground_y(q),q.y))*container.stretch_shrink)
			draw_polyline(ring,Color.WHITE,1.5,true)
	if editor and editor.district.stroking:
		_lot_outline(editor.district.area,Color.WHITE)
		for lot in editor.district.lots:
			_lot_outline(lot,Color.AQUAMARINE)
	if _drag_mode == "marquee":
		draw_rect(_marquee, Color(1.0, 0.7, 0.25, 0.12), true)
		draw_rect(_marquee, Color(1.0, 0.7, 0.25, 0.9), false, 1.0)


func cancel_interaction() -> bool:
	queue_redraw()
	for t in [editor.avenues,editor.landscape,editor.district,editor.sculpt_tool,editor.roads, editor.scatter, editor.lines, editor.water_tool]:
		if t.stroking:
			t.cancel()
			return true
	if _drag_mode == "move":
		editor.selection.cancel_move()
		_drag_mode = "none"
		return true
	if _drag_mode == "marquee":
		_drag_mode = "none"
		queue_redraw()
		return true
	return false
