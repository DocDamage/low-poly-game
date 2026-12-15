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

func check(ok:bool,label:String):
	if not ok:errors+=1
	print("PASS " if ok else "FAIL ",label)

func run():
	for i in 12:await process_frame
	var game=current_scene
	var sound=game.soundscape
	var radio=sound.radio
	check(radio.pack.assets.size()==850 and radio.pack.stations.size()==14,"catalog and stations")
	var valid:=0
	for id in radio.pack.assets:
		var stream=radio.pack.load_audio(id)
		if stream and stream.get_length()>0:valid+=1
	check(valid==850,"decodable clips %d"%valid)
	sound.options()
	for s in radio.pack.stations:
		radio.select(s.id)
		var first:String=radio.clip
		radio.advance()
		check(first!=radio.clip and radio.player.playing and sound.music.stream_paused and radio.player.bus=="Radio",s.name)
	radio.select("news")
	radio.observe(0.,false,-1)
	radio.observe(1.,true,-1)
	check(radio.player.stream_paused and radio.bulletin.playing,"weather interruption")
	radio.sync(true)
	check(radio.player.stream_paused and radio.bulletin.stream_paused,"movie during bulletin")
	radio.sync(false)
	radio.bulletin.stop()
	radio.end_report()
	check(not radio.player.stream_paused,"resumed radio")
	radio.select("auto")
	game.cinema.mode="Drive"
	radio.sync(false)
	check(radio.station.id=="pop" and radio.player.playing,"in car")
	radio.tune_car(1)
	check(radio.station.id!="pop" and radio.preference=="auto","car tuning")
	game.cinema.mode=""
	radio.sync(false)
	check(not sound.music.stream_paused and not radio.player.playing,"on foot")
	radio.source.select(6)
	radio.source.item_selected.emit(6)
	await create_timer(.8).timeout
	check(radio.player.get_playback_position()>.05 and root.get_node("Settings").get_value("radio_source")=="neon","tuning and playback")
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/radio.png")
	sound.popup.hide()
	var room:=Node3D.new()
	game.cinema.add_child(room)
	game.cinema.room=room
	var screen=preload("res://scripts/world/screen.gd").new()
	screen.mount(room,Vector3.ZERO,0.,1.)
	screen.key(KEY_M)
	for i in 5:await process_frame
	check(screen.player.is_playing() and radio.player.stream_paused and sound.music.stream_paused,"real movie pauses both")
	screen.key(KEY_M)
	for i in 5:await process_frame
	check(not radio.player.stream_paused and sound.music.stream_paused,"radio resumes exclusively")
	game.cinema.room=null
	room.queue_free()
	radio.select("auto")
	print("FAILURES ",errors)
	quit(errors)
