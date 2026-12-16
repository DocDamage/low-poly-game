extends Node3D
## Art deco hall at the top of the Paradise. The hinged door opens inwards.
const Props=preload("res://scripts/story/paradise_props.gd")
const BRASS="d79955"
const PINE="184447"
const PLUM="5c2836"
const BLACK="302838"
const CREAM="ffe1a2"
var stage
var door:Node3D
var knob:Node3D
var spill:OmniLight3D

func setup(the_stage):
	stage=the_stage
	var d=Props.new()
	var g=Props.new()
	d.panel(Vector3(0,-.078,4),Vector3(5.12,.15,17),"56332f")
	d.panel(Vector3(0,3.369,4),Vector3(5.24,.165,17),"44303e")
	d.panel(Vector3(0,3.257,5.9),Vector3(2.382,.071,11.881),PINE)
	d.panel(Vector3(0,.004,6),Vector3(2.227,.008,12),PLUM)
	for s in [-1,1]:
		d.panel(Vector3(1.24*s,1.65,-.074),Vector3(1.123,3.32,.137),PINE)
		d.panel(Vector3(1.77*s,1.65,5.91),Vector3(.14,3.32,11.92),"276066")
		d.panel(Vector3(1.673*s,.457,5.91),Vector3(.103,.911,11.92),BLACK)
		d.panel(Vector3(1.679*s,3.095,5.91),Vector3(.127,.247,11.91),BLACK)
		d.panel(Vector3(1.58*s,3.224,5.91),Vector3(.199,.117,11.91),BRASS)
		for y in [.093,.881,2.981]:
			d.panel(Vector3(1.604*s,y,5.91),Vector3(.081,.054,11.91),BRASS)
		for i in 15:
			d.panel(Vector3(1.61*s,.441,.41+i*.776),Vector3(.053,.797,.044),"9a583d")
			d.panel(Vector3(1.691*s,1.957,.41+i*.776),Vector3(.022,2.091,.022),"42746b")
			for sign in [-1,1]:
				var v:=Vector3(1.677*s,1.971,.41+i*.776)
				d.beam(v+Vector3.UP*.38,v+Vector3.BACK*.188*sign,.023,"66a28a")
				d.beam(v-Vector3.UP*.38,v+Vector3.BACK*.188*sign,.023,"66a28a")
		for x in [.858,.935,1.071]:
			d.panel(Vector3(x*s,.009,6),Vector3(.024,.003,11.998),BRASS)
		for i in 4:
			var z:=.841+3.062*i
			var lamp:=Vector3(s*1.487,2.171,z)
			d.panel(lamp,Vector3(.217,.777,.167),BLACK,.073)
			g.drum(lamp-Vector3.RIGHT*s*.098,.111,.558,CREAM,Basis.IDENTITY,8,.637)
			for y in [-.261,.232]:d.drum(lamp+Vector3(-.098*s,y,0),.129,.044,BRASS)
			if i<3:
				var source=stage.glow(self,lamp-Vector3.RIGHT*s*.224,3.45)
				source.light_energy=1.48
				source.light_color=Color("ffb76d")
			_side_door(d,s,z+1.47,307-2*i+int(s>0))
		for x in [.737,1.516]:
			d.panel(Vector3(s*x,1.316,.033),Vector3(.119,2.626,.142),BLACK)
			d.panel(Vector3(s*x,1.316,.11),Vector3(.048,2.626,.022),BRASS)
		for j in 5:
			d.panel(Vector3(s*(.916+.109*j),1.317,.031),Vector3(.019,2.631,.032),"60817a")
	for i in 11:
		var base:=Vector3(0,.011,.631+i*1.046)
		for side in [-1,1]:
			var axis:=Basis(Vector3.UP,PI*.25*side)
			d.panel(base+Vector3.RIGHT*.697*side,Vector3(.086,.007,.086),"d39d5c",0.,axis)
			d.panel(base+Vector3.RIGHT*.493*side,Vector3(.163,.006,.163),"863c43",0.,axis)
		for scale_factor in [.476,.282]:
			d.panel(base+Vector3.UP*(.001 if scale_factor<.3 else 0.),Vector3(scale_factor,.001,scale_factor),"783448" if scale_factor>.3 else PLUM,0.,Basis(Vector3.UP,PI*.25))
	d.panel(Vector3(0,2.824,-.074),Vector3(1.461,.981,.149),PINE)
	d.panel(Vector3(0,2.462,.048),Vector3(1.562,.14,.146),BLACK)
	d.panel(Vector3(0,2.541,.073),Vector3(1.622,.031,.116),BRASS)
	d.panel(Vector3(0,2.882,.05),Vector3(2.861,.603,.141),BLACK,.041)
	for y in [2.605,3.157]:g.panel(Vector3(0,y,.127),Vector3(2.77,.014,.015),"ffad69")
	_sign(self,"P A R A D I S E",Vector3(0,2.961,.139),.0079,CREAM)
	_sign(self,"H  O  T  E  L",Vector3(0,2.739,.14),.00377,"fda051")
	_sign(self,"3",Vector3(-1.122,1.673,.106),.013,CREAM)
	_sign(self,"F L O O R",Vector3(-1.122,1.305,.106),.00266,CREAM)
	# A strip of electric morning blue comes through the blinds behind Ruth.
	d.panel(Vector3(0,1.653,-4.118),Vector3(5.14,3.309,.149),"425b6c")
	for s in [-1,1]:d.panel(Vector3(s*2.47,1.68,-2.1),Vector3(.134,3.4,4.24),PINE)
	g.panel(Vector3(-.184,1.878,-4.023),Vector3(2.394,2.081,.049),"86dfe9")
	for i in 13:
		d.panel(Vector3(-.184,.852+i*.166,-3.94),Vector3(2.429,.057,.124),"234055",0.,Basis(Vector3.RIGHT,.251))
	d.panel(Vector3(-.184,1.878,-3.867),Vector3(.056,2.096,.071),BLACK)
	d.panel(Vector3(.348,.336,-2.886),Vector3(2.55,.673,.761),"522935",.087)
	d.panel(Vector3(.348,.688,-2.886),Vector3(2.61,.078,.82),BRASS,.078)
	d.bake(self)
	g.bake(self,false)
	spill=stage.glow(self,Vector3(.256,2.338,-.691),4.76)
	spill.light_color=Color("6ee9ff")
	_build_door()

func _sign(parent,words:String,at:Vector3,size:float,tint:String):
	var letters=stage.signpost(parent,words,at,size)
	letters.outline_size=0
	letters.modulate=Color(tint)
	return letters

func _side_door(d,s:int,z:float,number:int):
	var shift:=Vector3(1.588*s,1.217,z)
	d.panel(shift,Vector3(.119,2.434,1.36),BLACK)
	d.panel(shift-Vector3.RIGHT*s*.05,Vector3(.092,2.391,1.227),"72374a")
	d.panel(shift+Vector3(-.104*s,.368,0),Vector3(.071,.242,.412),BRASS)
	var text=_sign(self,str(number),shift+Vector3(-.143*s,.368,0),.00384,BLACK)
	text.rotation.y=-s*PI*.5
	d.panel(shift+Vector3(-.096*s,-.167,.433),Vector3(.19,.077,.065),BRASS)

func _build_door():
	door=stage.group(self,Vector3(-.679,0,.021))
	var trim=Props.new()
	trim.panel(Vector3(.679,1.207,0),Vector3(1.355,2.395,.083),"6c3543")
	for row in [[.467,.658],[1.664,1.481]]:
		trim.panel(Vector3(.679,row[0],.045),Vector3(1.167,row[1],.037),"a44f48")
		trim.panel(Vector3(.679,row[0],.061),Vector3(1.123,row[1]-.046,.029),"62303d")
		trim.panel(Vector3(.679,row[0],.081),Vector3(1.003,row[1]-.164,.031),"773b42")
	for i in range(-4,5):
		var a:=Vector3(.679,1.87,.101)
		trim.beam(a,a+Vector3(.091*i,.342-.012*i*i,0),.019,BRASS)
	trim.panel(Vector3(.679,1.725,.114),Vector3(.752,.359,.061),BRASS,.026)
	trim.panel(Vector3(.679,1.725,.146),Vector3(.701,.314,.018),BLACK)
	_sign(door,"309",Vector3(.679,1.725,.161),.00574,"ffd17d")
	trim.panel(Vector3(1.19,1.071,.105),Vector3(.127,.292,.031),BRASS)
	trim.drum(Vector3(1.19,1.123,.156),.058,.114,BRASS,Basis(Vector3.RIGHT,PI*.5))
	trim.bake(door)
	knob=stage.group(door,Vector3(1.19,1.123,.215))
	stage.block(knob,Vector3(.211,.043,.037),Vector3(-.082,0,0),"f3bd72")
