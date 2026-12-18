extends SceneTree
## Real water field, motor, actor pivots and camera. No asset pack required.
const Motor = preload("res://scripts/world/parkour.gd")
const Swim = preload("res://scripts/world/swim.gd")

class TestWorld:
	var water := WaterMap.new(640.)
	var terrain := TerrainMap.new(640.)
	var water_view:
		get: return self
	var _time := 0.
	var objects := []
	var deck = null
	var splashes := 0
	var wakes := 0
	var held := {}
	var active := false
	var pulses := 0
	var closure := INF
	func world_rect(): return Rect2(Vector2.ONE * (-.5 * water.span), Vector2.ONE * water.span)
	func query_aabb(_a): return objects
	func walkable(p): return p.x < closure
	func rail_floor(p): return p.y
	func height_at(_point): return deck
	func pulse(_v, _t): pulses += 1
	func foot(_p, _road): pass
	func trigger(_axis): return 0.
	func splash(_p, _size): splashes += 1
	func add_drop(_p, _size, _height): wakes += 1

class Actor extends Node3D:
	var hips := Node3D.new()
	var head := Node3D.new()
	var chest := Node3D.new()
	var arms := []
	var elbows := []
	var thighs := []
	var shins := []
	func _init():
		add_child(hips)
		hips.add_child(chest)
		chest.add_child(head)
		for pair in [arms, elbows, thighs, shins]:
			for i in 2:
				var limb := Node3D.new()
				add_child(limb)
				pair.append(limb)
	func pose(_t, _amount): pass

var scene := TestWorld.new()
var swim := Swim.new()
var motor := Motor.new()
var avatar := Actor.new()
var lens := Camera3D.new()
var cam := {"ed":{"world":scene, "avenues":scene, "rig":{"camera":lens}},
	"main":{"ops":scene, "soundscape":scene, "hud":{"phone":{"tale":{"stage":null}}}},
	"current":Vector3.ZERO, "pad":scene, "room":null, "parkour":motor,
	"heading":0., "pitch":0., "third_person":false, "avatar":avatar, "saved_fov":58.}
var errors := 0
var checks := 0
var hz := 60

func check(ok: bool, what: String):
	checks += 1
	if not ok:
		printerr("FAIL ", what, " at ", hz, " Hz ", cam.current, " ", swim.hint)
		errors += 1

func start(at: Vector3):
	swim.reset(cam)
	motor.reset()
	scene.deck = null
	scene.closure = INF
	scene.active = false
	scene.objects.clear()
	scene.held.clear()
	scene.splashes = 0
	scene.wakes = 0
	cam.current = at

func travel(seconds: float, direction: Vector3, down := false, up := false, fast := false):
	if down: scene.held[JOY_BUTTON_LEFT_STICK] = true
	else: scene.held.clear()
	var v := direction * (8.4 if fast else 3.8)
	for i in roundi(seconds * hz):
		if not swim.move(cam, 1. / hz, v, up, fast):
			motor.move(cam, 1. / hz, v, up, fast)

func crossing():
	start(Vector3(-113, 0, 0))
	travel(4., Vector3.RIGHT)
	check(swim.active and not motor.grounded() and cam.current.x > -109., "walk off bank into water")
	check(swim.depth == 0. and is_equal_approx(cam.current.y, scene.water.level()), "float at surface")
	check(scene.splashes == 1 and scene.wakes > 0, "one entry splash and a moving wake")
	travel(1.25, Vector3.RIGHT, true)
	check(swim.depth > 4. and swim.oxygen < 100., "dive below surface")
	var saved := swim.snapshot()
	var point: Vector3 = cam.current
	swim.reset(cam)
	swim.restore(cam, JSON.parse_string(JSON.stringify(saved)))
	check(cam.current.is_equal_approx(point) and is_equal_approx(swim.oxygen, saved.oxygen), "resume dive and air")
	travel(1.6, Vector3.ZERO, false, true)
	check(swim.depth == 0. and swim.oxygen == 100., "rise and breathe")
	travel(5., Vector3.LEFT, false, false, true)
	check(not swim.active and motor.grounded() and cam.current.x < -110., "walk back ashore")
	motor.press_jump()
	travel(.2, Vector3.RIGHT)
	check(cam.jump_y > .4, "jump again after exit")
	start(Vector3(-113, 0, 0))
	travel(.23, Vector3.RIGHT, false, false, true)
	motor.press_jump()
	travel(.32, Vector3.RIGHT, true, true, true)
	check(not swim.active and cam.current.y > 0., "jump passes over water before landing")
	travel(1., Vector3.RIGHT)
	check(swim.active and scene.splashes == 1, "jump into water")

func dive():
	start(Vector3.ZERO)
	scene.active = true
	travel(14., Vector3.ZERO, true)
	check(swim.depth > 50. and is_equal_approx(swim.capacity, swim.depth), "reach the deep lake bed")
	check(is_equal_approx(cam.current.y, scene.water.bed_y(Vector2.ZERO) + Swim.CLEARANCE), "seabed collision")
	check("L3" in swim.hint and "X rise" in swim.hint, "controller prompts")
	var old := swim.depth
	travel(.5, Vector3.RIGHT)
	check(is_equal_approx(old, swim.depth), "hold position without vertical input")
	swim.oxygen = .4
	travel(.6, Vector3.ZERO, true)
	check(swim.recovering and swim.depth < old, "out of air overrides held dive")
	travel(9., Vector3.ZERO)
	check(swim.depth == 0. and swim.oxygen > 0., "emergency ascent reaches air")
	travel(6., Vector3.ZERO)
	check(swim.oxygen == 100. and not swim.recovering, "refill at surface")
	cam.current = Vector3(175, 0, 0)
	travel(.15, Vector3.ZERO)
	check(not swim.active and motor.grounded() and swim.snapshot().is_empty(), "direct travel clears dive")
	swim.restore(cam, {"depth":25., "oxygen":10.})
	check(not swim.active and cam.current.y == 0., "dry save cannot create water")

func obstacles():
	start(Vector3.ZERO)
	scene.deck = .35
	travel(2., Vector3.RIGHT)
	check(not swim.active and is_equal_approx(cam.current.y, .35), "avenue over lake")
	start(Vector3.ZERO)
	var dock := {"uid":"pier", "display_name":"Dock", "basis":Basis.IDENTITY, "visible":true,
		"layer":"prop", "position":Vector3.ZERO, "scale":Vector3.ONE, "size":Vector3(5, .45, 3), "loaded":false}
	scene.objects.append(dock)
	travel(.45, Vector3.RIGHT)
	check(not swim.active and is_equal_approx(cam.current.y, .45), "dry wooden dock")
	travel(1.2, Vector3.RIGHT)
	check(swim.active, "drop off dock")
	travel(1.8, Vector3.LEFT)
	check(not swim.active and is_equal_approx(cam.current.y, .45), "exit onto dock")
	start(Vector3.ZERO)
	dock.layer = "vehicle"
	dock.display_name = "Boat"
	dock.position = Vector3(5., -1., 0.)
	scene.objects.append(dock)
	travel(3., Vector3.RIGHT)
	check(cam.current.x < 2.5 and swim.active, "hull blocks swimmer")
	scene.closure = 2.7
	scene.objects.clear()
	travel(1., Vector3.RIGHT)
	check(cam.current.x < 2.7 and swim.active, "closed site remains blocked")

func viewpoint():
	start(Vector3.ZERO)
	travel(2., Vector3.ZERO, true)
	swim.camera(cam, .016, Basis.IDENTITY)
	check(lens.global_position.is_equal_approx(cam.current) and not avatar.visible, "first person underwater")
	check(lens.get_node("Underwater").visible, "underwater lens")
	cam.third_person = true
	swim.camera(cam, .016, Basis.IDENTITY)
	check(avatar.visible and lens.global_position.y < scene.water.level(), "third person underwater")
	for i in 30: swim.camera(cam, .016, Basis.IDENTITY)   # the body blends into the swim clip
	check(avatar.hips.rotation.x < -1., "swimming pose")
	travel(3., Vector3.ZERO, false, true)
	swim.camera(cam, .016, Basis.IDENTITY)
	check(lens.global_position.y > scene.water.level() and not lens.get_node("Underwater").visible, "clear air after surfacing")
	swim.reset(cam)
	check(avatar.hips.rotation.is_zero_approx(), "reset swim pose")

func expedition_water():
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://build/Examples/NewAvalon.world.json"))
	var sites: Dictionary = data.city.expedition_sites
	scene.water.from_dict(data.water, data.world.size[0])
	for shore in ["Lake Sterling Shore", "Lake Wintergreen Shore", "West River Shore", "East Shore"]:
		var a: Array = sites[shore]
		var b: Array = sites[shore.trim_suffix(" Shore") + " Deep" if shore != "East Shore" else "East Shore Deep"]
		var start_point := Vector3(a[0], 0., a[1])
		var goal := Vector3(b[0], 0., b[1])
		var direction := start_point.direction_to(goal)
		start(start_point)
		check(not scene.water.has_water_cell(Vector2(a[0], a[1])), shore + " starts dry")
		for i in 900:
			if (goal - cam.current).dot(direction) <= 0.: break
			travel(1. / hz, direction, false, false, true)
		check(swim.active and (goal - cam.current).dot(direction) <= 0., "reachable from " + shore)
		travel(14., Vector3.ZERO, true)
		check(swim.depth >= 15. and is_equal_approx(swim.depth, swim.capacity), "deep dive from " + shore)
		travel(11., Vector3.ZERO, false, true)
		check(swim.oxygen > 0. and swim.depth == 0., "return to air at " + shore)

## Swim out to each southern key and walk up its beach (data/advanced/southern_keys.json).
func island_landing():
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://build/Examples/NewAvalon.world.json"))
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/advanced/southern_keys.json"))
	scene.terrain.from_dict(data.terrain, data.world.size[0])
	scene.water.from_dict(data.water, data.world.size[0])
	for isl in cfg.islands:
		var c := Vector3(isl.centre[0], 0., isl.centre[1])
		var a := deg_to_rad(float(isl.angle))
		var out := c + Vector3(cos(a), 0., sin(a)) * (float(isl.radii[0]) + 60.)
		start(Vector3(out.x, scene.water.level(), out.z))
		var direction := out.direction_to(c)
		for i in 1800:
			if not swim.active and not scene.water.has_water_cell(Vector2(cam.current.x, cam.current.z)): break
			travel(1. / hz, direction, false, false, true)
		for i in 60:   # then walk on up the beach
			travel(1. / hz, direction, false, false, false)
		check(not swim.active and motor.grounded() and cam.current.y > -.01 and not scene.water.has_water_cell(Vector2(cam.current.x, cam.current.z)), "%s: swim ashore and stand on the beach (y %.2f)" % [isl.name, cam.current.y])
	scene.terrain.from_dict({}, 640.)

func _initialize():
	run.call_deferred()

func run():
	root.add_child(avatar)
	root.add_child(lens)
	scene.water.terrain = scene.terrain
	scene.water.settings.depth = 52.
	scene.water.paint(Vector2.ZERO, 110., true, scene.world_rect())
	scene.water.rebuild()
	for rate in [30, 60, 120]:
		hz = rate
		crossing()
		dive()
		obstacles()
	viewpoint()
	hz = 30
	expedition_water()
	island_landing()
	lens.free()
	avatar.free()
	print("Swimming and diving • ", checks, " checks • failures ", errors)
	quit(errors)
