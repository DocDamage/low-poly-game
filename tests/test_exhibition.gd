extends SceneTree

var errors:=0
var out:String
func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(360).timeout.connect(func():quit(2))

func check(ok:bool,caption:String):
	print("PASS " if ok else "FAIL ",caption)
	if not ok:errors+=1

func snap(key:String):
	if DisplayServer.get_name()=="headless":return
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	var shot:=root.get_texture().get_image()
	shot.resize(960,504)
	shot.save_png(out+"/"+key+".png")

func run():
	for i in 10:await process_frame
	var game=current_scene
	var hud=game.hud
	var ed=game.editor
	var city=game.management
	var tour=load("res://scripts/world/landmarks.gd")
	var cam=game.cinema
	hud.set_simple(true)
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/WorldExhibition.world.json"))
	for i in 18:await process_frame
	check(ed.world.objects.values().filter(func(item):return item.layer=="structure").size()==78 and ed.world.missing_objects().is_empty(),"Load 78 independent landmarks")
	var o=ed.world.objects.values().front()
	check(o.size.y>329 and o.size.y<331,"Outdoor Eiffel Tower at full size")
	hud.hide()
	game.toggle_play()
	check(game.life.attractions.size()==78,"All visitor gates connected to exhibition avenues")
	await snap("Tower")
	cam.enter("Walk")
	cam.hour=20
	cam.lighting()
	cam.current=Vector3(1110,0,73)
	cam.heading=0
	cam.pitch=.42
	cam._move(.01)
	await snap("PearlLights")
	cam.current=Vector3(1305,0,19)
	cam.pitch=-.08
	cam._move(.01)
	await snap("Performers")
	cam.current=Vector3(1300,0,43)
	cam.pitch=.27
	cam._move(.01)
	await snap("Marquee")
	cam.hour=13
	cam.lighting()
	cam.leave()
	hud.show()
	hud.neighborhood.show_page(4)
	await snap("Venues")
	hud.neighborhood.hide()
	cam.interior(o)
	cam._move(.05)
	await snap("Esplanade")
	cam.leave()
	var totals=city.analyze()
	var demand:=0
	var power:=0
	var care:=800
	for k in tour.ENTRIES:
		var desc=tour.ENTRIES[k]
		demand+=int(desc.get("demand",0))
		power+=int(desc.get("output",0))
		care+=int(desc.get("care",0))
	print("CAPACITY ",totals.limits," demand ",totals.grid_load)
	check(totals.grid_load==demand and totals.limits.Power==power-demand,"Grid supply after tech loads")
	check(totals.limits.Hospital==care,"Medical capacity")
	var count:=0
	for site in ed.world.objects.values():
		if site.layer!="structure":continue
		cam.interior(site)
		var walk=cam.fitout
		var key=walk.key
		for j in walk.levels.size():
			if j:walk.change(cam,1)
			if j%12==0:await process_frame
			count+=1
			if not walk.clear(cam.current):
				print("BAD SPAWN ",key,j)
				errors+=1
			for n in walk.plan.get("tour",{}):
				var point=cam.room.to_global(walk.stop(int(n)))
				if walk.walk(cam.current,point).distance_to(point)>.05:
					print("BLOCKED ",key,j,n)
					errors+=1
				cam.current=point
				cam.use_room()
			if key+str(j) in ["Eiffel1","Eiffel3","Khufu0","Pantheon1","Market0","Flight0","Medical1","Stonecircle0","Taipei100","Lyric0","Lagoon0","Wall0","Himeji2","Colosseum0","Cosmos1","Pearl1","Mile0","Flush0","Dice0","Cactus0","Louvre0","Cache0","Hydro0","Pear0","Pulse0","SunFarm0","Burj97","Taj1","Parthenon0","Breeze0"]:
				cam.current=cam.room.to_global(Vector3(0,0,walk.plan.depth*.5-2.35))
				if key in ["Pantheon","Cosmos","Louvre"]:cam.pitch=.65
				if key=="Pearl":cam.pitch=.86
				if key=="Breeze":
					cam.landmark_view=2
					cam.fitout.cutaway(false)
					cam.room.hide()
				if key=="Khufu":
					cam.current=cam.room.to_global(Vector3(0,0,20))
					cam.pitch=.51
				if key=="Flight":
					cam.current=cam.room.to_global(Vector3(0,0,11))
					cam.heading=-.89
				if key=="Medical":
					cam.current=cam.room.to_global(Vector3(0,0,16))
					cam.heading=-PI*.5
				hud.hide()
				cam._move(.01)
				await snap(key+str(j))
				if cam.landmark_view:
					cam.landmark_view=0
					cam.room.show()
					cam.fitout.cutaway(true)
		if walk.stairs:
			var spiral=walk.stairs
			walk.change(cam,spiral.order.front()-walk.index)
			cam.current=cam.room.to_global(Vector3(0,0,walk.plan.depth*.5-2.35))
			var landing=spiral.base*Vector3(0,0,-2.2)
			cam.current=walk.walk(cam.current,landing,cam)
			if Vector2(cam.current.x-landing.x,cam.current.z-landing.z).length()>.02:
				print("DOOR BLOCKED ",key)
				errors+=1
			if key=="Eiffel":
				check(spiral.steps[0]+spiral.steps[1]==674,"First two stair counts")
				cam.heading=-PI*.5
				cam._move(.01)
				await snap("Stairs")
			if spiral.order.size()>1:
				for direction in [1,-1]:
					var turns:int=spiral.turns.back()
					for k in range(1,turns*60+1):
						var angle:float=k*TAU/60*direction
						var point:Vector3=spiral.base*Vector3(2.2*sin(angle),0,-2.2*cos(angle))
						var last:Vector3=cam.current
						cam.current=walk.walk(cam.current,point,cam)
						if absf(cam.current.y-last.y)>.24:
							print("JUMP ",key,k)
							errors+=1
							break
						if k%600==0:await process_frame
					var dest:int=-1 if direction==1 else 0
					check(walk.index==spiral.order[dest] and absf(cam.current.y-site.position.y-spiral.heights[dest])<.05,"Climb "+key+" "+str(direction))
					var inside=cam.room.to_global(Vector3(0,0,walk.plan.depth*.5-2.35))
					cam.current=walk.walk(cam.current,inside,cam)
					check(cam.current.distance_to(inside)<.02,"Enter landing "+key)
					cam.current=walk.walk(cam.current,landing,cam)
		if cam.tour_stop!=3:
			print("TOUR FAILED ",key)
			errors+=1
		cam.leave()
		if not site.visible or not site._model.visible:errors+=1
		await process_frame
	print("Tested ",count," spaces")
	cam.interior(o)
	for i in range(1,4):
		var event:=InputEventKey.new()
		event.pressed=true
		event.keycode=KEY_1+i-1
		cam._input(event)
		cam._move(.05)
		await snap("Tour"+str(i))
		event.keycode=KEY_E
		cam._input(event)
		check(cam.landmark_view==0 and cam.room.visible,"Return from view "+str(i))
	cam.leave()
	var highrise=ed.world.objects.values().filter(func(s):return s.asset_id.ends_with("/Burj")).front()
	cam.interior(highrise)
	var press:=InputEventKey.new()
	press.pressed=true
	press.keycode=KEY_END
	cam._input(press)
	check(cam.fitout.index==162 and cam.current.y>580 and not highrise._model.visible,"Top storey")
	press.keycode=KEY_HOME
	cam._input(press)
	check(cam.fitout.index==0,"Home to podium")
	press.keycode=KEY_PAGEUP
	cam._input(press)
	check(cam.fitout.index==1,"Next storey")
	press.keycode=KEY_G
	cam._input(press)
	check(cam.fitout.index==0,"Go to next tour stop")
	cam.leave()
	print("FAILURES ",errors)
	quit(int(errors>0))
