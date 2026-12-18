extends Node3D
## Local forward is -Z. All limb meshes are built around anatomical pivots.
const COATS:=["1c7684","c84936","455da1","df9030","416a4e","99547d","495160","369981","953a42","e8c89c","5e5093","bb6646"]
const SKINS:=["d88e61","f2b98f","935940","73432f","e7a777","ad6849","ffc99c","bf7651"]
const HAIRS:=["302428","462e27","241f28","a34a28","e1ae5e","61372b","352c32","43322e"]
const STYLES:=["Side sweep","Curls","High bun","Crop","Ponytail","Cap","Bob","Quiff","Watch cap","Long bob","Twin knots","Fringe","Crest","Cloud","Waves","Braids","Receding","Shaved","Pageboy","Long waves","Curtain bangs","Half knot","Side part","Soft fade","Silver streak","Cornrows","Long locs","Braided bun"]
const OUTFITS:=["Zip jacket","Polo","Cardigan","Hoodie","Denim jacket","Striped tee","Dockside"]
const INK:=Color("242234")
const IVORY:=Color("fff4da")
const HARBOR={"style":8,"outfit":6,"glasses":false,"beard":true,"long_beard":true,"Skin":"edb18c","Hair":"684b3d","Knit":"c35433","Iris":"83aba6","Whiskers":"b3a89c","Coat":"272733","Pants":"364357","head_scale":1.2,"build_scale":1.1}
const PARTS={
	"Jaw":["Soft","Square","Tapered","Round","Heart"],
	"Gaze":["Bright","Almond","Downturned","Narrow","Wide","Relaxed"],
	"Brow":["Classic","Fine","Arched","Straight","High","Bold"],
	"Nose":["Button","Petite","Broad","Long","Wide"],
	"Mouth":["Smile","Pensive","Smirk","Grin","Neutral"],
	"Mark":["Clear","Freckles","Sun spots","Beauty marks","Face paint"],
	"Ear":["None","Studs","Pearls","Hoops","Drops","Threads"],
	"Specs":["None","Round","Square","Wire","Shades","Aviators","Readers","Acetate","Cat eye","Oversize","Oval","Midnight","Blue mirror","Rose tint","Sepia","Forest lens"],
	"Hat":["None","Ball cap","Wide brim","Pom knit","Headband","Headphones","Top hat","Beret","Garden hat","Fedora","Sun hat","Boater","Visor","Crown"],
	"Neck":["None","Scarf","Cowl","Chain","Medallion","Pendant"],
	"Bag":["None","Day pack","Trail pack","Crossbody","Satchel"],
	"Layer":["None","Pockets","Brass vest","Braces","Dress straps"],
	"Shoe":["Classic","Trainers","High tops","Boots","Oxfords","Runners","Flip flops","Sandals","Riding boots","Court shoes","Skate shoes","Field boots","Floral sneakers"],
	"Shirt":["Base outfit","Crew tee","Sailor tee","Polo","Field shirt","Track jersey","Tux shirt","Business tie","Island print","Plaid","Rash guard","Rugby","Bow & braces","Hooded top","Varsity","Safari","Sash tee"],
	"Outer":["No coat","Blazer","Peacoat","Trench","Puffer","Quilted","Dinner jacket","Parka","Moto jacket","Rose coat"],
	"Leg":["Original","Slim jeans","Cargo","Suit pants","City shorts","Board shorts","Utility","Track pants","Pinstripe","Swim shorts","Carpenter","Tennis shorts","Flares"],
	"Sock":["Bare","Ankle","Crew","Team","Ribbed","Knee high","Cuffed"],
	"Cape":["No cape","Shoulder","Drape","Regal","Scalloped","Evening","Chevron"]
}
const APPEARANCE=["ShirtLogo","SockLogo","HatLogo","OuterColor","CapeColor","ShoeColor","SockColor","Trim","height_scale","face_width","face_length","eye_size","nose_size","Skin","Coat","Hair","style","outfit","glasses","beard","long_beard","Iris","Knit","Whiskers","Pants","head_scale","build_scale"]
static var library={}
var iris:Color
var knit:Color
var whiskers:Color
var long_beard:bool
var material:ShaderMaterial

static func appearance(player:Dictionary)->Dictionary:
	var result={}
	for key in APPEARANCE+PARTS.keys():
		if player.has(key):result[key]=player[key]
	if not result.has("style"):result.merge(HARBOR)
	return result

static func load_cast():
	if not library.is_empty():return
	var root=load("res://data/cast/HarborCast.glb").instantiate()
	for part in root.find_children("*","MeshInstance3D",true,false):
		library[String(part.name)]=part.mesh
	root.free()

func accessory(parent:Node3D,key:String)->MeshInstance3D:
	var node=MeshInstance3D.new()
	node.name=key
	node.mesh=library[key]
	node.material_override=material
	parent.add_child(node)
	return node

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

func fitted(parent,key,player):
	var index=clampi(int(player.get(key,0)),0,PARTS[key].size()-1)
	if index==0 and key not in ["Jaw","Gaze","Brow","Nose","Mouth"]:return null
	return accessory(parent,"Frames" if key=="Specs" and index==1 else key+str(index))

func badge(parent,value:String,at:Vector3,width:float):
	if value.is_empty():return
	var label=Label3D.new()
	label.text=value.to_upper()
	label.font_size=48
	label.pixel_size=width/maxf(1.,ThemeDB.fallback_font.get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1,48).x)
	label.outline_size=6
	label.modulate=trim
	label.position=at
	label.rotation.y=PI
	label.visibility_range_end=14.
	parent.add_child(label)

func fabric(node,key,player):
	if node and player.has(key):
		var tint=material.duplicate()
		tint.set_shader_parameter("knit",Color(player[key]))
		node.material_override=tint
	return node

func build(index:int,child:=false,player:Dictionary={},job:="") -> void:
	identity=index
	kid=child
	role=job
	custom=not player.is_empty()
	var hero=index==37 and custom
	if hero:player=appearance(player)
	load_cast()
	var seed_id:=absi(("resident/"+str(index)).hash())
	var rng:=RandomNumberGenerator.new()
	rng.seed=seed_id
	phase=rng.randf_range(0,TAU)
	style=clampi(int(player.get("style",index%8)),0,STYLES.size()-1)
	outfit=clampi(int(player.get("outfit",rng.randi_range(0,5))),0,OUTFITS.size()-1)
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
	long_beard=player.get("long_beard",false)
	iris=Color(player.get("Iris",["779997","ae8050","967462","7893b5"][index%4]))
	knit=Color(player.get("Knit","c35433"))
	whiskers=Color(player.get("Whiskers",hair.to_html()))
	pants=Color(player.get("Pants",pants.to_html()))
	trim=Color(player.get("Trim",trim.to_html()))
	material=ShaderMaterial.new()
	material.shader=PALETTE
	for key in ["skin","coat","hair","trim","pants","iris","knit","whiskers"]:
		material.set_shader_parameter(key,get(key))
	add_child(hips)
	var stature:=rng.randf_range(0.94,1.045) if not kid else 0.713
	var width:=clampf(player.get("build_scale",rng.randf_range(0.94,1.13)),.85,1.24)
	hips.scale=Vector3(width,clampf(player.get("height_scale",1.),.89,1.12),width)*stature
	var pack:=int(kid or identity%7==4)
	var short:=int(outfit in [1,5,6])
	var shirt=int(player.get("Shirt",0))
	var jacket=int(player.get("Outer",0))
	if shirt>0 and job!="chef":
		chest=fitted(hips,"Shirt",player)
		short=int(shirt in [1,2,3,5,8,10,11,14,16])
		badge(chest,player.get("ShirtLogo",""),Vector3(0,.293,-.158),.264)
	elif outfit==6 and job!="chef":chest=accessory(hips,"Dockside")
	else:chest=piece(hips,"Body%d%d"%[6 if job=="chef" else outfit,pack],Vector3.ZERO)
	if custom:
		head=fitted(chest,"Jaw",player)
		for part in ["Gaze","Brow","Nose","Mouth","Mark","Ear"]:
			var piece_node=fitted(head,part,player)
			if part in ["Gaze","Nose"]:
				var factor:float=clampf(player.get("eye_size" if part=="Gaze" else "nose_size",1.),.8,1.2)
				piece_node.scale=Vector3(factor,1.,factor)
				piece_node.position.y=(1.-factor)*(.2 if part=="Gaze" else .145)
		for part in ["Bag","Layer","Neck"]:fitted(chest,part,player)
		fabric(fitted(chest,"Outer",player),"OuterColor",player)
		fabric(fitted(chest,"Cape",player),"CapeColor",player)
	else:head=accessory(chest,"Face")
	head.position=Vector3(0,.542,0)
	head.scale=Vector3.ONE*clampf(player.get("head_scale",1.23 if kid else 1.13),.87,1.32)
	head.scale.x*=clampf(player.get("face_width",1.),.87,1.12)
	head.scale.y*=clampf(player.get("face_length",1.),.88,1.12)
	var hat=int(player.get("Hat",0))
	var cut=9 if job=="chef" else (style+1 if style>=9 else style)
	if hat in [1,2,3,6,7,8,9,10,11] and job!="chef":
		cut=10 if style in [2,4,6,9,10,11,15] else 17
	if cut!=18:accessory(head,"Cut"+str(cut))
	if custom:
		fitted(head,"Hat",player)
		if hat>0:badge(head,player.get("HatLogo",""),Vector3(0,.422,-.291),.24)
	if player.has("Specs"):
		glasses=player.Specs>0
		fitted(head,"Specs",player)
	elif glasses:accessory(head,"Frames")
	if beard:accessory(head,"Mariner" if long_beard else "Scruff")
	for s in [-1,1]:
		var leg=clampi(int(player.get("Leg",0)),0,12)
		var thigh=accessory(hips,"Leg"+str(leg)) if leg else piece(hips,"Thigh",Vector3.ZERO)
		thigh.position.x=.094*s
		thighs.append(thigh)
		if leg or int(player.get("Sock",0))>0 or int(player.get("Shoe",0))>0:
			var shin=accessory(thigh,"Calf"+str(maxi(1,leg)))
			shin.position.y=-.36
			shins.append(shin)
			var sock=fabric(fitted(shin,"Sock",player),"SockColor",player)
			if sock:badge(sock,player.get("SockLogo","").left(3),Vector3(0,-.242,-.098),.094)
			fabric(accessory(shin,"Shoe"+str(clampi(int(player.get("Shoe",0)),0,12))),"ShoeColor",player)
		else:shins.append(piece(thigh,"Boot",Vector3(0,-.36,0)))
		var arm:=piece(chest,"Arm%d"%short,Vector3(s*.212,.424,0))
		arms.append(arm)
		elbows.append(piece(arm,("Left" if s<0 else "Right")+str(short),Vector3(0,-.27,0)))
		if jacket:
			fabric(accessory(arm,"JacketArm"),"OuterColor",player)
			fabric(accessory(elbows.back(),"JacketCuff"),"OuterColor",player)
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
	if has_node("Motion"):
		get_node("Motion").perform(action,t,power)
		return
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

