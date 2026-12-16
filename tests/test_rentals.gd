extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	var story="--story-test" in OS.get_cmdline_user_args()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 8:await process_frame
	var cam=m.cinema
	cam.leave()
	cam.enter("Walk")
	var cash=phone.tale.player().cash
	var fleet=preload("res://scripts/leisure/rental_fleet.gd").MODELS
	for model in fleet:
		var id=fleet[model][0]
		phone.open("Military fleet" if preload("res://scripts/leisure/heron.gd").military(model) else "Rentals")
		var before=cam.current
		var original=m.editor.rig.camera.global_transform
		if model in ["Plane","Jet","Launch"]:
			phone.rent(id)
		else:
			for button in phone.rows.get_children():
				if button is Button and button.text.begins_with(model+" "):
					button.pressed.emit()
					break
		var session=phone.tale.ui.session
		check(session!=null,"rented "+model)
		if not session:continue
		var scene=session.scene
		if id=="fly":
			check(scene.body.has_node(model),"selected aircraft")
			if scene.helicopter:
				var origin=scene.body.position
				scene.step(.2,Vector2.ZERO,false,false,false)
				check(scene.body.position==origin,"steady hover")
				scene.throttle_axis=1.
		else:
			check(scene.sport.hull.has_node(model),"selected watercraft")
			check(scene.sport.jump_points.is_empty(),"clear launch")
		for j in 120:scene.step(1./60.,Vector2(.25,-.8),false,true,false)
		if id=="fly":
			check(scene.speed>(18. if scene.helicopter else 35.) and scene.altitude>125 and scene.bank<0 and not scene.done,"powered climb and roll")
		else:
			var s=scene.sport
			check(s.speed>10 and s.at.distance_to(Vector2(0,1050))>9 and s.direction.x<0,"thrust, turn, wake")
			s.at=Vector2(0,450)
			scene.step(.05,Vector2.UP,false,false,false)
			check(s.speed==0.,"shore stop")
			s.at=Vector2(0,1050)
			for j in 50:scene.step(1./60.,Vector2.UP,false,true,false)
		for i in 2:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/rental-"+(id if model in ["Plane","Jet","Launch"] else model)+".png")
		session.toggle_pause()
		check(session.paused,"pause")
		session.leave_round()
		check(not phone.movie and cam.current==before and m.editor.rig.camera.global_transform.is_equal_approx(original),"return to street")
		await process_frame
	check(cash==phone.tale.player().cash,"no activity payout")
	print("Rental failures ",errors)
	quit(errors)
