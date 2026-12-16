extends SceneTree
var failed=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func verify(ok,title):
	if not ok:
		failed+=1
		printerr("FAIL ",title)

func run():
	for i in 12:await process_frame
	var m=current_scene
	var h=m.hud
	await h.start_role("Story")
	var s=h.phone.tale
	s.ui.cancel()
	for i in 12:await process_frame
	var ed=m.editor
	var routes=ed.avenues.routes
	verify(ed.avenues.stock_mesh!=null and ed.avenues.surface.mesh==ed.avenues.stock_mesh,"Blender road network "+ed.avenues.survey_key())
	var net=m.life.graph
	var anchor=net.get_closest_point(Vector3.ZERO)
	var ends={}
	var seen={}
	for route in routes:
		for end in [0,-1]:
			var pos=route.line[end]
			var key=Vector2(pos.x,pos.z).snapped(Vector2(.1,.1))
			if not ends.has(key):ends[key]=[]
			ends[key].append(pos.y)
			var n=net.get_closest_point(pos)
			verify(not net.get_id_path(anchor,n).is_empty(),"Disconnected approach "+str(key))
		for i in range(1,route.line.size()):
			var a=route.line[i-1]
			var b=route.line[i]
			verify(absf(a.y-b.y)<=.125*a.distance_to(b)+.01,"grade "+str(a)+" "+str(b))
			var key=(a+b).snapped(Vector3.ONE*.05)
			verify(not seen.has(key),"duplicate segment "+str(key))
			seen[key]=true
	for o in ed.world.objects.values():
		if o.layer=="road":
			var at=Vector2(o.position.x,o.position.z).snapped(Vector2(.1,.1))
			if at in ends:ends[at].append(.23)
		if o.layer=="structure" and o.uid!="pier_fishing":
			verify(not ed.world.water.has_water_cell(Vector2(o.position.x,o.position.z)),"building in water "+o.uid)
	for key in ends:
		verify(ends[key].size()>=2,"open road end "+str(key))
		verify(ends[key].max()-ends[key].min()<.1,"disconnect at "+str(key))
	print("Road check ",routes.size()," routes, ",ends.size()," nodes, ",seen.size()," spans, ",ed.avenues.junctions.size()," joined crossings")
	if "--shots" in OS.get_cmdline_user_args():
		h.hide()
		m.cinema.leave()
		m.cinema.hour=12
		m.cinema.lighting()
		ed.rig.set_perspective(true)
		for frame in [["harbor",Vector3(159,87,-57),Vector3(143,0,-101)],["fairhaven",Vector3(-1440,63,-48),Vector3(-1470,0,-10)],["union",Vector3(-784,176,-680),Vector3(-784,0,-480)],["shops",Vector3(293,115,-107),Vector3(297,0,-170)],["east",Vector3(1244,72,-50),Vector3(1278,0,-10)],["round",Vector3(271,70,-19),Vector3(271,0,-42)]]:
			for i in 12:
				ed.rig.camera.position=frame[1]
				ed.rig.camera.look_at(frame[2])
				await process_frame
			await RenderingServer.frame_post_draw
			var shot=root.get_texture().get_image()
			shot.resize(960,540)
			shot.save_png("res://build/story-"+frame[0]+".png")
	print("Road failures ",failed)
	quit(failed)

