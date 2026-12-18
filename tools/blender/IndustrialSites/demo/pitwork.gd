extends Node3D
## Life in the pit: automatic ore trucks on the haul road, blasting, and the climb out of it.

var world: Node3D
var loop: RefCounted
var trucks := []
var blocked := Vector3.INF                                  # a rockslide on the road stops traffic here
var charge := false
var blown := 0
const LOOSE_LIMIT := 64                                    # live boulders; the oldest settles out first
var loose: Array[RigidBody3D] = []


func _ready() -> void:
	var up := []
	for p in world.lay.routes.haul:
		up.push_front(world.v3(p))
	var ramp: Array = world.lay.routes.ramp.duplicate()
	ramp.reverse()
	for p in ramp.slice(1):
		up.append(world.v3(p))
	for p in [[-40, -330], [-44, -352], [-90, -374], [-200, -384], [-262, -398], [-270, -418], [-263, -430]]:
		up.append(Vector3(p[0], 0.0, -p[1]))
	up = [Vector3(118, -150, -48), Vector3(160, -150, -30), Vector3(205, -150, -8)] + up
	loop = load("res://path.gd").new(side(up, 4.6))
	var back := up.duplicate()
	back.reverse()
	for p in side(back, 4.6):
		loop.push(p)
	loop.push(loop.pts[0])
	for e in world.sys.fleet.role("ai_haul"):
		join(e)
	if world.ledger.own("fleet"):
		more()
	world.sys.uses.kinds.merge({"load": func(_q): return ["Read the face board", func(): world.say("Face 4", "Park a haul truck in the digger's swing. Scoop with Space, slew over the bed, empty with C.", 7)],
		"dump": func(_q): return ["Read the hopper sign", func(): world.say("Hopper", "Reverse up. Hold R to tip the bed.", 5)],
		"charge": func(_q): return ["Sign out charges", func():
			charge = true
			world.say("Officer Quill", "Six sticks, one signature. Walk, do not run.", 5)
			world.sys.uses.event("charges", {})],
		"blast": func(_q): return [func(): return "Fire the blast" if charge else "Blast point: no charges signed out", blast]})


func more() -> void:
	for k in 3:
		join({"node": world.sys.fleet.add("haul_truck_240t", Vector3.ZERO)})


static func side(list: Array, off: float) -> Array:
	var out := []
	for i in list.size():
		var d: Vector3 = list[mini(i + 1, list.size() - 1)] - list[maxi(i - 1, 0)]
		d.y = 0
		out.append(list[i] + Vector3(d.z, 0, -d.x).normalized() * off)
	return out


func join(e: Dictionary) -> void:
	var n: Node3D = e.node
	world.sys.fleet.still(n, "haul_truck_240t", true)
	trucks.append({"node": n, "parts": (n.get_meta("rig") if n.has_meta("rig") else n).get_meta("parts"), "s": loop.length * trucks.size() / 4.0, "v": 0.0, "load": false, "stop": 0.0})


func _process(dt: float) -> void:
	var half = loop.length / 2
	for t in trucks:
		t.parts.load.visible = t.load
		if t.stop > 0:
			t.stop -= dt
			t.parts.bed.rotation.x = move_toward(t.parts.bed.rotation.x, .9 if t.load and t.stop > 2 else 0.0, dt * .35)
			if t.stop <= 0:
				if t.load:
					world.sys.plant.tip(60.0)
				t.load = not t.load
			continue
		var s: float = t.s + t.v * dt
		var halt := false
		for o in trucks:
			var gap := fposmod(o.s - t.s, loop.length)
			halt = halt or (o != t and gap < 20.0)
		var p: Vector3 = t.node.position
		halt = halt or p.distance_to(world.player.focus()) < 11.0 and not world.player.ride or p.distance_to(blocked) < 34.0
		t.v = move_toward(t.v, 0.0 if halt else 8.5 if t.load else 11.5, dt * (6.0 if halt else 1.5))
		if t.s < half and s >= half or s >= loop.length:
			t.stop = 8.0
			t.v = 0.0
		t.s = fposmod(s, loop.length)
		var to: Transform3D = loop.pose(t.s, 3.4)
		t.node.transform = t.node.transform.interpolate_with(to, minf(1.0, dt * 6)) if t.node.position.distance_to(to.origin) < 30 else to
		for w in ["w0L", "w0R", "w1L", "w1R"]:
			t.parts[w].rotation.x -= t.v * dt / 1.9


func blast() -> void:
	if not charge:
		world.say("", "The explosives store is in the north-east corner, behind the fence.", 5)
		return
	charge = false
	world.synth.play("horn", -8)
	for k in [3, 2, 1]:
		world.hud.warn("Blasting in %d" % k, 1.0)
		await get_tree().create_timer(1.0).timeout
	var at := Vector3(236, -120, -100)
	world.synth.play("boom", 2)
	var names := ["boulder_ironstone_3", "boulder_granite_2", "boulder_limestone_2", "boulder_basalt_2"]
	for k in 14:
		throw(names[k % 4], at + Vector3(randf_range(-8, 8), randf_range(0, 8), randf_range(-8, 8)), Vector3(randf_range(-7, -1), randf_range(3, 9), randf_range(-3, 5)))
	blown += 1
	world.sys.plant.ore += 120.0
	world.sys.uses.event("blasted", {})


## A loose Jolt boulder.
func throw(asset: String, at: Vector3, v := Vector3.ZERO) -> RigidBody3D:
	var b := RigidBody3D.new()
	var c := CollisionShape3D.new()
	var s := SphereShape3D.new()
	var i: Dictionary = world.lib.info[asset]
	s.radius = i.rad * .62
	c.shape = s
	c.position.y = s.radius * .8
	b.add_child(c)
	b.add_child(world.lib.rig(asset))
	b.mass = maxf(50.0, pow(i.rad, 3) * 240)
	b.position = at
	b.linear_velocity = v
	b.angular_velocity = Vector3(randf(), randf(), randf()) * 3
	b.collision_layer = 4
	b.collision_mask = 5
	b.continuous_cd = true
	add_child(b)
	loose = loose.filter(is_instance_valid)
	loose.append(b)
	while loose.size() > LOOSE_LIMIT:
		loose.pop_front().queue_free()
	return b
