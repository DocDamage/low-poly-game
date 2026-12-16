extends SceneTree
func _initialize():run.call_deferred()
func run():
	var stage=Node3D.new()
	root.add_child(stage)
	var sun=DirectionalLight3D.new()
	stage.add_child(sun)
	sun.rotation_degrees=Vector3(-42,-29,0)
	sun.light_energy=1.8
	var env=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR
	env.environment.background_color=Color("bfd4dc")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color.WHITE
	env.environment.ambient_light_energy=.48
	stage.add_child(env)
	var c=Camera3D.new()
	stage.add_child(c)
	var site=preload("res://scripts/story/location_art.gd").place(stage,"Airfield")
	var building=site.get_node("AirfieldBuilding8")
	var point=building.world_aabb().get_center()
	c.position=point+Vector3(26,4,37)
	c.look_at(point-Vector3.UP*6.)
	var fx=preload("res://scripts/world/collapse.gd").new()
	stage.add_child(fx)
	fx.fracture(building,point-Vector3.UP*12+Vector3(4,0,4))
	building.hide()
	fx.set_process(false)
	for frame in 360:
		fx._process(1./60.)
		if frame%4==0:await process_frame
		if frame in [0,56,103,160,240]:
			for n in 4:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("res://build/phase"+str(frame)+".png")
	print("SECTIONS ",fx.sections.size()," IMPACTS ",fx.impacts," PIECES ",fx.pieces)
	if fx.impacts<25 or not fx.settling:quit(1)
	else:quit()
