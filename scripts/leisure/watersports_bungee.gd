extends RefCounted
## Quay Drop. World-space waist harness, elastic tension only beyond the
## slack length. Score against actual changes of vertical direction.
const SITE = Vector2(78, 144)
const REST = 30.0
const WINDOW = 0.46
const FLIP_TIME = 0.86
const RIGHT = Vector3(0.5, 0, 0.8660254)
const FORWARD = Vector3(0.8660254, 0, -0.5)
const TARGETS = [Vector3(0, -43, 6.2), Vector3(0, -38.55, -5.8), Vector3(0, -36.4, 2.3)]
const RADIUS = 3.1

var stage
var pivot: Node3D
var actor
var cord := []
var target: Node3D
var cue: Label3D
var anchor := Vector3.ZERO
var velocity := Vector3.ZERO
var flying := false
var elapsed := 0.0
var bounce := 0
var tension := 0.0
var acceleration := 0.0
var bottom := -1.0
var pressed_at := -1.0
var flipping := false
var flip := 0.0
var tricks := 0
var poses := 0
var rings := 0
var bonus := 0
var score := 0
var view_height := 0.0

func setup(owner_stage) -> void:
	stage = owner_stage
	anchor = Vector3(SITE.x, stage.sea(SITE) + 51, SITE.y)
	_build_tower()
	for i in 20:
		var tint: String = stage.FIRE if i % 5 <= 1 else stage.INK
		cord.append(stage.beam(stage, anchor, anchor + Vector3.DOWN, 0.083, tint))
	pivot = stage.group(stage, anchor + Vector3(0, -2, 0.15))
	pivot.rotation.y = PI
	actor = stage.rider(pivot, false)
	actor.position = -actor.hips.position
	target = stage.group(stage)
	for j in 24:
		var a := Vector3.RIGHT.rotated(Vector3.UP, TAU * j / 24) * RADIUS
		var b := Vector3.RIGHT.rotated(Vector3.UP, TAU * (j + 1) / 24) * RADIUS
		stage.beam(target, a, b, 0.16, stage.MINT if j % 3 else stage.INK, true)
	cue = stage.marker(stage, Vector3.ZERO, 0.37, stage.GOLD)
	_aim()
	view_height = pivot.position.y + 2.6

func _aim() -> void:
	target.position = anchor + TARGETS[bounce] + RIGHT * (-4.5 if bounce == 1 else 4.5)

func offset() -> Vector3:
	var gap := target.position - pivot.position
	gap.y = 0
	return gap

func window_open() -> bool:
	if bottom >= 0.0: return elapsed - bottom <= WINDOW
	# Give advance notice as the spring brakes the fall. A few tenths more
	# speed are lost while the cord is still stretching.
	return velocity.y < 0.0 and acceleration > 0.0 and -velocity.y <= WINDOW * (acceleration + 2.5)

func tick(dt: float, axis: Vector2, pressed: bool, _held: bool, secondary: bool) -> void:
	if not flying:
		if not pressed: return
		flying = true
		velocity = Vector3(0, 2.25, 4.75)
		return
	elapsed += dt
	if secondary and not flipping and bottom < 0 and not window_open():
		flipping = true
		flip = 0
	if flipping: flip = minf(1, flip + dt / FLIP_TIME)
	if pressed and pressed_at < 0.0:
		if window_open(): pressed_at = elapsed
		else: stage.flash("Wait for POSE at the low point", 0.75)
	var rope := pivot.position - anchor
	var outward := rope.normalized()
	var stretch := rope.length() - REST
	tension = maxf(0, 4.15 * stretch + 0.31 * velocity.dot(outward)) if stretch > 0 else 0.0
	var force := Vector3.DOWN * 12.0 - tension * outward
	force -= velocity * Vector3(0.45, 0.085, 0.45)
	force += 3.2 * (RIGHT * axis.x - FORWARD * axis.y)
	# The deck buttress keeps the swing on the seaward side of the tower.
	if rope.z < -10: force.z += -6.0 * (10 + rope.z) - 2 * minf(velocity.z, 0)
	acceleration = force.y
	var old_y := velocity.y
	velocity += force * dt
	pivot.position += velocity * dt
	if old_y < 0 and velocity.y >= 0 and bottom < 0:
		bottom = elapsed
		bonus = 0
		if offset().length() <= RADIUS:
			rings += 1
			bonus += 100
		if flipping and flip >= 1.0:
			tricks += 1
			bonus += 80
		score += bonus
	if bottom >= 0 and elapsed > bottom + WINDOW:
		_judge()
	elif elapsed > 20:
		stage.finish(score, "Swing settled   •   %d poses" % poses, poses >= 2)

func _judge() -> void:
	var error := absf(pressed_at - bottom)
	var line := "Missed pose"
	if error <= WINDOW:
		var perfect := error < 0.145
		poses += 1
		score += 200 if perfect else 125
		line = "Perfect pose   +200" if perfect else "Held pose   +125"
	if bonus >= 100: line += "   •   Ring   +100"
	if bonus == 80 or bonus == 180: line += "   •   Flip   +80"
	stage.flash(line, 0.85)
	bounce += 1
	if bounce == TARGETS.size():
		stage.finish(score, "%d/3 poses   •   %d rings   •   %d flips" % [poses, rings, tricks], poses >= 2)
		return
	pressed_at = -1
	bottom = -1
	flipping = false
	flip = 0
	_aim()

func draw(dt: float) -> void:
	var posing := pressed_at >= 0
	var tuck := sin(PI * flip)
	var dive := clampf(-velocity.y / 15, -0.30, 1.0)
	pivot.rotation.x = -1.42 * dive - TAU * smoothstep(0.0, 1.0, flip)
	pivot.rotation.z = clampf(velocity.x * 0.09, -0.5, 0.5)
	actor.chest.rotation.x = -0.12 - 0.36 * tuck
	actor.head.rotation.x = 0.26 + 0.30 * dive
	for i in 2:
		var s := 2 * i - 1
		var extension := 1.36 if flying else 0.16
		actor.arms[i].rotation.z = s * (2.38 if posing else extension - 1.12 * tuck)
		actor.arms[i].rotation.x = 1.3 * tuck + 0.13 * sin(stage.clock * 7.0 + i)
		actor.elbows[i].rotation.x = 0.14 + 0.8 * tuck
		actor.thighs[i].rotation.z = s * (0.70 if posing else 0.10)
		actor.thighs[i].rotation.x = 1.55 * tuck + 0.16 * s * dive
		actor.shins[i].rotation.x = -1.97 * tuck - 0.3 * absf(dive)
	_draw_cord()
	var p := pivot.position
	var cam: Camera3D = stage.host.cam
	var speed := clampf(absf(velocity.y) / 23, 0, 1)
	var wide := smoothstep(0, 1.6, elapsed)
	view_height = lerpf(view_height, p.y + 2.6 + wide, 1 - exp(-dt * 9.0))
	cam.global_position = p - FORWARD * (5 + wide * 3.65 + speed)
	cam.global_position.y = view_height
	cam.fov = 57.0 + 6.0 * wide
	cam.look_at(p + Vector3.UP * (velocity.y * 0.076 - 0.08 - 0.35 * wide), Vector3.UP)
	cue.position = p + Vector3.UP * 1.65
	cue.text = ""
	if not flying:
		stage.host.text("Space / A to jump   •   Pose at 2 of 3 low points to win", "48 m platform   •   Three rebounds")
		return
	var prompt := "Steer into the ring   •   Shift / X to flip   •   Space / A when POSE appears"
	if window_open():
		cue.text = "POSE" if not posing else "HELD"
		cue.modulate = Color(stage.MINT)
		prompt = "Space / A now!" if not posing else "Hold that pose"
	elif not flipping and velocity.y < -1.0:
		cue.text = "Shift / X   FLIP"
		cue.modulate = Color(stage.GOLD)
	var aim := "On target"
	var gap := offset()
	if gap.length() > RADIUS:
		if absf(gap.dot(RIGHT)) > absf(gap.dot(FORWARD)):
			aim = "Right" if gap.dot(RIGHT) > 0 else "Left"
		else:
			aim = "Forward" if gap.dot(FORWARD) > 0 else "Back"
	var stats := "Drop %d/3   •   %s   •   %d poses   •   %d pts" % [bounce + 1, aim, poses, score]
	stage.host.text(prompt if window_open() else stage.hint(prompt), stats)

func _draw_cord() -> void:
	var harness: Vector3 = actor.hips.to_global(Vector3(0.16, 0.06, -0.12))
	var length := anchor.distance_to(harness)
	var slack := minf(5.2, maxf(0.0, REST - length) * 0.55)
	var last := anchor
	for i in cord.size():
		var t := float(i + 1) / cord.size()
		var p := anchor.lerp(harness, t)
		# A loose loop clears the deck, hangs below the harness and straightens under load.
		var bow := Vector3(0.08 * sin(2.5 * stage.clock + 3 * t), -1.0, 0.38 + 0.16 * cos(PI * t))
		p += bow * sin(PI * t) * slack
		stage.span(cord[i], last, p)
		last = p

func _build_tower() -> void:
	var tower: Node3D = stage.group(stage, anchor)
	var pier := Vector3(0, -51, -14)
	stage.box(tower, Vector3(6.8, 0.48, 7.6), pier + Vector3.UP * 0.36, stage.INK)
	for s in [-1, 1]:
		for z in [-16, -12]:
			stage.box(tower, Vector3(0.46, 56, 0.46), Vector3(s * 2.5, -31, z), stage.INK)
			for j in 6:
				var y := -51.0 + j * 8
				stage.beam(tower, Vector3(s * 2.5, y, z), Vector3(-s * 2.5, y + 8, z), 0.28, "25808c")
		stage.beam(tower, Vector3(s * 1.62, -16, -12), Vector3(s * 1.62, -3.1, -0.5), 0.43, stage.GOLD)
		stage.box(tower, Vector3(0.14, 3.3, 0.14), Vector3(1.6 * s, -1.5, -0.4), stage.FIRE)
		for z in [-10, -7, -4, -1]:
			stage.box(tower, Vector3(0.12, 1.0, 0.12), Vector3(s * 1.62, -2.3, z), stage.INK)
		stage.box(tower, Vector3(0.14, 0.12, 11.6), Vector3(s * 1.62, -1.8, -6.2), stage.GOLD, true)
	stage.box(tower, Vector3(6.1, 0.52, 5.6), Vector3(0, -3.06, -14), stage.FIRE)
	stage.box(tower, Vector3(3.6, 0.44, 12.8), Vector3(0, -3.02, -6), stage.INK)
	stage.box(tower, Vector3(3.6, 0.06, 0.48), Vector3(0, -2.8, 0.16), stage.GOLD, true)
	for i in 5:
		stage.box(tower, Vector3(0.42, 0.05, 0.22), Vector3(0, -2.78, -i * 2 - 1), stage.MILK)
	stage.box(tower, Vector3(3.45, 0.22, 0.22), Vector3(0, 0, -0.4), stage.FIRE)
	stage.drum(tower, Vector3(0, 0, -0.16), 0.26, 0.26, 0.64, stage.GOLD).rotation.x = PI / 2
