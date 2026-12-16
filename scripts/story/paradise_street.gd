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
	var stone=Props.new()
	var glow=Props.new()
	stone.panel(Vector3(15,-.102,5),Vector3(133,.177,68),"424455")
	stone.panel(Vector3(15,-.05,-1.71),Vector3(130,.10,8.7),"b78e7e")
	stone.panel(Vector3(15,-.052,17.7),Vector3(130,.114,9.6),"aa8e80")
	for x in range(-38,75,2):
		stone.panel(Vector3(x,.003,.1),Vector3(.016,.004,5.1),"856961")
		stone.panel(Vector3(x,.003,2.551),Vector3(1.969,.055,.25),"dcbd94")
		if x%4==0:stone.panel(Vector3(x,-.011,7.57),Vector3(2.4,.003,.105),PEARL)
	stone.panel(Vector3(13,-.011,7.83),Vector3(115,.003,.064),"e2ac53")
	stone.panel(Vector3(13,.001,1.727),Vector3(113,.003,.016),"866961")
	for k in range(-4,9):
		var x:=float(8*k-1)
		_facade(stone,glow,x,-2.57,k,false)
		_facade(stone,glow,x,16.,k,true)
		if k%2==0:_palm(stone,x,13.6)
	# Layered silhouettes close both ends of the set beyond the boulevard.
	for side in [-1,1]:
		for k in 11:
			var tower:=Vector3((53.+26.*float(side>0)+6.*(k%3))*side,0,-26.+6.5*k)
			var height:=12.+1.43*(k*17%13)
			stone.panel(tower+Vector3.UP*(height*.5-1.),Vector3(7.,height+2.,6.9),"45566e" if k%2 else "655d76",.234)
			stone.panel(tower+Vector3.UP*height,Vector3(4.,2.79,5.6),"394a65")
			for floor_index in int(height/2.7):
				stone.panel(tower+Vector3(-side*3.51,2.+2.7*floor_index,0),Vector3(.052,.44,5.98),"9c7d82" if floor_index%3 else "cd947b")
	_stairs(stone)
	for k in 3:_shop(stone,glow,k)
	stone.bake(self)
	glow.bake(self,false)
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

func _facade(d,g,x:float,z:float,k:int,opposite:bool):
	var side:=-1. if opposite else 1.
	var height:=9.86+3.4*posmod(k*7,3)
	var color:String=["a36152","45656d","b26e55","b48c67","864d55","3b646b"][posmod(k,6)]
	d.panel(Vector3(x,height*.5,z-2.51*side),Vector3(7.994,height,5.02),color)
	d.panel(Vector3(x,height,z),Vector3(8,.265,.87),STEEL)
	d.panel(Vector3(x,3.31,z),Vector3(7.98,.165,.65),PEARL)
	d.panel(Vector3(x,1.618,z+.02*side),Vector3(7.58,2.881,.122),PINE)
	for col in 4:
		var wx:=x+col*1.84-2.76
		d.panel(Vector3(wx,1.528,z+.092*side),Vector3(1.611,2.026,.072),STEEL)
		d.panel(Vector3(wx,1.608,z+.167*side),Vector3(.043,2.1,.055),BRASS)
		for row in int((height-3.2)/3.3):
			var at:=Vector3(wx,4.998+3.26*row,z+side*.057)
			var warm:=(col*7+row*3+k)%5==0
			d.panel(at,Vector3(1.278,2.171,.129),"613941")
			d.panel(at+Vector3.BACK*side*.071,Vector3(1.117,2.017,.069),"254658")
			if warm:g.panel(at+Vector3.BACK*side*.111,Vector3(1.08,1.994,.014),"ffb36f")
			d.panel(at+Vector3.BACK*side*.139,Vector3(1.235,.098,.053),PEARL)
			d.panel(at+Vector3.BACK*side*.139,Vector3(.058,2.076,.053),PEARL)
			d.panel(at-Vector3.UP*1.071,Vector3(1.483,.104,.483),PEARL)
	if opposite or k>2 or k<0:
		d.panel(Vector3(x,2.971,z+.186*side),Vector3(7.47,.54,.157),STEEL)
		var nameplate:String=["LIDO  LOUNGE","OCEAN  BATHS","BLUE  FIN","P A R A D I S E","LAUNDRY","PALM  GRILL"][posmod(k,6)]
		_sign(nameplate,Vector3(x,2.98,z+.29*side),.008,PEARL,PI if opposite else 0.)
		for i in 15:
			d.panel(Vector3(x-3.451+i*.493,2.526,z+.69*side),Vector3(.49,.083,1.288),PEARL if i%2 else color,0.,Basis(Vector3.RIGHT,side*.211))

func _palm(d,x:float,z:float):
	d.drum(Vector3(x,3,z),.217,6,"89564a",Basis.IDENTITY,8,.63)
	for i in 8:
		var axis:=Basis(Vector3.UP,i*PI*.25)
		var start:=Vector3(x,5.96,z)
		var high:=start+axis*Vector3(1.27,.53+.253*(i%2),0)
		var finish:=start+axis*Vector3(2.78,-.79+.649*(i%2),0)
		var broad:=axis.z*.427
		var tint:=Color("235955" if i%2 else "338070")
		d.face(start,high+broad,finish,high-broad,tint)
		d.face(start,high-broad,finish,high+broad,tint.darkened(.2))

func _stairs(d):
	# Each footfall takes two treads of the exterior steel stair.
	for i in 36:
		var at:=Vector3(-10.65+.3*i,6.12-.17*i,-.54)
		d.panel(at-Vector3.UP*.035,Vector3(.319,.07,1.642),STEEL)
		d.panel(at+Vector3(.149,-.012,0),Vector3(.021,.029,1.651),BRASS)
	for z in [-1.339,.26]:
		var top:=Vector3(-10.8,6.12,z)
		var bottom:=Vector3(0,0,z)
		d.beam(top,bottom,.161,STEEL)
		d.beam(top+Vector3.UP,bottom+Vector3.UP,.047,"422a36")
		d.beam(top+Vector3.UP*.961,bottom+Vector3.UP*.961,.026,BRASS)
		for j in 13:
			var p:=top.lerp(bottom,j/12.)
			d.panel(p+Vector3.UP*.468,Vector3(.041,.975,.041),STEEL)
	for x in [-10.8,-7.2,-3.6]:
		var h:float=-x*6.12/10.8
		d.panel(Vector3(x,h*.5,-1.271),Vector3(.141,h,.141),STEEL)
		d.beam(Vector3(x,h-1.68,-1.271),Vector3(x,h,.21),.137,STEEL)
		d.panel(Vector3(x,h-.076,-1.05),Vector3(.139,.117,2.76),STEEL)
	d.panel(Vector3(-11.61,6.044,-1.11),Vector3(1.686,.152,2.877),STEEL)
	d.panel(Vector3(-11.61,7.205,-2.423),Vector3(1.359,2.147,.153),"34212c")
	d.panel(Vector3(-1.123,2.844,-1.879),Vector3(.102,5.688,.102),STEEL)
	d.panel(Vector3(-.474,3.151,-1.886),Vector3(2.449,.505,.109),PEARL)
	d.panel(Vector3(-.474,3.151,-1.823),Vector3(2.399,.459,.046),PINE)
	_sign("HARBOR ST",Vector3(-.474,3.151,-1.792),.0076,"fffbe8")
	d.panel(Vector3(-8.28,7.79,-1.96),Vector3(1.071,5.276,.463),"472639")
	_sign("H\nO\nT\nE\nL",Vector3(-8.28,7.79,-1.718),.018,"ff987a")

func _shop(d,g,k:int):
	var x:=3.91+4.643*k
	var color:String=["b14235","206165","bc6c32"][k]
	d.panel(Vector3(x,2.903,-2.318),Vector3(4.56,.63,.202),color)
	_sign(["CITRUS","FLOWERS","FRESH  FRUIT"][k],Vector3(x,2.946,-2.196),.009,PEARL)
	for i in 14:
		var paint:String=PEARL if i%2 else color
		var px:=x-2.139+.33*i
		d.panel(Vector3(px,2.525,-.935),Vector3(.33,.061,2.86),paint,0.,Basis(Vector3.RIGHT,.147))
		d.panel(Vector3(px,2.232,.48),Vector3(.33,.216,.039),paint)
		g.drum(Vector3(px,2.084,.469),.037,.077,"ffce88",Basis.IDENTITY,8)
	for s in [-1,1]:
		d.panel(Vector3(x+2.176*s,1.22,-.248),Vector3(.06,2.44,.06),"724034")
	d.panel(Vector3(x,.344,-.623),Vector3(4.111,.689,1.054),"643837")
	for i in 5:d.panel(Vector3(x,.095+.139*i,-.081),Vector3(4.113,.112,.034),"9d5840")
	d.panel(Vector3(x,.719,-.62),Vector3(4.271,.128,1.183),"d39158")
	for i in 5:
		if i==2 and k==0:continue
		var center:=Vector3(x-1.601+i*.804,.845,-.626)
		d.panel(center,Vector3(.783,.132,.962),"693d32")
		for s in [-1,1]:
			d.panel(center+Vector3(s*.375,.072,0),Vector3(.031,.169,.969),"e2ac71")
			d.panel(center+Vector3(0,.072,s*.462),Vector3(.738,.166,.031),"ca8a54")
		for j in 12:
			var at:=center+Vector3((j%3-1)*.221,.143,(floorf(j/3.)-1.5)*.209)
			if k==1:
				at.y+=.187+.082*sin(j*75.)
				d.beam(at,at-Vector3.UP*.293,.02,PINE)
			var hue:String=[["ef6820","ffab15","ffb728"],["e84c62","ffdc73","ee8183"],["8ea84a","e14435","f88418"]][k][i%3]
			d.drum(at,.067,.108,hue,Basis.IDENTITY,7,1.36)
			d.drum(at+Vector3.UP*.073,.091,.044,hue,Basis.IDENTITY,7,.529)

func _make_crate():
	crate=stage.group(self,STALL)
	var slats=Props.new()
	slats.panel(Vector3(0,.024,-.361),Vector3(.8,.048,.717),"875036")
	for s in [-1,1]:
		for i in 3:
			slats.panel(Vector3(.39*s,.056+.087*i,-.352),Vector3(.037,.068,.743),"df9e5c")
			slats.panel(Vector3(0,.056+.087*i,-.352+s*.348),Vector3(.765,.068,.03),"be733c")
	slats.bake(crate)
	var fruit=SphereMesh.new()
	fruit.radial_segments=10
	fruit.rings=5
	fruit.radius=.095
	fruit.height=.182
	for i in 20:
		var orange=stage.group(self)
		var rind=MeshInstance3D.new()
		rind.mesh=fruit
		var color=StandardMaterial3D.new()
		color.albedo_color=Color(FRUIT[i%FRUIT.size()])
		rind.material_override=color
		orange.add_child(rind)
		stage.block(orange,Vector3(.032,.018,.044),Vector3(0,.089,0),PINE)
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
