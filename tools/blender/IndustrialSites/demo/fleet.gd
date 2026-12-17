extends Node3D
## Creates every moving thing in the layout and remembers it by role.

const Library := preload("res://library.gd")
const TITLES := {"haul_truck_240t": "Haul truck", "articulated_dumper": "Dumper", "quarry_pickup": "Pickup", "crew_bus": "Crew bus", "mountain_bike": "Mountain bike", "quad_bike": "Quad bike", "offroad_buggy": "Buggy", "rescue_helicopter": "Rescue helicopter", "jetski_orange": "Jet ski", "jetski_blue": "Jet ski"}
var world: Node3D
var all := []                                               # {asset, node, role, data}


func _ready() -> void:
	for q in world.lay.rigs:
		var n: Node3D
		match q.role:
			"drive": n = load("res://car.gd").new()
			"boat": n = load("res://boat.gd").new()
			"fly": n = load("res://heli.gd").new()
			"sub": n = load("res://sub.gd").new()
			"excavator", "ai_dig": n = load("res://excavator.gd").new()
			_: n = Node3D.new()
		n.position = world.v3(q.at)
		n.rotation.y = q.rz
		var rig: Node3D = world.lib.rig(q.asset)
		n.add_child(rig)
		n.set_meta("rig", rig)
		var e := {"asset": q.asset, "node": n, "rig": rig, "role": q.role, "data": q, "name": title(q.asset)}
		all.append(e)
		if n.has_method("setup"):
			n.setup(world, e)
		elif q.role in ["static", "wreck", "repair"]:
			still(n, q.asset)
		add_child(n)


static func title(asset: String) -> String:
	return TITLES.get(asset, asset.trim_suffix("_120t").replace("_", " ").capitalize().to_lower().capitalize())


func still(n: Node3D, asset: String, kinematic := false) -> PhysicsBody3D:
	var s: Shape3D = world.lib.shape(asset)
	if s == null:
		return null
	var b: PhysicsBody3D = AnimatableBody3D.new() if kinematic else StaticBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = s
	b.add_child(c)
	n.add_child(b)
	return b


func role(r: String) -> Array:
	return all.filter(func(e): return e.role == r)


func find(asset: String) -> Dictionary:
	for e in all:
		if e.asset == asset:
			return e
	return {}


func add(asset: String, at: Vector3, rz := 0.0) -> Node3D:
	var n: Node3D = world.lib.rig(asset)
	n.position = at
	n.rotation.y = rz
	add_child(n)
	return n


## Boom gates rise for whoever drives up. The laboratory door waits for its keycard.
func _barrier(e: Dictionary, dt: float, eye: Vector3) -> void:
	if e.has("hit") == false:
		e.hit = still(e.node, e.asset)
	var open: bool = e.node.position.distance_to(eye) < 14.0 if not e.data.get("locked", false) else world.sys.finds.opened
	for p in e.rig.get_meta("parts"):
		var n: Node3D = e.rig.get_meta("parts")[p]
		if p == "rock_gate":
			n.rotation.z = move_toward(n.rotation.z, 1.35 if open else 0.0, dt * 1.2)
		elif p == "lift_door":
			n.position.y = move_toward(n.position.y, 3.9 if open else 0.0, dt * 1.6)
	e.hit.collision_layer = 0 if open else 1


var t := 0.0


func _process(dt: float) -> void:
	t += dt
	var eye: Vector3 = world.player.focus()
	for e in all:
		if e.role == "barrier":
			_barrier(e, dt, eye)
		elif e.role == "float" and e.node.position.distance_squared_to(eye) < 160000.0:
			var p: Vector3 = e.node.position
			e.node.position.y = world.water.height(world.water.bodies[0], p)
			e.node.rotation.x = .05 * sin(t * 1.1 + p.x)
			e.node.rotation.z = .05 * sin(t * .9 + p.z)
		elif e.role == "fish" and e.node.position.distance_squared_to(eye) < 10000.0:
			if not e.has("home"):
				e.home = e.node.position
			var a: float = t * .25 + e.home.x
			var r := 4.0 + fmod(absf(e.home.z), 5.0)
			var to: Vector3 = e.home + Vector3(cos(a) * r, sin(a * 1.7) * .8, sin(a) * r)
			e.node.rotation.y = atan2(-(to.x - e.node.position.x), -(to.z - e.node.position.z))
			e.node.position = to
			var tail: Node3D = e.rig.get_meta("parts").get("tail")
			if tail:
				tail.rotation.y = .5 * sin(t * 9.0 + e.home.x)
