extends RefCounted
## Runs every machine part named by the modelling convention (spinx_, belt_, shake_ ...). One clock per asset.

const KINDS := {"spinx": 1, "spiny": 2, "spinz": 3, "shake": 4, "rock": 5, "swing": 5, "belt": 6, "flow": 7, "lift": 8}
const RATE := {"spinx": 3.0, "spiny": 2.4, "spinz": 1.5, "shake": 9.0, "rock": 1.6, "swing": 1.4, "belt": 1.6, "flow": 1.6, "lift": .7}
const HELD := ["spillway_gate", "sluice_gate", "intake_gate", "tailrace_gate", "canal_gate", "bulkhead_door", "hydraulic_door", "lab_hatch", "treasure_chest", "yard_boom_gate", "access_hatch", "lift_two_post", "lift_four_post"]
var speed := {}                                             # asset -> current rate, eased toward want
var want := {}
var phase := {}
var live := []                                              # [node, asset, kind, rate, amount]


func kind_of(asset: String, part: String) -> String:
	var k := part.get_slice("_", 0)
	return k if KINDS.has(k) and asset not in HELD else ""


func add(node: GeometryInstance3D, asset: String, part: String, mesh: Mesh) -> void:
	var k := kind_of(asset, part)
	if k == "":
		return
	if not speed.has(asset):
		speed[asset] = want.get(asset, 1.0)
		phase[asset] = randf() * 5.0
	if k == "flow":                                         # ore travels up the line of the belt
		var b := mesh.get_aabb()
		node.set_instance_shader_parameter("pivot", Vector3(0, maxf(0, b.size.y - .5), -b.size.z).normalized())
	var amount := .12 if part.begins_with("rock") else .25 if k == "swing" else .35
	live.append([node, asset, KINDS[k], RATE[k], amount])


func drop(node: Node) -> void:
	for i in range(live.size() - 1, -1, -1):
		if live[i][0] == node:
			live.remove_at(i)


func set_run(prefix: String, v: float) -> void:
	for a in speed:
		if a.begins_with(prefix):
			want[a] = v
	want[prefix] = v


func step(dt: float) -> void:
	for a in speed:
		speed[a] = move_toward(speed[a], want.get(a, 1.0), dt * .4)
		phase[a] += dt * speed[a]
	for q in live:
		if speed[q[1]] > 0.001:
			q[0].set_instance_shader_parameter("motion", Vector4(q[2], fposmod(phase[q[1]] * q[3], TAU * 350.0) if q[2] < 6 or q[2] == 8 else fposmod(phase[q[1]] * q[3], 550.0), q[4], 0))
