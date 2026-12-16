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
	Outing.start(phone,"dizzy",0,0)
	var trip=phone.trip
	var g=trip.game
	await shot("gates")
	check(g.stations.filter(func(row):return row[4]=="ride").size()==16,"16 stations")
	var stamps=0
	for i in g.stations.size():
		var row=g.stations[i]
		g.button(KEY_R,true)
		g.choice=i
		g.button(KEY_E,true)
		check(g.can_walk(g.at) and g.closest==row,"Destination "+row[1])
		if row[0]=="Pip" or row[0]=="Round":await shot(row[0])
		g.button(KEY_E,true)
		if row[4]!="ride":continue
		check(g.riding==row[0],"Board "+row[0])
		if g.riding=="Bolt":
			var peak=0.
			var lap=g.laps
			for n in 6000:
				g.ride_time+=.02
				g.animate_rides(.02)
				peak=maxf(peak,g.parts.Bolt.position.y)
				if n==650 or n==1000:await shot("coaster"+str(n))
				if n==925:
					g.button(KEY_Q,true)
					await shot("drop")
					g.button(KEY_Q,true)
				if n==1650:await shot("loops")
				if not g.riding:break
			check(g.laps>lap and peak>90 and g.flips==9,"Peak %.1f   inversions %d"%[peak,g.flips])
		else:
			g.step(.02,Vector2.ZERO)
			var origin=g.camera_seat.origin
			g.park_time+=.83
			g.step(.02,Vector2.ZERO)
			check(origin.distance_to(g.camera_seat.origin)>.001 or row[0]=="Plunge","Seat motion "+row[0])
			g.ride_time=32
			g.step(.02,Vector2.ZERO)
	check(g.passport.rides.size()==16 and g.passport.met.size()==2 and g.passport.shows.size()==2,"Passport")
	trip.finish()
	print("Park failures ",errors)
	quit(errors)
func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
