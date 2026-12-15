extends SceneTree
func _initialize():
	run.call_deferred()
func run():
	var errors:=0
	var set_room:=Node3D.new()
	root.add_child(set_room)
	var tv=preload("res://scripts/world/screen.gd").new()
	tv.mount(set_room,Vector3.ZERO,0.,1.)
	tv.player.volume_db=-80
	for i in tv.films.size():
		tv.key(KEY_M)
		await create_timer(.53).timeout
		if not tv.player.is_playing() or tv.player.stream_position<=.05 or not tv.video or tv.video.get_width()<1:
			print("Failed ",tv.films[i])
			errors+=1
		else:print("Playing ",tv.films[i]," ",tv.video.get_size())
		tv.key(KEY_M)
		if not tv.player.paused:errors+=1
		tv.key(KEY_M)
		if tv.player.paused:errors+=1
		tv.key(KEY_PERIOD)
		await process_frame
	if tv.index!=0 or tv.films.size()!=20:errors+=1
	set_room.queue_free()
	await process_frame
	print("FAILURES ",errors)
	quit(errors)
