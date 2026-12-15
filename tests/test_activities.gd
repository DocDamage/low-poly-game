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
	var seen:={}
	var fixtures:=0
	var models:=0
	for site in ed.world.objects.values():
		if site.layer!="structure":continue
		cam.interior(site)
		var w=cam.fitout
		var key=w.key
		models+=w.props.furnished
		if w.props.stations:fixtures+=1
		else:print("Room without stand ",key)
		if key=="Louvre":
			w.change(cam,1)
			cam.current=cam.room.to_global(Vector3(9.4,0,14.6))
			cam.heading=-.76
			cam._move(.01)
			await snap("SculptureCourt")
			w.change(cam,-1)
		if key=="Cosmos" or key=="Orbit":
			w.change(cam,w.levels.size()-1)
			check(w.props.stations.size()==2,key+" scope eyepieces")
			cam.current=cam.room.to_global(Vector3(.29*w.plan.width-4.,0,4.2))
			cam.heading=-.78
			cam.pitch=.16
			cam._move(.01)
			await snap("Instrument"+key)
		if key=="Louvre" or key=="Forma":
			w.change(cam,2 if key=="Louvre" else 1)
			check(w.props.pictures.size()==(24 if key=="Louvre" else 12),key+" painting count")
			cam.current=cam.room.to_global(Vector3(-6.9,0,25.1) if key=="Louvre" else Vector3(-7,0,4))
			cam.heading=0 if key=="Louvre" else PI/2
			cam._move(.01)
			await snap("Gallery"+key)
		if key=="Fossil":
			for k in 3:
				if k:w.change(cam,1)
				cam.current=cam.room.to_global(Vector3(-10,0,26))
				cam.heading=.1
				cam.pitch=.068
				cam._move(.01)
				await snap("Fossil"+str(k))
				if k==0:
					cam.current=cam.room.to_global(Vector3(-17,0,18))
					cam.heading=PI*.5
					cam.pitch=0.
					cam._move(.01)
					await snap("FossilPlate")
				if k==1:
					cam.current=cam.room.to_global(Vector3(10,0,8))
					cam.heading=-.1
					cam._move(.01)
					await snap("SeaGallery")
			w.change(cam,-2)
		if key=="Lagoon":
			check(w.habitat.species.size()>=16 and w.habitat.swimmers.size()==48,"Aquarium uses both animal packs")
			cam.current=cam.room.to_global(Vector3(0,0,.5))
			cam.heading=-PI/2
			cam._move(.01)
			await snap("OceanTank")
			var first=w.habitat.swimmers[0][0]
			var start:Vector3=first.position
			w.habitat._process(.45)
			check(first.position.distance_to(start)>.01,"Tank animation")
			w.change(cam,1)
			check(w.habitat.swimmers.size()==18,"Lab tank")
			w.change(cam,-1)
		if key in ["GlassGarden","Recovery","Oasis"]:
			check(w.habitat.flowers>=24,"Flower assets "+key)
			cam.current=cam.room.to_global(Vector3(0,0,w.plan.depth*.5-2.35))
			cam.heading=-.91
			cam.pitch=-.13
			cam._move(.01)
			await snap("Bloom"+key)
		var origin:Vector3=cam.current
		var press:=InputEventKey.new()
		press.keycode=KEY_X
		press.pressed=true
		if key=="Eiffel":
			Input.parse_input_event(press)
			await process_frame
			await process_frame
		else:cam._input(press)
		var a=cam.activity
		if not a:
			check(false,"No activity "+key)
			quit(2)
			return
		if a.mode=="sport":await snap("Sport"+key)
		if a.mode in ["garden","reef","sport"]:check(a.exhibits.all(func(model):return is_instance_valid(model)),"Activity models "+key)
		if not seen.has(a.mode):
			seen[a.mode]=true
			await snap("Play"+a.mode)
		match a.mode:
			"reels":
				for i in 3:
					for step in 100:
						if a.reel(i)==a.goals[i]:break
						a.elapsed+=.07
					a.activate()
			"art":
				for i in 3:
					a.activate()
					a.move_cursor(1,0)
			"scope":
				a.activate()
				check(a.progress==0,"Reject unfocused "+key)
				a.change_zoom(3.)
				for i in 3:
					var motion:=InputEventMouseMotion.new()
					motion.relative=(a.SKY[a.target()][2]-a.pan)*a.zoom/.58
					a.handle(motion)
					a.activate()
					if i==0:await snap("Look"+key)
				if key=="Orbit":
					press.keycode=KEY_TAB
					a.handle(press)
					check(a.archive.photo.get_width()==6200,"Full Deep Field")
					await snap("DeepField")
					a.archive.aim(1)
					await snap("Galaxy")
					a.handle(press)
			"match":
				for i in 4:
					a.cursor=a.values.find(i)
					a.activate()
			"music":
				a.replay=-1
				for tone in a.goals:a.note(tone)
			"balance","budget":
				for i in 3:
					a.cursor=i
					for j in absi(a.goals[i]-a.values[i]):a.move_cursor(0,signi(a.values[i]-a.goals[i]))
				a.activate()
			"fossil":
				for i in 18:
					check(a.guide.photo!=null,"Plate "+str(a.cursor))
					a.answer=a.Fossils.GROUPS.find(a.Fossils.CASES[a.cursor][1])
					a.activate()
					a.move_cursor(1,0)
			"library":
				if key=="Stacks":
					await snap("Bookshelf")
					a.archive.index=a.archive.data.books.map(func(b):return b.key).find("1661")
					a.archive.read()
					a.archive.go(16)
					await snap("Sherlock")
				check(a.archive.data.books.size()>=40,"Publication count")
				a.archive.index=a.archive.data.books.map(func(b):return b.key).find("28847")
				a.archive.read()
				a.archive.go(0)
				press.keycode=KEY_RIGHT
				for i in 3:a.handle(press)
				if key=="Stacks":
					press.keycode=KEY_I
					a.handle(press)
					await snap("Illustrated")
				press.keycode=KEY_X
			"garden":
				for i in 3:
					a.cursor=i
					for j in a.goals[i]:
						for k in 80:
							a.elapsed=k*.1
							if absf(a.meter()-.5)<.12:break
						a.activate()
			"reef":
				for i in 5:
					a.pan=a.fish(i)-a.MID
					a.activate()
			"route":
				for i in 9:
					a.cursor=i
					for k in 4:
						if a.values[i]==a.goals[i]:break
						a.activate()
			"restore":
				for i in 9:
					if a.values[i]!=i:
						a.cursor=i
						a.activate()
						a.cursor=a.values.find(i)
						a.activate()
			"sport":
				for i in 3:
					for j in 200:
						a.elapsed=j*.04
						if absf(a.meter()-a.centre())<.085:break
					a.activate()
			"camera":
				for i in 3:
					a.cursor=i
					a.point_camera()
					await process_frame
					a.activate()
					await RenderingServer.frame_post_draw
					await process_frame
		check(a.solved,"Play "+key)
		press.keycode=KEY_X if a.mode=="library" else KEY_ESCAPE
		game._input(press)
		if a.mode=="art":check(w.props.pictures[0][1]==a.chosen[0],"Rehung selection "+key)
		check(cam.activity==null and cam.current==origin and cam.room and cam.room.visible,"Resume "+key)
		cam.leave()
		await process_frame
	check(fixtures==78,"Activity fixtures at every entrance")
	print("Library models ",models)
	check(models>50,"Furnished from shared assets")
	print("Fixtures ",fixtures,"  Modes ",seen.keys())
	ed.save_world(out+"/activities.world.json")
	ed.open_world(out+"/activities.world.json")
	for i in 8:await process_frame
	var player=ed.world.city.neighborhood.player if ed.world.city.get("neighborhood",{}).has("player") else ed.world.city.player
	check(player.get("activities",{}).size()==78,"Activity journal reload")
	check(player.get("curated",{}).size()==2,"Gallery choices reload")
	print("FAILURES ",errors)
	quit(int(errors>0))

