extends Control

var editor: WorldEditor
var texture: ImageTexture
var dirty := true
var elapsed := 0.0
const RES := 192
const COLORS := {
	"road": "374355", "nature": "376743", "structure": "f6e5c1", "vehicle": "ffc157", "prefab": "dda575"
}


func setup(ed: WorldEditor) -> void:
	editor = ed
	custom_minimum_size = Vector2(164, 164)
	set_anchors_and_offsets_preset(PRESET_TOP_RIGHT)
	offset_left = -176
	offset_right = -12
	offset_top = 12
	offset_bottom = 176
	mouse_default_cursor_shape = CURSOR_POINTING_HAND
	tooltip_text = "Click to center the view. M hides the map."
	for signal_ref in [
		ed.world.objects_changed, ed.world.settings_changed, ed.world.water_changed, ed.world.terrain_changed
	]:
		signal_ref.connect(invalidate)
	ed.world.object_transformed.connect(func(_id): invalidate())
	ed.avenues.network_changed.connect(invalidate)
	ed.rig.view_changed.connect(queue_redraw)


func invalidate() -> void:
	dirty = true


func _process(dt: float) -> void:
	elapsed += dt
	if dirty and is_visible_in_tree() and elapsed > 0.35:
		elapsed = 0
		dirty = false
		_render()
		queue_redraw()


func _render() -> void:
	var world := editor.world
	var span := world.world_size
	var img := Image.create(RES, RES, false, Image.FORMAT_RGBA8)
	img.fill(Color("638260"))
	if not world.terrain.flat or not world.water.empty:
		for y in RES:
			for x in RES:
				var p := ((Vector2(x, y) + Vector2.ONE * 0.5) / RES - Vector2.ONE * 0.5) * span
				var h := world.terrain.height_at(p)
				var col := Color("638260").lightened(clampf(h * 0.014, 0, 0.7))
				img.set_pixel(x, y, Color("387ca0") if world.water.is_water(p, 0.01) else col)
	for o in world.objects.values():
		if not o.visible or not COLORS.has(o.layer):
			continue
		var r := BuilderWorld.footprint_rect(o)
		var pt := Vector2i((r.position / span + Vector2.ONE * 0.5) * RES)
		var extent := Vector2i((r.size / span * RES).ceil()).max(Vector2i.ONE)
		img.fill_rect(Rect2i(pt, extent), Color(COLORS[o.layer]))
	for route in editor.avenues.routes:
		for v in route.line:
			var px := Vector2i((Vector2(v.x, v.z) / span + Vector2.ONE * 0.5) * RES)
			img.fill_rect(
				Rect2i(px, Vector2i.ONE * maxi(1, roundi(route.width * RES / span.x))), Color(COLORS.road)
			)
	texture = ImageTexture.create_from_image(img)


func _draw() -> void:
	if texture == null:
		return
	draw_rect(Rect2(Vector2.ZERO, size), Color("222a33"))
	draw_texture_rect(texture, Rect2(Vector2.ONE * 3, size - Vector2.ONE * 6), false)
	var rig := editor.rig
	var c := (
		(
			(Vector2(rig.target.x, rig.target.z) / editor.world.world_size + Vector2.ONE * 0.5)
			* (size - Vector2.ONE * 6)
		)
		+ Vector2.ONE * 3
	)
	draw_circle(c, 3, Color.WHITE)
	draw_arc(
		c,
		clampf(rig.distance / editor.world.world_size.y * size.y * 0.45, 6, 76),
		0,
		TAU,
		48,
		Color.WHITE,
		1.3,
		true
	)
	draw_line(c, c + Vector2.UP.rotated(-deg_to_rad(rig.yaw)) * 12, Color.WHITE, 2, true)


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var p: Vector2 = (
			((event.position - Vector2.ONE * 3) / (size - Vector2.ONE * 6) - Vector2.ONE * 0.5)
			* editor.world.world_size
		)
		editor.rig.target = Vector3(p.x, editor.world.ground_y(p), p.y)
		accept_event()
