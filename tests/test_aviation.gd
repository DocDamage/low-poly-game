extends SceneTree
## No imported assets needed. Drive the actual sport using only the inputs the
## player has, with a 10 Hz keyboard pilot to exercise both slow and fast frames.
const Air = preload("res://scripts/leisure/aviation.gd")

class Field:
	var obstacle := false
	func _get(key): return self if key == "terrain" else null
	func height_at(_where): return 0.
	func world_rect(): return Rect2(-2000,-2000,4000,4000)
	func query_aabb(_bounds):
		return [{"layer":"structure","visible":true}] if obstacle else []

class StandIn extends Node3D:
	var hips := Node3D.new()
	var head := Node3D.new()
	var chest := Node3D.new()
	var arms := [Node3D.new(),Node3D.new()]
	var elbows := [Node3D.new(),Node3D.new()]
	var thighs := [Node3D.new(),Node3D.new()]
	var shins := [Node3D.new(),Node3D.new()]
	func _init():
		add_child(hips)
		hips.add_child(chest)
		chest.add_child(head)
		for i in 2:
			chest.add_child(arms[i])
			arms[i].add_child(elbows[i])
			hips.add_child(thighs[i])
			thighs[i].add_child(shins[i])
	func pose(_time,_stride): pass

var cam := Camera3D.new()
var field := Field.new()
var story := {"hud":{"ed":{"world":field}}}
var outcome := {}
var failures := 0
var stats := ""

func actor(parent):
	var n := StandIn.new()
	parent.add_child(n)
	return n

func block(parent,_size,at,_tint,_lit=false):
	return Air.Art.part(parent,at)

func text(_hint, readout):
	stats = readout

func result(score, summary, won):
	check(outcome.is_empty(),"a run ends only once")
	outcome = {"won":won, "score":score, "summary":summary}

func check(ok:bool, label:String):
	if not ok:
		printerr("FAIL ",label,"   ",outcome,"   ",stats)
		failures += 1

func _initialize():
	run.call_deferred()

func start(mode:String):
	var sport := Air.new()
	outcome.clear()
	field.obstacle = false
	root.add_child(sport)
	sport.setup(self,mode)
	check(cam.global_transform.is_finite() and not stats.is_empty(),"camera and HUD on entry")
	return sport

func run():
	root.add_child(cam)
	var flight = start("plane")
	flight.step(1.,Vector2.UP,false,true,false)
	check(flight.speed>42. and flight.altitude>130.,"boost and climb")
	flight.step(4.,Vector2.RIGHT,false,false,true)
	check(flight.precision and flight.speed<30. and flight.heading<0.,"precision and right bank")
	field.obstacle = true
	flight.step(.1,Vector2.ZERO,false,false,false)
	check(flight.done and not outcome.get("won"),"collision with a placed building")
	flight.step(.1,Vector2.ZERO,false,false,false)
	flight.free()
	flight = start("plane")
	flight.step(11.,Vector2.DOWN,false,false,false)
	check(flight.done and not outcome.get("won"),"terrain ends a dive")
	flight.free()
	flight = start("plane")
	flight.step(30.,Vector2.UP,false,false,false)
	check(flight.done and flight.altitude>Air.CEILING and flight.index==0,"overflying a gate is a miss and the ceiling is enforced")
	flight.free()
	flight = start("plane")
	flight.step(65.,Vector2.ZERO,false,false,false)
	check(flight.done and flight.index==1 and not outcome.get("won"),"straight flight misses the turn and reaches the map edge")
	flight.free()
	test_gates()
	test_gates(true)
	test_landing()
	var fall = start("dive")
	fall.step(20.,Vector2.ZERO,false,false,false)
	check(fall.done and not outcome.get("won"),"opening the canopy is required")
	fall.free()
	fall = start("dive")
	while fall.altitude>20. and not fall.done:
		fall.step(.1,Vector2.ZERO,false,false,false)
	fall.step(2.,Vector2.ZERO,true,true,false)
	check(fall.done and fall.opening<1. and not outcome.get("won"),"an opening canopy needs time to slow the fall")
	fall.free()
	fall = start("dive")
	fall.step(2.,Vector2.ZERO,true,false,false)
	fall.step(4.,Vector2.ZERO,false,false,true)
	check(fall.fast_glide and fall.sink>14.,"optional fast descent")
	fall.step(60.,Vector2.ZERO,false,false,false)
	check(fall.done and not outcome.get("won"),"landing outside the circle")
	fall.free()
	print("Aviation failures ",failures)
	quit(failures)

func test_gates(boost:=false):
	var f = start("plane")
	for i in 1300:
		var target:Vector3 = Basis(Vector3.UP,-f.heading)*(f.gate.position-f.body.position)
		var yaw := atan2(target.x,-target.z)
		var steer := signf(yaw) if absf(yaw)>.048 else 0.
		var climb := signf(-target.y) if absf(target.y)>6. else 0.
		f.step(.1,Vector2(steer,climb).limit_length(),false,boost,false)
		if f.done: break
	check(f.index==9 and outcome.get("won",false) and f.points>900,"nine gates from a continuous keyboard flight")
	if boost: check(f.elapsed<70.,"full throttle cuts the flight time")
	f.free()

func test_landing():
	var d = start("dive")
	var seen_open := false
	for i in 600:
		var delta:Vector2 = Air.ZONE - d._xz()
		var steer := Vector2(signf(delta.x) if absf(delta.x)>2. else 0.,signf(delta.y) if absf(delta.y)>2. else 0.)
		d.step(.1,steer,d.altitude<180. and not d.deployed,d.altitude<9.,false)
		if d.done: break
		if d.canopy.visible and d.sink<7. and d.jumper.hips.rotation.x>-.2: seen_open=true
	check(seen_open,"canopy inflates, slows descent and changes the pose")
	check(outcome.get("won",false) and d.points>870 and d.sink<4.,"steer into bullseye and flare")
	d.free()
