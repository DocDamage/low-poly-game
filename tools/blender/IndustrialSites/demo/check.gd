extends Node
## Automated walk-through: godot --headless --path demo -- quarry|dam --check

var world: Node3D
var p: CharacterBody3D
var passed := 0
var failed := []
var heard := {}


func _ready() -> void:
	await get_tree().process_frame
	world = get_parent().world
	world.ledger.path = "user://check_ledger.json"
	world.ledger.d.finds = []
	world.ledger.d.owned = []
	world.ledger.d.done = []
	world.sys.events.enabled = false
	p = world.player
	world.sys.uses.happened.connect(func(n, q): heard[n] = q)
	await settle(60.0)
	var t: Node = load("res://check_%s.gd" % world.site).new()
	t.c = self
	add_child(t)
	var args := OS.get_cmdline_user_args()
	if "--jobs" in args:
		await play()
	elif "--only" in args:                                    # one part of the walk-through
		await t.call(args[args.find("--only") + 1], world)
	else:
		await common()
		await t.run()
		await play()
	print("CHECK %s: %d passed, %d failed" % [world.site, passed, failed.size()])
	for f in failed:
		print("  FAILED ", f)
	p = null
	get_parent().quit(1 if failed else 0)


func play() -> void:
	var j: Node = load("res://check_jobs.gd").new()
	j.c = self
	add_child(j)
	await j.run()


func expect(what: String, ok: bool, detail: Variant = "") -> void:
	if ok:
		passed += 1
		print("  ok      ", what, "    ", detail)
	else:
		failed.append("%s    %s" % [what, detail])
		print("  FAILED  ", what, "    ", detail)


func wait(secs: float) -> void:
	for i in int(secs * 60):
		await get_tree().physics_frame


func settle(secs := 20.0) -> void:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < secs * 1000:
		world.streamer.update(p.focus(), true)
		await get_tree().physics_frame
		if world.streamer.settled():
			break
	for i in 4:
		world.streamer.update(p.focus(), true)
		await get_tree().physics_frame


func go(at: Vector3) -> void:
	p.keys = {}
	p.auto = Vector3.INF
	if p.ride:
		world.sys.uses.board(null)
	p.mode = "walk"
	p.place(at)
	await settle()
	p.place(at)
	await wait(.6)


func hold(keys: Array, secs: float) -> void:
	for k in keys:
		p.keys[k] = true
	await wait(secs)
	p.keys = {}


func use(kind: String) -> Dictionary:
	for q in world.lay.uses:
		if q.use == kind:
			return q
	return {}


func fleet(asset: String, n := 0) -> Dictionary:
	var l: Array = world.sys.fleet.all.filter(func(e): return e.asset == asset and e.node.has_method("enter"))
	return l[n] if l.size() > n else {}


## Press E on the nearest prompt at a place and report what happened.
func press(at: Vector3) -> void:
	await go(at)
	await get_tree().process_frame
	await get_tree().process_frame
	world.sys.uses.press()
	await wait(.2)
	world.hud.close()


## Drive in a straight line and return the distance covered.
func drive(e: Dictionary, secs := 4.0, steer := 0.0) -> float:
	world.sys.uses.board(e.node)
	await settle()
	await wait(1.0)
	var from: Vector3 = e.node.global_position
	e.node.drive = Vector2(steer, 1)
	await wait(secs)
	e.node.drive = Vector2.INF
	var d: float = e.node.global_position.distance_to(from)
	world.sys.uses.board(null)
	return d


## A scripted driver takes the player's vehicle round a whole course, gate by gate.
func race(q: Dictionary) -> void:
	heard.erase("race_done")
	world.sys.races.begin(q)
	await settle()
	var me: Node3D = p.ride
	var stuck := 0
	for i in q.par * 60 * 3:
		await get_tree().physics_frame
		if heard.has("race_done") or world.sys.races.now.is_empty():
			break
		var to: Vector3 = me.to_local(_ahead(q, me.global_position))
		var v: float = me.linear_velocity.length()
		var a := atan2(to.x, -to.z)
		stuck = stuck + 1 if v < .6 and world.sys.races.clock > 0 else maxi(0, stuck - 1)
		me.drive = Vector2(clampf(a * 1.8, -1, 1), 1.0 if v < lerpf(16.0, 5.0, clampf(absf(a) * 1.6, 0, 1)) else 0.0)
		if stuck > 240:
			break
	me.drive = Vector2.INF
	var done: Dictionary = heard.get("race_done", {})
	expect("a driver finishes the " + q.name, not done.is_empty(), "place %s, par %d s, %s" % [done.get("place", "-"), q.par, world.ledger.d.best.get(q.name, "gate %d of %d at %s" % [world.sys.races.next, q.marks.size(), me.global_position])])
	world.sys.uses.board(null)


func _ahead(q: Dictionary, at: Vector3) -> Vector3:
	var mark: Vector3 = q.marks[world.sys.races.next]
	if q.gap == 0:
		return mark
	var best := 0.0
	for s in range(0, int(q.path.length), 4):
		if q.path.at(s).distance_to(at) < q.path.at(best).distance_to(at):
			best = s
	return q.path.at(best + 9.0) if best + 9.0 < (world.sys.races.next + 1) * q.gap + 4 else mark


func common() -> void:
	expect("terrain settles", world.streamer.settled(), "%d chunks" % world.streamer.chunks.size())
	expect("library loads", world.lib.info.size() == 935, "%d assets in %.1f s" % [world.lib.info.size(), world.lib.ready_in])
	var bad := []
	for a in world.lib.info:
		for part in world.lib.meshes.get(a, {"none": [null]}):
			if world.lib.meshes.get(a, {"none": [null]})[part][0] == null:
				bad.append(a + "/" + part)
	expect("every part of every asset has a first LOD", bad.is_empty(), bad.slice(0, 6))
	var four = world.lib.meshes.values().filter(func(m): return [0, 1, 2, 3].all(func(k): return m.values().any(func(l): return l[k] != null))).size()
	expect("every asset has four LODs", four == 935, four)
	await go(world.v3(world.lay.spawn))
	expect("player stands on the ground", p.is_on_floor(), p.global_position)
	var from: Vector3 = p.global_position
	p.yaw = PI
	await hold([KEY_W], 3.0)
	expect("player walks", p.global_position.distance_to(from) > 6.0, "%.1f m" % p.global_position.distance_to(from))
	var lost := []
	for q in world.lay.rooms:
		await go(world.v3(q.at, .3))
		if p.global_position.distance_to(world.v3(q.at)) > 2.6:
			lost.append("%s in %s %s" % [q.name, q.of, p.global_position - world.v3(q.at)])
	expect("every room can be stood in", lost.is_empty(), "%d rooms %s" % [world.lay.rooms.size(), lost])
	var unused = world.lay.uses.filter(func(q): return not world.sys.uses.spots.any(func(s): return s.at.distance_to(q.pos) < .1)).map(func(q): return q.use)
	expect("every control does something", unused.filter(func(u): return u not in ["flow", "lab_hatch"]).is_empty(), unused)
	for j in world.sys.jobs.JOBS[world.site]:
		world.sys.jobs.begin(j[0])
		if world.sys.jobs.mark == Vector3.INF:
			failed.append("job %s has no place to point at" % j[0])
	world.sys.jobs.now = {}
	world.sys.jobs.mark = Vector3.INF
	world.sys.events.end()
	world.sys.manager.open()
	expect("management panel opens", world.hud.busy())
	world.ledger.d.money = 20000.0
	var k: String = {"quarry": "crusher", "dam": "runner"}[world.site]
	world.sys.manager.buy(k)
	expect("upgrades can be bought", world.ledger.own(k))
	world.hud.close()
