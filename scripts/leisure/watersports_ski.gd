extends RefCounted
## Harbor slalom. Chart coordinates are X,Z. The length of a gate runs
## perpendicular to the leg into it, even when returning after a miss.
const START = Vector2(-66, 148)
const COURSE = [
	Vector2(-137,171), Vector2(-220,208), Vector2(-301,246), Vector2(-325,303),
	Vector2(-238,283), Vector2(-148,257), Vector2(-64,290), Vector2(30,266),
	Vector2(123,290), Vector2(207,252), Vector2(213,191), Vector2(137,169),
	Vector2(37,201), Vector2(-36,162)
]
const RAMPS = [1, 6, 11]
const BASIN = Rect2(-464, 137, 928, 183)
const HALF_GATE = 10.0
const RAMP_HEIGHT = 1.6
const LIMIT = 95.0
const SPIN_TIME = 0.78
const WAKE_SIZE = 26

var stage
var hull: Node3D
var rider
var active: Node3D
var ahead: Node3D
var passed: Node3D
var sign: Label3D
var ramps := {}
var wake := MultiMesh.new()
var trail := []
var wake_head := 0
var last_foam := START
var at := START
var direction := Vector2.ZERO
var slide := Vector2.ZERO
var steer := 0.0
var speed := 0.0
var charge := 1.0
var boosting := false
var gate := 0
var elapsed := 0.0
var started := false
var air := 0.0
var rise := 0.0
var spin := 0.0
var spinning := false
var queued_spin := 0.0
var tricks := 0
var landings := 0
var score := 0
var chase := Vector2.ZERO
var pitch := 0.0

func build_rider(owner_stage) -> void:
	stage = owner_stage
	direction = leg(0)
	chase = direction.rotated(0.54)
	hull = stage.group(stage)
	_build_ski()
	_build_wake()
	rider = stage.rider(hull, true)
	rider.sit()
	rider.position = Vector3(0, 0.20, 0.19)
	for i in 2:
		var s := 2 * i - 1
		rider.thighs[i].rotation.z = s * 0.43
		rider.thighs[i].rotation.x = 1.1
		rider.shins[i].rotation.x = -1.52
		rider.arms[i].rotation.x = 1.18
		rider.elbows[i].rotation.x = 0.88

func setup(owner_stage) -> void:
	build_rider(owner_stage)
	active = _gate(true)
	ahead = _gate(false)
	passed = _gate(false)
	passed.hide()
	for i in RAMPS:
		ramps[i] = _ramp(i)
	_mark()

func leg(i: int) -> Vector2:
	var origin: Vector2 = COURSE[i - 1] if i > 0 else START
	return origin.direction_to(COURSE[i])

func _mark() -> void:
	if gate > 0:
		passed.transform = active.transform
		passed.show()
	active.position = _position(COURSE[gate])
	active.rotation.y = -atan2(leg(gate).x, -leg(gate).y)
	ahead.visible = gate + 1 < COURSE.size()
	if ahead.visible:
		ahead.position = _position(COURSE[gate + 1])
		ahead.rotation.y = -atan2(leg(gate + 1).x, -leg(gate + 1).y)
	for i in ramps: ramps[i].visible = i >= gate - 1 and i <= gate + 1

func _position(p: Vector2) -> Vector3:
	return Vector3(p.x, stage.sea(p), p.y)

func _gate(current: bool) -> Node3D:
	var node: Node3D = stage.group(stage)
	var tint: String = stage.MINT if current else stage.GOLD
	for s in [-1, 1]:
		var buoy: Node3D = stage.group(node, Vector3(s * HALF_GATE, 0, 0))
		stage.drum(buoy, Vector3(0, 0.2, 0), 0.98, 0.75, 0.75, stage.INK)
		stage.drum(buoy, Vector3(0, 0.95, 0), 0.72, 0.48, 0.8, tint, true)
		stage.drum(buoy, Vector3(0, 1.50, 0), 0.48, 0.4, 0.3, stage.MILK)
		stage.drum(buoy, Vector3(0, 2.12, 0), 0.41, 0.16, 1.0, stage.FIRE)
		stage.box(buoy, Vector3(0.1, 3, 0.1), Vector3(0, 3.50, 0), stage.INK)
		stage.box(buoy, Vector3(1.8, 1.1, 0.1), Vector3(-s * 0.90, 4.42, 0), tint, true)
	if current:
		for s in [-1, 1]:
			stage.beam(node, Vector3(s * 1.2, 3.8, 0), Vector3(0, 2.9, 0), 0.33, tint, true)
		sign = stage.marker(node, Vector3(0, 5.1, 0), 1.8, tint)
	return node

func _ramp(index: int) -> Node3D:
	var node: Node3D = stage.group(stage, _position(COURSE[index]))
	node.rotation.y = -atan2(leg(index).x, -leg(index).y)
	var deck: Node3D = stage.group(node, Vector3(0, RAMP_HEIGHT * 0.5, 4))
	deck.rotation.x = atan(RAMP_HEIGHT / 8.0)
	stage.box(deck, Vector3(9, 0.24, 8.16), Vector3(0, -0.12, 0), stage.INK)
	stage.box(node, Vector3(9, 1.45, 0.32), Vector3(0, 0.66, 0.23), stage.FIRE)
	for s in [-1, 1]:
		stage.box(deck, Vector3(0.5, 0.12, 8.16), Vector3(s * 4.22, 0, 0), stage.FIRE)
		for j in [-2, 0, 2]:
			stage.beam(deck, Vector3(2.45 * s, 0.03, j + 0.7), Vector3(0, 0.03, j - 0.6), 0.20, stage.GOLD, true)
	return node

func tick(dt: float, axis: Vector2, _pressed: bool, held: bool, trick: bool) -> void:
	if not started:
		if axis.y >= -0.05 and not held: return
		started = true
	elapsed += dt
	if elapsed >= LIMIT:
		stage.finish(score, "Time up   •   %d of %d gates" % [gate, COURSE.size()], false)
		return
	steer = lerpf(steer, axis.x, 1 - exp(-10 * dt))
	# A trick tapped just before the lip carries into the jump.
	queued_spin = 0.22 if trick else maxf(0, queued_spin - dt)
	boosting = held and charge > (0.0 if boosting else 0.2) and axis.y < 0.2
	charge = clampf(charge + dt * (-0.31 if boosting else 0.065), 0, 1)
	var target := 31.0 if boosting else maxf(0, -axis.y) * 21.5
	var rate := 21.0 if boosting or axis.y > 0.12 else (12.0 if target > speed else 4.2)
	speed = move_toward(speed, target, rate * dt)
	var turn := lerpf(2.15, 1.10, speed / 31.0) if air <= 0.0 else 0.6
	direction = direction.rotated(turn * steer * dt).normalized()
	slide = slide.lerp(direction * speed, 1 - exp(-dt * (7.5 if air <= 0.0 else 1.4)))
	var next := at + slide * dt
	if not BASIN.has_point(next) or (stage.water and not stage.water.has_water_cell(next + direction * 1.8)):
		# Return to open water. A turn in place remains possible at every speed.
		direction = at.direction_to(COURSE[gate])
		slide = direction * 3.0
		speed = 3.0
		stage.flash("Harbor limit   •   Back on course")
	else:
		_crossing(at, next)
		at = next
		if stage.done: return
	if air > 0.0:
		rise -= 13.0 * dt
		air += rise * dt
		if queued_spin > 0 and not spinning:
			spinning = true
			spin = 0.0
			queued_spin = 0
			stage.flash("360", 0.55)
		if spinning: spin = minf(1, spin + dt / SPIN_TIME)
		if air <= 0.0:
			_land()

func _crossing(p: Vector2, q: Vector2) -> void:
	var offset: Vector2 = p - COURSE[gate]
	var normal := leg(gate)
	var before := offset.dot(normal)
	var after := before + (q - p).dot(normal)
	if (before < 0) == (after < 0) or is_zero_approx(after - before): return
	var across := absf((p.lerp(q, before / (before - after)) - COURSE[gate]).cross(normal))
	if across > HALF_GATE:
		if across < 28.0: stage.flash("Missed gate   •   Turn back between the flags")
		return
	if gate in RAMPS and across <= 4.5 and after >= 0 and air <= 0.0:
		air = RAMP_HEIGHT
		rise = maxf(2.0, speed * 0.34)
		stage.flash("Shift / X   •   Spin now", 0.65)
	score += 100
	charge = minf(1, charge + 0.09)
	gate += 1
	if gate == COURSE.size():
		score += roundi((LIMIT - elapsed) * 10)
		stage.finish(score, "%.1f s   •   %d jumps   •   %d spins" % [elapsed, landings, tricks], true)
	else:
		_mark()

func _land() -> void:
	air = 0.0
	landings += 1
	if stage.surface: stage.surface.splash(_position(at), 2.7)
	if spinning and spin < 1.0:
		speed *= 0.36
		slide *= 0.36
		stage.flash("Short rotation   •   Spin earlier")
	else:
		tricks += int(spinning)
		score += 200 if spinning else 50
		charge = minf(1.0, charge + 0.25)
		stage.flash("Landed 360   +200" if spinning else "Clean jump   +50")
	spin = 0.0
	spinning = false

func _on_ramp() -> float:
	if gate not in RAMPS: return 0.0
	var d: Vector2 = at - COURSE[gate]
	var depth := -leg(gate).dot(d)
	if absf(d.cross(leg(gate))) > 4.5 or depth < 0.0 or depth > 8.0: return 0.0
	return RAMP_HEIGHT * (1.0 - depth / 8.0)

func draw(dt: float) -> void:
	if passed.visible and at.distance_squared_to(COURSE[gate - 1]) > 625.0:
		passed.hide()
		if ramps.has(gate - 1): ramps[gate - 1].hide()
	var crest := Vector3.ZERO
	if stage.water and stage.surface: crest = stage.water.wave_at(at, stage.surface._time)
	var ramp := _on_ramp()
	var lift := maxf(air, ramp)
	var bank := steer * minf(speed / 18.0, 1.0)
	var tilt := 0.06 + clampf(crest.y * direction.x + crest.z * direction.y, -0.12, 0.12)
	if ramp > 0.0: tilt = 0.2
	if air > 0.0: tilt = clampf(rise * 0.042, -0.25, 0.35)
	pitch = lerpf(pitch, tilt, 1 - exp(-12 * dt))
	hull.position = _position(at) + Vector3.UP * (lift + crest.x * 0.58)
	hull.rotation = Vector3(pitch, -atan2(direction.x, -direction.y) - TAU * smoothstep(0, 1, spin), -0.44 * bank)
	rider.chest.rotation = Vector3(-0.25 - 0.12 * speed / 31.0, 0, -0.26 * bank)
	rider.head.rotation.x = 0.17 - pitch
	rider.head.rotation.y = -0.4 * steer
	rider.hips.position.y = 0.58 + 0.11 * minf(air, 1.0)
	_wash(lift)
	var offset: Vector2 = COURSE[gate] - at
	var bearing := direction.angle_to(offset)
	var nav := "Ahead"
	if absf(bearing) > 0.08: nav = "Left" if bearing < 0 else "Right"
	if absf(bearing) > 2.2: nav = "Turn back " + nav.to_lower()
	var title := "FINISH" if gate + 1 == COURSE.size() else ("RAMP" if gate in RAMPS else "GATE %02d" % (gate + 1))
	sign.text = title
	sign.pixel_size = clampf(offset.length() * 0.00067, 0.012, 0.090)
	var prompt := "↑ Throttle   ↓ Brake   ← → Steer   •   Hold Space / A to boost"
	if gate in RAMPS: prompt = "Aim for the striped ramp   •   Shift / X at takeoff to spin"
	if air > 0.0 and not spinning: prompt = "Shift / X   •   Spin before landing"
	var stats := "%d/%d   •   %.1f s   •   %s %d m   •   %d km/h   •   Boost %d%%   •   %d pts" % [
		gate, COURSE.size(), LIMIT - elapsed, nav, roundi(offset.length()), roundi(speed * 3.6), roundi(charge * 100), score]
	stage.host.text(stage.hint(prompt), stats)
	if started:
		chase = chase.rotated(chase.angle_to(direction) * (1 - exp(-8.0 * dt)))
	var f := Vector3(chase.x, 0, chase.y)
	var cam: Camera3D = stage.host.cam
	cam.fov = lerpf(56, 68, speed / 31.0)
	cam.global_position = hull.position - f * (5.4 + speed * 0.046) + Vector3.UP * (2.6 + speed * 0.025)
	var look_ahead := lerpf(1.1, 4.0, smoothstep(0, 0.62, elapsed))
	cam.look_at(hull.position + f * look_ahead + Vector3.UP * (0.65 - 0.2 * lift), Vector3.UP)

func _build_wake() -> void:
	var foam := SphereMesh.new()
	foam.radius = 1.0
	foam.height = 2.0
	foam.radial_segments = 6
	foam.rings = 2
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("b4f3fa")
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	foam.material = mat
	wake.transform_format = MultiMesh.TRANSFORM_3D
	wake.mesh = foam
	wake.instance_count = WAKE_SIZE * 4
	var wash := MultiMeshInstance3D.new()
	wash.multimesh = wake
	wash.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	stage.add_child(wash)
	for i in WAKE_SIZE: trail.append({})

func _wash(lift: float) -> void:
	if lift < 0.1 and speed > 2.0 and last_foam.distance_to(at) >= 0.6:
		last_foam = at
		var p := at - direction * 1.22
		if stage.surface: stage.surface.add_drop(p, 0.82, -speed * 0.0025)
		trail[wake_head] = {"start": stage.clock, "from": _position(p), "speed": speed, "right": hull.basis.x}
		wake_head = (wake_head + 1) % WAKE_SIZE
	for i in WAKE_SIZE:
		var mark: Dictionary = trail[i]
		if mark.is_empty(): continue
		var age: float = stage.clock - mark.start
		var side: Vector3 = mark.right
		side.y = 0
		side = side.normalized()
		var basis := Basis(side, Vector3.UP, side.cross(Vector3.UP))
		for j in 4:
			var spray := j > 1
			var t := minf(1, age / (0.42 if spray else 1.22))
			var s := 1.0 if j % 2 == 0 else -1.0
			var size := Vector3(0.22 + t * 0.45, 0.085, 0.65) * (1 - t)
			var p: Vector3 = mark.from + side * s * (0.32 + 2.2 * t)
			if spray:
				p.y += 4 * t * (1 - t) * mark.speed * (0.017 + 0.007 * (i % 3))
				size = Vector3(0.07, 0.10, 0.19) * (1 - t)
			wake.set_instance_transform(i * 4 + j, Transform3D(basis.scaled_local(size), p))
		if age >= 1.22: mark.clear()

func _build_ski() -> void:
	# Cross sections from the jet nozzle to the prow, (Z, half beam, keel, chine).
	_shell([Vector4(1.49, 0.48, -0.14, 0.19), Vector4(0.6, 0.60, -0.23, 0.20),
		Vector4(-0.66, 0.60, -0.19, 0.25), Vector4(-1.23, 0.41, 0.02, 0.37),
		Vector4(-1.60, 0.09, 0.24, 0.42)], stage.INK)
	_shell([Vector4(1.44, 0.47, 0.13, 0.26), Vector4(-0.50, 0.565, 0.14, 0.31),
		Vector4(-1.19, 0.42, 0.28, 0.45), Vector4(-1.61, 0.09, 0.35, 0.47)], stage.FIRE)
	_shell([Vector4(-0.31, 0.42, 0.18, 0.73), Vector4(-0.63, 0.47, 0.20, 0.86),
		Vector4(-1.34, 0.26, 0.38, 0.52), Vector4(-1.59, 0.08, 0.42, 0.49)], stage.MILK)
	_shell([Vector4(1.17, 0.29, 0.2, 0.67), Vector4(0.78, 0.30, 0.21, 0.79),
		Vector4(-0.32, 0.19, 0.20, 0.68)], "26394e")
	for side in [-1, 1]:
		stage.box(hull, Vector3(0.20, 0.06, 1.42), Vector3(0.4 * side, 0.31, 0.42), stage.INK)
		stage.beam(hull, Vector3(0.34 * side, 0.57, 0.94), Vector3(0.34 * side, 0.31, 0.1), 0.084, stage.GOLD)
		stage.box(hull, Vector3(0.21, 0.06, 0.05), Vector3(0.28 * side, 0.23, 1.48), stage.FIRE, true)
		stage.box(hull, Vector3(0.18, 0.07, 0.07), Vector3(0.30 * side, 0.98, -0.43), stage.INK)
	stage.beam(hull, Vector3(0, 0.71, -0.60), Vector3(0, 0.98, -0.43), 0.14, stage.INK)
	stage.box(hull, Vector3(0.60, 0.05, 0.05), Vector3(0, 0.98, -0.43), stage.GOLD)
	stage.box(hull, Vector3(0.44, 0.19, 0.06), Vector3(0, 0.87, -0.70), "214c64").rotation.x = 0.45
	stage.drum(hull, Vector3(0, 0.06, 1.47), 0.13, 0.11, 0.20, "576676").rotation.x = PI / 2
	stage.drum(hull, Vector3(0, 0.06, 1.57), 0.08, 0.08, 0.02, stage.INK).rotation.x = PI / 2

func _shell(sections: Array, tint: String) -> void:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	mesh.set_smooth_group(-1)
	var last := []
	for v: Vector4 in sections:
		var rim := [Vector3(-v.y, v.w, v.x), Vector3(v.y, v.w, v.x),
			Vector3(v.y * 0.67, v.z, v.x), Vector3(-v.y * 0.67, v.z, v.x)]
		if last.is_empty():
			for k in [0,1,2,0,2,3]: mesh.add_vertex(rim[k])
		else:
			for k in 4:
				var n := (k + 1) % 4
				for point in [last[n], last[k], rim[k], last[n], rim[k], rim[n]]: mesh.add_vertex(point)
		last = rim
	for k in [0,2,1,0,3,2]: mesh.add_vertex(last[k])
	mesh.generate_normals()
	stage.color_mesh(hull, mesh.commit(), Vector3.ZERO, tint)
