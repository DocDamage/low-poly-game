extends SceneTree
const Handling=preload("res://scripts/world/road_handling.gd")
var failures=0

func simulate(initial,turn,gas,brake,grip,time,hz=60,heavy=false,top_speed=0.):
	var car={"speed":float(initial),"steering":0.,"heading":0.}
	var tires=Handling.new()
	var travel=Vector3.ZERO
	for frame in roundi(time*hz):
		travel+=tires.step(car,1./hz,turn,gas,brake,grip,heavy,top_speed)
	car["travel"]=travel
	car["slip"]=tires.slip
	return car

func check(result,label):
	if not result:failures+=1
	print("PASS " if result else "FAIL ",label)

func _initialize():
	var cruise=simulate(0,0,1,false,1,9)
	check(cruise.speed==32 and cruise.travel.z<0,"forward limit")
	check(simulate(0,0,1,false,1,9,60,true).speed==23,"heavy vehicle")
	check(simulate(0,1,-1,false,1,2).heading>0,"reverse steering")
	var specs=preload("res://scripts/world/fleet_specs.gd").DATA
	for style in specs:
		var limit=specs[style][4]
		var run=simulate(0,0,1,false,1,16,60,specs[style][0]>5.6,limit)
		check(run.speed==limit,style+" rated speed")
	var dry=simulate(25,0,-1,false,1,1)
	var wet=simulate(25,0,-1,false,.72,1)
	check(dry.speed<wet.speed and dry.travel.length()<wet.travel.length(),"winter braking distance")
	var grip=simulate(21,.9,1,false,1,.45)
	var slide=simulate(21,.9,1,true,1,.45)
	check(absf(grip.slip)<absf(slide.slip),"handbrake drift")
	var slow=simulate(10,1,1,false,1,.5)
	var fast=simulate(30,1,1,false,1,.5)
	check(absf(slow.heading)>absf(fast.heading),"speed sensitivity")
	var a=simulate(12,.5,1,false,1,1,30)
	var b=simulate(12,.5,1,false,1,1,120)
	check(a.travel.distance_to(b.travel)<.8 and absf(a.heading-b.heading)<.1,"30 vs 120 fps")
	quit(failures)
