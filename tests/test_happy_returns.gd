extends SceneTree
## Happy Returns in Story mode: travel from the phone, borrow the Psychical Society's kit, record every
## anomaly, photograph the ghosts after dark, survive Mr. Jolly, run the lost reels, ride the ghost
## train and close all six cases.
## godot --path . --script tests/test_happy_returns.gd
const Sites=preload("res://scripts/quad/sites.gd")
var Haunt
var Train
var errors=0
func _initialize():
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
	root.get_texture().get_image().save_png("res://build/haunt-%s.png"%name)
## Stand at a local point of the park, facing a local target.
func put(cam,park:Node3D,local:Vector3,face=null):
	await focus()
	cam.current=park.to_global(Vector3(local.x,.12,local.z))
	if face!=null:
		var to:Vector3=face-local
		cam.heading=atan2(-to.x,-to.z)
	cam.velocity=Vector3.ZERO
	cam.parkour.reset()
	await frames(6)
	for i in 60:
		if cam.parkour.grounded():break
		await process_frame
func cash(m)->float:
	return float(m.life.trade.player().get("cash",0.))
func run():
	await frames(12)
	Haunt=load("res://scripts/quad/parks/haunt.gd")
	Train=load("res://scripts/quad/parks/ghost_train.gd")
	var m=current_scene
	var phone=m.hud.phone
	await m.hud.start_role("Story")
	phone.tale.ui.cancel()
	await frames(8)
	var cam=m.cinema
	check(m.editor.world.city.get("avalon",false) and phone.tale.active(),"Story mode in New Avalon")
	m.life.trade.player().cash=2000.
	cam.hour=11.
	# ---------------------------------------------------------------- arrive by day
	phone.open("Field trips")
	var button=null
	for b in phone.rows.get_children():
		if b is Button and "Happy Returns" in b.text:button=b
	check(button!=null,"Field trips lists Happy Returns")
	var notes:=0
	for n in phone.rows.get_children():
		if n is Label and ("The Last Rider" in n.text or "Ghost Train" in n.text):notes+=1
	check(notes>=2,"Field trips lists the cases")
	if button:button.pressed.emit()
	await frames(20)
	check(Vector2(cam.current.x,cam.current.z).distance_to(Sites.gate("haunt"))<2. and cam.mode=="Walk","arrived at the park gate")
	check(cam.venues and cam.venues.loaded.has("haunt"),"park streams in")
	var park=cam.venues.loaded.haunt.get_node("Haunt")
	var data:Dictionary=Haunt.layout()
	await hold([],2.5)
	await shot("day_gate")
	var start:Vector3=park.to_local(cam.current)
	await hold([KEY_W],2.5)
	var now:Vector3=park.to_local(cam.current)
	check(start.x-now.x>4.,"walks in through the gate (%.1f m)"%(start.x-now.x))
	var visible:=0
	for k in park.ghosts:visible+=int(park.ghosts[k].visible)
	check(visible==0 and park.glow<.05,"no ghosts by day")
	var p=func(k):return Haunt.v3(data.places[k])
	# the Society lends the kit
	await put(cam,park,p.call("trailer"),p.call("trailer")+Vector3(0,0,5))
	check(park.focus=="trailer","Society caravan by the gate (%s)"%park.hint)
	await tap(KEY_E)
	check(park.book().kit,"borrowed the ghost-hunting kit")
	# Madame Verity
	var before:=cash(m)
	await put(cam,park,p.call("verity"),Haunt.v3(data.verity.body))
	check(park.focus=="verity","Madame Verity offers a fortune (%s)"%park.hint)
	await tap(KEY_E)
	check(int(park.book().fortunes)==1 and absf(before-cash(m)-1.)<.01,"fortune told for $1")
	# record every anomaly; the EMF meter climbs as you close in
	var first:Dictionary=data.anomalies[0]
	park.remaining=0.
	await put(cam,park,Haunt.v3(first.at)+Vector3(30,0,0))
	await frames(4)
	var far:String=park.hint
	await put(cam,park,Haunt.v3(first.at)+Vector3(4,0,0))
	await frames(4)
	check(far.count("|")<park.hint.count("|") or "Record" in park.hint,"EMF meter rises near an anomaly (%s -> %s)"%[far.substr(0,9),park.hint.substr(0,9)])
	for a in data.anomalies:
		await put(cam,park,Haunt.v3(a.at)+Vector3(1,0,0))
		await frames(2)
		if park.focus=="evidence:"+String(a.id):await tap(KEY_E)
	check(park.book().evidence.size()==data.anomalies.size(),"recorded all %d anomalies (%d)"%[data.anomalies.size(),park.book().evidence.size()])
	# ---------------------------------------------------------------- after dark
	cam.hour=21.
	await put(cam,park,Vector3(18,0,30),Vector3(0,0,0))
	await hold([],3.)
	visible=0
	for k in park.ghosts:visible+=int(park.ghosts[k].visible)
	check(park.night and park.glow>.9 and visible>=4,"after dark the ghosts appear (%d)"%visible)
	var spin:float=park.carousel.rotation.y
	await frames(20)
	check(park.carousel.rotation.y>spin,"the carousel turns by itself")
	check(park.bulbs.size()>=2 and park.bulbs[0].emission_energy_multiplier>1.,"ride bulbs light up (%d bulb materials)"%park.bulbs.size())
	await shot("night_plaza")
	# photograph the four midway ghosts
	park.rotor.rotation.x=-PI/2
	for g in ["GhostRider","GhostBoy","GhostOperator","GhostLady"]:
		var ghost:Node3D=park.ghosts[g]
		park.gone.erase(g)
		for attempt in 3:
			var target:Vector3=park.to_local(ghost.global_position)
			var stand:=target+Vector3(7,0,4) if g!="GhostLady" else target+Vector3(14,0,0)
			park.jolly_at=Haunt.v3(data.jolly.home)
			await put(cam,park,stand,target)
			await frames(3)
			if park.focus=="photo:"+g:
				await tap(KEY_E)
				break
		check(g in park.book().photos,"photographed %s (%s)"%[g,park.hint.substr(0,40)])
	for id in ["rider","balloon","wheel","hurrah"]:check(id in park.book().done,"case closed: %s"%id)
	# Mr. Jolly creeps up while you look away, and freezes when watched
	var home:Vector3=Haunt.v3(data.jolly.home)
	park.jolly_at=home
	await put(cam,park,home+Vector3(14,0,0),home+Vector3(40,0,0))
	await hold([],2.)
	var d1:float=park.jolly_at.distance_to(park.to_local(cam.current)*Vector3(1,0,1)+Vector3(0,home.y,0))
	check(d1<12.5,"Mr. Jolly moves while your back is turned (%.1f m)"%d1)
	await put(cam,park,park.to_local(cam.current),park.jolly_at)
	await frames(10)
	var held:Vector3=park.jolly_at
	await hold([],1.5)
	check(park.jolly_at.distance_to(held)<.2,"he freezes when you look at him")
	await shot("jolly")
	var caught:int=int(park.book().caught)
	await put(cam,park,park.jolly_at+Vector3(3,0,0),park.jolly_at+Vector3(20,0,0))
	await hold([],2.5)
	check(int(park.book().caught)==caught+1,"Mr. Jolly catches you")
	check(park.to_local(cam.current).x>120.,"and you run all the way to the gate (x %.0f)"%park.to_local(cam.current).x)
	# Mr. Jolly's Last Show: three reels to the projection booth
	for i in park.reels.size():
		park.jolly_at=home
		await put(cam,park,park.reels[i].position+Vector3(1.2,0,0),park.reels[i].position)
		await frames(2)
		if park.focus=="reel:%d"%i:await tap(KEY_E)
	check(park.book().carried.size()==3,"found all three reels (%d)"%park.book().carried.size())
	var booth:=Vector3(float(data.projector[0]),0,float(data.projector[2]))
	park.jolly_at=home
	await put(cam,park,booth+Vector3(1,0,0),Haunt.v3(data.singers[1]))
	check(park.focus=="projector","projection booth takes the reels (%s)"%park.hint)
	await tap(KEY_E)
	check(park.book().delivered.size()==3,"the last Jubilee show runs")
	await frames(10)
	check(park.ghosts.GhostUsher.visible,"the usher appears by the booth")
	var usher:Vector3=park.to_local(park.ghosts.GhostUsher.global_position)
	park.jolly_at=home
	await put(cam,park,usher+Vector3(-3,0,-6),usher)
	await frames(3)
	if park.focus=="photo:GhostUsher":await tap(KEY_E)
	check("reels" in park.book().done,"case closed: Mr. Jolly's Last Show")
	await put(cam,park,Haunt.v3(data.places.theatre)+Vector3(4,0,-4),Haunt.v3(data.singers[1]))
	await hold([],1.)
	await shot("quartet")
	# ---------------------------------------------------------------- Grimsby's Ghost Train
	park.jolly_at=home
	await put(cam,park,p.call("ghost_train"),p.call("ghost_train")+Vector3(0,0,-8))
	check(park.focus=="train","ghost train boarding (%s)"%park.hint)
	before=cash(m)
	await tap(KEY_E)
	check(cam.activity!=null and cam.activity.get_script()==Train,"riding the ghost train ($%d)"%int(before-cash(m)))
	if cam.activity!=null and cam.activity.get_script()==Train:
		var ride=cam.activity
		ride.speed=5.
		var shots:=0
		var until:=Time.get_ticks_msec()+90000
		while Time.get_ticks_msec()<until:
			if not is_instance_valid(ride) or cam.activity!=ride:break
			var here:Array=ride.at(ride.travelled)
			var near:Array=ride.scene_near(here[0],here[1])
			if near[0]!=null and not near[0].key in ride.snapped and float(near[1])<5.:
				if shots==1:await shot("ride")
				await tap(KEY_E)
				shots+=1
			await process_frame
	check(cam.activity==null and cam.mode=="Walk","off the ride, on foot")
	check(park.book().train.size()==6,"photographed all six scenes (%d)"%park.book().train.size())
	check("train" in park.book().done,"case closed: Grimsby's Ghost Train")
	check(park.book().done.size()==6,"all six cases closed")
	# buildings are solid
	cam.hour=11.
	var fun:Vector3=p.call("funhouse")
	await put(cam,park,fun+Vector3(0,0,-12),fun+Vector3(2,0,8))
	await hold([KEY_W],3.)
	var q:Vector3=park.to_local(cam.current)
	check(Vector2(q.x-56,q.z-60).length()>4.,"the funhouse is solid (%.1f m from its middle)"%Vector2(q.x-56,q.z-60).length())
	print("Happy Returns failures ",errors)
	DirAccess.remove_absolute("user://session.lock")
	quit(errors)
