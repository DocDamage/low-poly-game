extends SceneTree
## Run --script tests/test_atlas.gd using an isolated APPDATA directory.
## Append -- --story-test to exercise story, active GPS and save restoration.
var errors=0
var atlas
var gps
var cam
var m
var role="Citizen"

func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(ok,label):
	if not ok:
		errors+=1
		printerr("FAIL ",label)
	else:print("PASS ",label)

func frames(n=5):
	for i in n:await process_frame

func shot(id):
	await frames(4)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/atlas-"+role+"-"+id+".png")

func key(code):
	for down in [true,false]:
		var e=InputEventKey.new()
		e.pressed=down
		e.keycode=code
		e.physical_keycode=code
		Input.parse_input_event(e)

func click(pos,shift=false,button=MOUSE_BUTTON_LEFT):
	for down in [true,false]:
		var e=InputEventMouseButton.new()
		e.position=pos+atlas.global_position
		e.global_position=e.position
		e.pressed=down
		e.button_index=button
		e.shift_pressed=shift
		Input.parse_input_event(e)

func run():
	await frames(12)
	m=current_scene
	cam=m.cinema
	atlas=m.hud.atlas
	gps=atlas.gps
	var phone=m.hud.phone
	var story="--story-test" in OS.get_cmdline_user_args()
	if story:role="Story"
	await m.hud.start_role(role)
	await frames()
	if story:
		phone.tale.ui.cancel()
		await frames()
		key(KEY_TAB)
	else:
		phone.open()
		phone.open("GPS")
	await frames()
	check(atlas.visible and paused,"open and pause")
	check(atlas.art.chart!=null,"Blender terrain loaded")
	check(not story or gps.auto_stop.kind=="story","story guidance")
	await shot("overview")
	if gps.world.world_size==Vector2(5680,5680):
		atlas.action("expansion")
		await frames()
		await shot("districts")
		check(atlas.district_mode and atlas.results.size()==14 and atlas.art.expanded.size()==669,"fourteen expansion districts and 669 new lots")
		if not atlas.results.is_empty():
			var area=atlas.results[0]
			atlas.select(area,false)
			await frames()
			check(atlas.zoom>atlas.fit and atlas.search.text==area.title and not atlas.results.is_empty(),"district drilldown")
			await shot("expansion")
			atlas.search.clear()
			atlas.layout(true)
	atlas.action("filter/Transit")
	await frames()
	check(atlas.results.size()>0 and atlas.results.all(func(o):return o.kind in ["train","plane","fuel"]),"transit filter")
	atlas.action("filter/All")
	key(KEY_H)
	await frames()
	check(not atlas.icons and atlas.pins.size()<=1,"hide place icons")
	key(KEY_H)
	atlas.search.text="Afterglow"
	atlas.search.text_changed.emit(atlas.search.text)
	await frames()
	check(atlas.results.size()==1 and atlas.results[0].uid=="high_32","search")
	for item in atlas.hits:
		if item.key=="item/0":
			click(item.rect.get_center())
			break
	await frames()
	check(gps.stops.size()==1 and gps.stops[0].uid=="high_32","venue selection")
	key(KEY_DELETE)
	key(KEY_HOME)
	await frames()
	check(gps.stops.is_empty(),"clear route")
	var pos=Vector2(780,-780)
	var screen=atlas.project(pos)
	var before=atlas.zoom
	click(screen,false,MOUSE_BUTTON_WHEEL_UP)
	await frames()
	check(atlas.zoom>before and atlas.unproject(screen).distance_to(pos)<.1,"zoom and projection")
	click(screen)
	await frames()
	check(gps.stops.size()==1 and gps.legs.size()==1,"free pin")
	if not gps.stops.size():
		quit(1)
		return
	check(gps.legs[0].path.size()>2 and gps.remaining>1000,"street route")
	atlas.layout(true)
	await frames()
	click(atlas.project(Vector2(1470,455)),true)
	await frames()
	check(gps.stops.size()==2 and gps.legs.size()==2,"add second stop")
	await shot("route")
	var path=gps.legs[1].path
	key(KEY_ENTER)
	await frames(18)
	check(not paused and not atlas.visible and cam.mode=="Walk","return to street")
	await shot("minimap")
	key(KEY_Z)
	await frames()
	check(atlas.mini.expanded,"expand radar")
	await shot("expanded")
	key(KEY_Z)
	await frames()
	var start=gps.legs[0].path[0]
	cam.current=Vector3(0,0,-1000)
	await frames(10)
	gps.tick(.1)
	check(gps.legs[0].path[0].distance_to(start)>100,"off-route recalculation")
	check(gps.legs[1].path==path,"later stops preserved")
	key(KEY_TAB)
	await frames()
	check(atlas.visible,"Tab opens")
	atlas.center=Vector2(0,-60)
	atlas.zoom=1.15
	atlas.queue_redraw()
	await shot("detail")
	click(Vector2(600,380),false,MOUSE_BUTTON_RIGHT)
	await frames()
	check(gps.stops.size()==1,"undo stop")
	key(KEY_ESCAPE)
	await frames()
	check(not paused and cam.mode=="Walk","Esc returns without leaving walk")
	var goal=gps.position(gps.stops[0])
	cam.current=Vector3(goal.x,0,goal.y)
	gps.tick(.15)
	check(gps.stops.is_empty(),"auto arrival")
	if story:check(gps.marker().kind=="story","lead resumed")
	if not story:
		m.hud.neighborhood.start_shift("Taxi")
		await frames(12)
		gps.tick(.2)
		check(cam.mode=="Drive" and atlas.mini.visible and gps.marker().get("kind")=="work","drive with job guidance")
		gps.plot(gps.point(Vector2(780,-780),"East Ridge"))
		await frames()
		check(cam.mode=="Drive" and gps.marker().kind=="pin" and not gps.legs[0].path.is_empty(),"drive with manual route")
		await shot("drive")
		gps.clear()
		check(gps.marker().get("kind")=="work","driving route resumed")
		cam.leave()
		cam.enter("Walk")
	if "--quick" not in OS.get_cmdline_user_args():await edits()
	print("Atlas failures ",errors)
	quit(errors)

func edits():
	var w=m.editor.world
	var o=w.get_object("high_32")
	gps.plot(gps.building(o))
	var old=gps.position(gps.stops[0])
	var xf=o.transform
	xf.origin.x+=45
	w.set_object_transform(o.uid,xf)
	atlas.open()
	check(gps.position(gps.stops[0]).distance_to(old+Vector2(45,0))<.01,"moving venue")
	check(w.footprint_rect(o) in atlas.art.blocks,"live footprint")
	atlas.close()
	var paths=w.city.paths.duplicate(true)
	var r=paths[0].duplicate(true)
	r.points=[[1470,828],[1640,870]]
	paths.append(r)
	m.editor.avenues.set_paths(paths)
	atlas.open()
	check(atlas.art.streets.size()==paths.size(),"new street")
	check(gps.life.graph.get_point_position(gps.nearest(Vector2(1640,870))).distance_to(Vector3(1640,0,870))<2,"new graph")
	atlas.close()
	w.water.paint(Vector2(600,-1400),45.,true,w.world_rect())
	w.water.rebuild()
	atlas.open()
	check(atlas.art.chart==null and atlas.art.water!=null,"painted water")
	var texture=atlas.art.water
	w.terrain.sculpt(Vector2(500,-1400),90.,"raise",22.)
	w.terrain.rebuild()
	await frames()
	check(not w.terrain.flat and texture!=atlas.art.water,"sculpted ground")
	atlas.close()
	var slot="user://atlas-"+role+".world.json"
	check(load("res://scripts/world/world_io.gd").save(slot,w,m.editor.rig)==OK,"world save")
	cam.leave()
	m.editor.open_world(slot)
	m.life.rebuild()
	await m.hud.start_role(role)
	await frames(8)
	atlas.open()
	check(gps.stops.size()==1 and gps.position(gps.stops[0]).distance_to(old+Vector2(45,0))<.01,"reload and waypoint")
	check(atlas.art.streets.size()==paths.size() and atlas.art.water!=null,"reload and map")
	atlas.close()

	var extra=w.get_records(["high_32"])[0]
	extra.uid="atlas_test_building"
	extra.position[0]+=115
	w.apply_records([extra],["high_32"])
	atlas.open()
	check(gps.stops.is_empty() and not atlas.art.spots.any(func(p):return p.uid=="high_32"),"deleted destination")
	check(atlas.art.spots.any(func(p):return p.uid=="atlas_test_building"),"added building")
	w.apply_records([],["atlas_test_building"])
	await frames()
	check(not atlas.art.spots.any(func(p):return p.uid=="atlas_test_building"),"live map invalidation")
	gps.plot(gps.point(Vector2(1640,870),"Road extension"))
	check(not gps.legs[0].path.is_empty() and gps.legs[0].end.distance_to(Vector2(1640,870))<2,"route along new street")
	# Break the junction at (1470, 828) while keeping the target on the extension.
	paths[-1].points[0]=[1470,870]
	m.editor.avenues.set_paths(paths)
	await frames()
	check(gps.legs[0].path.is_empty(),"disconnected road")
	paths.pop_back()
	m.editor.avenues.set_paths(paths)
	await frames()
	check(atlas.art.streets.size()==paths.size() and not gps.legs[0].path.is_empty(),"recalculate on street deletion")
	atlas.close()
	gps.plot(gps.point(Vector2(0,0),"First"))
	gps.plot(gps.point(Vector2(0,-1200),"Second"),true)
	if cam.room:cam.leave()
	if cam.mode!="Walk":cam.enter("Walk")
	cam.current=Vector3.ZERO
	gps.tick(.1)
	check(gps.stops.size()==1 and gps.marker().title=="Second","advance to next stop")
	gps.clear()
	if role=="Story":
		m.hud.phone.tale.state().era=1928
		atlas.open()
		check(atlas.art.spots.any(func(p):return p.title=="Bell Hotel"),"historic destinations")
		atlas.close()
		m.hud.phone.tale.state().era=0
