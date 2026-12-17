extends Node3D
## Channel 3½, New Avalon public access, in the Dead Air Building on the harbour's south shore.
## Walk in (or stand at the door) and press E to go on air: a talk show with interviews, absurd local
## commercials, or Live at Eleven. Art: tools/blender/public_access.py. The show itself: studio.gd.
const Studio=preload("res://scripts/quad/parks/studio.gd")
static var plan:Dictionary
var area:="tv"
var host
var cam
var hint:=""
var focus:=""
var clock:=0.
var beacon:MeshInstance3D
var on_air:Label3D

static func layout()->Dictionary:
	if plan.is_empty():plan=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/PublicAccess.json"))
	return plan

func build(root:Node3D,phone)->void:
	root.add_child(self)
	name="Channel"
	host=phone
	cam=phone.cam
	var data:=layout()
	add_child(load("res://data/locations/PublicAccess.glb").instantiate())
	on_air=label("ON AIR",Vector3(0,4.0,-10.47),.0095,Color("ff3b2e"))
	on_air.billboard=BaseMaterial3D.BILLBOARD_DISABLED
	on_air.rotation.y=PI
	on_air.modulate.a=.25
	beacon=MeshInstance3D.new()
	var bulb:=SphereMesh.new()
	bulb.radius=.45
	bulb.height=.9
	var hot:=StandardMaterial3D.new()
	hot.albedo_color=Color("ff3b2e")
	hot.emission_enabled=true
	hot.emission=Color("ff3b2e")
	hot.emission_energy_multiplier=3.
	bulb.material=hot
	beacon.mesh=bulb
	beacon.position=Vector3(data.mast[0],data.mast[1],data.mast[2])
	add_child(beacon)
	var lamp:=OmniLight3D.new()
	lamp.position=Vector3(0,6.5,1)
	lamp.omni_range=18.
	lamp.light_energy=1.6
	lamp.light_color=Color("fff1d6")
	add_child(lamp)

func label(text:String,at:Vector3,px:float,color:Color)->Label3D:
	var l:=Label3D.new()
	add_child(l)
	l.text=text
	l.position=at
	l.pixel_size=px
	l.font_size=64
	l.outline_size=10
	l.modulate=color
	l.billboard=BaseMaterial3D.BILLBOARD_FIXED_Y
	l.visibility_range_end=220.
	return l

func player()->Dictionary:
	return host.main.life.trade.player()

func book()->Dictionary:
	return player().get_or_add("channel",{"aired":0,"best":0,"shows":[]})

func tick(p_cam,dt:float)->void:
	cam=p_cam
	clock+=dt
	beacon.visible=fposmod(clock,1.6)<.8
	var live:bool=cam.activity is Studio and cam.activity.on_air
	on_air.modulate.a=1. if live else .25
	var q:=to_local(cam.current)
	var inside:=absf(q.x)<13.6 and q.z>-12.5 and q.z<9.6
	if live or cam.activity is Studio:
		focus=""
		hint=""
		return
	focus="studio" if inside or Vector2(q.x,q.z+13.).length()<5. else ""
	var b:=book()
	hint=("Channel 3½   /   Go on air"+("   •   %d shows aired, best %s viewers"%[int(b.aired),comma(int(b.best))] if int(b.aired)>0 else "   •   talk show, commercials or live news")) if focus!="" else ""

static func comma(n:int)->String:
	var s:=str(n)
	var out:=""
	for i in s.length():
		if i>0 and (s.length()-i)%3==0:out+=","
		out+=s[i]
	return out

func use()->bool:
	if focus!="studio":return false
	Studio.new().open(cam,self)
	return true
