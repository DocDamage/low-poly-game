extends SceneTree
## Overdue Island in Story mode: travel from the phone, walk ashore, ride the safari, climb a
## tower, log dinosaurs, run the expeditions and stay out of the predator paddocks.
## godot --path . --script tests/test_overdue_island.gd
const Sites=preload("res://scripts/quad/sites.gd")
const Isle=preload("res://scripts/quad/parks/isle.gd")
const View=preload("res://scripts/quad/parks/isle_view.gd")
var errors=0
func _initialize():
	# A test window that was closed early leaves the lock behind; the restore prompt would take the keys.
	DirAccess.remove_absolute("user://session.lock")
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func key(code,down):
	var e:=InputEventKey.new()
	e.keycode=code
	e.physical_keycode=code
	e.pressed=down
	Input.parse_input_event(e)
## Walking pauses while the window is in the background, so take focus back before each input.
func focus():
	if root.has_focus():return
	DisplayServer.window_move_to_foreground()
	root.grab_focus()
	for i in 30:
		if root.has_focus():return
		await process_frame
func tap(code):
	await focus()
	key(code,true)
	await process_frame
	key(code,false)
	for i in 3:await process_frame
func hold(codes,seconds):
	await focus()
	for c in codes:key(c,true)
	var end:=Time.get_ticks_msec()+int(seconds*1000.)
	while Time.get_ticks_msec()<end:await process_frame
	for c in codes:key(c,false)
	await process_frame
func frames(n):
	for i in n:await process_frame
func shot(name):
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/overdue-%s.png"%name)
func put(cam,_old,local:Vector3,heading:=0.):
	await focus()
	var isle=cam.venues.loaded.isle.get_node("Isle")
	cam.current=isle.to_global(Vector3(local.x,Isle.height(Vector2(local.x,local.z))+.065,local.z))
	cam.heading=heading
	cam.velocity=Vector3.ZERO
	cam.parkour.reset()
	await frames(6)
	for i in 90:
		if cam.parkour.grounded():break
		await process_frame
func run():
	await frames(12)
	var m=current_scene
	var phone=m.hud.phone
	await m.hud.start_role("Story")
	phone.tale.ui.cancel()
	await frames(8)
	var cam=m.cinema
	check(m.editor.world.city.get("avalon",false) and phone.tale.active(),"Story mode in New Avalon")
	var water=m.editor.world.water
	var off:=Sites.ORIGIN.isle+Vector2(0,-560)
	check(water.water_depth(off)>20.,"deep sea between the city and the island (%.0f m)"%water.water_depth(off))
	check(water.water_depth(Sites.ORIGIN.isle+Vector2(60,-150))<6.,"shallow shelf at the dock (%.1f m)"%water.water_depth(Sites.ORIGIN.isle+Vector2(60,-150)))
	# Phone > Field trips lists the island and its expeditions
	phone.open("Field trips")
	var button=null
	for b in phone.rows.get_children():
		if b is Button and "Overdue Island" in b.text:button=b
	check(button!=null,"Field trips lists Overdue Island")
	var notes:=0
	for n in phone.rows.get_children():
		if n is Label and ("Headcount" in n.text or "Night tracks" in n.text):notes+=1
	check(notes>=2,"Field trips lists the expeditions")
	if button:button.pressed.emit()
	await frames(20)
	var gate:Vector2=Sites.gate("isle")
	check(Vector2(cam.current.x,cam.current.z).distance_to(gate)<2. and cam.mode=="Walk","arrived at the island gate")
	check(cam.venues and cam.venues.loaded.has("isle"),"island streams in")
	var isle=cam.venues.loaded.isle.get_node("Isle")
	check(isle.residents.size()==32 and isle.fliers.size()==6,"32 dinosaurs and 6 pteranodons (%d, %d)"%[isle.residents.size(),isle.fliers.size()])
	var kinds:={}
	for a in isle.residents:kinds[a.species]=true
	check(kinds.size()==8,"eight dinosaur species on the ground")
	check(absf(cam.current.y-Sites.isle_ground(gate))<.6,"standing on the beach, not in the sea (y %.2f)"%cam.current.y)
	await hold([],4.)
	await shot("arrival")
	# Walk ashore up the lodge path
	for i in 120:
		if cam.parkour.grounded():break
		await process_frame
	await frames(10)
	var start:Vector3=cam.current
	for attempt in 4:
		await hold([KEY_W],2.)
		if Vector2(cam.current.x-start.x,cam.current.z-start.z).length()>4.:break
	check(not cam.swim.active,"walking, not swimming")
	check(Vector2(cam.current.x-start.x,cam.current.z-start.z).length()>4.,"walks inland %.1f m"%Vector2(cam.current.x-start.x,cam.current.z-start.z).length())
	var data:Dictionary=Isle.layout()
	# Safari tour from the Tar Pit Garage
	var cash:float=float(isle.player().get("cash",isle.player().get("money",0.)))
	await put(cam,isle,Isle.v3(data.places.depot)+Vector3(0,0,-8))
	await frames(4)
	check("Safari" in isle.hint,"garage offers the safari tour (%s)"%isle.hint)
	await tap(KEY_E)
	check(cam.activity is View and cam.activity.kind=="safari","boarded the safari truck")
	if cam.activity is View:
		var ride=cam.activity
		var t0:float=ride.travelled
		await hold([],4.)
		check(ride.travelled-t0>15.,"truck drives the loop (%.0f m)"%(ride.travelled-t0))
		ride.travelled=float(ride.lengths[int(data.stops["Long Meadow"])])-2.
		await hold([],1.5)
		check(ride.dwell>0.,"stops at Long Meadow")
		var herd=null
		for a in isle.residents:
			if a.get_meta("range")=="Long Meadow" and a.species=="Brachiosaurus":herd=a
		if herd:
			var to:Vector3=herd.position-ride.eye
			ride.yaw=wrapf(atan2(-to.x,-to.z)-ride.heading,-PI,PI)
			ride.pitch=-.05
		await frames(4)
		await shot("safari")
		await tap(KEY_E)
		check(isle.journal().has("Brachiosaurus"),"logged a brachiosaur from the truck")
		await tap(KEY_ESCAPE)
	check(cam.activity==null and cam.mode=="Walk","off the truck, on foot")
	# Field station: start the headcount
	await put(cam,isle,Isle.v3(data.places.station)+Vector3(0,0,-7))
	await frames(4)
	check("Field station" in isle.hint,"field station offers an expedition (%s)"%isle.hint)
	await tap(KEY_E)
	check(isle.stage()=="headcount","Headcount expedition started")
	# Tower relay deck view over Tyrant Hollow
	var tower:Array=data.towers["Hollow Tower"]
	await put(cam,isle,Vector3(tower[0],0,tower[2]-4.))
	await frames(4)
	check(isle.focus=="tower:Hollow Tower","tower offers the climb (%s)"%isle.focus)
	await tap(KEY_E)
	check(cam.activity is View and cam.activity.kind=="tower","on the Hollow Tower deck")
	if cam.activity is View:
		var deck=cam.activity
		var hollow:Dictionary=data.ranges["Tyrant Hollow"]
		var to:Vector3=Vector3(hollow.center[0],hollow.center[1],hollow.center[2])-deck.eye
		deck.yaw=atan2(-to.x,-to.z)
		deck.pitch=-.32
		await hold([KEY_F],.2)
		await frames(30)
		await shot("tower")
		await tap(KEY_E)
		check(isle.journal().has("Tyrannosaurus"),"logged the tyrannosaur from the deck")
		await tap(KEY_ESCAPE)
	check(cam.activity==null,"climbed down")
	# Log a beast on foot, then finish the headcount and get paid
	var trike=null
	for a in isle.residents:
		if a.species=="Triceratops":trike=a
	await put(cam,isle,trike.position+Vector3(0,0,-12))
	await frames(6)
	check(isle.focus=="log","walking near a herd offers a log (%s)"%isle.hint)
	await tap(KEY_E)
	check(isle.journal().size()>=3,"logged on foot (%d species)"%isle.journal().size())
	var before:float=float(m.editor.world.city.economy.cash) if m.editor.world.city.has("economy") else 0.
	for key in Isle.Animal.library().dinos:isle.record(key,"Survey")
	check("headcount" in isle.book().done,"Headcount pays out when all nine are logged")
	# Clutch check
	isle.book().active="clutch"
	for i in data.nests.size():
		await put(cam,isle,Isle.v3(data.nests[i])+Vector3(0,0,-2.5))
		await frames(3)
		await tap(KEY_E)
	check("clutch" in isle.book().done,"Clutch check complete")
	# Night tracks after 19:00
	isle.book().active="tracks"
	cam.hour=20.5
	for i in data.tracks.size():
		await put(cam,isle,Isle.v3(data.tracks[i])+Vector3(0,0,-2))
		await frames(3)
		await tap(KEY_E)
	check(int(isle.book().tracks)==5,"read all five tracks (%d)"%int(isle.book().tracks))
	await put(cam,isle,Isle.v3(data.blind)+Vector3(0,0,-3))
	await frames(3)
	await tap(KEY_E)
	check("tracks" in isle.book().done,"Night tracks complete")
	cam.hour=10.
	# The live fence keeps walkers out of Tyrant Hollow
	var hollow:Dictionary=data.ranges["Tyrant Hollow"]
	var outside:=Vector3(hollow.center[0],0,hollow.center[2]-hollow.radii[1]-6.)
	await put(cam,isle,outside,0.)
	cam.heading=PI
	await hold([KEY_W],3.)
	var q:Vector3=isle.to_local(cam.current)
	var k:float=Vector2((q.x-hollow.center[0])/hollow.radii[0],(q.z-hollow.center[2])/hollow.radii[1]).length()
	check(k>.97,"fence holds (%.2f of the paddock radius)"%k)
	await shot("fence")
	print("Overdue Island failures ",errors)
	DirAccess.remove_absolute("user://session.lock")
	quit(errors)
