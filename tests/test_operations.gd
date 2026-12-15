extends SceneTree
var m
var out:String
var errors:=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(value:bool,msg:String):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",msg)

func shot(key:String,p:Vector3,d:float):
	m.ops.focus(p,d)
	for i in 10:await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/"+key+".png")

func run():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	for i in 10:await process_frame
	m=current_scene
	m.hud.set_simple(true)
	var ed=m.editor
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/PierDistrict.world.json"))
	for i in 25:await process_frame
	var ops=m.ops
	m.cinema.hour=12
	m.cinema.lighting()
	m.toggle_play()
	for i in 12:await process_frame
	m.toggle_play()
	check(ops.sites.size()==16,"16 facilities")
	var rail=ops.first("Rail")
	var metro=ops.first("Metro")
	check(rail.stations.size()==3 and metro.stations.size()==2 and rail.transfer==metro,"Connected rail and metro")
	var avenue:=Rect2(382,-262,6,18)
	check(ops.available(avenue,false,0)=="An avenue crosses this site." and ops.available(avenue,false,0,[385])=="","Permit road only at marked crossing")
	await ops.open_railway()
	check(ops.ui.visible and ops.selected==rail.data.id,"Railway shortcut")
	ops.ui.hide()
	m.cinema.season=1
	m.cinema.lighting()
	await shot("station",rail.position+Vector3.UP*2,52)
	rail.board_local()
	check(m.cinema.following.has("ticket"),"Board from platform")
	for i in 20:await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/cab.png")
	m.toggle_play()
	ops.exit_train()
	check(m.cinema.mode=="Walk","Return to platform")
	for a in rail.actors.values():
		if a.node==rail.train:
			ops.enter_ride(a,true)
			ops.exit_train()
			check(m.cinema.mode=="Walk","Alight after menu ride")
			if m.life.running:m.toggle_play()
			break
	m.cinema.leave()
	m.cinema.lighting()
	ed.rig.yaw=22
	await shot("platform",rail.position+Vector3(4,2,0),22)
	ops.ui.page()
	await shot("services",rail.position+Vector3(-10,0,7),64)
	ops.ui.switch(1)
	await process_frame
	ops.ui.switch(2)
	await process_frame
	ops.ui.hide()
	for n in ops.sites.values():
		if n.kind in ["Rail","Metro"] and n!=n.head:continue
		print(n.kind," ",n.position," ",ops.available(ops.pad(n.kind,n.position),n.kind=="Port",n.position.y))
		if n.kind!="Rail":await shot("site-"+n.kind,n.position,ops.SITES[n.kind][1]*.91)
	m.life.running=true
	ops.records.auto=false
	var gated:=false
	var delivery:=0
	var routes:Array=rail.stations
	var gate_before:bool=rail.closed
	for i in 1100:
		ops._process(.1)
		gated=gated or rail.closed
		if i%20==0:m.soundscape.scan()
		if i%100==0:await process_frame
	for n in rail.stations:delivery+=int(n.data.cargo)
	check(gated and rail.data.local.runs>=4 and metro.data.local.runs>=3,"Signals, crossing, bidirectional timetable")
	check(delivery>0 and rail.data.haul.runs>=3,"Cargo and warehouse delivery")
	check(rail.data.transfers+metro.data.transfers>0,"Transfer passengers")
	check(ops.first("Airfield").data.count>0,"Air passenger revenue")
	print("Job ",ops.first("Yard").data," hour ",m.cinema.hour)
	check(ops.first("Yard").data.mode==2,"Construction stages")
	ops.invoke(ops.first("Yard"))
	ops.invoke(ops.first("Port"))
	ops.invoke(rail)
	for i in 800:ops._process(.1)
	check(ops.first("Yard").data.mode==0,"Salvage")
	check(ops.first("Port").ferry.visible,"Ferry switch")
	check(rail.data.haul.index==0 and rail.data.haul.dwell>0,"Hold freight")
	for name in ops.EVENTS:
		ops.emergency(name)
		if name=="Burst main":check(ops.utility("Water")<1,"Water outage")
		ops.dispatch()
		if name=="Building fire":await shot("fire",ops.response.position,30)
		for i in 500:ops._process(.1)
		check(ops.incident.is_empty(),"Resolve "+name)
		await process_frame
	m.life.running=false
	var count:=int(rail.data.departures)
	ed.save_world(out+"/operations.world.json")
	ed.open_world(out+"/operations.world.json")
	for i in 15:await process_frame
	check(int(ops.first("Rail").data.departures)==count,"Persistent line state")
	ops.focus(Vector3(-361,0,-370))
	check(ops.place("Arena"),"Build facility")
	ed.undo()
	check(ops.sites.size()==16,"Undo")
	ops.focus(ops.first("Rail").position)
	check(not ops.place("Rail"),"Refuse overlapping station")
	ops.focus(Vector3(-365,0,-407))
	ops.ui.switch(1)
	ops.ui.hide()
	ops.selected=ops.first("Rail").data.id
	ops.remove_site()
	check(ops.first("Rail").stations.size()==2,"Rebuild after a station closes")
	ed.undo()
	check(ops.first("Rail").stations.size()==3,"Restore station")
	ops.emergency("Grid shutdown")
	ops.dispatch()
	ed.save_world(out+"/response.world.json")
	ed.open_world(out+"/response.world.json")
	for i in 6:await process_frame
	check(ops.incident.sent and ops.engine!=null,"Restore dispatched engine")
	print("FAILURES ",errors)
	quit(errors)
