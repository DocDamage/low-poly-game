extends Node3D
## A dim vault to meet the creatures in. WASD, mouse, E to tap the glass.

var tanks := {}
var body: CharacterBody3D
var cam: Camera3D
var prompt: Label
var yaw := 0.0
var pitch := 0.0
var override := {}
var flicker: OmniLight3D
var clock := 0.0


func _ready() -> void:
	var data: Dictionary = (load("res://AlienTanks.info.json") as JSON).data
	var pack: Node3D = load("res://AlienTanks.glb").instantiate()
	add_child(pack)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("10161e")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("7f9bb0")
	env.ambient_light_energy = .7
	env.glow_enabled = true
	env.glow_intensity = .5
	env.fog_enabled = true
	env.fog_light_color = Color("1c2a36")
	env.fog_density = .018
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	_box(Vector3(0, -.1, 0), Vector3(24, .2, 22), "39424c")
	_box(Vector3(0, 6.1, 0), Vector3(24, .2, 22), "252d37")
	for q in [[Vector3(0, 3, -11), Vector3(24, 6, .4)], [Vector3(0, 3, 11), Vector3(24, 6, .4)], [Vector3(-12, 3, 0), Vector3(.4, 6, 22)], [Vector3(12, 3, 0), Vector3(.4, 6, 22)]]:
		_box(q[0], q[1], "46525e")
	for k in 6:
		for x in [-11.6, 11.6]:
			_box(Vector3(x, 3, -9.5 + k * 3.8), Vector3(.7, 6, .5), "56626f")
		_box(Vector3(0, 5.8, -9.5 + k * 3.8), Vector3(23, .4, .4), "333d48")
	for p in [Vector3(0, 5.2, 4), Vector3(0, 5.2, -4)]:
		var l := OmniLight3D.new()
		l.position = p
		l.light_color = Color("9fc4d8")
		l.omni_range = 12
		l.light_energy = 1.8
		add_child(l)
	flicker = OmniLight3D.new()
	flicker.light_color = Color("ff5a4a")
	flicker.omni_range = 5
	add_child(flicker)
	_person()
	for n in data.vault:
		var node := pack.get_node(n) as Node3D
		var at: Array = data.vault[n]
		node.position = Vector3(at[0], 0, -at[1])
		node.rotation = Vector3(0, deg_to_rad(at[2]), 0)
		_bump(node, n)
		var tag: String = n.trim_prefix("Tank_")
		if data.tanks.has(tag):
			tanks[tag] = load("res://alien_tank.gd").attach(node, data.tanks[tag], cam)
	tanks.Hatchling.light_sleeper = true
	tanks.Choir.wake_distance = 5.5
	flicker.position = (pack.get_node("Tank_Nine") as Node3D).position + Vector3.UP * 3.2


func _box(at: Vector3, size: Vector3, hex: String) -> void:
	var b := StaticBody3D.new()
	var v := MeshInstance3D.new()
	var m := BoxMesh.new()
	m.size = size
	v.mesh = m
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(hex)
	mat.roughness = .85
	v.material_override = mat
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	b.add_child(v)
	b.add_child(c)
	b.position = at
	add_child(b)


func _bump(node: Node3D, n: String) -> void:
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	if n.begins_with("Tank_") and n != "Tank_Burrower":
		var s := CylinderShape3D.new()
		s.radius = .8 if n == "Tank_Hatchling" else 1.28
		s.height = 4
		c.shape = s
	else:
		var s := BoxShape3D.new()
		s.size = {"Tank_Burrower": Vector3(3.2, 4, 2), "Lab_ControlDesk": Vector3(2.6, 4, .85), "Lab_Pump": Vector3(1.3, 4, .8), "Lab_SampleRack": Vector3(1.8, 4, .5)}.get(n, Vector3(.4, 4, .4))
		c.shape = s
	c.position.y = 2
	b.add_child(c)
	node.add_child(b)


func _person() -> void:
	body = CharacterBody3D.new()
	var c := CollisionShape3D.new()
	var s := CapsuleShape3D.new()
	s.radius = .3
	s.height = 1.75
	c.shape = s
	c.position.y = .875
	body.add_child(c)
	add_child(body)
	body.position = Vector3(0, .05, -9.2)
	yaw = PI
	cam = Camera3D.new()
	cam.position.y = 1.6
	cam.near = .05
	cam.fov = 70
	body.add_child(cam)
	cam.make_current()
	var layer := CanvasLayer.new()
	add_child(layer)
	prompt = Label.new()
	prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	prompt.position.y -= 70
	prompt.add_theme_font_size_override("font_size", 26)
	prompt.add_theme_color_override("font_outline_color", Color(.05, .07, .1))
	prompt.add_theme_constant_override("outline_size", 7)
	layer.add_child(prompt)


func nearest() -> Node:
	var best: Node = null
	var d := 2.6
	for t in tanks.values():
		var q: float = (t.tank.global_position - body.global_position).length()
		if q < d:
			d = q
			best = t
	return best


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= e.relative.x * .0028
		pitch = clampf(pitch - e.relative.y * .0028, -1.4, 1.4)
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		elif e.physical_keycode == KEY_E and nearest():
			nearest().tap()


func _physics_process(dt: float) -> void:
	var key := func(k: Key) -> float: return 1.0 if Input.is_physical_key_pressed(k) else 0.0
	var move := Vector3(key.call(KEY_D) - key.call(KEY_A), 0, key.call(KEY_S) - key.call(KEY_W)).limit_length(1)
	var want := Basis(Vector3.UP, yaw) * move * (5.5 if key.call(KEY_SHIFT) > 0 else 3.2)
	body.velocity = Vector3(want.x, body.velocity.y - 12 * dt, want.z)
	body.move_and_slide()


func _process(dt: float) -> void:
	clock += dt
	body.rotation.y = yaw
	cam.rotation.x = pitch
	flicker.light_energy = 1.3 if sin(clock * 2.2) > -.2 and int(clock * 13) % 9 != 0 else .15
	var t := nearest()
	prompt.text = "%s\nE  tap the glass" % t.info.name.capitalize() if t else ""
