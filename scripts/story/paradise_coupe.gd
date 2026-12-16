extends Node3D
## Two-door coupe. Local -Z is forward, axle centres are 3 m apart.
const Props=preload("res://scripts/story/paradise_props.gd")
const BLUE="80c9e9"
const DEEP="347597"
const TRIM="d5e4e1"
const CREAM="ffefd2"
const NAVY="17273a"
const TIRE_RADIUS=.375
var roof:Node3D
var steering:Node3D
var ignition:Node3D
var throttle:Node3D
var hubs:=[]
var hinges:={}

func setup(stage):
	roof=stage.group(self)
	steering=stage.group(self,Vector3(-.42,.886,-.314))
	ignition=stage.group(self,Vector3(-.228,.748,-.43))
	throttle=stage.group(self,Vector3(-.302,.357,-.493))
	Props.mount(self,"coupebody0")
	Props.mount(self,"coupelamps0",false)
	Props.mount(throttle,"coupepedal0")
	Props.mount(roof,"coupetop0")
	Props.mount(steering,"couperim0")
	for s in [-1,1]:
		for z in [-1.49,1.49]:
			var hub=stage.group(self,Vector3(s*.888,TIRE_RADIUS,z))
			Props.mount(hub,"coupewheel"+str(hubs.size()))
			hubs.append(hub)
		var hinge=stage.group(self,Vector3(.916*s,0,-.617))
		hinges[s]=hinge
		Props.mount(hinge,"coupedoor"+str(int(s>0)))
	var plate=stage.signpost(self,"AV  •  309",Vector3(0,.707,2.353),.0022)
	plate.modulate=Color(NAVY)
	plate.outline_size=0
	steering.rotation.x=-.37
	preload("res://scripts/story/location_art.gd").place(ignition,"Ignition")

func drive(distance_m:float):
	for wheel in hubs:wheel.rotation.x=-distance_m/TIRE_RADIUS

func doors(side:int,amount:float):
	hinges[side].rotation.y=side*clampf(amount,0.,1.)*1.19

func seat(side:int)->Vector3:
	return Vector3(.42*side,-.11,.18)

# Solve the two links in the shoulder's own space so the grip survives a
# different player height, clothing width, lean or steering angle.
static func reach(actor,index:int,point:Vector3):
	var rel:Vector3=actor.chest.to_local(point)-actor.arms[index].position
	var d:=clampf(rel.length(),.02,.55)
	var pitch:=atan2(Vector2(rel.x,rel.z).length(),-rel.y)
	var upper:=.27
	var lower:=.281
	pitch-=acos(clampf((upper*upper+d*d-lower*lower)/(2.*upper*d),-1.,1.))
	actor.arms[index].rotation=Vector3(pitch,atan2(-rel.x,-rel.z),0)
	actor.elbows[index].rotation=Vector3(PI-acos(clampf((upper*upper+lower*lower-d*d)/(2.*upper*lower),-1.,1.)),0,0)

func grip(actor):
	for i in 2:reach(actor,i,steering.to_global(Vector3(.177*(2*i-1),.048,0)))

func sit(actor,side:int):
	actor.position=seat(side)
	actor.rotation=Vector3.ZERO
	actor.seated=true
	actor.pose(0.,0.)
	for i in 2:
		actor.thighs[i].rotation.x=1.779
		actor.shins[i].rotation.x=-1.42
		actor.arms[i].rotation=Vector3(.19,0,.08*(2*i-1))
		actor.elbows[i].rotation=Vector3(1.18,0,0)
	if side<0:grip(actor)
