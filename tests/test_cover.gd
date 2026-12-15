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
	create_timer(110).timeout.connect(func():quit(2))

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
	var Venues=load("res://scripts/world/venues.gd")
	var Street=load("res://scripts/world/high_street.gd")
	var game=current_scene
	var hud=game.hud
	var life=game.life
	var cam=game.cinema
	var trade=life.trade
	hud.set_simple(true)
	hud.welcome()
	await snap("Modes")
	hud.start_role("Citizen")
	for i in 30:await process_frame
	check(life.running and hud.neighborhood.visible and hud.neighborhood.page==2,"Citizen onboarding")
	if life.running:game.toggle_play()
	hud.neighborhood.hide()
	hud.hide()
	var rig=game.editor.rig
	cam.season=1
	cam.hour=16.8
	cam.lighting()
	for key in ["center","pier_sushi","high_4"]:
		if key!="center":
			rig.target=life.w.get_object(key).position
			rig.yaw=rad_to_deg(life.w.get_object(key).rotation.y)+32
			rig.distance=64
		else:rig.distance=155
		rig.pitch=-28
		rig.snap_to_target()
		for i in 12:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/full-"+key+".png")
		await snap(key)
	quit()