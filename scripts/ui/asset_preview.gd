class_name AssetPreview
extends SubViewportContainer
## Larger live 3D preview of the selected asset (slowly turning, drag to rotate).

var _vp: SubViewport
var _cam: Camera3D
var _holder: Node3D
var _aabb := AABB()
var _yaw := 35.0
var _asset := ""
var _auto := true
var _label: Label


func _ready() -> void:
	stretch = true
	custom_minimum_size = Vector2(200, 110)
	_vp = SubViewport.new()
	_vp.own_world_3d = true
	_vp.transparent_bg = false
	_vp.msaa_3d = Viewport.MSAA_4X
	add_child(_vp)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color("16191d")
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.85, 0.88, 0.95)
	e.ambient_light_energy = 0.55
	env.environment = e
	_vp.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	_vp.add_child(sun)
	_cam = Camera3D.new()
	_vp.add_child(_cam)
	_holder = Node3D.new()
	_vp.add_child(_holder)
	_label = Label.new()
	_label.set_anchors_preset(Control.PRESET_CENTER)
	_label.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	add_child(_label)
	gui_input.connect(_on_input)


func show_asset(id: String) -> void:
	_asset = id
	for c in _holder.get_children():
		c.queue_free()
	if id == "":
		_label.text = "No asset selected"
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
		return
	_label.text = "Loading…"
	AssetCache.request(id, func(aid: String, ok: bool):
		if aid != _asset:
			return
		if not ok:
			_label.text = "Model unavailable"
			return
		var inst := AssetCache.instantiate(aid)
		if inst == null:
			return
		_label.text = ""
		_holder.add_child(inst)
		_aabb = WBUtil.tree_aabb(inst, _holder)
		_vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
		_frame())


func _process(delta: float) -> void:
	if _auto and _asset != "" and is_visible_in_tree():
		_yaw += delta * 20.0
		_frame()


func _frame() -> void:
	if _aabb.size == Vector3.ZERO:
		return
	Thumbnailer.frame_camera(_cam, _aabb, _yaw, -25.0)


func _on_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_auto = false
		_yaw -= e.relative.x * 0.6
		_frame()
	elif e is InputEventMouseButton and e.double_click:
		_auto = true
