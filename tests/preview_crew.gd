extends SceneTree
const Worker=preload("res://scripts/world/trade_worker.gd")
const Kit=preload("res://scripts/world/night_kit.gd")
const Trades=preload("res://scripts/world/trades.gd")
func _person(i,j,k):
	var n=preload("res://scripts/world/resident.gd").new()
	n.build(i,j,k)
	return n
func _initialize():run.call_deferred()
func run():
	var stage=Node3D.new()
	root.add_child(stage)
	var camera=Camera3D.new()
	stage.add_child(camera)
	camera.current=true
	camera.fov=41
	var light=DirectionalLight3D.new()
	stage.add_child(light)
	light.rotation_degrees=Vector3(-48,74,0)
	light.shadow_enabled=true
	var fill=DirectionalLight3D.new()
	stage.add_child(fill)
	fill.rotation_degrees=Vector3(-30,-90,0)
	fill.light_energy=.65
	Kit.panel(stage,Vector3(0,-.1,0),Vector3(30,.2,30),"66788a")
	Kit.panel(stage,Vector3(-5,4,0),Vector3(.2,8,30),"254155")
	for i in range(-2,3):
		Kit.put(stage,"Scaffold",Vector3(-4,0,i*4),PI/2)
		Kit.put(stage,"Barrier",Vector3(-3,0,i*3.4),PI/2)
	var card=Label.new()
	root.add_child(card)
	card.position=Vector2(32,24)
	card.add_theme_font_size_override("font_size",24)
	card.add_theme_constant_override("outline_size",8)
	var frame=0
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://build/crew_frames"))
	for i in [3,2,4,5,8,9,10,-1]:
		var w=Worker.new()
		stage.add_child(w)
		w.setup(self,i)
		card.text="NEW AVALON     /     "+(Trades.LIST[i][1]+"   •   "+Trades.LIST[i][2] if i>=0 else "Materials   •   Loading the hoist")
		for j in (288 if i<0 else 96):
			var t=j/24.
			w.animate(t)
			camera.position=Vector3(2.43,1.42,-1.34+.12*t) if i>=0 else Vector3(4.5,2.3,.72)
			camera.look_at(Vector3(0,1.02,-.22) if i>=0 else Vector3(0,1.18,1.68))
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg("res://build/crew_frames/%04d.jpg"%frame,.95)
			frame+=1
		w.free()
	quit()
