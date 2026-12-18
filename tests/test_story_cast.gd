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
		# the group's people still here (some may have walked off across town)
		var near: Array = crowd.people.filter(func(p): return p.kit == kit and p.global_position.distance_to(at) < 45.)
		var active := near.filter(func(p): return p.visible and p.can_process())
		check(active.size() == near.size() and near.size() >= 3, "%s at %s are awake near the player (%d)" % [kit, venues[kit].place, active.size()])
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
		# planted feet stay planted while walking, and nobody floats
		var slip := 0.0
		var walked := 0.0
		var prev := {}
		var up := {}
		for t in 90:
			await process_frame
			for p in near:
				var soles: Array = p.shins.map(func(sh): return sh.global_transform * Vector3(0, -p._sole, 0))
				var low: int = 0 if soles[0].y <= soles[1].y else 1
				if p.walking and p._stance >= 0:
					low = p._stance
					if prev.get(p, [-1])[0] == low:
						slip += Vector2(soles[low].x - prev[p][1].x, soles[low].z - prev[p][1].z).length()
					walked += get_root().get_process_delta_time() if false else 1.0 / Engine.get_frames_per_second()
					prev[p] = [low, soles[low]]
				else:
					prev.erase(p)
					var f: float = crowd._floor(p.global_position)
					if not is_nan(f) and soles[low].y - f > 0.12: up[p] = up.get(p, 0) + 1
		check(walked == 0.0 or slip / walked < 0.2, "%s walk without their feet sliding (%.2f m/s)" % [kit, slip / maxf(walked, 0.01)])
		var high := up.keys().filter(func(p): return up[p] > 45).map(func(p): return p.name)
		check(high.is_empty(), "%s don't float (off the ground over half the time) %s" % [kit, high])
		var clips := {}
		for p in near: clips[p.player.current_animation] = true
		await frames(240)
		var changed := 0
		for p in near:
			if not clips.has(p.player.current_animation): changed += 1
		check(clips.size() > 1, "%s act out different parts (%d clips)" % [kit, clips.size()])
		var far := crowd.people.filter(func(p): return p.global_position.distance_to(cam.current) > 200.)
		var awake_far := far.filter(func(p): return p.visible or p.can_process()).map(func(p): return "%s %.0f" % [p.name, p.global_position.distance_to(cam.current)])
		check(far.size() > 0 and awake_far.is_empty(), "far people sleep (%d) %s" % [far.size(), awake_far])
		await shot(kit)
	print("PASS story cast" if errors == 0 else "FAIL story cast %d" % errors)
	quit(errors)
