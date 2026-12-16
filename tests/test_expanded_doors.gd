extends SceneTree
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run():
	for i in 12:await process_frame
	var m=current_scene
	await m.hud.start_role("Citizen")
	for i in 5:await process_frame
	var cam=m.cinema
	var world=m.editor.world
	var total=0
	var entered=0
	var districts={}
	var kinds={}
	var key=InputEventKey.new()
	key.pressed=true
	key.keycode=KEY_E
	cam.enter("Walk")
	for o in world.objects.values():
		if not o.uid.begins_with("avalon_ext_") or o.layer!="structure":continue
		total+=1
		var rect=world.footprint_rect(o)
		for dir in [Vector2.DOWN,Vector2.UP,Vector2.LEFT,Vector2.RIGHT]:
			var p=rect.get_center()+dir*(rect.size*.5+Vector2.ONE*1.5)
			if world.water.has_water_cell(p):continue
			cam.current=Vector3(p.x,world.ground_y(p),p.y)
			cam.parkour.reset(cam.current)
			cam.doorway()
			if cam.door_uid!=o.uid:continue
			cam.play_input(key)
			if cam.room and cam.room_uid==o.uid and cam.room.get_child_count()>0:
				entered+=1
				districts[o.extra.district]=true
				kinds[cam.room_kind]=true
			if cam.room:cam.enter("Walk")
			break
		if total%8==0:await process_frame
	print("Expanded entries ",entered," / ",total," across ",districts.size()," districts and ",kinds.size()," venue types")
	quit(0 if total>0 and entered>=.95*total and districts.size()==14 else 1)
