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
	await m.hud.start_role("Story")
	var phone=m.hud.phone
	phone.tale.ui.cancel()
	for i in 8:await process_frame
	var stage=phone.tale.stage
	var county=stage.county
	var cam=m.cinema
	cam.leave()
	cam.enter("Drive")
	if not m.life.running:m.toggle_play()
	cam.paused=false
	m.hud.atlas.art.directory()
	check(county.paths.size()==6,"six sites")
	for id in county.paths:
		var path=county.paths[id]
		var p=path[0]
		cam.current=Vector3(p.x,0,p.y)
		cam.speed=5.
		county.tick(.1)
		check(county.chunks.has(id) and stage.street_clear(p),"approach "+county.NAMES[id])
		check(m.hud.atlas.art.spots.any(func(stop):return stop.title==county.NAMES[id]),"listed")
		if id<3:
			check(path.size()==65 and Array(path).all(func(point):return stage.street_clear(point)),"clear racing line")
			for i in range(1,path.size()):
				cam.current=Vector3(path[i].x,0,path[i].y)
				county.tick(.5)
			check(m.editor.world.city.get("lap_times",{}).get(county.NAMES[id],0.)==32.,"ordered lap")
			county.active=-1
		cam.speed=0.
		var camera=Camera3D.new()
		m.editor.add_child(camera)
		camera.current=true
		camera.position=Vector3(p.x+50,165,p.y+120)
		camera.look_at(Vector3(p.x,0,p.y-78))
		for j in 5:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/county-"+str(id)+".png")
		camera.queue_free()
		m.editor.rig.camera.current=true
	var world=m.editor.world
	var paths=world.city.paths.duplicate(true)
	var new_road=paths[0].duplicate(true)
	new_road.points=[[-1920,-2570],[-1350,-2570]]
	paths.append(new_road)
	m.editor.avenues.set_paths(paths)
	m.hud.atlas.refresh_level()
	check(not county.paths.has(0) and county.paths.size()==5,"custom street takes priority")
	paths.pop_back()
	m.editor.avenues.set_paths(paths)
	m.hud.atlas.refresh_level()
	check(county.paths.size()==6,"restore cleared site")
	print("County failures ",errors)
	quit(errors)
