extends Node3D
## Verse two, sampled on the same song clock as the surrounding street shots.
## No process callbacks, timers or simulated bodies. A seek reproduces the take.
const Hall=preload("res://scripts/story/paradise_hall.gd")
const Street=preload("res://scripts/story/paradise_street.gd")
const Coupe=preload("res://scripts/story/paradise_coupe.gd")
const Props=preload("res://scripts/story/paradise_props.gd")
const PARKED=Vector3(12,0,4.75)
const FORWARD=-PI*.5
var movie
var stage
var hall=Hall.new()
var street=Street.new()
var coupe=Coupe.new()
var hero
var ruth
var heels:Node3D
var lips:Node3D
var eyes:=[]
var key:OmniLight3D
var smoke:=[]
var tracks:=[]
var time:=0.

func setup(the_movie):
	movie=the_movie
	stage=movie.story.stage
	position=Vector3.UP*2450.
	add_child(hall)
	add_child(street)
	street.add_child(coupe)
	hall.setup(stage)
	street.setup(stage)
	coupe.setup(stage)
	coupe.position=PARKED
	coupe.rotation.y=FORWARD
	hero=movie.lead(self)
	ruth=stage.actor("Ruth",self)
	for actor in [hero,ruth]:
		actor.set_process(false)
		for s in [-1,1]:
			var lid=stage.group(actor.head,Vector3(.07*s,.16,-.184))
			var shape=Props.new()
			shape.drum(Vector3.ZERO,.034,.014,actor.skin.to_html(false),Basis(Vector3.RIGHT,PI*.5),12)
			shape.panel(Vector3(0,-.001,-.008),Vector3(.053,.004,.003),"633d38",0.,Basis(Vector3.BACK,.067*s))
			shape.bake(lid)
			eyes.append(lid)
	lips=stage.group(ruth.head,Vector3(0,.064,-.165))
	var mouth=Props.new()
	mouth.drum(Vector3.ZERO,.036,.006,"532330",Basis(Vector3.RIGHT,PI*.5),12)
	mouth.drum(Vector3(0,-.014,-.004),.015,.004,"cf6062",Basis(Vector3.RIGHT,PI*.5),10)
	mouth.bake(lips)
	_make_heels()
	_make_smoke()
	key=stage.glow(self,Vector3.ZERO,4.2)
	key.light_color=Color("ffe1c3")

func _make_heels():
	heels=stage.group(self)
	var d=Props.new()
	# The two ankle straps meet at the hand. A separate slope, toe cap,
	# lining and brass heel tip give each pump a legible side silhouette.
	for s in [-1,1]:
		var p:=Vector3(.022*s,-.135+.046*s,.058*s)
		d.beam(Vector3.ZERO,p+Vector3(-.043,.01,0),.013,"d94641")
		d.beam(Vector3.ZERO,p+Vector3(.012,.02,0),.013,"f56953")
		d.panel(p+Vector3(-.017,0,0),Vector3(.096,.054,.089),"b4253c",.031)
		d.panel(p+Vector3(-.011,.024,0),Vector3(.072,.019,.065),"ffc37d",.029)
		d.beam(p+Vector3(-.038,-.012,0),p+Vector3(-.051,-.142,0),.018,"86263d")
		d.panel(p+Vector3(-.051,-.14,0),Vector3(.023,.014,.024),"ffc875")
		d.panel(p+Vector3(.066,-.074,0),Vector3(.188,.026,.086),"e44045",.028,Basis(Vector3.BACK,-.723))
		d.panel(p+Vector3(.157,-.121,0),Vector3(.159,.042,.101),"db2c3d",.046)
		d.panel(p+Vector3(.161,-.089,0),Vector3(.116,.043,.094),"f94e4b",.039,Basis(Vector3.BACK,-.176))
		d.panel(p+Vector3(.168,-.146,0),Vector3(.153,.009,.082),"ffc190",.038)
	d.bake(heels)

func _make_smoke():
	var puff=SphereMesh.new()
	puff.radius=.5
	puff.height=1.
	puff.radial_segments=10
	puff.rings=5
	for i in 16:
		var cloud=MeshInstance3D.new()
		cloud.mesh=puff
		var m=StandardMaterial3D.new()
		m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		cloud.material_override=m
		cloud.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		street.add_child(cloud)
		smoke.append(cloud)
	for s in [-1,1]:
		tracks.append(stage.block(street,Vector3(1,.003,.21),PARKED+Vector3(-1.49,-.009,.889*s),"24222d"))

func sample(seconds:float):
	time=seconds
	var inside:=time<123.65
	hall.visible=inside
	street.visible=not inside
	heels.visible=time>=115.85 and time<133.78
	hero.visible=true
	ruth.visible=time>=115.85
	lips.visible=false
	if inside:
		_corridor()
	else:
		street.sample(time)
		coupe.position=PARKED
		coupe.rotation=Vector3(0,FORWARD,0)
		coupe.roof.show()
		coupe.drive(0.)
		coupe.steering.rotation.z=0.
		coupe.ignition.rotation.z=0.
		coupe.throttle.rotation.x=0.
		for side in [-1,1]:coupe.doors(side,0.)
		for puff in smoke:puff.hide()
		for track in tracks:track.hide()
		if time<130.50:_run()
		elif time<134.20:_slide()
		else:_cockpit()
	# Preserve the eye highlights between blinks, including on a glasses rig.
	var a:=maxf(_blink(113.49),maxf(_blink(116.08),_blink(122.44)))
	var b:=maxf(_blink(119.92),_blink(134.78))
	for i in eyes.size():
		var amount:=a if i<2 else b
		eyes[i].visible=amount>.01
		eyes[i].scale=Vector3(1.036,maxf(amount,.01),.72)
	if heels.visible:
		heels.global_position=ruth.elbows[1].to_global(Vector3(0,-.288,0))
		heels.rotation=Vector3(.21*sin(8.22*time),-.29+.183*sin(time*5.),.28*sin(7.*time))

func _blink(t:float)->float:
	return 1.-smoothstep(.013,.088,absf(time-t))

func _view(eye:Vector3,target:Vector3,fov:float,bank:=0.):
	movie.view(to_global(eye),to_global(target),fov,bank)
	key.light_energy=.92 if time<123.65 else 1.6
	key.position=target+(eye-target).normalized()*1.51+Vector3.UP*.661

func _anchor(actor)->Vector3:
	return to_local(actor.head.to_global(Vector3(0,.166,-.108)))

func _pose(actor,at:Vector3,yaw:float,phase:=0.,walk:=0.,sprint:=0.):
	actor.position=at
	actor.rotation=Vector3(0,yaw,0)
	actor.seated=false
	for i in 2:
		actor.arms[i].rotation=Vector3.ZERO
		actor.elbows[i].rotation=Vector3.ZERO
		actor.thighs[i].rotation=Vector3.ZERO
		actor.shins[i].rotation=Vector3.ZERO
	actor.chest.rotation=Vector3.ZERO
	actor.chest.position.y=.006*sin(time*3.38)
	actor.pose(phase,walk)
	if sprint>0:actor.run_stride(phase,sprint)
	actor.head.rotation=Vector3(.018*sin(time*3.12)+.137*sprint,0,0)

func _corridor():
	var approach:=clampf((time-109.75)/3.2,0.,1.)
	var listen:=smoothstep(112.96,114.08,time)*(1.-smoothstep(115.65,116.21,time))
	var back:=smoothstep(115.79,116.81,time)
	var entry:=smoothstep(115.94,117.66,time)
	var turn:=smoothstep(116.68,117.91,time)
	var opening:=smoothstep(115.81,116.32,time)
	hall.door.rotation.y=1.624*opening-.126*smoothstep(116.37,116.69,time)
	hall.knob.rotation.z=.451*smoothstep(115.66,115.95,time)*(1.-smoothstep(116.39,116.76,time))
	hall.spill.light_energy=2.99*opening
	var player:=Vector3(.346+.563*approach+.169*back,0,5.818-5.314*approach+1.293*back-.132*listen)
	var gait:=1.-smoothstep(.865,1.,approach)
	_pose(hero,player,-.103+.967*listen+1.524*back,time*7.86,gait+.71*sin(back*PI))
	hero.head.rotation.y=.324*listen+.34*sin(PI*back)
	hero.head.rotation.z=-.304*listen
	hero.chest.rotation.z=.126*listen
	hero.arms[0].rotation.x+=1.031*listen+.532*sin(PI*back)
	hero.elbows[0].rotation.x+=.955*listen+.819*sin(PI*back)
	hero.arms[0].rotation.z-=.332*listen
	if listen>0.:
		var hand:Vector3=hero.elbows[1].to_global(Vector3(0,-.281,0))
		Coupe.reach(hero,1,hand.lerp(to_global(Vector3(1.237,1.336,.118)),listen))
	_pose(ruth,Vector3(-.185+.059*turn,0,-.918+2.623*entry),-PI+1.512*turn,time*10.51,sin(PI*entry))
	ruth.arms[1].rotation=Vector3(.198+.324*sin(time*9.)*sin(entry*PI),0,.24)
	ruth.elbows[1].rotation.x=.586+.404*sin(entry*PI)
	ruth.arms[0].rotation.x+=1.245*sin(entry*PI)
	ruth.head.rotation.y=.258*sin(entry*PI)
	ruth.head.rotation.z=.108*sin(time*5.6)*sin(entry*PI)
	if time<112.95:
		var eye:=Vector3(-.341-.659*approach,1.217+.666*approach,8.078-5.364*approach)
		_view(eye,Vector3(.143,1.544+.471*approach,3.215*(1.-approach)),54.-6.*approach,-1.6+1.6*approach)
	elif time<115.85:
		var t:=(time-112.95)/2.9
		var face:=_anchor(hero)
		_view(Vector3(-.523+.418*t,1.511+.111*t,.318+.075*t),face+Vector3(0,-.014,-.087),37.-6.*t,1.7*t)
	elif time<117.97:
		var t:=(time-115.85)/2.12
		_view(Vector3(-.811+.425*t,1.095+.326*t,3.617+.794*t),Vector3(.155+.165*t,1.18,entry*1.476),46.+5.*t,-4.6*(1.-t))
	elif time<119.50:
		var t:=(time-117.97)/1.53
		var hand:=to_local(ruth.elbows[1].to_global(Vector3(0,-.288,0)))
		_view(hand+Vector3(.531-.228*t,-.062+.102*t,.916-.248*t),hand+Vector3(.041,-.108,0),32.-4.*t,-3.+3.*t)
	elif time<121.5:
		var t:=(time-119.50)/2.
		var word:=sin(PI*smoothstep(119.51,119.89,time))+.98*sin(PI*smoothstep(119.88,120.43,time))
		lips.visible=word>.074
		lips.scale=Vector3(.877+.151*word,.548*word,.804)
		ruth.head.rotation.z=.143-.151*word
		ruth.head.rotation.x=.062-.161*word
		ruth.head.rotation.y=.119-.401*smoothstep(.746,.983,t)
		ruth.chest.rotation.x=-.138*sin(PI*t)
		var face:=_anchor(ruth)
		_view(Vector3(1.256-.222*t,1.529+.049*t,2.419-.198*t),face+Vector3(.042,-.009,-.091),33.-3.*t)
	else:
		var t:=(time-121.50)/2.15
		var nod:=smoothstep(.433,.842,t)
		hero.head.rotation.x=-.111+.21*nod-.106*sin(PI*nod)
		hero.head.rotation.y=-.114+.51*smoothstep(.738,1.,t)
		hero.head.rotation.z=.077*(1.-nod)
		var face:=_anchor(hero)
		_view(Vector3(-.349+.357*t,1.417+.145*t,2.526-.241*t),face+Vector3(-.024,-.027,-.105),32.-4.*t)

func _run():
	var lead:=(time-127.2)*3.39+1.678
	_stride(ruth,lead,.851,0.)
	_stride(hero,lead-1.54,1.329,.29)
	if time<125.72:
		var t:=(time-123.65)/2.07
		var mid:Vector3=ruth.position.lerp(hero.position,.43)
		_view(mid+Vector3(4.615-t,2.51-1.313*t,7.267-1.83*t),mid+Vector3(.554,.774,0),47.-8.*t,3.1*t)
	elif time<127.20:
		var t:=(time-125.72)/1.48
		var mid:Vector3=ruth.position.lerp(hero.position,.33)
		_view(mid+Vector3(3.896-.942*t,1.282-.913*t,3.91-.729*t),mid+Vector3(.043,1.072,0),45.+5.*t,-3.7+3.7*t)
	elif time<128.37:
		var t:=(time-127.20)/1.17
		_view(Vector3(5.061+.967*t,1.71-.838*t,4.61-.723*t),Vector3(3.126+1.436*t,1.142-.394*t,.183+.914*t),43.+6.*t,2.7*t)
	elif time<129.62:
		var t:=(time-128.37)/1.25
		_view(Vector3(lead+.521,.144+.171*t,3.661+.351*t),Vector3(lead-.778,.39+.084*t,1.258),42.,-3.8+3.8*t)
	else:
		var t:=(time-129.62)/.88
		var mark:Vector3=ruth.position
		_view(mark+Vector3(3.16,1.438+.32*t,-1.351),mark+Vector3(-.362,.933,.128),44.+5.*t,-3.*t)

func _stride(actor,x:float,lane:float,delay:float):
	var stairs:=1.-smoothstep(-.62,.16,x)
	var veer:=smoothstep(-1.231,1.561,x)
	var reach:=smoothstep(8.89,13.1-1.54*float(actor==hero),x)
	var curb:=smoothstep(11.61-delay,12.26-delay,x)
	var z:=lerpf(-.541,lane,veer)+(3.277-lane)*reach
	var phase:=x*PI/.6+delay
	var jump:=sin(smoothstep(3.465,5.76,x)*PI)
	var heading:=.429*sin(PI*veer)+.649*sin(PI*reach)
	var ground:=maxf(0.,.084-x*6.12/10.8)
	_pose(actor,Vector3(x,ground+.328*jump+.051*sin(curb*PI),z),FORWARD-heading,phase,1.,1.)
	actor.head.rotation.x-=.234*stairs+.193*jump
	actor.chest.rotation.x+=.121*stairs
	actor.hips.position.y-=.117*stairs
	for i in 2:
		actor.thighs[i].rotation.x+=.343*jump
		actor.shins[i].rotation.x-=.493*jump
		if stairs>0:_step(actor,i,x,stairs)
		actor.arms[i].rotation.z+=(2*i-1)*(.449*jump+.188*stairs)
	if actor==ruth:
		actor.arms[1].rotation.z+=.23
		actor.elbows[1].rotation.x-=.25

# Lock each sole on alternate double treads. Solve from the hip to the
# moving contact point instead of running the flat-ground cycle on a slope.
func _step(actor,i:int,x:float,amount:float):
	var cycle:=fposmod(x+.15+.6*i,1.2)
	var travel:=1.2*smoothstep(.108,1.025,cycle)-cycle
	var lift:=.233*sin(PI*smoothstep(.03,1.075,cycle))
	var stature:float=actor.hips.scale.y
	var drop:float=(actor.hips.position.y+.567*travel-lift)/stature
	var lead:=(travel-.044)/stature
	var d:=clampf(Vector2(lead,drop).length(),.08,.7979)
	var thigh:=atan2(lead,drop)+acos(clampf((.36*.36+d*d-.438*.438)/(.72*d),-1.,1.))
	var shin:=acos(clampf((.36*.36+.438*.438-d*d)/(.72*.438),-1.,1.))-PI
	actor.thighs[i].rotation.x=lerpf(actor.thighs[i].rotation.x,thigh,amount)
	actor.shins[i].rotation.x=lerpf(actor.shins[i].rotation.x,shin,amount)

func _slide():
	var open_driver:=smoothstep(130.718,131.391,time)*(1.-smoothstep(132.489,133.03,time))
	var sit_driver:=smoothstep(131.383,132.657,time)
	var walk:=smoothstep(132.174,133.39,time)
	var sit_passenger:=smoothstep(133.296,134.2,time)
	var open_passenger:=smoothstep(132.639,133.276,time)*(1.-smoothstep(133.894,134.361,time))
	coupe.doors(-1,open_driver)
	coupe.doors(1,open_passenger)
	var start:=Vector3(11.321,0,3.277).lerp(Vector3(11.2,0,3.126),open_driver)
	_enter(hero,-1,start,sit_driver,open_driver,0.)
	if time<132.174:
		_hood()
	else:
		var approach:=Vector3(13.514-2.118*walk,0,6.124+.674*walk+.317*sin(walk*PI))
		_enter(ruth,1,approach,sit_passenger,open_passenger,sin(walk*PI))
	if time<132.474:
		var t:=(time-130.50)/1.974
		_view(Vector3(17.161-1.094*t,1.235+.882*t,3.13+4.132*t),Vector3(13.16,1.072+.224*sin(t*PI),3.812+2.103*t),41.+5.*t,-4.+7.*t)
	else:
		var t:=(time-132.474)/1.726
		_view(Vector3(14.781-4.445*t,2.228-.939*t,9.595-.334*t),Vector3(11.964,.877,5.91-.217*t),42.-4.*t,2.-2.*t)

func _hood():
	var t:=clampf((time-130.50)/1.674,0.,1.)
	var vault:=smoothstep(.0,.313,t)*(1.-smoothstep(.72,1.,t))
	var plant:=sin(PI*smoothstep(.006,.576,t))
	# The hips skim the bonnet. Both legs swing clear of its leading edge.
	var x:=12.865+.649*smoothstep(.0,.32,t)+.221*sin(PI*t)
	var z:=3.277+2.847*t
	_pose(ruth,Vector3(x,0,z),FORWARD-.67*(1.-vault),time*11.3,1.-vault)
	ruth.hips.position.y=lerpf(ruth.hips.position.y,1.087+.086*plant,vault)
	ruth.chest.rotation=Vector3(.171*vault,.263*sin(PI*t),.234*vault-.317*plant)
	ruth.head.rotation=Vector3(-.118*vault,-.473*vault,.19*plant)
	for i in 2:
		var kick:=(1.589+.493*i)*vault
		ruth.thighs[i].rotation.x=lerpf(ruth.thighs[i].rotation.x,kick,vault)
		ruth.shins[i].rotation.x=lerpf(ruth.shins[i].rotation.x,-.22-.41*i,vault)
	ruth.arms[0].rotation=Vector3(-.28,0,-.694*plant-.179)
	ruth.elbows[0].rotation.x=.156
	ruth.arms[1].rotation=Vector3(.229+.589*vault,0,.215+.857*vault)
	ruth.elbows[1].rotation.x=.712+.318*vault

func _enter(actor,side:int,start:Vector3,progress:float,opening:float,pace:float):
	var at:=start.lerp(coupe.transform*coupe.seat(side),progress)
	_pose(actor,at,lerp_angle(PI*.5 if side==1 else FORWARD,FORWARD,smoothstep(0.,.68,progress)),time*9.5,pace)
	var duck:=sin(PI*progress)
	actor.hips.position.y=lerpf(actor.hips.position.y,.58,progress)-.153*duck
	actor.chest.rotation.x-=.496*duck
	actor.head.rotation.x-=.331*duck
	actor.head.rotation.y+=.412*opening*side
	for i in 2:
		actor.thighs[i].rotation.x=lerpf(actor.thighs[i].rotation.x,1.736,progress)
		actor.shins[i].rotation.x=lerpf(actor.shins[i].rotation.x,-1.346,progress)
		actor.arms[i].rotation.x+=.347*progress
		actor.elbows[i].rotation.x+=.97*progress
	if progress>=.999:
		if side==-1:coupe.grip(actor)
	else:
		var hand:=1 if side==-1 else 0
		actor.arms[hand].rotation.x+=1.273*opening
		actor.elbows[hand].rotation.x+=.197*opening

func _passengers(look:float,point:float,press:float,twist:float):
	for actor in [hero,ruth]:
		var driver:bool=actor==hero
		var side:=-1 if driver else 1
		_pose(actor,coupe.transform*coupe.seat(side),FORWARD)
		actor.seated=true
		actor.pose(0.,0.)
		actor.chest.position.y=.005*sin(time*3.)
		for i in 2:
			var pedal:=press if driver and i==1 else 0.
			actor.thighs[i].rotation.x=1.779-.041*pedal
			actor.shins[i].rotation.x=-1.536+.211*pedal
			actor.arms[i].rotation=Vector3(.176,0,.122*(2*i-1))
			actor.elbows[i].rotation.x=1.147
	hero.chest.rotation.x-=.164*point
	hero.head.rotation.x-=.393*point
	hero.head.rotation.y=-.751*look
	ruth.chest.rotation=Vector3(-.043-.169*point,.322*look,.192*point)
	ruth.head.rotation=Vector3(-.033-.116*point,.724*look+.411*point,-.191*look)
	if point>0.:
		var hand:Vector3=ruth.elbows[0].to_global(Vector3(0,-.281,0))
		var indicate:=coupe.to_global(Vector3(-.134,.541,-.297))
		Coupe.reach(ruth,0,hand.lerp(indicate,point))
	coupe.grip(hero)
	if twist>0.:
		var handle:Vector3=coupe.ignition.to_global(Vector3(0,0,.089))
		var grip:Vector3=coupe.steering.to_global(Vector3(.177,.048,0))
		Coupe.reach(hero,1,grip.lerp(handle,twist))

func _cockpit():
	var glance:=smoothstep(134.228,134.682,time)*(1.-smoothstep(135.028,135.738,time))
	var point:=smoothstep(134.865,135.712,time)*(1.-smoothstep(136.65,137.348,time))
	var press:=smoothstep(136.454,136.902,time)
	var twist:=smoothstep(137.044,137.631,time)*(1.-smoothstep(138.186,138.932,time))
	coupe.doors(1,1.-smoothstep(133.894,134.361,time))
	coupe.ignition.rotation.z=-1.452*smoothstep(137.729,138.198,time)+.513*smoothstep(138.203,138.631,time)
	coupe.throttle.rotation.x=.376*press
	coupe.steering.rotation.z=.111*sin(5.617*time)*smoothstep(138.473,139.32,time)
	if time>=138.2:_launch()
	_passengers(glance,point,press,twist)
	if time<135.19:
		var t:=(time-134.2)/.99
		_inside(Vector3(.204-.127*t,1.279-.084*t,-1.564+.096*t),Vector3(.059-.048*t,1.146-.061*t,.079),37.+2.*t,-1.+2.*t)
	elif time<136.10:
		var t:=(time-135.19)/.91
		_inside(Vector3(.021,1.421-.071*t,.388-.086*t),Vector3(.031-.073*t,.743-.077*t,-.234),52.-4.*t,1.8*t)
	elif time<137.06:
		var t:=(time-136.1)/.96
		_inside(Vector3(.102,.342+.047*t,-.173-.033*t),Vector3(-.317,.252,-.454),32.-3.*t,-4.2)
	elif time<138.20:
		var t:=(time-137.06)/1.14
		_inside(Vector3(.113-.051*t,1.125-.056*t,.092-.038*t),Vector3(-.337,.846-.067*t,-.369),37.-3.*t,3.6*t)

func _inside(eye:Vector3,aim:Vector3,fov:float,bank:float):
	_view(coupe.transform*eye,coupe.transform*aim,fov,bank)

func _launch():
	var elapsed:=time-138.2
	var roll:=maxf(0.,elapsed-.553)
	var distance:=4.23*roll*roll
	coupe.position.x+=distance
	coupe.rotation.x=.029*sin(PI*smoothstep(.432,1.19,elapsed))
	coupe.drive(distance+5.24*smoothstep(.093,1.19,elapsed))
	for mark in tracks:
		mark.visible=distance>.005
		mark.scale.x=maxf(.01,minf(6.3,distance))
		mark.position.x=PARKED.x-1.49+.5*mark.scale.x
	for i in smoke.size():
		var age:=elapsed-.113-.047*i
		var puff=smoke[i]
		puff.visible=age>0 and age<1.431
		if not puff.visible:continue
		var size:=.16+age*(.564+.136*sin(i))
		puff.position=PARKED+Vector3(-1.52-.3*age-.447*sin(2.467*i)*age,.114+age*(.23+.15*cos(i)),(2*(i%2)-1)*(.967+.334*age))
		puff.scale=Vector3(1.296,.816,1.)*size
		puff.material_override.albedo_color=Color(.789,.839,.925,.337*(1.-age/1.431))
	if time<139.36:
		var t:=elapsed/1.16
		var rim:Vector3=coupe.position+Vector3(-1.49,.369,.966)
		_view(rim+Vector3(-.753-.962*t,-.121+.083*t,1.091+.613*t),rim+Vector3(.093*t,.031,0),46.-5.*t,3.2-3.*t)
	else:
		var t:=(time-139.36)/1.84
		var at:Vector3=coupe.position
		_view(at+Vector3(-5.193-4.31*t,.622+2.644*t,3.875-2.692*t),at+Vector3(1.043+4.*t,.734+.18*t,0),44.+6.*t,-2.4+2.4*t)
