extends SceneTree
## The player's body plays real clips for what it is doing
## (scripts/world/rig/player_motion.gd): idle, the chosen walk, jog, run, sprint,
## crouch, run start and stop, jump, fall, light/heavy/roll landings, vault,
## mantle, climb, swim, seated rides and upper-body actions over walking.
## Feet stay on the ground for every body size; every clip it names exists.

var failed := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		print("FAIL ", what)


func hero(extra := {}) -> Node3D:
	var body: Node3D = load("res://scripts/world/resident.gd").new()
	root.add_child(body)
	var look: Dictionary = load("res://scripts/world/resident.gd").HARBOR.duplicate()
	look.merge(extra, true)
	body.build(37, false, look)
	return body


func run(m: PlayerMotion, seconds: float, ctx: Dictionary) -> void:
	var t := 0.0
	while t < seconds:
		m.ground(1.0 / 30.0, ctx)
		t += 1.0 / 30.0


func feet_y(body: Node3D) -> float:
	var low := 9.0
	for i in 2:
		var shin: Node3D = body.shins[i]
		var chain: Transform3D = body.transform * body.hips.transform * body.thighs[i].transform * shin.transform
		low = minf(low, (chain * Vector3(0, -0.40, 0)).y)
	return low


func _init() -> void:
	var t: Dictionary = PlayerMotion.tuning()
	for key in ["walk_style_default", "run_start_speed"]:
		check(t.has(key), "tuning has " + key)
	var names := [t.idle.clip, t.crouch.idle, t.crouch.walk, t.crouch.run, t.swim.tread, t.swim.stroke, t.swim.sprint, t.swim.dive]
	names.append_array(t.idle.fidgets)
	names.append_array(t.walk_styles)
	names.append_array(t.actions.values())
	for g in t.gaits:
		if g.clip != "walk_style":
			names.append(g.clip)
	names.append_array(["Jump_Start", "Jump_Air", "Fall", "Land_Light", "Land_Heavy", "Land_Roll", "Vault", "Mantle", "Climb_Wall", "Run_Start", "Run_Stop", "Walk_Stop", "Ride_Hold", "Ride_Scare"])
	for n in names:
		check(ClipLibrary.library().has_animation(n), "clip exists: " + n)

	var body := hero()
	var m := PlayerMotion.of(body)
	check(PlayerMotion.of(body) == m, "one motion node per body")
	check(not body.is_processing(), "the body's code sway is off while clips play")
	run(m, 1.0, {"speed": 0.0})
	check(m.base == "Idle", "standing still idles (%s)" % m.base)
	var ground_idle := feet_y(body)
	check(absf(ground_idle) < 0.08, "idle feet on the ground (%.3f)" % ground_idle)
	var expect := {1.4: "Walk", 3.2: "Jog", 5.0: "Run", 7.0: "Sprint"}
	for speed in expect:
		run(m, 1.0, {"speed": speed})
		check(m.base == expect[speed], "%.1f m/s plays %s (%s)" % [speed, expect[speed], m.base])
		check(m.base_speed > 0.3 and m.base_speed < 3.0, "%s plays at a sane rate (%.2f)" % [m.base, m.base_speed])
	run(m, 0.1, {"speed": 0.0})
	check(m.base == "Run_Stop", "stopping from a sprint skids (%s)" % m.base)
	run(m, 1.5, {"speed": 0.0})
	check(m.base == "Idle", "after the skid it idles again (%s)" % m.base)
	run(m, 0.1, {"speed": 5.0, "running": true})
	check(m.base == "Run_Start", "bursting into a run pushes off (%s)" % m.base)
	run(m, 1.0, {"speed": 0.0, "crouch": 1.0})
	check(m.base == "Hunker_Crouch", "crouching still (%s)" % m.base)
	run(m, 0.5, {"speed": 1.0, "crouch": 1.0})
	check(m.base == "Crouch_Walk", "crouch-walking (%s)" % m.base)
	var crouch_hips: float = body.hips.position.y
	check(crouch_hips < 0.6, "crouching lowers the hips (%.2f)" % crouch_hips)

	run(m, 1.0, {"speed": 0.0})
	run(m, 0.1, {"state": "air", "vertical": 4.0})
	check(m.base == "Jump_Start", "take-off (%s)" % m.base)
	run(m, 0.4, {"state": "air", "vertical": 1.0})
	check(m.base == "Jump_Air", "in the air (%s)" % m.base)
	run(m, 0.5, {"state": "air", "vertical": -7.0})
	check(m.base == "Fall", "falling fast flails (%s)" % m.base)
	run(m, 0.05, {"state": "air", "vertical": -10.0})
	run(m, 0.05, {"speed": 0.0})
	check(m.base == "Land_Heavy", "a hard landing squashes (%s)" % m.base)
	run(m, 1.2, {"speed": 0.0})
	run(m, 0.1, {"state": "air", "vertical": -3.0})
	run(m, 0.05, {"speed": 0.0})
	check(m.base == "Land_Light", "a small drop lands lightly (%s)" % m.base)
	run(m, 0.1, {"state": "air", "vertical": -15.0})
	run(m, 0.05, {"speed": 3.0, "roll": 0.2})
	check(m.base == "Land_Roll", "a long drop rolls (%s)" % m.base)
	run(m, 1.0, {"speed": 0.0})

	run(m, 0.2, {"state": "vault", "phase": 0.4})
	check(m.base == "Vault", "vaulting (%s)" % m.base)
	check(absf(m.base_time - 0.4 * m._anim("Vault").length) < 0.02, "the vault follows the parkour phase")
	run(m, 0.2, {"state": "mantle", "phase": 0.6})
	check(m.base == "Mantle", "mantling (%s)" % m.base)
	run(m, 0.5, {"state": "climb", "climb_rate": 1.6})
	check(m.base == "Climb_Wall", "climbing (%s)" % m.base)

	m.swim(0.5, 0.0, 0.0, false)
	check(m.base == "Tread_Water", "treading water (%s)" % m.base)
	m.swim(0.5, 0.8, 0.0, false)
	check(m.base == "Swim", "swimming (%s)" % m.base)
	m.swim(0.5, 0.8, 0.0, true)
	check(m.base == "Swim_Sprint", "swim sprint (%s)" % m.base)
	m.swim(0.5, 0.8, -1.0, false)
	check(m.base == "Dive_Swim", "diving (%s)" % m.base)

	m.seated(0.5, "Ride_Hold")
	check(m.base == "Ride_Hold", "holding on during a ride (%s)" % m.base)
	m.seated(0.2, "Ride_Scare")
	check(m.base == "Ride_Scare", "jumping at a scare (%s)" % m.base)

	run(m, 1.0, {"speed": 1.4})
	var swing_free: Quaternion = body.arms[0].quaternion
	for i in 12:
		body.perform("photo", 0.5, 0.0)
		m.ground(1.0 / 30.0, {"speed": 1.4})
	check(m.action == "Photo_Take", "taking a photo plays the photo clip (%s)" % m.action)
	check(body.arms[0].quaternion.angle_to(swing_free) > 0.3, "the photo raises the arms over the walk")
	check(m.base == "Walk", "the legs keep walking under the action (%s)" % m.base)
	for i in 10:
		m.ground(1.0 / 30.0, {"speed": 1.4})
	check(m.action == "", "the action fades when it stops being performed")

	for size in [{"height_scale": 0.89, "build_scale": 0.85}, {"height_scale": 1.12, "build_scale": 1.24}]:
		var other := hero(size)
		var om := PlayerMotion.of(other)
		run(om, 0.5, {"speed": 0.0})
		check(absf(feet_y(other)) < 0.08, "feet on the ground at height %.2f (%.3f)" % [size.height_scale, feet_y(other)])
		other.free()
	var styled := hero()
	styled.set("walk_style", "Walk_Swagger")
	var sm := PlayerMotion.of(styled)
	run(sm, 0.5, {"speed": 1.4})
	check(sm.base == "Walk" or sm.base == "Walk_Swagger", "walk style clip plays (%s)" % sm.base)
	cave_view()
	await more_moves()
	print(("PASS" if failed == 0 else "FAIL") + " player motion %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)


## The cave shows the body over the shoulder, the camera stays inside the rock
## while walking the passages, and V's first-person view hides the body.
func cave_view() -> void:
	var cave = load("res://scripts/expedition/cave_world.gd").new()
	root.add_child(cave)
	cave.setup(0)
	cave.show_body(hero())
	var steps := 0
	var outside := 0
	for i in 240:
		cave.step(1.0 / 30.0, Vector2(0.15 * sin(i * 0.05), -1.0), false, i > 120, false, Vector2(0.01, 0))
		steps += 1
		if cave.body.visible and not cave._inside(cave.camera.position):
			outside += 1
	check(cave.body != null and cave.body.get_parent() == cave, "the body is in the cave")
	check(outside == 0, "the over-the-shoulder camera stays inside the cave (%d / %d frames out)" % [outside, steps])
	check(cave.camera.position.distance_to(cave.feet + Vector3.UP * 1.62) > 0.3 or not cave.body.visible, "the camera sits behind the player")
	var m: PlayerMotion = PlayerMotion.of(cave.body)
	check(m.base in ["Walk", "Jog", "Run", "Sprint", "Idle", "Walk_Stop", "Run_Stop", "Run_Start"], "the body walks the passage (%s)" % m.base)
	cave.third_person = false
	cave.step(1.0 / 30.0, Vector2.ZERO, false, false, false, Vector2.ZERO)
	check(not cave.body.visible, "first person hides the body in the cave")
	cave.free()


## The wider main-character set: hills, stairs, rain, emotes and the wheel.
func more_moves() -> void:
	var lib := ClipLibrary.library()
	var mine := 0
	for c in lib.get_animation_list():
		if String(ClipLibrary.info(c).get("layer", "")) == "player":
			mine += 1
	check(mine >= 190, "the player has their own big move set (%d clips)" % mine)
	for c in PlayerMotion.tuning().emotes:
		check(lib.has_animation(String(c)), "emote clip exists: " + String(c))
	var b := hero()
	var m: PlayerMotion = PlayerMotion.of(b)
	for i in 20: m.ground(1.0 / 30.0, {"speed": 1.3, "slope": 0.25})
	check(m.base == "Walk_Uphill", "walking up a hill leans in (%s)" % m.base)
	for i in 20: m.ground(1.0 / 30.0, {"speed": 1.3, "slope": -0.7})
	check(m.base == "Stairs_Down", "steep steps down use the stair clip (%s)" % m.base)
	for i in 20: m.ground(1.0 / 30.0, {"speed": 1.3, "rain": 0.8})
	check(m.base == "Walk_Rain", "rain hunches the walk (%s)" % m.base)
	for i in 30: m.ground(1.0 / 30.0, {"speed": 3.0, "rain": 0.8})
	check(m.base == "Jog", "running in the rain is still a jog (%s)" % m.base)
	for i in 40: m.ground(1.0 / 30.0, {"speed": 0.0, "rain": 0.8})
	check(m.base == "Idle_Cold", "standing in the rain shivers (%s)" % m.base)
	check(m.emote("Emote_Air_Guitar"), "an emote starts")
	for i in 60: m.ground(1.0 / 30.0, {"speed": 0.0})
	check(m.base == "Emote_Air_Guitar", "the emote holds while standing (%s)" % m.base)
	m.ground(1.0 / 30.0, {"speed": 1.5})
	m.ground(1.0 / 30.0, {"speed": 1.5})
	check(m.emote_clip == "" and m.base != "Emote_Air_Guitar", "moving ends the emote (%s)" % m.base)
	m.interact("talk")
	check(m.action == "Wave", "talking waves (%s)" % m.action)
	var host := Node.new()
	root.add_child(host)
	var w := EmoteWheel.open(host, b)
	await process_frame
	check(w != null and w.picks.size() >= 20, "the wheel lists the emotes")
	w.choose(1)
	await process_frame
	check(m.emote_clip == String(PlayerMotion.tuning().emotes[1]) and not host.has_node("EmoteWheel"), "picking from the wheel plays it and closes (%s)" % m.emote_clip)
	host.free()
	b.free()
