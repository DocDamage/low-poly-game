extends SceneTree

var errors:=0
var out:String
func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(360).timeout.connect(func():quit(2))

func check(ok:bool,caption:String):
	print("PASS " if ok else "FAIL ",caption)
	if not ok:errors+=1

func snap(key:String):
	if DisplayServer.get_name()=="headless":return
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	var shot:=root.get_texture().get_image()
	shot.resize(960,504)
	shot.save_png(out+"/"+key+".png")

func run():
	for i in 10:await process_frame
	var game=current_scene
	var hud=game.hud
	var ed=game.editor
	var city=game.management
	var tour=load("res://scripts/world/landmarks.gd")
	var cam=game.cinema
	hud.set_simple(true)
	hud.hide()
	ed.world.set_world_size(Vector2(1100,740))
	ed.rig.target=Vector3(650,0,470)
	cam.enter("Walk")
	check(ed.world.world_rect().has_point(Vector2(cam.current.x,cam.current.z)),"Outlying camera enters on land")
	cam.leave()
	ed.rig.set_process(false)
	ed.landscape.generate(true,177,104.)
	ed.world.grid_view.configure(1.,Vector2.ZERO,ed.world.world_size,0.,false)
	var eye=ed.rig.camera
	eye.projection=Camera3D.PROJECTION_PERSPECTIVE
	eye.far=15000
	eye.fov=56
	eye.position=Vector3(370,232,630)
	eye.look_at(Vector3(0,0,-200))
	await snap("Island")
	ed.world.grid_view.water_view.hide()
	await snap("BoundaryNoWater")
	ed.world.grid_view.water_view.show()
	ed.world.grid_view.coast.hide()
	await snap("BoundaryNoCoast")
	print("FAILURES ",errors)
	quit(errors)
