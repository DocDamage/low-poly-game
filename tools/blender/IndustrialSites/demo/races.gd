extends Node3D
## Bike, buggy and boat races along the layout's routes, with rivals and a best time to beat.

var world: Node3D
var now := {}
var next := 0
var clock := 0.0
var rivals := []
var ring := MeshInstance3D.new()


func _ready() -> void:
	for q in world.lay.races:
		q.path = load("res://path.gd").new(world.lay.routes[q.route])
		q.marks = []
		if q.gap > 0:
			var s: float = q.gap
			while s < q.path.length - 10:
				q.marks.append(q.path.at(s))
				s += q.gap
			q.marks.append(q.path.at(q.path.length))
		else:
			q.marks = Array(q.path.pts).slice(1)
		if q.route != "regatta":
			world.sys.uses.add(q.path.at(0) + Vector3(3, 0, 3), "Race: " + q.name, begin.bind(q), 4.5)
	world.sys.uses.kinds.regatta = func(_q): return ["Race: Reservoir Regatta", begin.bind(world.lay.races[0])]
	var t := TorusMesh.new()
	t.inner_radius = 4.4
	t.outer_radius = 5.0
	ring.mesh = t
	ring.rotation.x = PI / 2
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("ffb52e")
	m.emission_enabled = true
	m.emission = Color("ff9a1e")
	ring.material_override = m
	ring.visible = false
	add_child(ring)


func begin(q: Dictionary) -> void:
	now = q
	next = 0
	clock = -3.0
	var best: Node3D = null
	for e in world.sys.fleet.all:
		if e.asset == q.vehicle or q.vehicle.begins_with("boat") and e.asset.begins_with("boat_race"):
			if best == null or e.node.global_position.distance_to(q.path.at(0)) < best.global_position.distance_to(q.path.at(0)):
				best = e.node
	var d: Vector3 = q.path.at(6) - q.path.at(0)
	best.freeze = false
	best.global_transform = Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.z)), q.path.at(0) + Vector3.UP * .8)
	best.linear_velocity = Vector3.ZERO
	best.angular_velocity = Vector3.ZERO
	world.sys.uses.board(best)
	for r in rivals:
		r.node.queue_free()
	rivals = []
	for k in 2:
		var n: Node3D = world.sys.fleet.add(["boat_race_teal", "boat_race_gold"][k] if q.vehicle.begins_with("boat") else q.vehicle, q.path.at(0))
		rivals.append({"node": n, "pace": q.path.length / (q.par * (1.02 + k * .12)), "side": 3.0 * (1 if k else -1), "s": 0.0})
	world.sys.uses.event("race_start", {"name": q.name})


func text() -> String:
	return "%s    %s    gate %d of %d    par %d s" % [now.name, "Ready" if clock < 0 else "%.1f s" % clock, next + 1, now.marks.size(), now.par]


func _process(dt: float) -> void:
	ring.visible = not now.is_empty()
	if now.is_empty():
		return
	clock += dt
	var me: Node3D = world.player.ride
	if me == null:
		now = {}
		world.say("", "Race abandoned.", 3)
		return
	if clock < 0:
		me.linear_velocity = Vector3(0, me.linear_velocity.y, 0)
		world.hud.warn(str(ceili(-clock)), .2)
	for r in rivals:
		if clock > 0:
			r.s = minf(r.s + r.pace * dt, now.path.length)
		var t: Transform3D = now.path.pose(r.s, 1.2, false)
		r.node.transform = Transform3D(t.basis, t.origin + t.basis.x * r.side)
	var to: Vector3 = now.marks[next]
	ring.position = to + Vector3.UP * 2.5
	var d := to - me.global_position
	ring.rotation.y = atan2(d.x, d.z)
	if Vector2(d.x, d.z).length() < 7.5:
		next += 1
		world.synth.play("coin", -12)
		if next >= now.marks.size():
			_finish()


func _finish() -> void:
	var place: int = 1 + rivals.reduce(func(a, r): return a + int(r.s >= now.path.length), 0)
	var best: float = world.ledger.d.best.get(now.name, 1e9)
	world.ledger.d.best[now.name] = minf(best, clock)
	world.ledger.finish("race" + now.name, [420, 240, 120][place - 1], now.name)
	world.hud.warn("Place %d in %.1f s%s" % [place, clock, "    New best" if clock < best else ""], 6)
	world.synth.play("fanfare", -10)
	world.sys.uses.event("race_done", {"name": now.name, "place": place})
	now = {}
