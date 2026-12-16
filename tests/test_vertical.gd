extends SceneTree
## Exercise the real courses and resident joints without any imported meshes.
const Event = preload("res://scripts/leisure/vertical.gd")

class StandIn extends "res://scripts/world/resident.gd":
	func piece(parent:Node3D,_key:String,at:Vector3) -> MeshInstance3D:
		var pivot := MeshInstance3D.new()
		parent.add_child(pivot)
		pivot.position = at
		return pivot

var cam := Camera3D.new()
var failures := 0
var outcome := {}
var hint := ""
var stats := ""

func actor(parent):
	var rig := StandIn.new()
	parent.add_child(rig)
	rig.build(37)
	return rig

func block(parent,size,at,_tint,_light=false):
	var part := MeshInstance3D.new()
	parent.add_child(part)
	part.position = at
	part.scale = size
	return part

func text(keys,readout):
	hint = keys
	stats = readout

func result(score,summary,won):
	check(outcome.is_empty(),"finish called just once")
	outcome = {"won":won, "score":score, "summary":summary}

func check(ok:bool,what:String):
	if not ok:
		failures += 1
		printerr("FAIL ",what,"  ",stats,"  ",hint)

func _initialize():
	run.call_deferred()

func start(mode:String):
	outcome.clear()
	stats = ""
	var event = Event.new()
	root.add_child(event)
	event.setup(self,mode)
	check(cam.global_transform.is_finite() and not stats.is_empty(),"initial camera and HUD")
	check(not cam.is_position_behind(event.body.head.global_position),"actor in front of camera")
	return event

func run():
	root.add_child(cam)
	var warmup = start("parkour")
	var course = warmup.course
	warmup.step(1.3,Vector2.UP,false,false,false)
	check(course._rail_ahead() and course.floor_id==0,"blocked by the first rail")
	warmup.step(.5,Vector2.UP,false,false,true)
	check(course.vaults.size()==1 and -course.p.z>5.5,"vault from a standing start")
	warmup.step(1.35,Vector2.UP,false,false,false)
	check(warmup.falls==1 and course.floor_id==0,"missed jump returns to start")
	warmup.free()
	test_run(30,false)
	test_run(75,true)
	test_wall()
	print("Vertical sports failures ",failures)
	quit(failures)

func test_run(hz:int,miss:bool):
	var event = start("parkour")
	var r = event.course
	var recovered := false
	# Only digital directions and discrete presses. Steer on the current roof,
	# and commit to the next landing after crossing its takeoff stripe.
	for tick in 30*hz:
		var here:Array = r.ROOFS[r.last_roof]
		var next:Array = r.ROOFS[mini(r.last_roof+1,r.ROOFS.size()-1)]
		var aim:float = next[0]
		if r.floor_id>=0: aim = clampf(aim,here[0]-here[4]+.45,here[0]+here[4]-.45)
		var offset:float = aim-r.p.x-r.vel.x*.13
		var axis := Vector2(signf(offset) if absf(offset)>.21 else 0.,-1.)
		var jump:bool = r.floor_id>=0 and here[3]+r.p.z<1. and here[3]+r.p.z>0.
		var vault:bool = r._rail_ahead() and r.p.z+r.RAILS[r.floor_id]<1.65
		var roll:bool = r.floor_id<0 and r.vel.y< -6. and r.roll_buffer<=0.
		if miss and r.checkpoint==3 and not recovered:
			event.step(1./hz,Vector2.RIGHT,false,false,false)
			if event.falls>0:
				check(r.floor_id==3 and absf(r.p.x-r.ROOFS[3][0])<.1,"return to elevated checkpoint")
				recovered = true
		else:
			event.step(1./hz,axis,jump,jump or r.floor_id<0,vault or roll)
		if event.done: break
	check(event.falls==int(miss) and recovered==miss,"falls match input")
	check(r.vaults.size()==4 and r.mantles.size()==3 and r.rolls.size()==1,"traverse all obstacles")
	check(outcome.get("won",false) and outcome.score>1000,"complete the roof run")
	event.step(.1,Vector2.UP,true,true,false)
	event.free()

func test_wall():
	var event = start("climb")
	var w = event.course
	event.step(.1,Vector2.RIGHT,true,true,false)
	event.step(.02,Vector2.ZERO,false,false,false)
	check(w.gold and w.hold==0 and w.grip<100.,"early release costs grip")
	# Keep choosing right, alternating between timed leaps and ordinary holds.
	# Intentionally skip chalk once on pitch two, then resume from its anchor.
	var used_chalk := false
	var caught := false
	for tick in 1600:
		var press:bool = w.state=="rest" and not w.charging
		var hold:bool = press or (w.charging and w.charge<.49)
		var chalk:bool = press and w.grip<40. and (w.pitch!=1 or event.falls>0)
		var old:String = w.state
		event.step(1./60.,Vector2.RIGHT,press,hold,chalk)
		if chalk and w.chalk==0: used_chalk = true
		if old!="rest" and w.state=="rest":
			if old=="slip":
				caught = w.pitch==1 and w.hold==0 and w.chalk==1 and w.grip==100.
			for i in 2:
				var palm:Vector3 = event.body.elbows[i].to_global(Vector3(0,-.28,0))
				var shoe:Vector3 = event.body.shins[i].to_global(Vector3(0,-.394,0))
				check(event.to_local(palm).distance_to(w._contact(w.contact,2.*i-1.,true))<.01,"palm on grip")
				check(event.to_local(shoe).distance_to(w._contact(w.contact,2.*i-1.,false))<.01,"boot on foothold")
		if event.done: break
	check(caught and event.falls==1 and used_chalk,"belay, recovery and chalk")
	check(w.shortcuts==2 and w.pitch==4,"both routes and all pitches")
	check(outcome.get("won",false) and outcome.score>1000,"top out and score")
	event.step(.1,Vector2.UP,true,true,false)
	event.free()
