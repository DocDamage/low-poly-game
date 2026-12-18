extends SceneTree
## The animated cast in Story mode: every kit person (knights, ninjas, holiday
## characters, townsfolk) stands at their venue, on the ground, and the ones
## near the player act out their roles while far ones sleep.
## godot --path . --script tests/test_story_cast.gd
var errors := 0
func _initialize():
	DirAccess.remove_absolute("user://session.lock")
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value, label):
	if not value: errors += 1
	print("PASS " if value else "FAIL ", label)
func frames(n):
	for i in n: await process_frame
func shot(name):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://production/qa/evidence/story_cast_%s.png" % name)
func run():
	await frames(12)
	var m = current_scene
	var phone = m.hud.phone
	await m.hud.start_role("Story")
	phone.tale.ui.cancel()
	await frames(8)
	var cam = m.cinema
	cam.hour = 12.
	var crowd: CastCrowd = phone.tale.crowd
	check(crowd != null, "Story mode has the cast crowd")
	var listed := 0
	for kit in CastActor.roles().people:
		listed += CastActor.roles().people[kit].size()
	check(crowd.people.size() == listed, "everyone is placed (%d of %d)" % [crowd.people.size(), listed])
	var venues: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CastCrowd.VENUES)).kits
	for kit in ["knights", "ninjas", "holiday"]:
		var a: Array = venues[kit].at
		var at := Vector3(a[0], a[1], a[2])
		cam.current = at + Vector3(0, 0, 9)
		cam.heading = 0.
		cam.velocity = Vector3.ZERO
		for t in 600:
			await process_frame
			var v = crowd.get_viewport().get_camera_3d()
			if v and v.global_position.distance_to(at) < 20.: break
		await frames(10)
		var view := crowd.get_viewport().get_camera_3d().global_position
		print("  player %s camera %s" % [cam.current, view])
		var near: Array = crowd.people.filter(func(p): return p.kit == kit)
		var active := near.filter(func(p): return p.visible and p.can_process())
		check(active.size() == near.size(), "%s at %s are awake near the player (%d)" % [kit, venues[kit].place, active.size()])
		var ground_ok := near.all(func(p): return absf(p.global_position.y - cam.current.y) < 3.0)
		check(ground_ok, "%s stand on the ground" % kit)
		var sunk := []
		for t in 60:
			await process_frame
			for p in near:
				for sh in p.shins:
					var sole: Vector3 = sh.global_transform * Vector3(0, -p._sole, 0)
					if sole.y < p.global_position.y - 0.02 and not p.name in sunk: sunk.append(p.name)
		check(sunk.is_empty(), "%s keep their feet above the floor %s" % [kit, sunk])
		var start := near.map(func(p): return p.global_position)
		await frames(900)
		var moved := 0
		for i in near.size():
			if near[i].global_position.distance_to(start[i]) > 1.5: moved += 1
		check(moved >= 1, "%s walk around (%d of %d moved)" % [kit, moved, near.size()])
		var c: Vector3 = near[0].get_meta("centre")
		check(near.all(func(p): return Vector2(p.global_position.x - c.x, p.global_position.z - c.z).length() < 40.0), "%s stay near their venue" % kit)
		var clips := {}
		for p in near: clips[p.player.current_animation] = true
		await frames(240)
		var changed := 0
		for p in near:
			if not clips.has(p.player.current_animation): changed += 1
		check(clips.size() > 1, "%s act out different parts (%d clips)" % [kit, clips.size()])
		var far := crowd.people.filter(func(p): return p.global_position.distance_to(cam.current) > 200.)
		check(far.size() > 0 and far.all(func(p): return not p.visible and not p.can_process()), "far people sleep (%d)" % far.size())
		await shot(kit)
	print("PASS story cast" if errors == 0 else "FAIL story cast %d" % errors)
	quit(errors)
