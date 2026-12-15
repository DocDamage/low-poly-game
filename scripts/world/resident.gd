extends Node3D
## Local forward is -Z. All limb meshes are built around anatomical pivots.
const COATS:=["1c7684","c84936","455da1","df9030","416a4e","99547d","495160","369981","953a42","e8c89c","5e5093","bb6646"]
const SKINS:=["d88e61","f2b98f","935940","73432f","e7a777","ad6849","ffc99c","bf7651"]
const HAIRS:=["302428","462e27","241f28","a34a28","e1ae5e","61372b","352c32","43322e"]
const STYLES:=["Side sweep","Curls","High bun","Crop","Ponytail","Cap","Bob","Quiff"]
const OUTFITS:=["Zip jacket","Polo","Cardigan","Hoodie","Denim jacket","Striped tee"]
const INK:=Color("242234")
const IVORY:=Color("fff4da")
var material:ShaderMaterial
const PALETTE=preload("res://scripts/world/wardrobe.gdshader")
var hips:=Node3D.new()
var chest:MeshInstance3D
var head:MeshInstance3D
var thighs:=[]
var shins:=[]
var arms:=[]
var elbows:=[]
var skin:Color
var hair:Color
var coat:Color
var pants:Color
var trim:Color
var style:int
var outfit:int
var glasses:bool
var kid:bool
var beard:bool
var role:String
var identity:int
var seated:=false
var eating:=false
var phase:float
var custom:=false

func build(index:int,child:=false,player:Dictionary={},job:="") -> void:
	identity=index
	kid=child
	role=job
	custom=not player.is_empty()
	var seed_id:=absi(("resident/"+str(index)).hash())
	var rng:=RandomNumberGenerator.new()
	rng.seed=seed_id
	phase=rng.randf_range(0,TAU)
	style=int(player.get("style",index%8))
	outfit=int(player.get("outfit",rng.randi_range(0,5)))
	glasses=player.get("glasses",index%6==1)
	beard=player.get("beard",not child and style in [0,3,5,7] and index%3==0)
	skin=Color(player.get("Skin",SKINS[rng.randi_range(0,7)]))
	hair=Color(player.get("Hair",HAIRS[rng.randi_range(0,7)]))
	coat=Color(player.get("Coat",COATS[rng.randi_range(0,11)]))
	pants=Color(["24334c","4c3d43","354651","345784","594538"][index%5])
	trim=Color(["f4c668","f4eee1","e7a95d","d9f0e6"][index%4])
	if job=="chef":
		coat=IVORY
		outfit=1
		style=3
	elif job=="medical":
		coat=Color("358b99")
		outfit=1
	if not custom and not child and index%13==8:hair=Color("a8a2a1")
	material=ShaderMaterial.new()
	material.shader=PALETTE
	for key in ["skin","coat","hair","trim","pants"]:
		material.set_shader_parameter(key,get(key))
	add_child(hips)
	var stature:=rng.randf_range(0.94,1.045) if not kid else 0.713
	var width:=rng.randf_range(0.94,1.13)
	hips.scale=Vector3(width,1,width)*stature
	var pack:=int(kid or identity%7==4)
	var short:=int(outfit in [1,5])
	chest=piece(hips,"Body%d%d"%[6 if job=="chef" else outfit,pack],Vector3.ZERO)
	head=piece(chest,"Head%d%d"%[8 if job=="chef" else style,int(glasses)+2*int(beard)],Vector3(0,.566,0))
	if kid:head.scale=Vector3.ONE*1.14
	for s in [-1,1]:
		var thigh:=piece(hips,"Thigh",Vector3(.094*s,0,0))
		thighs.append(thigh)
		shins.append(piece(thigh,"Boot",Vector3(0,-.36,0)))
		var arm:=piece(chest,"Arm%d"%short,Vector3(s*.212,.424,0))
		arms.append(arm)
		elbows.append(piece(arm,("Left" if s<0 else "Right")+str(short),Vector3(0,-.27,0)))
	pose(0,0)
	set_process(true)

func piece(parent:Node3D,key:String,at:Vector3) -> MeshInstance3D:
	var node:=MeshInstance3D.new()
	node.mesh=load("res://scenes/street/"+key+".res")
	node.material_override=material
	parent.add_child(node)
	node.position=at
	return node

func pose(t:float,amount:float) -> void:
	var size_factor:=hips.scale.y
	hips.position.y=(0.798-0.025*absf(sin(t))*amount)*size_factor if not seated else (0.555 if kid else 0.58)
	chest.rotation.y=sin(t)*0.091*amount
	chest.rotation.x=-0.07*amount-0.06 if seated else -0.052*amount
	for i in 2:
		var a:=t+PI*i
		var swing:=sin(a)*amount
		var knee:=maxf(0,cos(a))*0.79*amount
		thighs[i].rotation.x=1.48 if seated else 0.47*swing+0.46*knee
		shins[i].rotation.x=-1.51 if seated else -knee
		arms[i].rotation.z=(-1 if i==0 else 1)*0.113
		arms[i].rotation.x=0.36 if seated else -0.35*swing-0.07
		elbows[i].rotation.x=0.76 if seated else 0.19+amount*0.22

func run_stride(t:float,pace:float):
	chest.rotation.x-=.17*pace
	hips.position.y+=.071*absf(cos(t))*pace
	for i in 2:
		var beat:=t+PI*i
		thighs[i].rotation.x+=.32*sin(beat)*pace
		shins[i].rotation.x-=.81*maxf(0.,cos(beat))*pace
		arms[i].rotation.x-=.45*sin(beat)*pace
		elbows[i].rotation.x+=.83*pace

func perform(action:String,t:float,power:float):
	var ease:=sin(clampf(t,0.,1.)*PI)
	match action:
		"photo","spell","fish":
			var cast:=power if action=="fish" else 0.
			chest.rotation.x-=.12*cast
			for i in 2:
				var side:=1. if i else -1.
				var cycle:=sin(t*15.+i*PI)
				arms[i].rotation.z=-side*.28
				if action=="photo":
					arms[i].rotation.x=1.04
					elbows[i].rotation.x=1.74
				elif action=="spell":
					arms[i].rotation.x=.85+.12*cycle+.27*power
					elbows[i].rotation.x=1.11+.18*power
				else:
					arms[i].rotation.x=.86+cast*1.15+cycle*.13
					elbows[i].rotation.x=.88+.22*cycle+.18*cast
		"wave":
			arms[1].rotation.z=ease*1.92
			elbows[1].rotation.x=ease*(1.24+.45*sin(t*18.))
		"reach","water":
			chest.rotation.x-=ease*(.62 if action=="water" else .2)
			arms[1].rotation.x+=ease*1.17
			elbows[1].rotation.x+=ease*.39
			arms[0].rotation.x+=ease*.55

func sit(meal:=false) -> void:
	seated=true
	eating=meal
	pose(0,0)

func _process(dt:float) -> void:
	if not is_visible_in_tree():return
	phase+=dt
	head.rotation.y=0.15*sin(phase*1.33)
	head.rotation.x=-0.045+0.033*sin(phase*2.26)
	chest.position.y=0.005*sin(phase*2.5)
	if eating:
		var lift:=pow(maxf(0,sin(phase*2.1)),2)
		arms[0].rotation.x=0.65+0.38*lift
		elbows[0].rotation.x=0.49+1.35*lift
		head.rotation.x-=lift*0.18

