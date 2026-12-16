extends SceneTree
## Same motor and local collision queries used by Walk, without local packs.
const Motor = preload("res://scripts/world/parkour.gd")
const Stage = preload("res://scripts/story/avalon_stage.gd")
const MAP = "res://build/Examples/NewAvalon.world.json"

class ObjectBox extends RefCounted:
	var uid: String
	var position: Vector3
	var size: Vector3
	var basis := Basis.IDENTITY
	var scale := Vector3.ONE
	var layer := "structure"
	var visible := true
	var loaded := false
	var display_name := "Roof"

	func _init(key: String, at: Vector3, dimensions: Vector3, angle := 0.):
		uid = key
		position = at
		size = dimensions
		basis = Basis(Vector3.UP, angle)

	func world_aabb() -> AABB:
		var start := Vector3(-size.x * .5, 0, -size.z * .5)
		return Transform3D(basis.scaled_local(scale), position) * AABB(start, size)

class Street extends RefCounted:
	var objects := []
	var terrain:
		get: return self
	var water:
		get: return self
	var shore := INF
	var closure := INF
	var fixture_hit := {}

	func world_rect(): return Rect2(-2000, -2000, 4000, 4000)
	func height_at(_point): return 0.
	func has_water_cell(point): return point.x > shore
	func walkable(point): return point.x < closure
	func rail_floor(point): return point.y
	func foot(_point, _road): pass
	func pulse(_amount, _duration): pass
	func raycast(_a, _b): return fixture_hit
	func query_aabb(box: AABB):
		return objects.filter(func(obj): return obj.world_aabb().intersects(box))

class Roads:
	var deck = null
	func height_at(_point): return deck

var runner := Motor.new()
var city := Street.new()
var roads := Roads.new()
var tale := {"stage": null}
var cam := {"ed":{"world":city, "avenues":roads},
	"main":{"ops":city, "soundscape":city, "hud":{"phone":{"tale":tale}}},
	"current":Vector3.ZERO, "pad":city, "room":null}
var errors := 0
var checks := 0
var hz := 60
var records := {}

func check(ok: bool, what: String):
	checks += 1
	if not ok:
		printerr("FAIL ", what, " at ", hz, " Hz, ", runner.state, " ", cam.current)
		errors += 1

func start(at: Vector3, items: Array):
	cam.current = at
	runner.reset()
	city.objects = items
	city.shore = INF
	city.closure = INF
	city.fixture_hit.clear()
	roads.deck = null
	tale.stage = null

func tick(direction: Vector3, hold := false, sprint := false):
	runner.move(cam, 1. / hz, direction * (8.4 if sprint else 3.8), hold, sprint)

func travel(seconds: float, direction: Vector3, hold := false, sprint := false):
	for i in roundi(seconds * hz): tick(direction, hold, sprint)

func add_site(id: String) -> ObjectBox:
	var data: Dictionary = records[id]
	var xyz: Array = data.position
	var dim: Array = data.asset.size
	var box := ObjectBox.new(id, Vector3(xyz[0], xyz[1], xyz[2]),
		Vector3(dim[0], dim[1], dim[2]), deg_to_rad(data.rotation_deg[1]))
	box.scale = Vector3(data.scale[0], data.scale[1], data.scale[2])
	box.display_name = data.asset.name
	box.layer = data.layer
	return box

func run_map():
	var flat := add_site("avalon_1708")
	var adjacent := add_site("avalon_1711")
	start(Vector3(-1492, 0, -3), [flat, adjacent])
	travel(1.5, Vector3.BACK)
	check(cam.current.z < .9 and cam.current.y == 0, "Fairhaven wall stops walking")
	var ground: Vector3 = cam.current
	runner.press_jump()
	travel(1., Vector3.BACK, true)
	check(runner.state == "climb" and cam.current.y > 2., "grab the Fairhaven apartment")
	check(runner.resume_position(cam.current) == ground, "save while climbing uses last ground")
	var hanging: Vector3 = cam.current
	travel(.4, Vector3.ZERO, true)
	check(cam.current == hanging, "hang still")
	travel(.45, Vector3.RIGHT, true)
	check(cam.current.x > hanging.x + .85 and is_equal_approx(cam.current.y, hanging.y), "shimmy along wall")
	travel(.45, Vector3.LEFT, true)
	travel(11., Vector3.BACK, true)
	check(runner.grounded() and is_equal_approx(cam.current.y, flat.world_aabb().end.y), "mantle a 32 m roof")
	check(runner.resume_position(cam.current) == cam.current, "save on a roof")
	for i in 2 * hz:
		tick(Vector3.LEFT, false, true)
		if cam.current.x <= flat.world_aabb().position.x + .35: break
	runner.press_jump()
	travel(1.65, Vector3.LEFT, true, true)
	check(runner.grounded() and cam.current.x < adjacent.world_aabb().end.x and cam.current.y > 32., "run-up and cross Fairhaven roof gap")
	var warehouse := add_site("avalon_1852")
	start(Vector3(1450, 0, 705), [warehouse])
	runner.press_jump()
	travel(3.6, Vector3.BACK, true)
	check(runner.grounded() and is_equal_approx(cam.current.y, warehouse.world_aabb().end.y), "Ironworks warehouse without course")
	var fence := add_site("20c2210a361a1")
	start(fence.position + Vector3.LEFT, [fence])
	travel(.35, Vector3.RIGHT)
	check(cam.current.x < fence.position.x, "rotated fence blocks normal walk")
	runner.press_jump()
	travel(.14, Vector3.RIGHT, true)
	check(runner.state == "vault", "vault placed fence")
	travel(.8, Vector3.RIGHT)
	check(runner.grounded() and cam.current.x > fence.position.x + .4, "land beyond fence")
	var car := add_site("20c2210b95761")
	start(car.position + Vector3.FORWARD * 2., [car])
	travel(1.12, Vector3.BACK, true)
	check(runner.grounded() and is_equal_approx(cam.current.y, car.world_aabb().end.y), "parked car roof")
	start(Vector3(-1410, 0, -466), [])
	tale.stage = {"vintage":true, "occupied":[Rect2(-1414, -473.5, 8, 5)], "ROOF_HEIGHT": Stage.ROOF_HEIGHT}
	travel(3.4, Vector3.FORWARD, true)
	check(runner.grounded() and is_equal_approx(cam.current.y, Stage.ROOF_HEIGHT), "1928 Bell Hotel roof")
	tale.stage.vintage = false
	travel(1.6, Vector3.ZERO)
	check(runner.grounded() and cam.current.y == 0., "hotel dissolves at end of overlap")
	tale.stage.vintage = true
	travel(2., Vector3.BACK)
	check(cam.current.z > -468., "exit facade appearing around player at dawn")

func run_controls():
	start(Vector3.ZERO, [])
	runner.press_jump()
	travel(.27, Vector3.ZERO)
	check(cam.jump_y > .45 and cam.current.y == cam.jump_y, "jump changes position once")
	runner.press_jump()
	travel(.58, Vector3.ZERO)
	check(cam.jump_y == 0. and runner.grounded(), "no midair double jump")
	var wall := ObjectBox.new("tower", Vector3(0, 0, -3), Vector3(5, 7, 3))
	start(Vector3.ZERO, [wall])
	travel(1., Vector3.FORWARD, true)
	travel(.32, Vector3.BACK, true)
	check(runner.state == "air" and cam.current.z > 0., "push off the wall")
	travel(1.5, Vector3.ZERO)
	check(runner.grounded(), "land after kick")
	start(Vector3.ZERO, [wall])
	travel(1., Vector3.FORWARD, true)
	travel(1., Vector3.ZERO)
	check(runner.grounded() and cam.current.y == 0., "release and drop")
	start(Vector3.ZERO, [wall])
	travel(1., Vector3.FORWARD, true)
	travel(2., Vector3.LEFT, true)
	check(cam.current.x < -2. and cam.current.x > -2.5 and runner.state == "climb", "shimmy stops at corner")
	travel(2.2, Vector3.FORWARD, true)
	check(runner.grounded() and is_equal_approx(cam.current.y, 7.), "pull up after shimmy")
	start(Vector3.ZERO, [wall])
	travel(1., Vector3.FORWARD, true)
	cam.current = Vector3(50., 0., 50.)
	tick(Vector3.ZERO)
	check(runner.grounded() and cam.current == Vector3(50., 0., 50.), "teleport clears wall and speed")
	start(Vector3(0, 7, -3), [wall])
	var rolled := false
	for i in 2 * hz:
		tick(Vector3.BACK, false, true)
		rolled = rolled or runner.roll > 0.
	check(rolled and runner.grounded() and cam.current.y == 0., "roll out of running fall")
	start(Vector3.ZERO, [])
	city.shore = 1.
	travel(1., Vector3.RIGHT, true)
	check(cam.current.x <= 1., "open water remains blocked")
	roads.deck = .2
	travel(.5, Vector3.RIGHT)
	check(cam.current.x > 1. and is_equal_approx(cam.current.y, .2), "bridge deck over water")
	city.closure = cam.current.x + .4
	travel(1., Vector3.RIGHT, true)
	check(cam.current.x < city.closure, "operations site stays blocked")
	start(Vector3(1999, 0, 0), [])
	travel(2., Vector3.RIGHT, true, true)
	check(cam.current.x < 2000., "world edge")
	var rail := ObjectBox.new("rail", Vector3(0, 0, -1), Vector3(4, 1.1, .16))
	var roof := ObjectBox.new("canopy", Vector3(0, 2, -1), Vector3(4, .3, 2))
	start(Vector3.ZERO, [rail, roof])
	travel(1., Vector3.FORWARD, true)
	check(cam.current.z > -.9 and runner.grounded(), "no vault into low ceiling")
	roof.visible = false
	travel(1., Vector3.FORWARD, true)
	check(cam.current.z < -1.2, "hidden canopy no longer obstructs")
	var crate := ObjectBox.new("angled", Vector3.ZERO, Vector3(4, 1.7, 2), PI / 4.)
	var axis := crate.basis.z
	start(axis * 2., [crate])
	travel(1.1, -axis, true)
	check(runner.grounded() and is_equal_approx(cam.current.y, 1.7), "diagonal mantle")
	crate.loaded = true
	city.fixture_hit = {"uid":"angled", "normal":Vector3.UP, "position":Vector3.UP * 1.56}
	travel(.2, Vector3.ZERO)
	check(is_equal_approx(cam.current.y, 1.56), "loaded roof samples pick mesh")
	start(Vector3.ZERO, [])
	var road := ObjectBox.new("street", Vector3.ZERO, Vector3(6., .45, 6.))
	road.layer = "road"
	city.objects = [road]
	tick(Vector3.FORWARD)
	check(is_equal_approx(cam.current.y, .24) and runner.space.road, "road height and footstep surface")

func run_room():
	var base := Vector3(0., 1200., 0.)
	start(base + Vector3.BACK * 2., [])
	var table := Rect2(-2., -.5, 4., 1.).grow(.23)
	cam.room = {"position":base}
	cam.fitout = {"obstacles":[table], "tops":{table:1.13}, "LIMIT":5.48, "PADDING":.23, "CEILING":4.}
	travel(.8, Vector3.FORWARD)
	check(cam.current.z > .7, "table footprint blocks walking")
	travel(.17, Vector3.FORWARD, true)
	check(runner.state == "vault", "indoor vault")
	travel(.6, Vector3.FORWARD)
	check(runner.grounded() and cam.current.z < -.8 and cam.current.y == base.y, "indoor landing")
	travel(1., Vector3.FORWARD, true, true)
	check(cam.current.z >= -5.48, "room boundary")
	cam.fitout.tops.clear()
	cam.current = base + Vector3.BACK * 2.
	travel(1., Vector3.FORWARD, true)
	check(cam.current.z > .7 and runner.grounded(), "unknown-height partition remains solid")
	cam.fitout.tops[table] = 2.55
	travel(1., Vector3.FORWARD, true)
	check(cam.current.z > .7 and runner.grounded(), "no room above high cabinet")
	cam.room = null

func _initialize():
	var data = JSON.parse_string(FileAccess.get_file_as_string(MAP))
	for entry in data.objects: records[entry.uid] = entry
	for rate in [30, 60, 120]:
		hz = rate
		run_map()
		run_controls()
		run_room()
	print("Free parkour • ", checks, " checks • failures ", errors)
	quit(errors)
