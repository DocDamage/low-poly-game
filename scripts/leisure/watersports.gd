extends Node3D
## Temporary harbor props and camera. Positions are in New Avalon's world metres.
const Slalom = preload("res://scripts/leisure/watersports_ski.gd")
const Drop = preload("res://scripts/leisure/watersports_bungee.gd")
const INK = "142b40"
const MILK = "fff6db"
const MINT = "4affcf"
const FIRE = "ff552f"
const GOLD = "ffca41"

var host
var sport
var water
var surface
var clock := 0.0
var done := false
var palette := {}
var message := ""
var expires := 0.0

func setup(controller, mode: String) -> void:
	host = controller
	host.cam.projection = Camera3D.PROJECTION_PERSPECTIVE
	if host.story and host.story.hud:
		var world = host.story.hud.ed.world
		water = world.get("water")
		surface = world.get("water_view")
	sport = Slalom.new() if mode == "ski" else Drop.new()
	sport.setup(self)
	sport.draw(0.0)

func step(dt: float, axis: Vector2, pressed: bool, held: bool, secondary: bool) -> void:
	if done or dt <= 0.0: return
	# Resolve the flight, cord and gate crossings even on slow frames.
	var n := ceili(dt * 90.0)
	var h := dt / n
	for i in n:
		clock += h
		sport.tick(h, axis, pressed and i == 0, held, secondary and i == 0)
		if done: return
	sport.draw(dt)

func finish(score: int, summary: String, won: bool) -> void:
	done = true
	host.result(score, summary, won)

func flash(line: String, seconds := 1.2) -> void:
	message = line
	expires = clock + seconds

func hint(line: String) -> String:
	return message if clock < expires else line

func sea(at: Vector2) -> float:
	return water.level_at(at) if water else -0.35

func group(parent: Node3D, at := Vector3.ZERO) -> Node3D:
	var node := Node3D.new()
	parent.add_child(node)
	node.position = at
	return node

func box(parent: Node3D, size: Vector3, at: Vector3, tint: String, light := false) -> MeshInstance3D:
	return host.block(parent, size, at, tint, light)

func color_mesh(parent: Node3D, mesh: Mesh, at: Vector3, tint: String, light := false) -> MeshInstance3D:
	var key := tint + str(light)
	if not palette.has(key):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(tint)
		mat.roughness = 0.5
		if light: mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		palette[key] = mat
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = palette[key]
	parent.add_child(node)
	node.position = at
	return node

func drum(parent: Node3D, at: Vector3, low: float, high: float, height: float, tint: String, light := false) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.bottom_radius = low
	mesh.top_radius = high
	mesh.height = height
	mesh.radial_segments = 12
	mesh.rings = 0
	return color_mesh(parent, mesh, at, tint, light)

func beam(parent: Node3D, a: Vector3, b: Vector3, width: float, tint: String, light := false) -> MeshInstance3D:
	var node := box(parent, Vector3(width, width, 1.0), Vector3.ZERO, tint, light)
	span(node, a, b)
	return node

func span(node: Node3D, a: Vector3, b: Vector3) -> void:
	var dir := b - a
	node.position = (a + b) * 0.5
	node.basis = Basis(Quaternion(Vector3.BACK, dir.normalized())).scaled_local(Vector3(node.scale.x, node.scale.y, dir.length()))

func marker(parent: Node3D, at: Vector3, size: float, tint: String) -> Label3D:
	var label := Label3D.new()
	label.font_size = 48
	label.outline_size = 12
	label.outline_modulate = Color(INK)
	label.modulate = Color(tint)
	label.pixel_size = size / 48.0
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	parent.add_child(label)
	label.position = at
	return label

func rider(parent: Node3D, life_jacket: bool):
	var actor = host.actor(parent)
	actor.set_process(false)
	# Straps follow the player's chest and hips, including when rolling upside down.
	var tint := FIRE if life_jacket else GOLD
	box(actor.hips, Vector3(0.36, 0.09, 0.28), Vector3(0, 0.05, 0), INK)
	for s in [-1, 1]:
		box(actor.chest, Vector3(0.08, 0.40, 0.286), Vector3(s * 0.112, 0.28, 0), tint)
	if life_jacket:
		box(actor.chest, Vector3(0.345, 0.32, 0.31), Vector3(0, 0.25, 0), FIRE)
		for y in [0.16, 0.29]:
			box(actor.chest, Vector3(0.354, 0.046, 0.325), Vector3(0, y, 0), MILK, true)
	return actor
