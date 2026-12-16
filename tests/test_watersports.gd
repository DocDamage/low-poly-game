extends SceneTree
## Run without packs or autoloads. Drive through the same step() API as the player.
const WaterSports = preload("res://scripts/leisure/watersports.gd")

class StandIn extends Node3D:
	var hips := Node3D.new()
	var chest := Node3D.new()
	var head := Node3D.new()
	var arms := []
	var elbows := []
	var thighs := []
	var shins := []
	func _init():
		add_child(hips)
		hips.position.y = 0.8
		hips.add_child(chest)
		chest.add_child(head)
		for joints in [arms, elbows, thighs, shins]:
			for _i in 2:
				var joint := Node3D.new()
				add_child(joint)
				joints.append(joint)
	func sit(): hips.position.y = 0.58

class Basin extends RefCounted:
	var _time := 0.0
	var drops := 0
	var splashes := 0
	func has_water_cell(at): return absf(at.x) < 490.0 and at.y >= 133.0 and at.y < 324.0
	func wave_at(_p, _t): return Vector3(0.02, 0.04, -0.07)
	func level_at(_p): return -0.35
	func add_drop(_p, _width, _height): drops += 1
	func splash(_p, _size): splashes += 1

var cam := Camera3D.new()
var basin := Basin.new()
var story := {"hud":{"ed":{"world":{"water":basin, "water_view":basin}}}}
var scene
var failures := 0
var results := []
var hint := ""

func actor(parent):
	var n := StandIn.new()
	parent.add_child(n)
	return n

func block(parent, size, at, _tint, _light):
	var n := MeshInstance3D.new()
	n.mesh = BoxMesh.new()
	n.scale = size
	parent.add_child(n)
	n.position = at
	return n

func text(prompt, _stats): hint = prompt
func result(score, summary, won): results.append([score, summary, won])

func check(ok, label):
	if not ok:
		printerr("FAIL ", label)
		failures += 1

func _initialize(): exercise.call_deferred()

func start(mode):
	results.clear()
	if scene: scene.free()
	scene = WaterSports.new()
	root.add_child(scene)
	scene.setup(self, mode)
	return scene.sport

func exercise():
	root.add_child(cam)
	test_controls()
	test_course(false)
	test_course(true)
	test_bungee(false, 1.0 / 30)
	test_bungee(true, 1.0 / 60)
	test_bungee(true, 1.0 / 15)
	scene.free()
	print("Harbor sport failures ", failures)
	quit(failures)

func test_controls():
	var ski = start("ski")
	scene.step(1.0, Vector2.ZERO, false, false, false)
	check(ski.elapsed == 0.0 and ski.gate == 0, "clock waits for throttle")
	scene.step(0.8, Vector2.UP, true, true, false)
	check(ski.speed > 15 and ski.charge < 0.8, "boost costs charge")
	scene.step(1.0, Vector2.DOWN, false, false, false)
	check(ski.speed == 0, "braking to a stop")
	ski.at = Vector2(463.9,275)
	ski.direction = Vector2.RIGHT
	ski.slide = Vector2(25, 0)
	scene.step(0.1, Vector2.UP, false, false, false)
	check(ski.BASIN.has_point(ski.at) and ski.direction.x < 0, "keep off shore")
	var right: Vector2 = ski.leg(0).orthogonal()
	ski.at = ski.COURSE[0] + right * 12.0 - ski.leg(0)
	ski.direction = ski.leg(0)
	ski.slide = ski.direction * 20.0
	ski.speed = 20.0
	scene.step(0.2, Vector2.UP, false, false, false)
	check(ski.gate == 0, "outside the buoy pair does not count")
	ski.air = 0.4
	ski.rise = -3
	scene.step(0.2, Vector2.UP, false, false, true)
	check(ski.tricks == 0 and ski.speed < 12, "late spin costs speed")
	ski.elapsed = ski.LIMIT - 0.1
	scene.step(0.3, Vector2.ZERO, false, false, false)
	scene.step(0.3, Vector2.ZERO, false, false, false)
	check(results.size() == 1 and not results[0][2], "one result on timeout")

func test_course(keys: bool):
	var ski = start("ski")
	var dt := 1.0 / 30.0
	var valid := true
	var splashes := basin.splashes
	var steer := 0.0
	for frame in 3000:
		var desired: Vector2 = ski.at.direction_to(ski.COURSE[ski.gate])
		var angle: float = ski.direction.angle_to(desired)
		if not keys: steer = clampf(3.25 * angle, -1, 1)
		elif frame % 3 == 0: steer = signf(angle) if absf(angle) > 0.08 else 0.0
		scene.step(dt, Vector2(steer, -1).limit_length(), false, keys, ski.air > 0 and not ski.spinning)
		valid = valid and basin.has_water_cell(ski.at) and cam.global_transform.is_finite()
		if scene.done: break
	check(valid, "all gates on water with finite camera")
	check(ski.gate == ski.COURSE.size() and results.size() == 1 and results[0][2], "finish slalom with player controls")
	check(ski.tricks == 3 and ski.landings == 3 and ski.score >= 2000, "all three ramps and 360s")
	check(basin.splashes - splashes == 3 and basin.drops > 100, "splash and wake integration")

func test_bungee(play: bool, dt: float):
	var jump = start("bungee")
	scene.step(2, Vector2.ZERO, false, false, false)
	check(not jump.flying and jump.elapsed == 0, "wait on platform")
	scene.step(dt, Vector2.ZERO, true, true, false)
	var stretched := false
	var valid := true
	for _frame in ceili(21.0 / dt):
		var axis := Vector2.ZERO
		if play:
			var gap: Vector3 = jump.offset() - jump.velocity * 0.6
			axis = Vector2(gap.dot(jump.RIGHT), -gap.dot(jump.FORWARD)).limit_length()
		var pose: bool = play and jump.window_open() and jump.pressed_at < 0
		scene.step(dt, axis, pose, pose, play and not jump.flipping)
		stretched = stretched or jump.tension > 25.0
		valid = valid and jump.pivot.position.y > 1 and cam.global_transform.is_finite()
		if scene.done: break
	check(valid and stretched and jump.bounce == 3, "elastic cord catches three descents")
	check(results.size() == 1 and results[0][2] == play, "poses decide success")
	if play:
		check(jump.poses == 3 and jump.tricks == 3 and jump.rings == 3, "steered rings, poses and flips")
	else:
		check(jump.poses == 0 and jump.tricks == 0, "no passive stunts")
