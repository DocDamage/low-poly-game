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
	for i in 10:await process_frame
	var m=current_scene
	m.hud.set_simple(true)
	m.hud.hide()
	var ed=m.editor
	var cam=m.cinema
	var stage:=Node3D.new()
	ed.add_child(stage)
	stage.position.y=1200
	m.life._box(stage,Vector3(26,0.12,18),Vector3(0,-0.06,0),Color("97876e"))
	m.life._box(stage,Vector3(26,10,0.1),Vector3(0,4,2),Color("587e86"))
	cam.hour=14
	cam.lighting()
	ed.rig.set_perspective(true)
	cam.mode="Portrait"
	cam.set_process(false)
	var camera=ed.rig.camera
	ed.rig.set_process(false)
	camera.fov=46
	camera.far=3500
	var key:=OmniLight3D.new()
	stage.add_child(key)
	key.position=Vector3(-2,3,-2)
	key.omni_range=7
	key.light_energy=2.0
	camera.near=0.02
	for group in 3:
		for i in 5:
			var person=m.life._person(i+group*5,group==2 and i<2,{},"chef" if group==2 and i==4 else "")
			stage.add_child(person)
			person.position.x=(i-2)*0.79
			person.rotation.y=0.15*(i-2)
			if group==1:person.pose(i*0.8,0.8)
			if group==2 and i==3:person.sit(true)
		for close in [false,true]:
			for frame in 5:
				camera.global_position=stage.position+(Vector3(0,1.51,-1.38) if close else Vector3(0,1.28,-2.96))
				camera.look_at(stage.position+Vector3.UP*(1.41 if close else 0.99))
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(out+"/cast"+str(group)+str(int(close))+".png")
		for p in stage.get_children().slice(3):p.queue_free()
		await process_frame
	print("Rendered residents")
	quit()
