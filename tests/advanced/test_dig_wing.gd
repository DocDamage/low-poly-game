extends SceneTree
## The Pump Room diggings with the real Voxel Tools add-on: the player lands on
## voxel rock, walks, digs real rock away, cannot dig through the wing wall,
## leaves at the ladder, and the hole is still there after the wing is rebuilt
## from its store. Skips (exit 0, SKIP) when the add-on is not loaded.

const Wing = preload("res://scripts/expedition/dig_wing.gd")
const STORE := "user://test_dig_wing.sqlite"

var failed := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("PASS " if ok else "FAIL ", what)


func sdf(w: Wing, local: Vector3) -> float:
	return float(w.edit.tool.call("get_voxel_f", Vector3i(local.floor())))


func make() -> Wing:
	var w := Wing.new()
	root.add_child(w)
	check(w.setup(STORE), "wing builds on the add-on")
	return w


func frames(w: Wing, n: int, axis := Vector2.ZERO, use := false, look := Vector2.ZERO) -> void:
	for i in n:
		w.step(1.0 / 60.0, axis, false, false, use and i == 0, look if i == 0 else Vector2.ZERO)
		await physics_frame


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	if not Wing.available():
		print("SKIP dig wing: Voxel Tools add-on not loaded")
		quit()
		return
	var path := ProjectSettings.globalize_path(STORE)
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(path)
	var w := make()
	var waited := 0
	while not w.loaded() and waited < 900:
		await frames(w, 1)
		waited += 1
	check(w.loaded(), "rock around the ladder loads (%d frames)" % waited)
	await frames(w, 120)
	check(w.body.is_on_floor(), "player stands on voxel rock (y %.2f)" % w.body.position.y)
	check(w.hint.contains("climb back"), "ladder prompt at the entry")
	# Face south (into the rock, away from the ladder) and walk to the chamber wall.
	w.heading = PI
	await frames(w, 90, Vector2(0, -1))
	var walked := w.body.position.distance_to(w.entry)
	check(walked > 2.0, "walks into the chamber (%.1f m from the ladder)" % walked)
	check(w.hint.contains("swing the pick"), "pick prompt away from the ladder")
	var target := w.camera.global_position - w.camera.global_transform.basis.z * 3.0
	var local := w.terrain.to_local(target)
	var before := sdf(w, local)
	check(before < 0.0, "solid rock in front of the lamp first (sdf %.2f)" % before)
	var dug := 0
	for i in 6:
		await create_timer(0.3).timeout
		if w.dig():
			dug += 1
		await frames(w, 4)
	check(dug >= 3, "pick removes rock (%d of 6 swings)" % dug)
	var after := sdf(w, local)
	check(after > before and after < 50.0, "rock in front of the lamp is gone (sdf %.2f)" % after)
	check(not w.edit.permits(Vector3(0.6, 18, 25), 1.2), "wing wall cannot be dug through")
	# Back to the ladder and out.
	w.body.position = w.entry + Vector3.DOWN * 1.4
	await frames(w, 20)
	await frames(w, 2, Vector2.ZERO, true)
	check(w.exited, "E at the ladder leaves the diggings")
	var snap := w.snapshot()
	check(snap.has("x") and snap.has("heading"), "position is saved")
	check(w.save_started(), "dug rock starts writing")
	var state := 0
	waited = 0
	while state == 0 and waited < 900:
		await process_frame
		state = w.save_state()
		waited += 1
	check(state == 1, "dug rock written (%d frames)" % waited)
	w.queue_free()
	await process_frame
	await process_frame
	var again := make()
	again.restore({"x": 25.0, "y": 17.0, "z": 9.0, "heading": 1.0})
	waited = 0
	while not again.loaded() and waited < 900:
		await frames(again, 1)
		waited += 1
	check(absf(sdf(again, local) - after) < 0.01, "the hole is still there after re-entering")
	check(again.body.position.distance_to(Vector3(25, 17, 9)) < 0.5, "player returns to the saved spot")
	again.queue_free()
	await process_frame
	print(("PASS" if failed == 0 else "FAIL") + " dig wing %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)
