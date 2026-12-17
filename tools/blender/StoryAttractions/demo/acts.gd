extends RefCounted
## Moves residents and robots through the pivots exported by story_kit.py (the same ones resident.gd uses).

var list := []


func add(d: Dictionary, nodes: Dictionary) -> void:
	var id: String = d.node
	if not nodes.has(id):
		return
	var p := {"id": id, "root": nodes[id], "act": d.act, "pose": d.pose, "j": {}, "rest": {}, "t": randf() * 9.0, "near": 1.0, "look": 0.0}
	for part in ["Hips", "Chest", "Head", "Arm_L", "Arm_R", "Fore_L", "Fore_R", "Leg_L", "Leg_R", "Calf_L", "Calf_R"]:
		var n: Node3D = nodes.get(id + "_" + part)
		if n:
			p.j[part] = n
			p.rest[part] = n.transform
	list.append(p)


func of(id: String) -> Dictionary:
	for p in list:
		if p.id == id:
			return p
	return {}


func _turn(p: Dictionary, part: String, pitch: float, yaw := 0.0, roll := 0.0) -> void:
	if p.j.has(part):
		p.j[part].transform = p.rest[part] * Transform3D(Basis.from_euler(Vector3(pitch, yaw, roll)), Vector3.ZERO)


func update(dt: float, eye: Vector3, party: bool) -> void:
	for p in list:
		var root: Node3D = p.root
		var away := root.global_position.distance_to(eye)
		if away > 55.0 or p.has("held"):
			continue
		p.t += dt
		var t: float = p.t
		var act: String = p.act
		var lively := 1.35 if party else 1.0
		var head := sin(t * .5) * .12
		var bob := 0.0
		if away < 4.5 and p.pose != "lie":                  # people look at whoever walks up
			var to := root.global_transform.affine_inverse() * eye
			head = clampf(atan2(-to.x, -to.z), -1.0, 1.0)
		p.look = lerp_angle(p.look, head, minf(1.0, dt * 5.0))
		var nod := 0.0
		match act:
			"idle":
				_turn(p, "Arm_L", .04 * sin(t * 1.1))
				_turn(p, "Arm_R", .04 * sin(t * 1.1 + 1.0))
			"wave":
				_turn(p, "Arm_R", .1 * sin(t * 2.0), 0.0, .25 * sin(t * 7.0))
				_turn(p, "Fore_R", .2 * sin(t * 7.0))
			"dance":
				var w := t * 5.6 * lively
				bob = absf(sin(w * .5)) * .06 * lively
				_turn(p, "Arm_L", 1.2 + .9 * sin(w * .5), 0.0, -.2)
				_turn(p, "Arm_R", 1.2 - .9 * sin(w * .5), 0.0, .2)
				_turn(p, "Fore_L", .6)
				_turn(p, "Fore_R", .6)
				_turn(p, "Leg_L", .28 * sin(w * .5))
				_turn(p, "Leg_R", -.28 * sin(w * .5))
				_turn(p, "Calf_L", -.3 * maxf(0.0, sin(w * .5)))
				_turn(p, "Calf_R", -.3 * maxf(0.0, -sin(w * .5)))
				_turn(p, "Chest", 0.0, .25 * sin(w * .5), .07 * sin(w * .25))
			"sip":
				var s := smoothstep(.55, .9, sin(t * .7))
				_turn(p, "Arm_R", s * .7)
				_turn(p, "Fore_R", s * .75)
				nod = s * .12
			"clap":
				var c := absf(sin(t * 6.5))
				for side in ["L", "R"]:
					var q := 1.0 if side == "L" else -1.0
					_turn(p, "Arm_" + side, .55, q * (.1 - .35 * c))
					_turn(p, "Fore_" + side, .9, q * -.35)
			"paint", "keys", "dj", "cook", "shake", "drum", "strum":
				var speed: float = {"paint": 2.0, "keys": 9.0, "dj": 5.6, "cook": 3.0, "shake": 14.0, "drum": 8.0, "strum": 8.0}[act] * (1.5 if p.has("show") else 1.0)
				var size: float = {"paint": .3, "keys": .1, "dj": .16, "cook": .14, "shake": .2, "drum": .3, "strum": .14}[act]
				if act in ["drum", "strum"] and not p.has("show"):
					size *= .35
				_turn(p, "Arm_R", size * sin(t * speed), .1 * sin(t * speed * .5))
				_turn(p, "Fore_R", size * sin(t * speed + .6))
				if act != "strum" and act != "paint":
					_turn(p, "Arm_L", size * sin(t * speed + PI))
					_turn(p, "Fore_L", size * sin(t * speed + PI + .6))
				if act in ["dj", "drum", "strum"]:
					nod = .1 * absf(sin(t * 4.0))
					bob = .015 * absf(sin(t * 4.0))
			"sing":
				var big := 1.6 if p.has("show") else .6
				_turn(p, "Arm_L", .35 * big * (.5 + .5 * sin(t * .9)), 0.0, -.25 * big * (.5 + .5 * sin(t * .9)))
				_turn(p, "Chest", .05 * sin(t * 1.3), .16 * sin(t * .8))
				nod = -.12 * big * maxf(0.0, sin(t * 1.3))
			"bow":
				var b := smoothstep(.2, .8, sin(t * 1.1))
				_turn(p, "Chest", -.75 * b)
				_turn(p, "Arm_R", .5 * b)
			"cheer":
				var c := absf(sin(t * 5.0))
				bob = .07 * c
				_turn(p, "Arm_L", 2.5 + .3 * c)
				_turn(p, "Arm_R", 2.5 + .3 * c)
			"fume":
				_turn(p, "Arm_L", .8 + .3 * sin(t * 12.0))
				_turn(p, "Arm_R", .8 - .3 * sin(t * 12.0))
				_turn(p, "Fore_L", .8)
				_turn(p, "Fore_R", .8)
				nod = .1 * sin(t * 9.0)
			"fall":
				_turn(p, "Arm_L", 2.2 + sin(t * 17.0) * .5)
				_turn(p, "Arm_R", 2.2 + cos(t * 15.0) * .5)
				_turn(p, "Leg_L", .5 * sin(t * 13.0))
				_turn(p, "Leg_R", -.5 * sin(t * 13.0))
			"flash":
				nod = .04 * sin(t * 2.0)
		if act not in ["dance", "sing", "bow"]:
			_turn(p, "Chest", .014 * sin(t * 1.7))
		if p.j.has("Hips"):
			p.j.Hips.position = p.rest.Hips.origin + Vector3(0, bob, 0)
		_turn(p, "Head", -nod, p.look)
