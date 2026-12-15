extends SceneTree
const DATA=preload("res://scripts/world/landmark_catalog.gd").ENTRIES
func _initialize():
	run.call_deferred()
func run():
	var view:=SubViewport.new()
	view.size=Vector2i(384,384)
	view.own_world_3d=true
	view.transparent_bg=true
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	view.msaa_3d=Viewport.MSAA_4X
	root.add_child(view)
	var cam:=Camera3D.new()
	view.add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.far=6000
	cam.environment=Environment.new()
	cam.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	cam.environment.ambient_light_color=Color("dce9fc")
	cam.environment.ambient_light_energy=.65
	var sun:=DirectionalLight3D.new()
	view.add_child(sun)
	sun.rotation_degrees=Vector3(-52,-22,0)
	sun.light_energy=1.35
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=4500
	var model:=MeshInstance3D.new()
	view.add_child(model)
	var sheet:=Image.create(1152,2496,false,Image.FORMAT_RGBA8)
	sheet.fill(Color("1b3646"))
	var i:=0
	for key in DATA:
		model.mesh=load("res://scenes/landmarks/"+key+".res")
		var bounds:=model.get_aabb()
		var target:=bounds.get_center()
		cam.position=target+Vector3(.5,.66,1).normalized()*2300
		cam.look_at(target)
		var flat:AABB=cam.transform.affine_inverse()*bounds
		cam.size=maxf(flat.size.x,flat.size.y)*1.07
		for tick in 3:await process_frame
		await RenderingServer.frame_post_draw
		var pic:=view.get_texture().get_image()
		pic.convert(Image.FORMAT_RGBA8)
		pic.save_png("res://scenes/landmarks/"+key+".png")
		pic.resize(192,192,Image.INTERPOLATE_LANCZOS)
		sheet.blend_rect(pic,Rect2i(0,0,192,192),Vector2i(i%6,i/6)*192)
		i+=1
	sheet.save_png("res://build/street-tests/landmarks.png")
	quit()
