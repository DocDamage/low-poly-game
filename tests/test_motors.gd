extends SceneTree
const Motor=preload("res://scripts/world/avalon_motor.gd")
func _initialize():run.call_deferred()
func run():
	var scene=Node3D.new()
	root.add_child(scene)
	var env=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR
	env.environment.background_color=Color("182b3d")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color("e1ecff")
	env.environment.ambient_light_energy=.51
	scene.add_child(env)
	for angle in [-40,150]:
		var light=DirectionalLight3D.new()
		light.rotation_degrees=Vector3(-36,angle,0)
		light.light_energy=1.3
		scene.add_child(light)
	var c=Camera3D.new()
	c.projection=Camera3D.PROJECTION_ORTHOGONAL
	c.size=21.5
	c.position=Vector3(0,4.8,11)
	scene.add_child(c)
	c.look_at(Vector3(0,.7,0))
	Motor.load_library()
	var types=preload("res://scripts/world/fleet_specs.gd").TYPES
	var unique={}
	assert(Motor.BODIES.size()>=66)
	for page in 3:
		await sheet(page,scene,c,types,unique)
	await hangar(scene,c,true)
	await hangar(scene,c,false)
	print("PASS motor types, paint and wheels")
	quit()

func sheet(page,scene,c,types,unique):
	var suffix=["","-new","-heron"][page]
	var items=[]
	for index in range([0,26,54][page],[26,54,Motor.BODIES.size()][page]):
		var i=index-[0,26,54][page]
		var style=Motor.BODIES[index]
		var data=Motor.SPECS[style]
		var car=Motor.new().build(style,Color(data[6]),minf(data[0],4.48 if data[5]>2. else 5.3))
		var sides=1 if data[1]==0 else 2
		if sides==1:car.scale*=1.57
		assert(car.hubs.size()==sides and car.wheels.size()==data[3].size()*sides)
		items.append(car)
		assert(not unique.has(car.body.mesh))
		unique[car.body.mesh]=true
		scene.add_child(car)
		car.position=c.global_basis.y*((.5 if page==2 else 2.02)-i/6)*4.22+Vector3((i%6-2.5)*6,0,0)
		car.rotation.y=PI-.96
		car.animate(.5,.45,true,true)
		if car.enamel==null or car.hubs[0].rotation.y>=0 or absf(car.wheels[0].rotation.x)<.1:
			quit(1)
			return
		var tag=Label.new()
		root.add_child(tag)
		items.append(tag)
		tag.text=style+"   /   "+types[style]
		tag.add_theme_font_size_override("font_size",14)
		tag.add_theme_color_override("font_color",Color("c7e7ed"))
		tag.position=c.unproject_position(car.position-c.global_basis.y*.84)-Vector2(tag.size.x*.5,0)
	for i in 6:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/motors"+suffix+".png")
	for car in scene.get_children():
		if car is Motor:car.rotation.y+=PI
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/motors"+suffix+"-back.png")
	for item in items:item.free()

func hangar(scene,c,military):
	var items=[]
	var fleet=preload("res://scripts/leisure/rental_fleet.gd").MODELS
	var i=0
	c.size=18.
	for model in fleet:
		if preload("res://scripts/leisure/heron.gd").military(model)!=military:continue
		var data=fleet[model]
		var craft=Node3D.new()
		scene.add_child(craft)
		items.append(craft)
		if data[0]=="fly":
			preload("res://scripts/leisure/aviation_art.gd").plane(craft,null,model)
		else:
			preload("res://scripts/story/location_art.gd").place(craft,model)
		craft.position=c.global_basis.y*(1.-i/6)*5.75+Vector3((i%6-2.5)*5.12,0,0)
		craft.rotation.y=PI-.87
		craft.scale*=.414 if data[0]=="fly" else (.482 if military else .734 if data[0]=="launch" else 1.37)
		var tag=Label.new()
		root.add_child(tag)
		items.append(tag)
		tag.text=model+"   /   "+data[1]
		tag.add_theme_font_size_override("font_size",14)
		tag.add_theme_color_override("font_color",Color("c7e7ed"))
		tag.position=c.unproject_position(craft.position-c.global_basis.y*1.44)-Vector2(tag.size.x*.5,0)
		i+=1
	for frame in 5:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/heron.png" if military else "res://build/hangar.png")
	for item in items:item.free()
