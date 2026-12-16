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
	var Outing=preload("res://scripts/quad/outing.gd")
	cam.hour=13.
	cam.lighting()
	Outing.start(phone,"billa",0,0)
	var trip=phone.trip
	var g=trip.game
	check(g.plan.suites.size()==70 and is_instance_valid(g.kayak),"Suites and kayak")
	await shot("air")
	g.overview=0.
	await shot("desk")
	g.at=Vector2(91,-1)
	await shot("pier")
	var blocked=0
	for row in g.stops:
		if g.hit(g.position_of(row),"solid"):blocked+=1
	check(blocked==0,"All stops clear "+str(blocked))
	for i in g.plan.suites.size():
		var s=g.plan.suites[i]
		var p=Vector2(s[0],s[1])
		for j in i:
			var other=g.plan.suites[j]
			if p.distance_to(Vector2(other[0],other[1]))<12:blocked+=1
		if i>=10:
			for k in 22:
				if g.level(p+Vector2(0,-.5*k).rotated(s[2]))<1:blocked+=1
	check(blocked==0,"Suite paths "+str(blocked))
	g.button(KEY_R,true)
	g.selection=g.plan.poi.size()+12
	await shot("map")
	g.button(KEY_E,true)
	await shot("suite")
	var funds=g.player.cash
	g.button(KEY_E,true)
	check(g.book.suite==12 and g.player.cash==funds-45,"Paid stay")
	g.button(KEY_E,true)
	check(cam.hour>=15,"Rest")
	g.at=Vector2(146,7)
	g.update_nearby()
	g.button(KEY_E,true)
	check(g.afloat,"Kayak")
	await shot("kayak")
	for row in g.plan.poi:
		if row[3]=="buoy":
			g.at=g.position_of(row)
			g.update_nearby()
			g.use()
	check(g.book.reefs.size()==3,"Survey")
	g.button(KEY_F,true)
	for job in ["massage","sauna","plunge","yoga","race"]:
		var row=g.stops.filter(func(s):return s[3]==job)[0]
		g.button(KEY_R,true)
		g.selection=g.stops.find(row)
		g.button(KEY_E,true)
		g.button(KEY_E,true)
		if job=="race":
			check(g.race==0,"Race launched")
			for gate in g.plan.race:
				g.at=Vector2(gate[0],gate[1])
				g.step(.05,Vector2.ZERO)
			check(g.race<0 and g.book.has("best"),"Sprint saved")
		else:
			check(g.session==job,"Begin "+job)
			await shot(job)
			for i in 4:
				g.clock=i*3+1.5
				g.button(KEY_E,true)
			g.clock=11.99
			g.step(.05,Vector2.ZERO)
			check(g.session=="" and g.rhythm==4 and g.book.get(job,0)>0,"Complete "+job)
	trip.finish()
	print("Resort failures ",errors)
	quit(errors)
func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
