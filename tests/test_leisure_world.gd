extends SceneTree
## Integration with the real phone, Story save and cinema rig.
var failures=0

func check(ok,label):
	if not ok:
		printerr("FAIL ",label)
		failures+=1

func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run():
	for i in 12:await process_frame
	var main=current_scene
	main.hud.set_simple(true)
	await main.hud.start_role("Story")
	var phone=main.hud.phone
	var s=phone.tale
	var games=s.activities
	var u=s.ui
	var camera=main.editor.rig.camera
	var lead=s.beat().id
	u.cancel()
	for i in 3:await process_frame
	var original_fov=camera.fov
	var original_far=camera.far
	for key in games.List.SPORTS:
		phone.open("Activities")
		games.start(key)
		check(games.target_place()==games.List.SITES[key][1],"GPS "+key)
		games.launch(true)
		var host=u.session
		check(u.mode=="leisure" and phone.movie and host.current_id==key,"entered "+key)
		for i in 4:await process_frame
		host.grace=0.
		for i in 40:host._process(1./60.)
		check(camera.global_transform.is_finite() and host.controls.text!="","camera and prompt "+key)
		host.toggle_pause()
		check(host.paused,"pause "+key)
		u.cancel()
		check(not host.paused,"resume "+key)
		var cash=s.player().cash
		host.result(750,"Course complete",true)
		check(s.player().cash==cash+games.List.SITES[key][3],"prize "+key)
		host.play(key)
		host.result(950,"Better",true)
		check(s.player().cash==cash+games.List.SITES[key][3] and games.record(key).best==950,"daily limit "+key)
		u.cancel()
		await process_frame
		check(not u.session and not phone.movie and games.run().is_empty(),"leave "+key)
		check(is_equal_approx(original_fov,camera.fov) and is_equal_approx(camera.far,original_far),"restore lens "+key)
		check(s.beat().id==lead and s.stage.visible,"story unaffected "+key)
	phone.open("Activities")
	games.start("arcade")
	games.launch(true)
	check(s.cam.room_kind=="Arcade" and u.session.lobby!=null,"enter actual venue")
	var booth=u.session
	press(KEY_RIGHT)
	await process_frame
	press(KEY_ENTER)
	await process_frame
	check(booth.current_id=="maze","cabinet select with arrows")
	press(KEY_P)
	await process_frame
	check(booth.paused,"pause using keyboard")
	press(KEY_ESCAPE)
	await process_frame
	check(not booth.paused and booth.current_id=="maze","Escape resumes pause")
	press(KEY_ESCAPE)
	await process_frame
	check(booth.lobby!=null,"Escape to cabinet list")
	for key in games.List.GAMES:
		await process_frame
		booth.play(key)
		await process_frame
		check(booth.scene.size==Vector2(720,480) and booth.display.scale.x>0,"cabinet "+key)
		booth.grace=0.
		booth._process(.07)
		check(booth.controls.text!="","control tip "+key)
		booth.result(1200,"Test score",false)
		u.cancel()
		await process_frame
		check(booth.lobby and games.record(key).best==1200,"cabinet score "+key)
	u.cancel()
	await process_frame
	s.cam.use_room()
	check(u.session and u.session.lobby,"use E in arcade")
	u.cancel()
	await process_frame
	for i in games.List.GAMES.size():
		var key=games.List.GAMES.keys()[i]
		var cabinet=s.cam.room.get_node_or_null("Cabinet_"+key)
		check(cabinet!=null,"physical machine "+key)
		if not cabinet:continue
		s.cam.current=cabinet.to_global(Vector3(0.,0.,1.46))
		press(KEY_E)
		await process_frame
		check(u.session and u.session.current_id==key,"individual play "+key)
		u.cancel()
		u.cancel()
		await process_frame
	s.outside(s.Book.MAP.Fairhaven)
	check(s.save_slot(),"save")
	await s.reload_slot(s.AUTO)
	for i in 5:await process_frame
	check(games.record("plane").best==950 and games.record("prism").best==1200,"scores after reload")
	check(s.beat().id==lead and not phone.movie,"restore lead")
	print("Six sports and eight cabinets, integration failures ",failures)
	quit(failures)

func press(code):
	for down in [true,false]:
		var event=InputEventKey.new()
		event.keycode=code
		event.physical_keycode=code
		event.pressed=down
		Input.parse_input_event(event)
