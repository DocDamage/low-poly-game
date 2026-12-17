extends Node3D
## Gathers the cranes, their loads and the marked places where loads belong.

var world: Node3D
var list := []
var loads := []
var pads := []                                              # {at, what, node}


func _ready() -> void:
	for e in world.sys.fleet.role("crane"):
		if e.node.has_method("enter"):
			continue
		var c: Node = load("res://crane.gd").new()
		c.world = world
		c.e = e
		add_child(c)
		var entry := {"asset": e.asset, "node": c, "rig": e.rig, "role": "crane", "data": e.data, "name": str(e.data.get("unit", "Crane")) if e.data.has("unit") else "Crawler crane"}
		world.sys.fleet.all.append(entry)
		list.append(c)
	for q in {"dam": [["rotor", Vector3(-101, 15.1, 103), Vector3(-15, 15.1, 92)], ["spare_shaft", Vector3(10, 15.1, 108), Vector3(-42, 15.1, 92)], ["pallet_boxes", Vector3(-84, 180.1, 5), Vector3(-72, 180.1, -8)]],
			"quarry": [["parcel_supply", Vector3.INF, Vector3.INF], ["pipes", Vector3.INF, Vector3.INF]]}[world.site]:
		var at: Vector3 = q[1]
		var to: Vector3 = q[2]
		if at == Vector3.INF:
			var c: Node3D = list[0].e.node
			at = c.global_position + c.global_basis * Vector3(6 + loads.size() * 3, .1, -13)
			to = c.global_position + c.global_basis * Vector3(-9, .1, -9)
		cargo(q[0], at)
		if q[0] != "pallet_boxes":
			mark(to, q[0])


func cargo(asset: String, at: Vector3) -> Node3D:
	var n: Node3D = world.sys.fleet.add(asset, at)
	n.set_meta("what", asset)
	world.sys.fleet.still(n, asset, true)
	loads.append(n)
	return n


func mark(at: Vector3, what: String) -> void:
	var m := MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = 2.2
	t.outer_radius = 2.5
	m.mesh = t
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("f2c14e")
	mat.emission_enabled = true
	mat.emission = Color("f2a52e")
	m.material_override = mat
	m.position = at + Vector3.UP * .04
	add_child(m)
	pads.append({"at": at, "what": what, "node": m})


func nearest(at: Vector3, r := 3.2) -> Node3D:
	var best: Node3D = null
	for n in loads:
		var d := Vector2(n.global_position.x - at.x, n.global_position.z - at.z).length()
		if d < r and absf(n.global_position.y - at.y) < 6.5:
			best = n
			r = d
	return best


func placed(n: Node3D) -> void:
	for p in pads:
		if p.what == n.get_meta("what") and n.global_position.distance_to(p.at) < 3.4:
			p.node.visible = false
			pads.erase(p)
			world.synth.play("chime", -10)
			world.sys.uses.event("crane_set", {"what": p.what})
			return
