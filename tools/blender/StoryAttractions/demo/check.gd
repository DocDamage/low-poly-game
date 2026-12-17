extends RefCounted
## Automated checks: every room and control can be reached on foot, every control runs, every goal completes.

const STEP := .4
var s: Node3D
var main: Node
var bad := 0
var seen := {}
var floor_at: Array[Vector3] = []


func fail(what: String) -> void:
	bad += 1
	print("  FAIL  ", what)


func wait(sec: float) -> void:
	for i in int(sec * 60.0):
		await main.get_tree().physics_frame


func run(m: Node, site: Node3D) -> int:
	main = m
	s = site
	s.auto = true
	s.synth.quiet = true
	await wait(.5)
	print("== ", s.id)
	if not s.body.is_on_floor():
		fail("the player does not land at the start")
	for t in s.things.list:                                 # the vault is part of the walk
		if t.kind == "slide":
			s.things.use(t)
	await wait(2.0)
	flood(s.body.global_position)
	for t in s.things.lifts:
		flood(s.v3(t.at) + Vector3(0, t.rise - 1.0, -t.size - .2))
		flood(s.v3(t.at) + Vector3(0, 0, t.size + .2))       # some places are only reached by riding down
	print("  %d standing places reached" % floor_at.size())
	for r in s.lay.rooms:
		if not r.get("far", false) and not _room_reached(r):
			fail("room not reachable: " + r.name)
	for t in s.things.list:
		if t.kind != "ride" and not t.get("hard_to_reach", false) and not t.get("tiny", false) and not _thing_reached(t):
			fail("not reachable: %s %s %s" % [t.kind, t.text, t.at])
	await _walk_stairs()
	await _use_all()
	await _odd_rooms()
	if s.done.size() != s.goals.size():
		fail("goals finished %d of %d, missing %s" % [s.done.size(), s.goals.size(), s.goals.filter(func(g): return not s.done.has(g))])
	if s.nodes.has("Launch"):
		await _sail()
	if bad == 0:
		print("  ok: %d rooms, %d controls, %d goals" % [s.lay.rooms.size(), s.things.list.size(), s.goals.size()])
	return bad


func flood(from: Vector3, step := STEP) -> void:
	var k: float = s.size
	var b: CharacterBody3D = s.body
	var space := s.get_world_3d().direct_space_state
	var todo: Array[Vector3] = []
	var settle := func(p: Vector3, down: float) -> Variant:
		var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, .5, 0) * k, p - Vector3(0, down, 0) * k)
		q.exclude = [b.get_rid()]
		var h := space.intersect_ray(q)
		return null if h.is_empty() else h.position + Vector3(0, .05, 0) * k
	var start = settle.call(from, 2.5)
	if start == null:
		return fail("no floor at %s" % from)
	todo.append(start)
	var low: float = s.info.get("sea", -50.0) - .6
	while todo and floor_at.size() < 3000000:
		var p: Vector3 = todo.pop_back()
		var key := Vector3i(roundi(p.x / step), roundi(p.y / (.6 * k)), roundi(p.z / step))
		if seen.has(key):
			continue
		seen[key] = true
		floor_at.append(p)
		for d in [Vector3(step, 0, 0), Vector3(-step, 0, 0), Vector3(0, 0, step), Vector3(0, 0, -step)]:
			var k2 := Vector3i(roundi((p.x + d.x) / step), key.y, roundi((p.z + d.z) / step))
			if seen.has(k2):
				continue
			var up := Transform3D(Basis(), p + Vector3(0, .34, 0) * k)
			if b.test_move(up, d):
				continue
			var q = settle.call(p + d, .6)
			if q != null and absf(q.y - p.y) < .5 * k and q.y > low:
				todo.append(q)


func _room_reached(r: Dictionary) -> bool:
	var keep: Vector3 = s.body.global_position
	var box: Array = r.box
	var f: Array = r.frame
	for p in floor_at:
		var x: float = p.x - f[0][3]
		var y: float = -p.z - f[1][3]
		var u: float = f[0][0] * x + f[1][0] * y
		var v: float = f[0][1] * x + f[1][1] * y
		var z: float = p.y + .9 - f[2][3]
		if u > box[0] + .3 and u < box[1] - .3 and v > box[2] + .3 and v < box[3] - .3 and z > box[4] and z < box[5]:
			return true
	s.body.global_position = keep
	return false


func _thing_reached(t: Dictionary) -> bool:
	var at: Vector3 = s.v3(t.at)
	for p in floor_at:
		if absf(p.x - at.x) < t.reach and absf(p.z - at.z) < t.reach and absf(p.y + s.EYE * s.size - at.y) < 1.9 * s.size and Vector2(p.x - at.x, p.z - at.z).length() < t.reach and s._clear(p + Vector3(0, s.EYE * s.size, 0), at):
			return true
	return false


func _walk_stairs() -> void:
	## Really walk: through a door or up a flight, with the same controller the player has.
	if s.info.has("walks"):                                 # [name, start, turn, seconds, axis, at least]
		for r in s.info.walks:
			await _walk(r[0], s.v3(r[1]), deg_to_rad(r[2]), r[3], func(p): return Vector3(p.x, -p.z, p.y)[int(r[4])] * r[6] > r[5] * r[6])
		return
	var routes: Array = {
		"LuxuryIsland": [["villa stairs", Vector3(-4, .4, -21.2), 0.0, 4.2, func(p): return p.y > 4.3], ["yacht stairs", Vector3(-16.2, 1.2, 110.85), -PI / 2, 3.2, func(p): return p.y > 3.9], ["into the pool", Vector3(-11.2, .4, 5.5), -PI / 2, 2.4, func(p): return p.y < -.3]],
		"ScienceMuseum": [["front steps", Vector3(0, .1, 30), 0.0, 2.4, func(p): return p.y > .5], ["balcony stairs", Vector3(-8.85, .7, -1.4), 0.0, 5.0, func(p): return p.y > 5.6]],
		"InternationalExposition": [["pavilion steps", s.v3([46 * cos(deg_to_rad(22.5)) - 10.2 * cos(deg_to_rad(22.5)), 46 * sin(deg_to_rad(22.5)) - 10.2 * sin(deg_to_rad(22.5)), .1]), deg_to_rad(22.5 - 90.0), 2.0, func(p): return p.y > .25]]}[s.id]
	for r in routes:
		await _walk(r[0], r[1], r[2], r[3], r[4])


func _walk(name: String, from: Vector3, turn: float, sec: float, there: Callable) -> void:
	s.mode = "walk"
	s.body.global_position = from
	s.body.velocity = Vector3.ZERO
	s.yaw = turn
	s.push = Vector2(0, -1)
	await wait(sec)
	s.push = Vector2.ZERO
	if not there.call(s.body.global_position):
		fail("%s: ended at %s" % [name, s.body.global_position])


func _finish_game(t: Dictionary) -> void:
	var left := 260.0
	while not s.games.cur.is_empty() and left > 0.0:
		await wait(.25)
		left -= .25
	if left <= 0.0:
		fail("never finishes: %s %s, %s" % [t.kind, t.text, s.games.cur.get("g", "")])
		s.games._end("", false)
	if t.kind == "scene":
		await wait(t.length + .5)
		if t.on:
			fail("scene never ends: " + t.text)
	if t.has("tick") and t.kind in ["shoot", "course", "joust", "duel", "quiz", "rhythm", "scene", "chair", "fly", "crane", "hose", "gauge", "trip", "auction"] and not s.done.has(t.tick):
		fail("played but not won: %s, %s" % [t.text, s.l_words.text])
	if t.kind in ["course", "joust", "chair", "fly", "trip"]:
		await wait(.6)
		if not s.body.is_on_floor():
			fail("no floor at the exit of %s: %s" % [t.text, s.body.global_position])


func _odd_rooms() -> void:
	## Tokens on the walls of turning rooms, the mouse-size parts, and the places that move you about.
	for t in s.things.list:
		if t.kind == "drum":
			for turn in 4:
				for g in s.things.list:
					if g.kind == "grab" and g.group == t.group and not g.on:
						var p: Vector3 = s.things.where(g)
						if p.y - s.v3(t.to).y < -.5 and absf(p.x - s.v3(t.to).x) < t.half - .3:
							s.things.use(g)
				s.mode = "walk"
				s.body.global_position = s.v3(t.at) - Vector3(0, 1.0, 0)
				s.things.use(t)
				await _finish_game(t)
				await wait(1.0)
				if not s.body.is_on_floor():
					fail("the turning room drops the player to %s" % s.body.global_position)
		if t.kind == "shrink":
			s.body.global_position = s.v3(t.at) - Vector3(0, 1.0, 0)
			s.things.use(t)
			await _finish_game(t)
			seen.clear()
			floor_at.clear()
			flood(s.body.global_position, .1)
			for g in s.things.list:
				if g.get("tiny", false) and not _thing_reached(g):
					fail("not reachable when small: " + g.text)
				elif g.get("tiny", false):
					s.things.use(g)
			s.body.global_position = s.v3(t.at) - Vector3(0, 1.0, 0)
			s.things.use(t)
			await _finish_game(t)
			if absf(s.size - 1.0) > .01:
				fail("the player stays small")
	for z in s.lay.get("zones", []):
		if z.kind in ["shift", "leap", "enter"]:
			for i in int(z.get("need", 1)):
				var b: Array = z.box
				var f: Array = z.frame
				var q := [(b[0] + b[1]) * .5, (b[2] + b[3]) * .5, (b[4] + b[5]) * .5]
				var c := []
				for k in 3:
					c.append(f[k][0] * q[0] + f[k][1] * q[1] + f[k][2] * q[2] + f[k][3])
				s.mode = "walk"
				s.games.zone_in.clear()
				s.body.global_position = s.v3(c) + Vector3(0, 5.0 if z.kind == "leap" else 0.0, 0)
				s.body.velocity = Vector3.ZERO
				await wait(1.6 if z.kind == "leap" else .1)
			if z.has("tick") and not s.done.has(z.tick):
				fail("nothing happens at " + z.tick)


func _use_all() -> void:
	var order: Array = s.things.list.duplicate()              # salvage is sold before anything is bought
	order.sort_custom(func(a, b): return a.get("after", 0) * 10000 + a.uid < b.get("after", 0) * 10000 + b.uid)
	for t in order:
		if t.kind in ["slide", "stamp", "boat", "ride", "drum", "grab", "shrink"] or t.get("tiny", false):
			continue
		s.mode = "walk"
		s.body.global_position = s.v3(t.at) + Vector3(0, -1.0, 0)
		s.body.velocity = Vector3.ZERO
		match t.kind:
			"talk":
				for i in t.lines.size():
					s.things.use(t)
			"crank":
				for i in 7:
					s.things.use(t)
			"lift":
				var floor3: Vector3 = t.body.position
				s.body.global_position = floor3 + Vector3(0, .05, 0)
				await wait(.2)
				s.things.use(t)
				await wait(t.rise / 1.7 + 1.0)
				if absf(s.body.global_position.y - floor3.y - t.rise) > .3:
					fail("lift leaves the rider behind at %s" % s.body.global_position)
				s.things.use(t)
				await wait(t.rise / 1.7 + 1.0)
				if absf(s.body.global_position.y - floor3.y) > .4:
					fail("lift does not bring the rider down: %s" % s.body.global_position)
			"drop":
				for i in 2:
					s.things.use(t)
					await wait(6.5)
			_:
				for i in (t.nodes.size() if t.kind in ["carve", "dress"] else 1):
					s.things.use(t)
				if s.games.owns(t.kind):
					await _finish_game(t)
				await wait(1.3 if t.kind == "strip" else .05)
	await wait(9.0)
	for t in s.things.list:                                 # and everything that switches off again
		if t.kind in ["toggle", "party", "show", "band", "mirror", "ladder", "plasma", "pendulums", "lever", "switch", "door"] and t.on:
			s.mode = "walk"
			s.things.use(t)
	await wait(3.0)
	for t in s.things.list:
		if t.kind in ["roulette", "billiards", "slots", "race", "arm", "drop"] and t.on:
			await wait(8.0)
			if t.on:
				fail("never finishes: " + t.kind)
	for t in s.things.list:
		if t.kind == "stamp":
			s.things.use(t)
		if t.kind == "ride":
			s.mode = "walk"
			s.things.use(t)
			var a: Vector3 = s.body.global_position
			await wait(1.5)
			if s.body.global_position.distance_to(a) < 1.0:
				fail("the train does not carry the rider")
			s.stand()
			await wait(1.0)
			if s.body.global_position.y < -.2 or s.body.global_position.y > 1.0:
				fail("stepping off the train lands at %s" % s.body.global_position)


func _sail() -> void:
	for t in s.things.list:
		if t.kind == "boat":
			s.mode = "walk"
			s.things.use(t)
			var from: Vector3 = s.nodes.Launch.position
			s.push = Vector2(0, -1)
			await wait(4.0)
			if s.nodes.Launch.position.distance_to(from) < 15.0:
				fail("the launch is stuck at %s" % s.nodes.Launch.position)
			s.push = Vector2(1, -1)
			for i in 20:
				await wait(1.0)
				if not s.things._afloat(s.nodes.Launch.position):
					fail("the launch ran aground")
					break
			s.push = Vector2.ZERO
			s.use()
			await wait(.5)
			if not s.body.is_on_floor():
				fail("no dock underfoot after sailing: %s" % s.body.global_position)


# ------------------------------------------------------------------ pictures
func shots(m: Node, site: Node3D, out: String) -> void:
	main = m
	s = site
	s.auto = true
	s.synth.quiet = true
	var list: Array = s.info.shots if s.info.has("shots") else {
		"LuxuryIsland": [["arrival", [0, -66, 2.1], [0, 0, 3], []], ["foyer", [0, 15.3, 2], [0, 27, 2.6], []], ["salon", [-5.9, 15.4, 2], [-15, 21, 1.2], []], ["vault", [-12.4, 29, 2], [-17, 30, 1], ["slide"]], ["club", [46, 4.2, 2.4], [56, 13, 1.2], ["roulette"]], ["yacht", [-34, -134, 12], [0, -106, 2], []], ["party", [28, -20, 4], [15, -8, 1.4], ["party"]]],
		"ScienceMuseum": [["front", [-16, -58, 2], [0, -20, 6], []], ["hall", [0, -19, 2.6], [0, 6, 4], []], ["tesla", [-20.5, -5, 2.4], [-20.5, -17, 2.6], ["tesla"]], ["physics", [11, 2.4, 3], [22, -10, 1.2], ["cradle", "pendulums", "toggle"]], ["robots", [17.5, 10.5, 2.6], [20, 18, 1.4], ["arm", "band", "mirror"]], ["plasma", [-21.6, -.4, 2.2], [-21.6, 1.6, 2.0], ["plasma"]]],
		"InternationalExposition": [["gate", [0, -82, 1.7], [0, 0, 12], []], ["japan", [28, 6, 2], [42, 17, 3], ["show"]], ["kitchen", [39.6, 22.6, 1.9], [44, 21, 1.1], []], ["deck", [-5, 1.6, 17.6], [-30, 24, 5], []], ["fireworks", [2, -44, 1.8], [0, 0, 22], ["fireworks"]]]}[s.id]
	DirAccess.make_dir_recursive_absolute(out)
	await wait(1.0)
	for q in list:
		for kind in q[3]:
			for t in s.things.list:
				if t.kind == kind or t.text == kind:
					if s.games.owns(t.kind):
						s.mode = "walk"
						s.body.global_position = s.v3(t.at) - Vector3(0, 1, 0)
					if t.has("lock"):                        # the picture shows the job unlocked
						s.games.tally[t.lock[0]] = 99
						for f in s.things.list.filter(func(x): return x.kind == "fit"):
							s.nodes[f.node].visible = true
					s.things.use(t)
		if not s.games.cur.is_empty():                       # a game frames its own picture
			await wait(q[1][0])
			await RenderingServer.frame_post_draw
			main.get_viewport().get_texture().get_image().save_png(out.path_join("%s_%s.png" % [s.id, q[0]]))
			print("shot ", q[0], "  ", Engine.get_frames_per_second(), " fps")
			s.games._end("", false)
			continue
		s.mode = "shot"
		s.cam.global_position = s.v3(q[1])
		s.cam.look_at(s.v3(q[2]))
		s.body.global_position = s.v3(q[1]) + Vector3(0, -1.5, 0)
		await wait(2.2)
		await RenderingServer.frame_post_draw
		main.get_viewport().get_texture().get_image().save_png(out.path_join("%s_%s.png" % [s.id, q[0]]))
		print("shot ", q[0], "  ", Engine.get_frames_per_second(), " fps")
