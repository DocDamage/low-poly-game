extends SceneTree
func _initialize():start.call_deferred()
func start():
	var cam:=Camera3D.new()
	root.add_child(cam)
	var sky:=Environment.new()
	sky.background_mode=Environment.BG_COLOR
	sky.background_color=Color("8ab6bd")
	sky.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color=Color.WHITE
	sky.ambient_light_energy=.8
	cam.environment=sky
	var sun:=DirectionalLight3D.new()
	root.add_child(sun)
	sun.rotation=Vector3(-1.1,.87,0.)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.size=4.7
	cam.position=Vector3(8,.5,0)
	cam.look_at(Vector3(0,.25,0))
	var out=OS.get_cmdline_user_args()[1]
	var zoo=Node3D.new()
	root.add_child(zoo)
	var clips=[]
	var group=["Labrador","Shepherd","Malamute","Bulldog","Pinscher"]
	for i in 5:
		for j in 4:
			var body=load("res://scenes/fauna/"+group[i]+".scn").instantiate()
			zoo.add_child(body)
			body.position=Vector3(0,1.46-j*1.11,(2-i)*1.44)
			body.rotation.y=.2
			body.scale*= [.61,1.07,.91,1.42,1.57][i]
			var player=body.find_child("AnimationPlayer",true,false)
			if clips.is_empty():clips=Array(player.get_animation_list())
			if clips.size()!=21 or clips!=Array(player.get_animation_list()):
				print("FAIL clip list ",group[i])
				quit(1)
				return
			if j==0:
				var rig=body.find_children("*","Skeleton3D",true,false)[0]
				for clip in clips:
					player.play(clip)
					for fraction in [.1,.5,.9]:
						player.seek(fraction*player.current_animation_length,true)
						for bone in rig.get_bone_count():
							if not rig.get_bone_global_pose(bone).is_finite():
								print("FAIL pose ",group[i],clip,bone)
								quit(1)
								return
				print("PASS ",group[i]," 21 clips sampled")
			player.play(["Idle","Walk","Sit_Idle","Lie_Idle"][j])
			player.seek(.23,true)
			player.pause()
	for j in 5:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out+"/dogs.png")
	print("PASS five rigs, 21 clips each")
	quit()
