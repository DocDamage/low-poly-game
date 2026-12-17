extends SceneTree
## Run after importing demo assets: godot --headless --path godot --script res://smoke_test.gd
var failures := 0

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var demo: Node = load("res://demo.tscn").instantiate()
	root.add_child(demo)
	await process_frame
	for prefix in ["TH","CT","EN"]:
		demo.load_destination(prefix)
		await process_frame
		await physics_frame
		var world: Node3D = demo.world
		var bodies := world.find_children("*", "StaticBody3D", true, false)
		var moves: Array = demo.motor.motors
		check(bodies.size() > 20, prefix+" missing static collisions")
		check(moves.size() >= 2, prefix+" missing moving pivots")
		var markers := world.find_children("MARK_*", "Node3D", true, false)
		check(markers.size() >= 3, prefix+" missing markers")
		var start: Vector3 = demo.player.global_position + Vector3.UP
		var ray := PhysicsRayQueryParameters3D.create(start,start-Vector3(0,6,0),0xffffffff,[demo.player.get_rid()])
		check(not world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty(),prefix+" spawn has no floor")
		var moved := 0
		var initial := {}
		for entry in moves:
			var b: AnimatableBody3D = entry.body
			if "Lift" in String(b.name) or "Zip" in String(b.name):
				check(b.find_children("*","CollisionShape3D",true,false).size()>0, String(b.name)+" has no moving collision")
			initial[b] = b.transform
			entry.goal = 1.0
		for i in range(30): await physics_frame
		for entry in moves:
			var b: AnimatableBody3D = entry.body
			if not b.transform.is_equal_approx(initial[b]): moved += 1
		check(moved > 0, prefix+" no movement")
		print("AVA_TEST ",prefix," static=",bodies.size()," mechanisms=",moves.size()," markers=",markers.size()," moved=",moved)
	print("AVA_TEST failures=",failures)
	quit(1 if failures else 0)
