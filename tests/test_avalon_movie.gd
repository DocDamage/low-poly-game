extends SceneTree
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run():
	for i in 12:await process_frame
	var h=current_scene.hud
	h.set_simple(true)
	await h.start_role("Story")
	var s=h.phone.tale
	var u=s.ui
	var expected=u.movie.cuts.size()
	var dry_run=DisplayServer.get_name()=="headless"
	var count=0
	var errors=0
	var last=-1
	while h.phone.movie:
		# Headless checks sample the same timeline without waiting six minutes.
		if dry_run:
			u.tick(.4)
			if not h.phone.movie:break
		if u.shot!=last and u.phase>=u.movie.cuts[u.shot].seconds*.5:
			last=u.shot
			count+=1
			await snap("shot"+str(last+1))
			if "--full" not in OS.get_cmdline_user_args():
				u.cancel()
				break
		await process_frame
	for i in 6:await process_frame
	await snap("tracker")
	press(KEY_Q)
	for i in 8:await process_frame
	if u.mode!="talk":
		printerr("FAIL Q did not reach June")
		errors+=1
	await snap("talk")
	u.cancel()
	press(KEY_Y)
	for i in 8:await process_frame
	if not h.phone.visible or h.phone.page!="Journal":
		printerr("FAIL Y did not open Journal")
		errors+=1
	await snap("journal")
	h.phone.close()
	s.outside(s.Book.MAP["Bell Street"])
	s.state().era=1928
	for i in 8:await process_frame
	await snap("hotel")
	s.enter_zone("tube")
	current_scene.cinema.foot_camera(0.,Basis.IDENTITY,current_scene.cinema.current,false,false)
	for i in 8:await process_frame
	await snap("tube")
	# Replaying away from home must leave the player at the current objective.
	var before=s.cam.current
	var evidence=s.state().evidence.duplicate()
	h.phone.open("Story")
	var replay=h.phone.rows.get_children().filter(func(n):return n is Button and n.text=="Replay opening")
	if replay.size()==1:
		replay.front().pressed.emit()
		for i in 3:await process_frame
		if u.mode!="intro":
			printerr("FAIL replay did not start")
			errors+=1
		press(KEY_ESCAPE)
		for i in 3:await process_frame
	else:
		printerr("FAIL replay button missing")
		errors+=1
	if h.phone.movie or s.zone!="tube" or not before.is_equal_approx(s.cam.current) or s.state().evidence!=evidence:
		printerr("FAIL replay changed tunnel state or clues")
		errors+=1
	print("Live sequences ",count)
	quit(errors+int(count!=expected and "--full" in OS.get_cmdline_user_args()))

func press(code):
	for down in [true,false]:
		var event=InputEventKey.new()
		event.keycode=code
		event.physical_keycode=code
		event.pressed=down
		Input.parse_input_event(event)

func snap(label):
	if DisplayServer.get_name()=="headless":return
	await RenderingServer.frame_post_draw
	var im=root.get_texture().get_image()
	im.resize(960,540)
	im.save_png("res://build/story-"+label+".png")

