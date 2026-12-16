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
	Props.mount(self,"halld0")
	Props.mount(self,"hallg0",false)
	for s in [-1,1]:
		for i in 4:
			var z:=.841+3.062*i
			if i<3:
				var source=stage.glow(self,Vector3(s*1.263,2.171,z),3.45)
				source.light_energy=1.48
				source.light_color=Color("ffb76d")
			_side_door(s,z+1.47,307-2*i+int(s>0))
	_sign(self,"P A R A D I S E",Vector3(0,2.961,.139),.0079,CREAM)
	_sign(self,"H  O  T  E  L",Vector3(0,2.739,.14),.00377,"fda051")
	_sign(self,"3",Vector3(-1.122,1.673,.106),.013,CREAM)
	_sign(self,"F L O O R",Vector3(-1.122,1.305,.106),.00266,CREAM)
	spill=stage.glow(self,Vector3(.256,2.338,-.691),4.76)
	spill.light_color=Color("6ee9ff")
	_build_door()

func _sign(parent,words:String,at:Vector3,size:float,tint:String):
	var letters=stage.signpost(parent,words,at,size)
	letters.outline_size=0
	letters.modulate=Color(tint)
	return letters

func _side_door(s:int,z:float,number:int):
	var shift:=Vector3(1.588*s,1.217,z)
	var text=_sign(self,str(number),shift+Vector3(-.143*s,.368,0),.00384,BLACK)
	text.rotation.y=-s*PI*.5

func _build_door():
	door=stage.group(self,Vector3(-.679,0,.021))
	Props.mount(door,"halltrim0")
	_sign(door,"309",Vector3(.679,1.725,.161),.00574,"ffd17d")
	knob=stage.group(door,Vector3(1.19,1.123,.215))
	preload("res://scripts/story/location_art.gd").place(knob,"Knob")
