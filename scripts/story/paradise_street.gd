extends Node3D
## Scenery, moving background players and the vendor's tipping orange crate.
const Props=preload("res://scripts/story/paradise_props.gd")
const STEEL="283344"
const BRASS="cf9556"
const PINE="18595a"
const PEARL="ffe2b4"
const FRUIT=["f8791b","ffa727","f78919","ff9b24","f39228"]
const STALL=Vector3(3.87,.785,-.044)
var stage
var crate:Node3D
var oranges:=[]
var locals:=[]
var lamps:=[]

func setup(the_stage):
	stage=the_stage
	Props.mount(self,"streetstone0")
	Props.mount(self,"streetglow0",false)
	for k in range(-4,9):
		var x:=float(8*k-1)
		var title:String=["LIDO  LOUNGE","OCEAN  BATHS","BLUE  FIN","P A R A D I S E","LAUNDRY","PALM  GRILL"][posmod(k,6)]
		_sign(title,Vector3(x,2.98,15.71),.008,PEARL,PI)
		if k>2 or k<0:_sign(title,Vector3(x,2.98,-2.28),.008,PEARL)
	for k in 3:_sign(["CITRUS","FLOWERS","FRESH  FRUIT"][k],Vector3(3.91+4.643*k,2.946,-2.196),.009,PEARL)
	for i in 8:
		var p=stage.actor(["Anwar","Nia","Cal","Bea","Sal","Tess","Eddie","Pearl"][i],self)
		p.set_process(false)
		locals.append(p)
	_make_crate()
	for spot in [Vector3(4.2,2.2,.4),Vector3(11,2.52,.23),Vector3(-4.2,4.6,-1.4)]:
		var light=stage.glow(self,spot,5.2)
		light.light_energy=1.35
		lamps.append(light)

func _sign(words:String,at:Vector3,size:float,ink:String,yaw:=0.):
	var text=stage.signpost(self,words,at,size)
	text.modulate=Color(ink)
	text.outline_size=0
	text.rotation.y=yaw
	return text

func _make_crate():
	crate=stage.group(self,STALL)
	Props.mount(crate,"streetslats0")
	for i in 20:
		var orange=stage.group(self)
		preload("res://scripts/story/location_art.gd").place(orange,"Orange")
		oranges.append(orange)

func sample(t:float):
	var spill:=t-127.2
	crate.rotation.x=1.53*smoothstep(-.04,.47,spill)-.17*smoothstep(.51,.73,spill)
	for i in oranges.size():
		var o=oranges[i]
		var start:=Vector3((i%4-1.5)*.168,.183+.137*floorf(i/12.),-.104-.186*(floori(i/4.)%3))
		var delay:=.045+.026*(i*7%17)
		var dt:=clampf(spill-delay,0.,3.26)
		var turn:=Basis(Vector3.RIGHT,1.53*smoothstep(-.04,.47,delay))
		var origin:=STALL+turn*start
		var velocity:=Vector3(-1.9+.293*(i*11%19),0,1.67+.171*(i*7%13))
		var p:=origin+velocity*(dt-.153*dt*dt)
		var rise:=.32+.153*(i%6)
		var fall:=(rise+sqrt(rise*rise+19.62*(origin.y-.091)))/9.81
		# Segment the ballistic path at impact. Each bounce keeps 43% of the
		# normal speed, while rolling slows independently along the pavement.
		p.y=origin.y+rise*dt-4.905*dt*dt
		if dt>fall:
			var bounce:=dt-fall
			var v:=(9.81*fall-rise)*.43
			for j in 4:
				if bounce<=2*v/9.81:break
				bounce-=2*v/9.81
				v*=.43
			p.y=.091+maxf(0.,bounce*v-4.905*bounce*bounce)
		o.position=p if dt>0 else STALL+crate.basis*start
		o.basis=Basis(Vector3.UP.cross(velocity).normalized(),p.distance_to(origin)/.095)
	for i in locals.size():
		var actor=locals[i]
		var reaction:=smoothstep(.09,.38,spill-.06*i)*(1.-smoothstep(1.86,3.71,spill-.06*i))
		var walking:=i>3
		actor.position=[Vector3(3.44,0,-1.44),Vector3(8.91,0,-1.41),Vector3(12.32,0,-1.493),Vector3(.928,0,-.964),
			Vector3(4.566,0,5.381),Vector3(7.425,0,.322),Vector3(9.51,0,.257),Vector3(16.678,0,1.184)][i]
		if walking:
			actor.position.x+=(1.-2.*(i%2))*(clampf(spill-.24*i,-1.,0.)+.747*maxf(0.,spill-4.))
			actor.position.z+=reaction*(.328 if i%2==0 else -.248)
		actor.rotation.y=PI if not walking else lerp_angle((i%2-.5)*PI,PI,reaction)
		actor.pose(t*7.+i,.781*(1.-reaction) if walking else 0.)
		actor.head.rotation.y=.412*cos(.83*t+i)+reaction*.25
		actor.head.rotation.x=-.103-.271*reaction
		for arm in 2:
			actor.arms[arm].rotation.z+=(arm*2-1)*reaction*(.62+.125*i)
			actor.elbows[arm].rotation.x+=.92*reaction
