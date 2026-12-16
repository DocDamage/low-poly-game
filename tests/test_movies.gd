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
		var deadline:=Time.get_ticks_msec()+2500
		await process_frame
		while Time.get_ticks_msec()<deadline and (tv.player.stream_position<=.10 or not tv.video or tv.video.get_width()<1):
			await process_frame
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
	if tv.index!=0 or tv.films.is_empty():errors+=1
	if tv.films.size()>10:
		tv.key(KEY_COMMA,true)
		if tv.index!=tv.films.size()-10:errors+=1
		tv.key(KEY_PERIOD,true)
		if tv.index!=0:errors+=1
	var sources=tv.folder.path_join("Sources.txt")
	if FileAccess.file_exists(sources):
		var expected=PackedStringArray()
		for row in FileAccess.get_file_as_string(sources).split("\n",false):
			expected.append(row.get_slice("|",0).strip_edges()+".ogv")
		expected.sort()
		if tv.films!=expected:
			print("Movie files differ from Sources.txt")
			errors+=1
	set_room.queue_free()
	await process_frame
	print("FAILURES ",errors)
	quit(errors)
