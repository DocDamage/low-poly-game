extends SceneTree
# Run immediately after test_avalon_story in its isolated profile with -- --avalon --story.
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run():
	for i in 30:await process_frame
	var m=current_scene
	var s=m.hud.phone.tale
	if not s.active() or not s.state().end or s.ui.mode!="" or not m.life.running or m.cinema.mode!="Walk":
		printerr("FAIL fresh launch did not continue in free play")
		quit(1)
		return
	print("Continued ",s.state().future," + ",s.state().belong," with ",m.life.locations.size()," destinations")
	await s.reload_slot(s.CHECK)
	for i in 6:await process_frame
	if not s.active() or s.state().end or s.state().chapter!=7 or s.state().index!=0 or s.ui.mode!="" or s.beat().id=="":
		printerr("FAIL chapter restart")
		quit(1)
		return
	print("Restored chapter eight at ",s.beat().id)
	quit(0)
