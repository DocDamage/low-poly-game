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
	create_timer(110).timeout.connect(func():quit(2))

func check(ok:bool,caption:String):
	print("PASS " if ok else "FAIL ",caption)
	if not ok:errors+=1

func snap(key:String):
	if DisplayServer.get_name()=="headless":return
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	var shot:=root.get_texture().get_image()
	shot.resize(960,504)
	shot.save_png(out+"/"+key+".png")

func run():
	for i in 10:await process_frame
	var ops=current_scene.ops
	var life=current_scene.life
	var rail_sites:=[]
	for spec in [["west","Rail",-240,0],["junction","Rail",0,0],["east","Rail",240,0],["spur","Rail",240,64],["metro","Metro",0,-48],["city","Metro",280,-48]]:
		rail_sites.append({"kind":spec[1],"id":spec[0],"name":spec[0],"at":[spec[2],0,spec[3]],"branch":spec[0]=="spur"})
	ops.records.sites=rail_sites
	ops.rebuild()
	check(ops.sites.west.stations.back()==ops.sites.east and not ops.sites.spur.train,"Branch terminal starts on standby")
	ops.records.Rail_branch=true
	ops.rebuild()
	var rail=ops.sites.west
	var metro=ops.sites.metro
	check(rail.stations.back()==ops.sites.spur and not ops.sites.east.train,"Branch route selected")
	var trip=rail.data.local
	trip.index=1
	trip.dir=1
	trip.dwell=0
	trip.run=0
	rail.drive(trip,false,11.29)
	check(absf(rail.train.global_position.z-32)<1,"Curve and train alignment at midpoint")
	trip.index=0
	trip.dir=1
	trip.dwell=6
	trip.run=0
	var home=life._node(Vector3(-240,0,-5),3)
	var office=life._node(Vector3(280,0,-53),3)
	life._link(home,office)
	life.locations={"orig":home,"dest":office}
	life.trade.reset()
	life.commute.reset(life)
	var a={"index":1,"profile":{"cash":20},"ped":true,"home":"orig","work":"dest","destination":"dest","a":home,"stride":0,"node":life._person(1)}
	life.detail.add_child(a.node)
	a.node.position=life.walk.get_point_position(home)
	life.commute.plan(a)
	check(a.has("rail") and a.rail.legs.size()==2,"Plan real rail to metro transfer")
	var states:=[]
	for i in 2400:
		rail.drive(trip,false,.1)
		metro.drive(metro.data.local,false,.1)
		if not a.has("rail"):break
		if not states.has(a.rail.phase):states.append(a.rail.phase)
		life.commute.step(a,.1)
	check(not a.has("rail") and a.a==office and a.profile.cash==14 and "transfer" in states,"Named rider walks, boards twice, pays both fares and reaches office")
	print("FAILURES ",errors)
	quit(int(errors>0))