extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	var story="--story-test" in OS.get_cmdline_user_args()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 8:await process_frame
	var cam=m.cinema
	cam.leave()
	cam.enter("Walk")
	var Outing=preload("res://scripts/quad/outing.gd")
	cam.hour=13.
	cam.lighting()

	var sites=load("res://scripts/quad/sites.gd")
	var atlas=m.hud.atlas
	atlas.open()
	atlas.action("filter/Leisure")
	atlas.close()
	var input=InputEventKey.new()
	input.pressed=true
	for key in sites.ORIGIN:
		var gate=sites.gate(key)
		var matches=atlas.art.spots.filter(func(r):return r.title==sites.TITLE[key] and atlas.gps.position(r).distance_to(gate)<.05)
		check(matches.size()==1,"GPS "+key)
		cam.current=Vector3(gate.x,.08,gate.y)
		cam.parkour.reset()
		await process_frame
		await process_frame
		check(cam.venues.loaded.has(key) and cam.venues.loaded[key].visible,"City exterior "+key)
		if key in sites.WILD:
			Outing.start(phone,key,0,0)
			check(not phone.trip and Vector2(cam.current.x,cam.current.z).distance_to(gate)<1,"Walk-in field trip "+key)
			continue
		if key=="dizzy":
			var ride=cam.venues.midway
			var before=ride.distance
			await process_frame
			check(ride.distance!=before and ride.crowd.size()>=100,"Live midway from street")
		input.keycode=KEY_E
		cam.play_input(input)
		if key in ["hoops","golf"]:
			check(phone.visible,"Sports menu "+key)
			Outing.start(phone,key,9 if key=="golf" else 2,0 if key=="golf" else 11)
		var trip=phone.trip
		check(trip and trip.venue==key and trip.world_time,"Enter "+key)
		if not trip:continue
		await process_frame
		if key!="golf":check(trip.scene.get_world_3d()==cam.get_world_3d(),"Same World3D "+key)
		if key=="dizzy":check(trip.game==cam.venues.midway,"Midway keeps running on entry")
		if key=="skate":
			var g=trip.game
			g.yaw=0.
			g.speed=8.
			for i in 80:g.step(.016,Vector2.ZERO)
			check(g.p.y> -89,"Ride through Blender entrance")
			g.yaw=PI
			g.speed=13.
			for i in 172:g.step(.016,Vector2.ZERO)
			check(g.p.y< -106,"Clear fence and reach street")
		trip.finish()
		await process_frame
		check(Vector2(cam.current.x,cam.current.z).distance_to(gate)<50,"Leave locally "+key)
	cam.current=Vector3(410,.24,-530)
	cam.parkour.reset()
	input.keycode=KEY_PERIOD
	Input.parse_input_event(input)
	await process_frame
	input.pressed=false
	Input.parse_input_event(input)
	var trip=phone.trip
	check(trip and trip.venue=="skate","Street shortcut")
	if trip:
		var g=trip.game
		g.yaw=-PI/2
		g.speed=12.
		for i in 70:g.step(.016,Vector2.ZERO)
		trip._process(.016)
		check(cam.current.x>419 and absf(cam.current.z+530)<1,"Skate down city road")
		for entry in [[KEY_A,KEY_S,"Tre flip"],[KEY_D,KEY_S,"Laser flip"],[KEY_A,KEY_W,"360 hardflip"],[KEY_D,KEY_W,"360 inward heel"],[KEY_W,KEY_W,"Double impossible"]]:
			trip.held.clear()
			trip.held[entry[0]]=true
			trip.held[entry[1]]=true
			g.air=true
			g.action=""
			g.button(KEY_E,true)
			g.button(KEY_E,true)
			check(g.action==entry[2] and g.rig.clips.has(g.action),entry[2])
		trip.held.clear()
		g.air=false
		g.action=""
		g.speed=0.
		await shot("city-street")
		var before=cam.current
		trip.finish()
		check(cam.current.distance_to(before)<1. and m.hud.atlas.mini.get_parent()==phone.hud,"Dismount and restore HUD")
	print("District failures ",errors)
	quit(errors)
func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
