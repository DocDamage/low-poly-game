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
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/WorldExhibition.world.json"))
	for i in 18:await process_frame
	check(ed.world.objects.values().filter(func(item):return item.layer=="structure").size()==78 and ed.world.missing_objects().is_empty(),"Load 78 independent landmarks")
	hud.hide()
	var eye=ed.rig.camera
	ed.rig.set_process(false)
	eye.projection=Camera3D.PROJECTION_PERSPECTIVE
	eye.near=.07
	eye.fov=64
	eye.far=15000
	eye.position=Vector3(2080,72,650)
	eye.look_at(Vector3(2440,5,210))
	await snap("Cape")
	eye.position=Vector3(2196,1.72,0)
	eye.look_at(Vector3(2500,1,0))
	await snap("Shore")
	eye.position=Vector3(1450,2700,3520)
	eye.far=20000
	eye.look_at(Vector3.ZERO)
	await snap("Bay")
	quit()

