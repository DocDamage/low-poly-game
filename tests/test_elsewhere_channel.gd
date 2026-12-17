extends SceneTree
## Little Elsewhere and Channel 3½ in Story mode: travel from the phone, meet the residents, shop,
## run both errands, then walk into the Dead Air Building and host all three kinds of show.
## godot --path . --script tests/test_elsewhere_channel.gd
const Sites=preload("res://scripts/quad/sites.gd")
## Loaded once the game is running: these scripts need the game's autoloads.
var Quarter
var Studio
var Broadcast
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
	root.get_texture().get_image().save_png("res://build/elsewhere-%s.png"%name)
func put(cam,venue:Node3D,local:Vector3,heading:=PI):
	await focus()
	var at:=venue.to_global(Vector3(local.x,.12,local.z))
	cam.current=at
	cam.heading=heading
	cam.velocity=Vector3.ZERO
	cam.parkour.reset()
	await frames(6)
	for i in 60:
		if cam.parkour.grounded():break
		await process_frame
func is_studio(a)->bool:
	return a!=null and a.get_script()==Studio
func cash(m)->float:
	var p=m.life.trade.player()
	return float(p.get("cash",0.))
func travel(m,phone,label)->bool:
	phone.open("Field trips")
	var button=null
	for b in phone.rows.get_children():
		if b is Button and label in b.text:button=b
	if button:button.pressed.emit()
	await frames(20)
	return button!=null
func run():
	await frames(12)
	Quarter=load("res://scripts/quad/parks/elsewhere.gd")
	Studio=load("res://scripts/quad/parks/studio.gd")
	Broadcast=load("res://scripts/world/broadcast.gd")
	var m=current_scene
	var phone=m.hud.phone
	await m.hud.start_role("Story")
	phone.tale.ui.cancel()
	await frames(8)
	var cam=m.cinema
	check(m.editor.world.city.get("avalon",false) and phone.tale.active(),"Story mode in New Avalon")
	m.life.trade.player().cash=2000.
	# ---------------------------------------------------------------- Little Elsewhere
	check(await travel(m,phone,"Little Elsewhere"),"Field trips lists Little Elsewhere")
	var gate:Vector2=Sites.gate("elsewhere")
	check(Vector2(cam.current.x,cam.current.z).distance_to(gate)<2. and cam.mode=="Walk","arrived at the settlement gate")
	check(cam.venues and cam.venues.loaded.has("elsewhere"),"settlement streams in")
	var q=cam.venues.loaded.elsewhere.get_node("Elsewhere")
	check(q.residents.size()==8,"eight residents (%d)"%q.residents.size())
	var kinds:={}
	for a in q.residents:kinds[a.species]=true
	check(kinds.size()==8,"eight different kinds of resident")
	await hold([],3.)
	await shot("arrival")
	var start:Vector3=cam.current
	await hold([KEY_W],2.5)
	var moved:=Vector2(cam.current.x-start.x,cam.current.z-start.z)
	check(moved.length()>4. and q.to_local(cam.current).z>q.to_local(start).z,"walks in through the gate (%.1f m)"%moved.length())
	var data:Dictionary=Quarter.layout()
	var place=func(k):return Vector3(data.places[k][0],0,data.places[k][2])
	# Office of Arrivals hands out the paperwork errand
	await put(cam,q,place.call("office")+Vector3(0,0,10))
	await frames(4)
	check(q.focus=="shop:office","office offers errands (%s)"%q.hint)
	await tap(KEY_E)
	check(q.book().active=="paperwork","Paperwork Pending started")
	# Residents speak an alien language until you buy a phrasebook
	var first=q.residents[0]
	await put(cam,q,first.position+Vector3(0,0,-2.5))
	await frames(2)
	if q.focus.begins_with("talk:"):await tap(KEY_E)
	check(q.book().signed.size()==0 and "phrasebook" in q.hint,"no signature without a phrasebook (%s)"%q.hint)
	await put(cam,q,place.call("bureau")+Vector3(-7,0,0))
	await frames(3)
	var before:=cash(m)
	check(q.focus=="shop:bureau","bureau sells phrasebooks (%s)"%q.hint)
	await tap(KEY_E)
	check(q.book().phrasebook and absf(before-cash(m)-40.)<.5,"bought a phrasebook for $40")
	for a in q.residents:
		await put(cam,q,a.position+Vector3(0,0,-2.4))
		await frames(2)
		if q.focus!="talk:"+String(a.get_meta("who")):
			q.focus="talk:"+String(a.get_meta("who"))
		await tap(KEY_E)
	check(q.met().size()==8,"met all eight residents (%d)"%q.met().size())
	check("paperwork" in q.book().done,"Paperwork Pending complete (%d signatures)"%q.book().signed.size())
	await put(cam,q,q.residents[1].position+Vector3(1.2,0,-3.2),PI+.35)
	await hold([],.6)
	await shot("resident")
	# Welcome Wagon: loaf from the bakery to the landing pad
	await put(cam,q,place.call("office")+Vector3(0,0,10))
	await tap(KEY_E)
	check(q.book().active=="wagon","Welcome Wagon started")
	await put(cam,q,place.call("bakery")+Vector3(-6,0,0))
	check(q.focus=="shop:bakery","bakery open (%s)"%q.hint)
	await tap(KEY_E)
	check(q.book().loaf,"bought a welcome loaf")
	await put(cam,q,place.call("lander")+Vector3(0,0,-8))
	await frames(3)
	check(q.focus=="wagon","landing pad takes the loaf (%s)"%q.hint)
	await tap(KEY_E)
	check("wagon" in q.book().done,"Welcome Wagon complete")
	# Shops: weightless latte, second-hand weather, hindsight
	await put(cam,q,place.call("cafe")+Vector3(6,0,0))
	await tap(KEY_E)
	check(cam.parkour.low_gravity>0.,"weightless latte lightens jumps")
	var ground:float=cam.current.y
	var top:=ground
	await focus()
	key(KEY_SPACE,true)
	for i in 50:
		await process_frame
		top=maxf(top,cam.current.y)
	key(KEY_SPACE,false)
	await frames(60)
	check(top-ground>1.2,"floaty jump (%.2f m)"%(top-ground))
	await put(cam,q,place.call("weather")+Vector3(9,0,0))
	await tap(KEY_E)
	check(not cam.weather and int(q.book().weather)==1,"bought second-hand weather")
	await put(cam,q,place.call("hindsight")+Vector3(0,0,-7))
	await tap(KEY_E)
	check(int(q.book().readings)==1,"Hindsight & Co. reading")
	await put(cam,q,Vector3(0,0,-30),0.)
	await hold([],1.)
	await shot("plaza")
	# Buildings are solid
	var office:Vector3=place.call("office")
	await put(cam,q,office+Vector3(0,0,-22),0.)
	await hold([KEY_W],3.)
	var inside:Vector3=q.to_local(cam.current)
	check(inside.z<office.z-4.,"office hull is solid (stopped at z %.1f, hull at %.1f)"%[inside.z,office.z])
	cam.weather=true
	# ---------------------------------------------------------------- Channel 3½
	check(await travel(m,phone,"Channel 3½"),"Field trips lists Channel 3½")
	check(cam.venues and cam.venues.loaded.has("tv"),"station streams in")
	var tv=cam.venues.loaded.tv.get_node("Channel")
	await hold([],2.)
	await shot("station")
	await put(cam,tv,Vector3(0,0,-12.8))
	await frames(4)
	check(tv.focus=="studio","the door offers airtime (%s)"%tv.hint)
	await tap(KEY_E)
	check(is_studio(cam.activity),"in the studio")
	if is_studio(cam.activity):
		var s=cam.activity
		await frames(20)
		await shot("studio_menu")
		var start_cash:=cash(m)
		# Talk of the Town with an alien guest
		await tap(KEY_1)
		check(s.stage=="guest" and s.choices.size()==12,"eight residents and four locals to book (%d)"%s.choices.size())
		await tap(KEY_1)
		check(s.stage=="talk" and s.on_air,"on air with %s"%s.guest[2])
		await frames(30)
		await shot("talk")
		for k in [KEY_1,KEY_2,KEY_3]:await tap(k)
		check(s.stage=="done" and int(tv.book().aired)==1,"talk show aired")
		check(cash(m)>start_cash,"paid for the show (+$%d)"%int(cash(m)-start_cash))
		check(Broadcast.aired.size()==1,"show reruns on the city screens")
		await tap(KEY_E)
		# A local human guest
		await tap(KEY_1)
		await tap(KEY_9)
		check(s.guest[0]=="human","booked a local (%s)"%s.guest[2])
		await frames(10)
		await shot("talk_human")
		for k in [KEY_3,KEY_3,KEY_3]:await tap(k)
		await tap(KEY_E)
		# A commercial
		await tap(KEY_2)
		check(s.stage=="sponsor" and s.choices.size()==3,"three sponsors to choose from")
		await tap(KEY_1)
		await frames(10)
		await shot("ad")
		for k in [KEY_1,KEY_2,KEY_3]:await tap(k)
		check(s.stage=="done" and int(tv.book().aired)==3,"commercial aired")
		await tap(KEY_E)
		# Live at Eleven: follow the director's cues
		await tap(KEY_3)
		check(s.stage=="live","Live at Eleven on air")
		var hits:=0
		for n in 6:
			for i in 240:
				if s.cue>=0:break
				await process_frame
			if s.cue>=0:
				await tap(KEY_1+int(s.cue))
				hits+=1
		check(s.hits>=5,"clean camera cuts (%d)"%s.hits)
		await shot("live")
		s.timer=.1
		await frames(10)
		check(s.stage=="done" and int(tv.book().aired)==4,"live news aired")
		check(int(tv.book().best)>0,"best audience recorded (%d)"%int(tv.book().best))
		await tap(KEY_E)
		await tap(KEY_ESCAPE)
	check(cam.activity==null and cam.mode=="Walk","left the studio on foot")
	await frames(4)
	check("4 shows aired" in tv.hint,"door shows the station record (%s)"%tv.hint)
	print("Elsewhere & Channel failures ",errors)
	DirAccess.remove_absolute("user://session.lock")
	quit(errors)
