extends Node3D
## Every building door in the layout. Leaves swing open for whoever walks up.

var world: Node3D
var live := {}
var tick := 0


func _process(dt: float) -> void:
	tick += 1
	var eye: Vector3 = world.player.focus()
	if tick % 20 == 0:
		for i in world.lay.doors.size():
			var q: Array = world.lay.doors[i]
			var near := Vector3(q[0], q[2], -q[1]).distance_squared_to(eye) < 3600.0
			if near and not live.has(i):
				live[i] = _make(q)
			elif not near and live.has(i):
				live[i].queue_free()
				live.erase(i)
	for i in live:
		var n: Node3D = live[i]
		var near: bool = n.global_position.distance_to(eye) < 2.6 or (world.sys.has("people") and world.sys.people.anyone(n.global_position, 1.8))
		var leaf: Node3D = n.get_child(0)
		var want := 1.75 if near else 0.0
		if want > 0 and leaf.rotation.y == 0.0:
			world.synth.play("door", -20)
		leaf.rotation.y = move_toward(leaf.rotation.y, want, dt * 4.5)
		leaf.get_child(1).collision_layer = 0 if leaf.rotation.y > .2 else 1


func _make(q: Array) -> Node3D:
	var n := Node3D.new()
	n.position = Vector3(q[0], q[2], -q[1])
	n.rotation.y = q[3]
	var leaf := Node3D.new()
	leaf.position.x = -q[4] / 2 + .06
	n.add_child(leaf)
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = Vector3(q[4] - .14, q[5] - .12, .06)
	m.mesh = b
	m.position = Vector3(b.size.x / 2, b.size.y / 2 + .03, 0)
	m.material_override = _paint()
	leaf.add_child(m)
	var s := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = b.size
	c.shape = bs
	c.position = m.position
	s.add_child(c)
	leaf.add_child(s)
	add_child(n)
	return n


var coat: StandardMaterial3D
func _paint() -> Material:
	if coat == null:
		coat = StandardMaterial3D.new()
		coat.albedo_color = Color("2f7f86")
		coat.roughness = .6
	return coat
