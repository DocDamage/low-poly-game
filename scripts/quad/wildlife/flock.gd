extends Node3D
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const PERCH=Vector3(4,2.92,3)
var birds=[]
var nest
var young=[]
var sea=false
var tropical=false
var nesting=false
var states=[]
var meal=false
var deliveries=0
var construction=0
var velocities=[]
var refill_until=-1.
var age=-1
func build(parent,at,kinds,coastal=false,wild=false):
	parent.add_child(self)
	position=at
	sea=coastal
	tropical=wild
	nesting=not sea and not tropical
	Animal.prepare()
	if nesting:
		Animal.prop(self,"BirdGarden",Vector3.ZERO)
		nest=Animal.prop(self,"Nest",PERCH)
		for i in 2:
			var chick=Animal.new().spawn(self,kinds[0],PERCH+Vector3(.13*i-.065,.085,.01),i)
			chick.scale=Vector3.ONE*.49
			young.append(chick)
	elif sea:Animal.prop(self,"Breakwater",Vector3.ZERO)
	elif tropical:Animal.prop(self,"Roost",Vector3.ZERO)
	for i in 14:
		var pos=Vector3(i*1.84-10,8+i%3,cos(i*1.47)*6)
		var key=kinds[i%kinds.size()]
		var b=Animal.new().spawn(self,key,pos,i)
		birds.append(b)
		velocities.append(Vector3.ZERO)
		states.append("Fly")
	return self

func wire(i):
	var x=-10.+i*1.55
	return Vector3(x,7.52+.79*pow(x/13.,2),float(i%3)-1.)

func group_flight(i,b,t,dt):
	# Align to close neighbors and separate before banking back toward the flock.
	var center=Vector3.ZERO
	var steer=Vector3.ZERO
	var n=0
	for j in birds.size():
		if i==j or states[j]!="Fly":continue
		var diff=birds[j].position-b.position
		var d=diff.length_squared()
		if d>125.:continue
		n+=1
		center+=diff
		steer+=velocities[j]*.17
		if d<5.:steer-=diff*4.5/maxf(.15,d)
	var a=t*.235+i*.087
	var goal=Vector3(cos(a)*27,12.+sin(a*2.)*2.+i*.27,sin(a)*13)
	if sea:goal+=Vector3(0,-6,24)
	if tropical:goal.y+=8.
	var pull=(goal-b.position)*.72
	if n:pull+=center*.09/n+steer/n
	var v=velocities[i].lerp(pull.limit_length(10.),1.-exp(-dt*2.2))
	velocities[i]=v
	b.position+=v*dt
	b.rotation.y=lerp_angle(b.rotation.y,atan2(-v.x,-v.z),1.-exp(-dt*5.))
	b.rotation.z=lerpf(b.rotation.z,.29*sin(a),dt*4.)
	b.pose("glide" if sea and fmod(t+i,7.)<4.8 else "fly",dt,clampf(1.92/b.spec[1],1.3,7.))

func step(t,dt,hour):
	var night=hour<5.5 or hour>20.
	var season=fposmod(t,144.)
	if nesting:
		if season<age:construction=0
		age=season
		meal=false
	for i in birds.size():
		var b=birds[i]
		var cycle=fposmod(t+i*3.22,48.)
		var state="Fly"
		var action="look"
		var dest=wire(i)
		b.carry.hide()
		if sea:
			if night or cycle<8.:
				dest=Vector3((i%6)*2-5,.73,(i/6)*.33)
				state="Roost"
				action="rest"
			elif cycle>38. and cycle<44.:
				dest=Vector3(i*1.9-13,.12,16+sin(i)*6)
				state="Fish"
				action="peck"
		elif tropical:
			if night or cycle<12:
				dest=Vector3(i*1.32-8.6,9.14,0)
				state="Roost"
				action="rest"
		elif night or cycle<9.:
			state="Perch"
			action="rest" if night else "look"
		elif i==0:
			var round_time=fposmod(season,12.)
			var building=season<48.
			if round_time<5.5:
				dest=Vector3(-2,.08,5) if building else Vector3(.08,1.6,4.12)
				state="Gather" if building else "Forage"
				action="peck"
			else:
				dest=PERCH+Vector3(.057 if int(season/12.)%2 else -.057,.108,.143)
				state="Build" if building else "Feed chicks"
				action="deliver"
				b.carry.mesh=Animal.meshes.Twig if building else Animal.meshes.Berry
				b.carry.visible=b.position.distance_to(dest)>.17
		elif (cycle<15. and i%3!=0) or (t<refill_until and i in [2,3,4]):
			dest=Vector3((i%3-1)*.31,1.6,4.21 if i%2 else 3.79)
			state="Feeder"
			action="peck"
		elif cycle>41.:
			dest=Vector3(-5+i*.74,.04,6.+sin(i))
			state="Forage"
			action="peck"
		if state=="Fly":
			states[i]=state
			group_flight(i,b,t,dt)
			continue
		b.rotation.z=0
		if b.approach(dest,dt,8.6):
			b.pose("land" if b.position.distance_to(dest)<1.9 else "fly",dt,4.)
			states[i]="Approach"
			continue
		if state=="Build" and states[i]!=state:construction=mini(4,construction+1)
		if state=="Feed chicks":
			if states[i]!=state:deliveries+=1
			meal=true
		if state in ["Build","Feed chicks","Feeder"]:b.rotation.y=0 if dest.z>3.95 or state!="Feeder" else PI
		b.pose(action,dt,1.42 if action=="peck" else .71)
		states[i]=state
	if nesting:
		nest.visible=construction>0 or season>=48.
		nest.scale=Vector3.ONE*(1. if season>=48. else .3+construction*.175)
		for chick in young:
			chick.visible=season>=48.
			chick.rotation.y=PI
			chick.pose("beg" if meal else "rest",dt,1.6)
