extends Node3D
## Authoring pivots are transferred into physics-driven bodies; no actions added to InputMap.
var motors: Array[Dictionary] = []
var elapsed := 0.0
func install(root: Node3D) -> void:
	for pivot in root.find_children("MOVE_*", "Node3D", true, false):
		var body := AnimatableBody3D.new()
		var original_name := pivot.name
		pivot.name = String(original_name) + "_source"
		body.name = original_name
		body.sync_to_physics = false
		pivot.get_parent().add_child(body)
		body.transform = pivot.transform
		for child in pivot.get_children():
			child.reparent(body, true)
		for static_node in body.find_children("*", "StaticBody3D", true, false):
			for shape in static_node.find_children("*", "CollisionShape3D", true, false):
				shape.reparent(body, true)
			static_node.queue_free()
		pivot.queue_free()
		body.sync_to_physics = true
		motors.append({"body":body,"home":body.transform,"value":0.0,"goal":0.0})
	print("AVA_MECHANISMS ", motors.size())
func toggle_nearest(point: Vector3, radius := 8.0) -> String:
	var closest: Dictionary = {}
	var distance := radius
	for m in motors:
		var b: AnimatableBody3D = m.body
		var n := String(b.name)
		if not ("Lift" in n or "Zip" in n or "Fan" in n): continue
		var d := b.global_position.distance_to(point)
		if d < distance:
			closest = m
			distance = d
	if closest.is_empty(): return "No controllable mechanism nearby"
	var b: AnimatableBody3D = closest.body
	var n := String(b.name)
	closest.goal = fmod(float(closest.goal) + 1.0, 15.0 if "CT_Lift" in n else 2.0)
	return "%s → %d" % [n, closest.goal]
func _physics_process(delta: float) -> void:
	elapsed += delta
	for m in motors:
		var b: AnimatableBody3D = m.body
		var name_id := String(b.name)
		var home: Transform3D = m.home
		var t := home
		var speed := 0.4 if "Lift" in name_id else 0.12
		m.value = move_toward(float(m.value),float(m.goal),delta*speed)
		var q: float = m.value
		if "TH_Lift" in name_id: t.origin.y += 8*q
		elif "CT_Lift" in name_id: t.origin.y += 12*q
		elif "TH_Zip" in name_id: t.origin += Vector3(48,-51.8,-2.25)*q
		elif "CT_Gear" in name_id:
			var idx := int(name_id.get_slice("_",3))
			var speeds := [0.6,-0.873,0.6,-0.889,0.6,-1.108]
			t.basis = home.basis * Basis(Vector3.UP, elapsed*speeds[idx % 6])
		elif "CT_Pendulum" in name_id:
			t.basis = home.basis * Basis(Vector3.FORWARD, sin(elapsed*0.42)*0.23)
		elif "CT_Minute" in name_id or "CT_Hour" in name_id:
			var a := elapsed*TAU/60.0
			if "Hour" in name_id: a /= 12.0
			t.basis = home.basis * Basis(Vector3.BACK,a)
		elif "CT_Bell" in name_id:
			t.basis = home.basis * Basis(Vector3.RIGHT,sin(elapsed*2.2)*0.12)
		elif "EN_Fan" in name_id:
			t.basis = home.basis * Basis(Vector3.UP,elapsed*5.0*q)
		b.transform = t
