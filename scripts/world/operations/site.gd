extends Node3D
## Runtime nodes are rebuilt from a compact record in the city's save.
var ops
var game
var data:Dictionary
var kind:String
var title:String
var period:=60.0
var t:=0.0
var prev:=0.0
var state:=""
var actors:={}
var loops:={}
var status:Label3D
var root:=Node3D.new()
var blocks:Array[Rect2]=[]
const INK:=Color("263d50")
const CREAM:=Color("fbebc8")
const RED:=Color("cb473d")
const TEAL:=Color("147e80")
const GOLD:=Color("f9ac31")
const wood:=Color("a76032")
const GRASS:=Color("73a961")
const PAVE:=Color("a3a6a4")
const ROAD:=Color("485566")
const BLUE:=Color("4eb0c9")

func setup(owner_ops,record:Dictionary) -> void:
	ops=owner_ops
	game=ops.game
	data=record
	kind=data.kind
	title=ops.SITES[kind][0]
	position=WBUtil.arr_to_vec3(data.at)
	add_child(root)
	for key in ["elapsed","earned","count","mode","spent","stock"]:data.get_or_add(key,0)
	data.mode=int(data.mode)
	construct()
	t=fposmod(data.elapsed,period)
	prev=t
	status=placard(title,Vector3(0,8,0),0.42)
	status.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	status.visibility_range_end=122
	advance(0)

func construct() -> void:pass
func animate(_dt:float) -> void:pass
func action() -> void:pass
func mix() -> String:return ""
func control() -> String:return "Start"
func detail() -> String:return state

func advance(dt:float) -> void:
	prev=t
	data.elapsed+=dt
	t=fposmod(data.elapsed,period)
	loops.clear()
	animate(dt)
	for n in motors:n.advance(game.cinema.hour<6 or game.cinema.hour>=19)
	status.text=title+"   •   "+state
	status.visible=game.cinema.mode==""
	if kind not in ["Rail","Metro"]:
		for id in actors:actors[id].activity=state

func crossed(mark:float) -> bool:
	return (prev<mark and mark<=t) if prev<=t else (mark>prev or mark<=t)

func moving(n:Node3D,label:String,inside:="",perch:=Vector3(0,2,-1)) -> Node3D:
	actors[label]={"title":label,"node":n,"job":title+" • V view","activity":state,"points":true,"cabin":inside,"perch":perch,"site":data.id}
	return n

func build_node(at:=Vector3.ZERO,parent:Node3D=null) -> Node3D:
	var n:=Node3D.new()
	(parent if parent else root).add_child(n)
	n.position=at
	return n

func box(pos:Vector3,size:Vector3,c:Color,parent:Node3D=null,glow:=false) -> MeshInstance3D:
	return game.life._box(parent if parent else root,size,pos,c,glow)

func oval(pos:Vector3,size:Vector3,c:Color,parent:Node3D=null) -> MeshInstance3D:
	var n:=MeshInstance3D.new()
	n.mesh=preload("res://scenes/street/Facet.res")
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=c
	n.material_override=mat
	(parent if parent else root).add_child(n)
	n.scale=size
	n.position=pos
	return n

func placard(value:String,pos:Vector3,height:float,parent:Node3D=null) -> Label3D:
	var label:=Label3D.new()
	label.font_size=58
	label.outline_size=12
	label.modulate=CREAM
	label.outline_modulate=INK
	label.pixel_size=height/58
	label.text=value
	(parent if parent else root).add_child(label)
	label.position=pos
	return label

func z(zone:int,id:int) -> String:
	return "Zone_ (%d)::Vung%02d_Item_%03d"%[zone,zone,id]

const Motor=preload("res://scripts/world/avalon_motor.gd")
var motors=[]
func road_vehicle(style:String,pos:Vector3,length:float,yaw:=0.) -> Node3D:
	var n=Motor.new().build(style,Color(Motor.SPECS[style][6]),length)
	root.add_child(n)
	n.position=pos
	n.rotation_degrees.y=yaw
	motors.append(n)
	return n

func model(id:String,pos:Vector3,size:float,yaw:=0.0,parent:Node3D=null,solid:=false) -> Node3D:
	var n:=build_node(pos,parent)
	game.life.decorate(n,id,Vector3.ZERO,size)
	if not n.get_child_count():
		push_warning("Missing facility model "+id)
		return n
	n.rotation_degrees.y=yaw
	if solid:
		var dims:=WBUtil.arr_to_vec3(Catalog.get_asset(id).size)
		dims*=size/dims[dims.max_axis_index()]
		var extent:Vector3=n.basis.x.abs()*dims.x+n.basis.z.abs()*dims.z
		block(pos,extent.x,extent.z)
	return n

func block(pos:Vector3,w:float,d:float) -> void:
	blocks.append(Rect2(pos.x-w*0.5,pos.z-d*0.5,w,d).grow(0.28))

func person(at:Vector3,index:int,yaw:=0.0,child:=false,parent:Node3D=null) -> Node3D:
	var n:Node3D=game.life._person(index,child)
	(parent if parent else root).add_child(n)
	n.position=at
	n.rotation_degrees.y=yaw
	return n

func sound(event:String,at:=Vector3.ZERO,gain:=0.78) -> void:
	if not game.life.running and not ops.manual:return
	var audio=game.soundscape
	if game.cinema.room or audio.focus.distance_to(to_global(at))>90:return
	if audio.available(event,160):audio.play(event,to_global(at),"",gain)

func loop(key:String,event:String,n:Node3D,gain:=0.6) -> void:
	loops[key]={"event":event,"node":n,"gain":gain}

func earn(units:int,value:int,what:String) -> void:
	data.count+=units
	data.earned+=value
	ops.transaction(value)
	if units>0 and (data.count==units or data.count%100==0):ops.news(title+" • %d %s"%[units,what])

func board(maximum:int,fare:int) -> int:
	var riders:=mini(maximum,ceili((game.life.population+game.life.tourists.size())*0.12))
	if riders>0:earn(riders,riders*fare,"passengers")
	return riders

func yard(w:float,d:float,color:=PAVE) -> void:
	box(Vector3(0,-0.08,0),Vector3(w,0.24,d),color)
	for side in [-1,1]:
		box(Vector3(0,0.06,side*(d/2-0.18)),Vector3(w,0.12,0.32),CREAM)
		for i in 3:
			var x:float=(i-1)*(w/2-1)
			preload("res://scripts/world/city_details.gd").place(root,"YardLight",Vector3(x,.04,side*(d/2-1)))

func tree(x:float,y:float,depth:float,length:=6.0) -> Node3D:
	return model("@local/HanX Park::Tree_"+["Maple","Cherry_Blossom","Round_Large"][absi(int(x+depth))%3],Vector3(x,y,depth),length)

