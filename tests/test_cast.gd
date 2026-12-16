extends SceneTree
const Resident=preload("res://scripts/world/resident.gd")
func _initialize():
	run.call_deferred()

func run():
	var stage=Node3D.new()
	root.add_child(stage)
	var env=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR
	env.environment.background_color=Color("182b3d")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color("e1ecff")
	env.environment.ambient_light_energy=.47
	stage.add_child(env)
	var camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=2.54
	camera.position=Vector3(0,1.12,4)
	stage.add_child(camera)
	for angle in [-40,140]:
		var light=DirectionalLight3D.new()
		light.rotation_degrees=Vector3(-32,angle,0)
		light.light_energy=1.02 if angle<0 else 1.33
		stage.add_child(light)
	Resident.load_cast()
	print("Meshes ",Resident.library.keys())
	if Resident.library.size()<75:quit(1);return
	for group in 3:
		var cast=Node3D.new()
		stage.add_child(cast)
		for i in 4:
			var actor=Resident.new()
			cast.add_child(actor)
			if group==0:actor.build(37,false,{"name":"Alex"})
			else:actor.build(i+(group-1)*4,false,{"style":i+(group-1)*4,"glasses":i==2,"beard":i==3})
			actor.position.x=(i-1.5)*1.08
			actor.rotation.y=PI+([0.,.76,1.57,3.14][i] if group==0 else -.24)
			actor.set_process(false)
			if group==0 and (actor.style!=8 or actor.outfit!=6 or not actor.head.has_node("Mariner")):quit(1);return
		for frame in 6:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/cast-%d.png"%group)
		cast.queue_free()
		await process_frame
	print("PASS modular cast")
	quit()
