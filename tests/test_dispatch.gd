extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,caption):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",caption)
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	var cam=m.cinema
	var d=phone.dispatch
	var gps=m.hud.atlas.gps
	var story="--story-test" in OS.get_cmdline_user_args()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 10:await process_frame
	if "--sky" in OS.get_cmdline_user_args():
		cam.leave()
		cam.enter("Walk")
		cam.cycle=false
		cam.current=Vector3(0,0,-1000)
		cam.heading=0.
		cam.pitch=.18
		cam.descent=0.
		for h in [12.,17.6,23.]:
			cam.hour=h
			cam.lighting()
			for i in 10:
				cam._move(1./60.)
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("res://build/sky-"+str(int(h))+".png")
		cam.hour=12.
		cam.lighting()
	var wallet=m.life.trade.player()
	for towing in [false,true]:
		cam.leave()
		cam.enter("Walk")
		var car
		if towing:
			for o in m.editor.world.objects.values():
				if o.layer=="vehicle" and o.visible and cam.drive_car(o):
					car=o
					break
		cam.current=Vector3(0,0,-1000)
		var balance=wallet.cash
		gps.plot(gps.point(Vector2(740,-1000),"Dropoff"))
		var name="Tow" if towing else "Rides"
		if "--sky" in OS.get_cmdline_user_args() and not towing:
			phone.open()
			for j in 4:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("res://build/phone-launcher.png")
		phone.open(name)
		check(d.quote()=="",name+" quote "+d.quote())
		d.request()
		check(d.active(),name+" request")
		if not d.active():continue
		d.cancel()
		check(wallet.cash==balance and not d.active(),name+" cancellation")
		if "--sky" in OS.get_cmdline_user_args() and not towing:
			phone.open()
			for j in 4:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("res://build/phone-launcher.png")
		phone.open(name)
		d.request()
		var end=d.points[-1]
		for i in 350:
			d.tick(.05)
			if d.riding:break
		check(d.riding and cam.mode=="Follow" and wallet.cash==balance-d.fare,name+" pickup and fare")
		for i in 12:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/dispatch-"+name+".png")
		for i in 8000:
			if not d.active():break
			d.tick(.05)
		check(not d.active() and cam.mode=="Walk" and cam.current.distance_to(end)<10,name+" delivery")
		check(wallet.cash==balance-d.fare and gps.stops.is_empty(),name+" no double charge and clear stop")
		if towing:check(car.visible and car.position.distance_to(end)<2,"vehicle recovered")
		for i in 4:await process_frame
	print("Dispatch failures ",errors)
	quit(errors)
