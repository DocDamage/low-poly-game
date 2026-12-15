extends SceneTree

func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run():
	var args:=OS.get_cmdline_user_args()
	var out:=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	for i in 8: await process_frame
	var m=current_scene
	var ed=m.editor
	var cam=m.cinema
	m.hud.set_simple(true)
	var folder:=ProjectSettings.globalize_path("res://build") if OS.has_feature("editor") else OS.get_executable_path().get_base_dir()
	ed.open_world(folder.path_join("Examples/PierDistrict.world.json"))
	for i in 35: await process_frame
	m.toggle_play()
	for i in 6: await process_frame
	m.toggle_play()
	cam.hour=13
	cam.lighting()
	var errors:=0
	for pack in ["HanX School","Isometric Interiors"]:
		m.hud.build.hide()
		m.hud.show_menu(true,pack)
		m.hud.update_info()
		if m.hud.thumbs.size()!=(50 if pack=="HanX School" else 238):errors+=1
		await process_frame
		if DisplayServer.get_name()!="headless":
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out+"/"+pack+".png")
	m.hud.build.hide()
	for kind in ["School","Hospital","Homes","Restaurant"]:
		var obj=ed.world.get_object("pier_sushi") if kind=="Restaurant" else ed.world.objects.values().filter(func(o):return m.management.role(o)==kind).front()
		if kind=="Homes":
			ed.world.city.player={"Homes":obj.uid,"name":"Alex"}
		cam.interior(obj)
		cam._move(0.01)
		m.hud.update_info()
		print(kind," imported models ",cam.fitout.models," obstacles ",cam.fitout.obstacles.size())
		if cam.fitout.models<20 or not cam.fitout.clear(cam.current): errors+=1
		for i in 5: await process_frame
		if DisplayServer.get_name()!="headless":
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out+"/"+kind+".png")
		if kind=="Homes":
			cam.current=cam.room.to_global(Vector3(-2.94,0,2.3))
			cam.heading=PI
			cam._move(.01)
			if not await playback(cam,out+"/TV.png"):errors+=1
			cam.current=cam.room.to_global(Vector3(1,0,1))
			cam.heading=PI
			cam._move(.01)
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out+"/HouseArt.png")
			var key:=InputEventKey.new()
			key.pressed=true
			key.keycode=KEY_L
			cam._input(key)
			if cam.activity==null or cam.activity.archive.data.is_empty():errors+=1
			key.keycode=KEY_X
			cam._input(key)
		cam.leave()
		await process_frame
	var panel=m.hud.neighborhood
	panel.show_page(2)
	var controls=panel.portrait.get_parent().get_parent().get_parent().get_child(1)
	controls.get_child(0).select(7)
	controls.get_child(0).item_selected.emit(7)
	controls.get_child(1).select(3)
	controls.get_child(1).item_selected.emit(3)
	if panel.portrait.get_child(0).style!=7 or panel.portrait.get_child(0).outfit!=3:errors+=1
	for frame in 6:await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/wardrobe.png")
	panel.show_page(4)
	var finder=panel.rows.get_child(1)
	finder.text="High Street"
	finder.text_changed.emit(finder.text)
	var results=panel.rows.get_children().filter(func(row):return row is HBoxContainer and row.visible)
	if results.size()!=52:
		print("FAIL directory ",results.size())
		errors+=1
	var builder=panel.rows.get_child(0)
	builder.get_child(1).select(2)
	builder.get_child(2).pressed.emit()
	var rec:={"asset":{"id":panel.Venues.facade("Appliances")}}
	m.hud.prepare(rec)
	if rec.get("venue")!="Appliances" or rec.get("brand")!="Whirlpond":errors+=1
	ed.set_tool("select")
	panel.show_page(4)
	await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/directory.png")
	m.hud.neighborhood.hide()
	var graph=m.life.graph
	var high=ed.world.get_object("high_0")
	var route=graph.get_id_path(graph.get_closest_point(Vector3(138,0,-102)),graph.get_closest_point(Vector3(446,0,-154)))
	print("High Street route ",route.size()," points")
	if route.size()<10:errors+=1
	for obj in ed.world.objects.values():
		if obj.extra.get("district","")=="High Street" and (ed.world.water.is_water(Vector2(obj.position.x,obj.position.z),0.2) or absf(ed.world.ground_y(Vector2(obj.position.x,obj.position.z)))>0.1):
			print("FAIL land ",obj.uid)
			errors+=1
	cam.enter("Walk")
	cam.current=high.position+Vector3(1,0,15)
	cam.heading=0
	cam.pitch=0.08
	for frame in 20:await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/highstreet.png")
	cam.leave()
	var seen:={}
	var doors:=0
	var businesses:={}
	for obj in ed.world.objects.values():
		if obj.layer!="structure": continue
		var kind:String=m.management.venue(obj)
		if kind=="":continue
		doors+=1
		if m.management.role(obj)=="Business":
			var title:String=m.management.title(obj)
			if title==obj.display_name or businesses.has(title):errors+=1
			businesses[title]=obj.uid
			if not ResourceLoader.exists("res://scenes/street/"+load("res://scripts/world/high_street.gd").shop(title)[0]+"Wordmark.res" if kind=="Dispensary" else "res://scenes/signs/"+title+".tres"):
				print("Missing shop artwork ",title)
				errors+=1
		if seen.has(kind):continue
		seen[kind]=true
		cam.interior(obj)
		cam._move(0.01)
		if kind=="Cinema" and not await playback(cam,out+"/Feature.png"):errors+=1
		cam.use_room()
		m.hud.update_info()
		if cam.fitout.models<5 or not cam.fitout.clear(cam.current):
			print("FAIL fitout ",kind," ",cam.fitout.models)
			errors+=1
		if DisplayServer.get_name()!="headless":
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out+"/visit-"+kind+".png")
		cam.leave()
		await process_frame
	print("Pier District doors ",doors," kinds ",seen.keys()," names ",businesses.keys())
	if doors<112 or seen.size()<57 or businesses.size()<69:errors+=1
	var shop=ed.world.get_object("pier_sushi")
	cam.enter("Walk")
	cam.current=shop.position+Vector3.FORWARD*6.3
	cam.doorway()
	if cam.door_uid!=shop.uid:errors+=1
	cam.leave()
	ed.save_world(out+"/places.world.json")
	ed.open_world(out+"/places.world.json")
	await process_frame
	for brand in businesses:
		if m.management.title(ed.world.get_object(businesses[brand]))!=brand:errors+=1
	print("FAILURES ",errors)
	quit(errors)

func playback(cam,file:String):
	var tv=cam.room.get_node("MovieScreen")
	var event:=InputEventKey.new()
	tv.index=tv.films.find("Alice the Piper.ogv")
	event.keycode=KEY_PERIOD
	event.pressed=true
	cam._input(event)
	event.keycode=KEY_M
	cam._input(event)
	await create_timer(5.2).timeout
	var ok:bool=cam.main.soundscape.music.stream_paused and tv.player.is_playing() and tv.player.stream_position>.2 and tv.video!=null
	print("Film ",tv.films[tv.index]," ",tv.player.stream_position," ",tv.video.get_size())
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(file)
	cam._input(event)
	for i in 3:await process_frame
	ok=ok and tv.player.paused and not cam.main.soundscape.music.stream_paused
	cam._input(event)
	for i in 3:await process_frame
	ok=ok and cam.main.soundscape.music.stream_paused
	event.keycode=KEY_PERIOD
	cam._input(event)
	for i in 3:await process_frame
	print("Movie OST pause, resume and browse ",ok and not cam.main.soundscape.music.stream_paused)
	return ok and not cam.main.soundscape.music.stream_paused
