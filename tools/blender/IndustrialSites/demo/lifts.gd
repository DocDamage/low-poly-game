extends Node3D
## Lift cars with landing calls, sliding leaves and a floor panel. The dam's cars serve twelve levels and the crest.

const SPEED := 7.0
var world: Node3D
var cars := []


func _ready() -> void:
	for q in world.lay.lifts:
		var n: Node3D = world.lib.rig(q.car)
		n.rotation.y = q.rz
		add_child(n)
		var body: PhysicsBody3D = world.sys.fleet.still(n, q.car, true)
		body.sync_to_physics = false
		var c := {"q": q, "node": n, "y": float(q.stops[0][0]), "to": 0, "at": 0, "open": 1.0, "wait": 0.0, "gates": [], "v": 0.0}
		n.position = Vector3(q.at[0], c.y, -q.at[1])
		cars.append(c)
		var out := Basis(Vector3.UP, q.rz) * Vector3(0, 0, 2.6 if q.car == "lift_car" else 3.6)
		for k in q.stops.size():
			var p := n.position + out
			p.y = q.stops[k][0]
			world.sys.uses.add(p, func(): return "Call the %s" % q.name.to_lower() if c.at != k or c.to != k else "%s is here" % q.name, func(): c.to = k, 2.2)
			c.gates.append(_gate(q, n.position, float(q.stops[k][0])))
		c.use = world.sys.uses.add(n.position, "Choose a floor", open.bind(c), 1.7)


## A landing gate that only opens when the car is level, so nobody walks into the shaft.
func _gate(q: Dictionary, at: Vector3, y: float) -> StaticBody3D:
	var b := StaticBody3D.new()
	var s := CollisionShape3D.new()
	var box := BoxShape3D.new()
	var wide := 2.0 if q.car == "lift_car" else 3.4
	box.size = Vector3(wide, 2.4, .12)
	s.shape = box
	s.position = Vector3(0, 1.2, 1.5 if q.car == "lift_car" else 1.75)
	b.add_child(s)
	var m := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(wide, .12, .06)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("f2b233")
	for h in [.5, 1.0]:
		m = MeshInstance3D.new()
		m.mesh = mesh
		m.material_override = mat
		m.position = s.position + Vector3.UP * (h - 1.2)
		m.visibility_range_end = 60.0
		b.add_child(m)
	b.position = Vector3(at.x, y, at.z)
	b.rotation.y = q.rz
	add_child(b)
	return b


func inside(c: Dictionary, p: Vector3) -> bool:
	var d: Vector3 = p - c.node.position
	return Vector2(d.x, d.z).length() < 1.75 and d.y > -.6 and d.y < 2.6


func send(c: Dictionary, k: int) -> void:
	c.to = k
	world.hud.close()


func open(c: Dictionary) -> void:
	var rows := []
	var n: int = c.q.stops.size()
	for r in range(ceili(n / 4.0) - 1, -1, -1):
		var b := []
		for k in range(r * 4, mini(r * 4 + 4, n)):
			b.append([c.q.stops[k][1], send.bind(c, k)])
		rows.append(["%.0f to %.0f m" % [c.q.stops[r * 4][0], c.q.stops[mini(r * 4 + 3, n - 1)][0]], b])
	world.hud.panel(c.q.name, rows)


func _physics_process(dt: float) -> void:
	if world.sky.power < .5:                                # an outage holds every car where it is
		return
	for c in cars:
		var goal: float = c.q.stops[c.to][0]
		var d: float = goal - c.y
		var moving: bool = absf(d) > .005
		c.open = move_toward(c.open, 0.0 if moving else 1.0, dt * 1.4)
		var parts: Dictionary = c.node.get_meta("parts")
		if parts.has("leaf_L"):
			parts.leaf_L.position.x = -.5 - .92 * c.open * .55
			parts.leaf_R.position.x = .5 + .92 * c.open * .55
		if moving and c.open <= 0.0:
			c.v = move_toward(c.v, minf(SPEED, sqrt(2.0 * 2.2 * absf(d)) + .05), dt * 2.2)
			var step := clampf(d, -c.v * dt, c.v * dt)
			var rider = inside(c, world.player.global_position) and not world.player.ride
			c.y += step
			c.node.position.y = c.y
			if rider:
				world.player.global_position.y = c.y + .03
				world.player.velocity.y = 0
			c.use.at.y = c.y
			if absf(goal - c.y) < .005:
				c.at = c.to
				c.v = 0.0
				world.synth.play("chime", -18)
				if rider:
					world.sys.uses.event("lift", {"stop": c.q.stops[c.at][1], "lift": c.q.name})
		else:
			c.at = c.to
		for k in c.gates.size():
			var here: bool = k == c.at and not moving
			c.gates[k].visible = not here
			c.gates[k].collision_layer = 0 if here else 1
