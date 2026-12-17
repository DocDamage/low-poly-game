extends Node3D
## A small valley to try the Wanderer in: two pads, hills, pillars and rings to fly through.

const PADS := [Vector3(0, 0, 0), Vector3(-260, 24, -420)]
var ship


func _ready() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, 38, 0)
	sun.light_energy = 1.25
	sun.light_color = Color("fff1dc")
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 160
	add_child(sun)
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := ProceduralSkyMaterial.new()
	sky.sky_top_color = Color("5b8fb8")
	sky.sky_horizon_color = Color("cfdbe0")
	sky.ground_horizon_color = Color("cfdbe0")
	sky.ground_bottom_color = Color("7c8a7a")
	env.sky = Sky.new()
	env.sky.sky_material = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = .75
	env.fog_enabled = true
	env.fog_light_color = Color("cfdbe0")
	env.fog_density = .0007
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	_block(Vector3(0, -1, 0), Vector3(3000, 2, 3000), "8fa37c")
	_block(PADS[1] + Vector3(0, -12.2, 0), Vector3(60, 24, 60), "a39a86")
	for p in PADS:
		_disc(p + Vector3.UP * .03, 19, "59636e")
		_disc(p + Vector3.UP * .05, 17.5, "cfc5ad")
		_disc(p + Vector3.UP * .07, 16.9, "59636e")
	var rng := RandomNumberGenerator.new()
	rng.seed = 28
	for i in 70:
		var a := rng.randf() * TAU
		var r := rng.randf_range(90, 1100)
		var at := Vector3(cos(a) * r, 0, sin(a) * r)
		if at.distance_to(PADS[1] * Vector3(1, 0, 1)) < 90:
			continue
		var h := rng.randf_range(10, 70) * (1.0 + r / 900.0)
		_rock(at, rng.randf_range(12, 40), h, ["8c7b66", "9a8a72", "76806c"][i % 3])
	for i in 160:
		var at := Vector3(rng.randf_range(-400, 400), 0, rng.randf_range(-400, 400))
		if at.length() > 45 and at.distance_to(PADS[1] * Vector3(1, 0, 1)) > 60:
			_tree(at, rng.randf_range(.8, 1.7))
	for p in [Vector3(0, 40, -150), Vector3(-70, 62, -290), Vector3(-200, 70, -330)]:
		var ring := MeshInstance3D.new()
		var t := TorusMesh.new()
		t.inner_radius = 20
		t.outer_radius = 22
		t.rings = 20
		t.ring_segments = 6
		ring.mesh = t
		ring.material_override = _mat("ffb347", true)
		ring.position = p
		ring.rotation_degrees = Vector3(90, 0, 0)
		add_child(ring)
	ship = load("res://spaceship.gd").new()
	add_child(ship)


func _mat(hex: String, glow := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.roughness = .9
	if glow:
		m.emission_enabled = true
		m.emission = Color(hex)
	return m


func _solid(mesh: Mesh, shape: Shape3D, at: Vector3, hex: String) -> void:
	var b := StaticBody3D.new()
	var v := MeshInstance3D.new()
	v.mesh = mesh
	v.material_override = _mat(hex)
	var c := CollisionShape3D.new()
	c.shape = shape
	b.add_child(v)
	b.add_child(c)
	b.position = at
	add_child(b)


func _block(at: Vector3, size: Vector3, hex: String) -> void:
	var m := BoxMesh.new()
	m.size = size
	var s := BoxShape3D.new()
	s.size = size
	_solid(m, s, at, hex)


func _disc(at: Vector3, r: float, hex: String) -> void:
	var v := MeshInstance3D.new()
	var m := CylinderMesh.new()
	m.top_radius = r
	m.bottom_radius = r
	m.height = .02
	m.radial_segments = 28
	v.mesh = m
	v.material_override = _mat(hex)
	v.position = at
	add_child(v)


func _rock(at: Vector3, r: float, h: float, hex: String) -> void:
	var m := CylinderMesh.new()
	m.bottom_radius = r
	m.top_radius = r * .35
	m.height = h
	m.radial_segments = 7
	m.rings = 1
	_solid(m, m.create_convex_shape(), at + Vector3.UP * (h * .5 - 1), hex)


func _tree(at: Vector3, k: float) -> void:
	for q in [[.35, .35, 2.0, 1.0, "6d5a4a"], [2.0, 0.0, 4.2, 3.8, "4f7a4a"], [1.4, 0.0, 3.0, 5.8, "5f8c52"]]:
		var v := MeshInstance3D.new()
		var m := CylinderMesh.new()
		m.bottom_radius = q[0] * k
		m.top_radius = q[1] * k
		m.height = q[2] * k
		m.radial_segments = 7
		m.rings = 1
		v.mesh = m
		v.material_override = _mat(q[4])
		v.position = at + Vector3.UP * q[3] * k
		add_child(v)
