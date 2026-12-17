extends Node3D
## The maintenance cable car between the works terrace and the crest. Ride it or just watch it.

var world: Node3D
var path: RefCounted
var cabins := []
var s := 0.0
var way := 1.0
var hold := 6.0
var asset := "cablecar_cabin"


func _ready() -> void:
	path = load("res://path.gd").new(world.lay.cable.path)
	for k in 2:
		var n: Node3D = world.sys.fleet.add(asset, Vector3.ZERO)
		world.sys.fleet.still(n, asset, true)
		cabins.append(n)
	var im := ImmediateMesh.new()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("30363b")
	for off in [-2.0, 2.0]:
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP, mat)
		for i in 60:
			var t: Transform3D = path.pose(path.length * i / 59.0, 2.0, false)
			for e in [-.05, .05]:
				im.surface_add_vertex(t.origin + t.basis.x * off + Vector3.UP * e)
		im.surface_end()
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var m := MeshInstance3D.new()
	m.mesh = im
	add_child(m)
	world.sys.uses.add(path.at(0) + Vector3.DOWN * 4.4, "Ride the cable car up", ride.bind(0), 5.0)
	world.sys.uses.add(path.at(path.length) + Vector3.DOWN * 4.4, "Ride the cable car down", ride.bind(1), 5.0)


func ride(end: int) -> void:
	world.sys.uses.board(self)
	s = 0.0 if end == 0 else path.length
	way = 1.0 if end == 0 else -1.0
	hold = 1.5


func enter() -> void:
	pass


func leave() -> void:
	pass


func gauge() -> String:
	return "Cable car    %d%%" % int(s / path.length * 100)


func _physics_process(dt: float) -> void:
	var me: bool = world.player.ride == self
	hold -= dt
	if hold <= 0:
		s = clampf(s + way * dt * 7.0, 0, path.length)
		if s <= 0 or s >= path.length:
			way = -way
			hold = 8.0
			if me:
				var at = cabins[0].position + Vector3.DOWN * 4.0
				world.sys.uses.board(null)
				world.player.place(world.ground(at + cabins[0].basis.x * 3.4, 3, 9) + Vector3.UP * .2)
				world.sys.uses.event("cablecar", {})
	for k in 2:
		var t: Transform3D = path.pose(s if k == 0 else path.length - s, 2.0, false)
		var b := Basis(Vector3.UP, t.basis.get_euler().y)
		cabins[k].transform = Transform3D(b, t.origin + b.x * (-2.0 if k == 0 else 2.0) + Vector3.DOWN * 4.6)
	if me:
		world.player.global_position = cabins[0].global_position
		if not world.photo:
			world.cam.global_position = cabins[0].global_position + Vector3.UP * 1.75
			world.cam.rotation = Vector3(world.player.pitch, world.player.yaw, 0)
	global_position = Vector3.ZERO
