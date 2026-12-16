extends Node3D
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const PERCH=Vector3(4,2.92,3)
var sky
var serial=0
var free=false
var trips=[]
var pending=0.
var distant=false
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
var seed_visits={}
var age=-1
var partner=0
var attendant=0
func build(parent,at,kinds,coastal=false,wild=false,urban=false):
	parent.add_child(self)
	position=at
	sea=coastal
	tropical=wild
	free=urban
	nesting=not sea and not tropical and not free
	Animal.prepare()
	if nesting:
		partner=kinds.size()
		Animal.prop(self,"BirdGarden",Vector3.ZERO)
		nest=Animal.prop(self,"Nest",PERCH)
		for i in 2:
			var chick=Animal.new().spawn(self,kinds[0],PERCH+Vector3(.13*i-.065,.085,.01),i)
			chick.scale=Vector3.ONE*.49
			young.append(chick)
	elif sea:Animal.prop(self,"Breakwater",Vector3.ZERO)
	elif tropical:Animal.prop(self,"Roost",Vector3.ZERO)
	for i in (4 if free else 14):
		var pos=Vector3(i*1.84-10,8+i%3,cos(i*1.47)*6)
		if free:pos=roost(i)
		var key=kinds[i%kinds.size()]
		var b=Animal.new().spawn(self,key,pos,i)
		birds.append(b)
		velocities.append(Vector3.ZERO)
		states.append("Fly")
		trips.append({"active":false,"count":0,"depart":-1.,"goal":Vector3.ZERO,"activity":"","wait":0.,"remaining":0,"scan":0.,"cruise":0.})
	return self

func wire(i):
	var x=-10.+i*1.55
	return Vector3(x,7.52+.79*pow(x/13.,2),float(i%3)-1.)

func roost(i):
	if free:return Vector3((i-1)*.52,0.,0.)
	if sea:return Vector3((i%6)*2-5,.73,(i/6)*.33)
	if tropical:return Vector3(i*1.32-8.6,9.14,0)
	return wire(i)

func leg(i,b,route,going_home=false):
	route.wait=0.
	if going_home:
		b.rotation.x=0.
		route.goal=roost(i)
		route.activity="Return"
	else:
		var rng=RandomNumberGenerator.new()
		# A family shares feeding sites, but individual birds approach on separate tracks.
		rng.seed=serial*99041+route.count*127+b.species.hash()
		var next=sky.destination(self,b.species,b.global_position,rng)
		route.goal=to_local(next[0])
		route.activity=next[1]
		if free or sea:
			route.goal.x+=(i%3-1)*(.52 if not sea else 2.)
		route.count+=1
	route.active=true
	route.cruise=sky.clearance(b.global_position,to_global(route.goal),sea)-global_position.y
	route.scan=0.

func travel(i,b,t,dt,night):
	var route=trips[i]
	if not route.active:
		if night or t<route.depart:return false
		route.remaining=2+i%3
		leg(i,b,route)
	if night and route.activity!="Return":leg(i,b,route,true)
	if route.wait>0:
		route.wait-=dt
		states[i]=route.activity
		var fishing=route.activity=="Fish"
		if fishing and b.species in ["Puffin","Cormorant"]:
			var point=to_global(route.goal)
			var depth=sky.world.water.water_depth(Vector2(point.x,point.z))
			var progress=clampf(1.-route.wait/8.,0.,1.)
			var plunge=sin(progress*PI)
			b.position.y=route.goal.y-plunge*minf(depth*.83,3.6)
			b.rotation.x=-.77*sin(progress*TAU)
			states[i]="Dive" if plunge>.16 else "Fish"
			b.pose("fly" if b.species=="Puffin" else "look",dt,2.3)
		else:b.pose("peck" if fishing or route.activity=="Forage" else "look",dt,1.4 if fishing else .56)
		if route.wait<=0:
			b.rotation.x=0.
			b.position=route.goal
			route.remaining-=1
			leg(i,b,route,route.remaining<=0)
		return true
	var delta=route.goal-b.position
	var distance=Vector2(delta.x,delta.z).length()
	var speed=sky.SPEED.get(b.species,9.)
	if delta.length()<.19:
		velocities[i]=Vector3.ZERO
		b.position=route.goal
		b.rotation.z=0.
		if route.activity=="Return":
			route.active=false
			route.depart=t+12.+i%4*4.
			if seed_visits.has(i):seed_visits[i]=t+8.
			return false
		route.wait=(2.3 if b.species=="Tern" else 8.) if route.activity=="Fish" else 9.+i%6
		states[i]=route.activity
		return true
	route.scan-=dt
	if route.scan<=0:
		route.scan=.85
		route.cruise=sky.clearance(b.global_position,to_global(route.goal),sea)-global_position.y
	var altitude=maxf(route.goal.y,route.cruise+(i%4)*.52)
	var dive=route.activity=="Fish" and b.species in ["Tern","Pelican"]
	var aim=route.goal
	aim.y=lerpf(aim.y,altitude,smoothstep(0.,8. if dive else 20.,distance))
	var guide=aim-b.position
	var desired=guide.normalized()*speed
	if guide.y>6:desired.y=minf(desired.y,6.)
	# Climb before crossing a tall roof, then resume forward flight.
	if guide.y>10. and distance>20.:
		desired.x*=.32
		desired.z*=.32
	if distance>22:
		var separation=Vector3.ZERO
		var align=Vector3.ZERO
		var center=Vector3.ZERO
		var peers=0
		for j in birds.size():
			if i==j or states[j]!="Fly":continue
			var diff=birds[j].position-b.position
			var d=diff.length_squared()
			if d>196.:continue
			if d<6.:separation-=diff*4./maxf(.1,d)
			if b.species==birds[j].species:
				center+=diff
				align+=velocities[j]
				peers+=1
		if peers:desired=desired.lerp(align/peers,.17)+center*.09/peers
		desired=(desired+separation).limit_length(speed)
	var v=velocities[i].lerp(desired,1.-exp(-dt*3.))
	if distance<6.:v=delta.normalized()*speed
	velocities[i]=v
	b.position+=v.limit_length(delta.length()/maxf(dt,.001))*dt
	var yaw=atan2(-v.x,-v.z)
	b.rotation.z=lerpf(b.rotation.z,clampf(angle_difference(b.rotation.y,yaw),-.47,.47),minf(1.,dt*4.))
	b.rotation.y=lerp_angle(b.rotation.y,yaw,1.-exp(-dt*5.))
	var landing=delta.length()<2.4
	states[i]="Fly"
	var glide=(b.species in ["Tern","Gull","Pelican","Crow","Ibis"]) and fmod(t+i,7.)<4.8 and v.y<1.
	b.pose("land" if landing else "glide" if glide else "fly",dt,clampf(1.92/b.spec[1],1.3,7.))
	return true

func step(t,dt,hour):
	var night=hour<5.5 or hour>20.
	var season=fposmod(t,144.)
	if nesting:
		if season<age:
			construction=0
			attendant=partner if attendant==0 else 0
			if trips[attendant].active:leg(attendant,birds[attendant],trips[attendant],true)
		age=season
		meal=false
	distant=true
	for i in birds.size():
		var b=birds[i]
		b.visible=sky.enabled and sky.observer.distance_squared_to(b.global_position)<90000.
		if b.visible:distant=false
		if trips[i].depart<0.:trips[i].depart=t+(i*.4 if free else i*3.22)
		if nesting and t<refill_until and i in [2,3,4]:
			seed_visits[i]=refill_until
			if trips[i].active and trips[i].activity!="Return":leg(i,b,trips[i],true)
			trips[i].depart=maxf(trips[i].depart,refill_until)
		var cycle=fposmod(t+i*3.22,48.)
		var state="Fly"
		var action="look"
		var dest=wire(i)
		b.carry.hide()
		# One attending adult remains close to dependent chicks.
		var attending=nesting and i==attendant
		if not attending or trips[i].active:
			if travel(i,b,t,dt,night):continue
		if free:
			dest=roost(i)
			state="Roost"
			action="rest" if night else "look"
		elif sea:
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
		elif night or (cycle<9. and not attending and t>=seed_visits.get(i,-1.)):
			state="Perch"
			action="rest" if night else "look"
		elif attending:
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
		elif (cycle<15. and i%3!=0) or t<seed_visits.get(i,-1.):
			dest=Vector3((i%3-1)*.31,1.6,4.21 if i%2 else 3.79)
			state="Feeder"
			action="peck"
		elif cycle>41.:
			dest=Vector3(-5+i*.74,.04,6.+sin(i))
			state="Forage"
			action="peck"
		if state=="Fly":
			dest=roost(i)
			state="Perch" if nesting else "Roost"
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
