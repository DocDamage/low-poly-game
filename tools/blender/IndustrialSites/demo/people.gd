extends Node3D
## Staff and visitors: built from the game's residents, walking on baked navigation meshes and happy to talk.

const PARTS := ["Hips", "Chest", "Head", "Arm_L", "Arm_R", "Fore_L", "Fore_R", "Leg_L", "Leg_R", "Calf_L", "Calf_R"]
var world: Node3D
var models := {}
var crowd := []
var skin := StandardMaterial3D.new()
var tick := 0


func _ready() -> void:
	skin.vertex_color_use_as_albedo = true
	skin.roughness = .85
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(world.Library.root.path_join("workers.glb"), st)
	var all := doc.generate_scene(st)
	for m in all.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			m.mesh.surface_set_material(i, skin)
		m.visibility_range_end = 130.0
	for c in all.get_children():
		models[String(c.name)] = c
	for q in world.lay.people:
		spawn(q)


func spawn(q: Dictionary) -> Dictionary:
	var n: Node3D = models[q.model].duplicate()
	n.position = world.v3(q.at)
	n.rotation.y = q.rz
	add_child(n)
	var p := {"q": q, "node": n, "j": {}, "rest": {}, "leg": 0, "wait": randf() * 4, "path": PackedVector3Array(), "i": 0, "t": randf() * 9.0, "go": 0.0, "follow": false}
	for part in PARTS:
		var j := n.find_child(q.model + "_" + part, true, false)
		p.j[part] = j
		p.rest[part] = j.transform
	crowd.append(p)
	if q.get("lines", []).size():
		p.use = world.sys.uses.add(n.position, "Talk to " + q.name, talk.bind(p), 2.4)
	return p


func talk(p: Dictionary) -> void:
	p.said = (p.get("said", -1) + 1) % p.q.lines.size()
	world.say(p.q.name, p.q.lines[p.said], 6)
	p.wait = 5.0
	p.node.rotation.y = atan2(-(world.player.global_position.x - p.node.position.x), -(world.player.global_position.z - p.node.position.z))
	world.sys.uses.event("talked", {"name": p.q.name, "model": p.q.model})


func anyone(at: Vector3, r: float) -> bool:
	return crowd.any(func(p): return p.go > .1 and p.node.position.distance_squared_to(at) < r * r)


func _route(p: Dictionary, to: Vector3) -> void:
	var map := get_world_3d().navigation_map
	var way := PackedVector3Array()
	if NavigationServer3D.map_get_iteration_id(map) > 0:
		way = NavigationServer3D.map_get_path(map, p.node.position, to, true)
	p.path = way if way.size() > 1 and way[-1].distance_to(to) < 4.0 else PackedVector3Array([p.node.position, to])
	p.i = 1


func _physics_process(dt: float) -> void:
	tick += 1
	var eye: Vector3 = world.player.focus()
	for p in crowd:
		var n: Node3D = p.node
		if n.position.distance_squared_to(eye) > 22500.0:
			continue
		p.t += dt
		var speed := 0.0
		if p.follow:
			var d := n.position.distance_to(eye)
			if d > 3.0:
				if tick % 20 == 0 or p.path.is_empty():
					_route(p, eye)
				speed = 5.0 if d > 8 else 3.2
		elif p.q.walk.size() > 1:
			p.wait -= dt
			if p.wait < 0:
				if p.path.is_empty():
					p.leg = (p.leg + 1) % p.q.walk.size()
					_route(p, world.v3(p.q.walk[p.leg]))
				speed = 1.25
		if speed > 0 and p.i < p.path.size():
			var d: Vector3 = p.path[p.i] - n.position
			d.y = 0
			if d.length() < .3:
				p.i += 1
				if p.i >= p.path.size():
					p.path = PackedVector3Array()
					p.wait = randf_range(1.5, 6.0)
			else:
				n.position += d.normalized() * minf(speed * dt, d.length())
				n.rotation.y = lerp_angle(n.rotation.y, atan2(-d.x, -d.z), dt * 7)
				if tick % 3 == 0:
					n.position.y = lerpf(n.position.y, world.ground(n.position, 1.2, 4.0).y, .5)
		else:
			speed = 0.0
		p.go = move_toward(p.go, speed, dt * 6)
		if p.has("use"):
			p.use.at = n.position
		_pose(p)


func _pose(p: Dictionary) -> void:
	var w := minf(p.go / 1.4, 1.5)
	var a := sin(p.t * (4.0 + p.go * 1.6))
	var j: Dictionary = p.j
	for k in [["Leg_L", .55 * a * w], ["Leg_R", -.55 * a * w], ["Arm_L", -.5 * a * w], ["Arm_R", .5 * a * w], ["Calf_L", -.5 * maxf(0, -a) * w], ["Calf_R", -.5 * maxf(0, a) * w], ["Head", .04 * sin(p.t * .7)], ["Chest", .018 * sin(p.t * 1.6)]]:
		j[k[0]].transform = p.rest[k[0]] * Transform3D(Basis(Vector3.RIGHT, k[1]), Vector3.ZERO)
	j.Hips.position.y = p.rest.Hips.origin.y + .025 * absf(a) * w
