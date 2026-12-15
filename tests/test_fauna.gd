extends SceneTree
func _initialize():start.call_deferred()
func start():
	var camera:=Camera3D.new()
	root.add_child(camera)
	var sky:=Environment.new()
	sky.background_mode=Environment.BG_COLOR
	sky.background_color=Color("89bbbd")
	sky.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color=Color.WHITE
	sky.ambient_light_energy=.76
	camera.environment=sky
	var sun:=DirectionalLight3D.new()
	root.add_child(sun)
	sun.rotation=Vector3(-1.1,.87,0.)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=4.1
	camera.position=Vector3(8,2.1,0)
	camera.look_at(Vector3(0,1.35,0))
	var out=OS.get_cmdline_user_args()[1]
	for group in [["Horse","Cow","Goat","Pig","Kangaroo","Bear"],["Malamute","Shepherd","Labrador","Bulldog","Pinscher","Tabby","Cat","Rat"]]:
		var zoo=Node3D.new()
		root.add_child(zoo)
		camera.size=5.3 if group.size()==6 else 2.66
		camera.position.y=2.2 if group.size()==6 else 1.4
		camera.look_at(Vector3(0,1.35 if group.size()==6 else .65,0))
		for i in group.size():
			var body=load("res://scenes/fauna/"+group[i]+".scn").instantiate()
			zoo.add_child(body)
			body.position=Vector3(0,(i/3)*2.4-.87,(i%3-1)*2.77) if group.size()==6 else Vector3(0,(i/4)*1.2-.42,(i%4-1.5)*1.15)
			body.rotation.y=.32
			var player=body.find_child("AnimationPlayer",true,false)
			player.play("Walk")
			player.seek(.22,true)
			player.pause()
			var sk=body.find_children("*","Skeleton3D",true,false)[0]
			print(group[i]," ",sk.get_bone_count()," ",sk.global_position," ",body.find_children("*","MeshInstance3D",true,false)[0].get_aabb())
		for j in 5:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/"+group[0]+".png")
		zoo.free()
	quit()
