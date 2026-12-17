extends Node3D
## Shared geometry, independent suspension hubs and paint. Local forward is -Z.
const PAINTS={"Cyan":"26b3b5","Blue":"3c64ad","Pink":"d07689","Purple":"7e5f99","Light Pink":"ecb1a9","Orange":"e9733c","Yellow":"eeaf37","Light Yellow":"f7d687","White":"e6e3d7","Red":"ad3033","Magenta":"ad4866"}
const FLEET=preload("res://scripts/world/fleet_specs.gd")
## Frontier Motors: flying, diving, walking, hovering and floating bodies with their own moving parts.
const FRONTIER=preload("res://scripts/world/frontier_specs.gd")
static var SPECS=_merged(FLEET.DATA,FRONTIER.DATA)
## Road fleet on wheels (the showroom sheets and street tests). Frontier Motors keeps its own list.
static var BODIES=FLEET.DATA.keys()
static var FRONTIER_BODIES=FRONTIER.DATA.keys()
static var WHEELS=_merged(FLEET.WHEELS,FRONTIER.WHEELS)
static var TYPES=_merged(FLEET.TYPES,FRONTIER.TYPES)
static var frontier_root:Node3D
var mode:="road"
var frontier:=false
var spinners=[]
var legs=[]
var flames=[]
var steered=[]
var stride:=0.
var airborne:=false
var burn:=0.
var rider
var fuel_free:=false
var crank:MeshInstance3D
var spec:Array
var length_m:float
static var shapes={}
var body:MeshInstance3D
var hubs=[]
var wheels=[]
var enamel
var stops
var beams
var phase=0.
var prev=Vector3.INF

# Saved city lots retain their placement reference and dimensions. Resolve the
# same body for the street, the driver's seat and a flatbed, without a reroll.
const LOTS={
	"Sedan":["Saloon","Sprint","Estate","Harrier","Solstice","Vertex","Comet","Ion","Flare","Patrol","Taxi"],
	"Hatchback":["Touring","Rally","Shuttle","Mesa","Surf","Kestrel"],
	"Compact Car":["Pip","Touring","Rally"],
	"Box Truck":["Parcel","Frost"],
	"Pickup":["Ranch","Summit","Canyon"],
	"SUV":["Ridgeline","Mesa"],
	"Delivery Van":["Courier"], "Police Car":["Patrol","Interceptor"],
	"Taxi":["Taxi"], "Ambulance":["Medic"], "Fire Truck":["Engine"],
	"Tow Truck":["Recovery"], "City Bus":["Metro"], "Garbage Truck":["Foundry"]
}

static func _merged(a:Dictionary,b:Dictionary)->Dictionary:
	var out:=a.duplicate()
	out.merge(b)
	return out

static func mode_of(style:String)->String:
	return FRONTIER.MODES.get(style,"road")

## The rider stays visible: bikes, the jetpack and the balloon basket.
static func carries_rider(style:String)->bool:
	return SPECS.has(style) and (SPECS[style][1]==0 or style in ["Zephyr","Marigold"])

static func lot_style(obj) -> String:
	if obj.layer=="vehicle":
		for kind in LOTS:
			if kind in obj.display_name:
				var choices=LOTS[kind]
				return choices[obj.uid.hash()%choices.size()]
	return ""

static func matches(obj):
	return lot_style(obj)!=""

static func load_library():
	if not shapes.is_empty():return
	var root=load("res://data/motors/AvalonMotors.glb").instantiate()
	for part in root.find_children("*","MeshInstance3D",true,false):shapes[String(part.name)]=part.mesh
	root.free()
	if not frontier_root and ResourceLoader.exists("res://data/motors/FrontierMotors.glb"):
		frontier_root=load("res://data/motors/FrontierMotors.glb").instantiate()

static func paint_for(obj,player):
	if obj.uid==player.get("vehicle","") and player.has("paint"):return Color(player.paint)
	var style=lot_style(obj)
	if style in ["Patrol","Taxi","Kestrel","Interceptor","Medic","Engine","Recovery","Metro","Foundry","Frost"]:
		return Color(SPECS[style][6])
	for key in PAINTS:
		if obj.display_name.begins_with(key+" "):return Color(PAINTS[key])
	return Color(SPECS[style][6])

func for_lot(obj,player):
	var size=obj.size*obj.scale
	return build(lot_style(obj),paint_for(obj,player),maxf(size.x,size.z))

func build(style,color,length):
	load_library()
	name="AvalonMotor"
	spec=SPECS[style]
	fuel_free=WHEELS[style] in ["Spokes","Roller"] or style=="Ion"
	length_m=length
	scale=Vector3.ONE*length/spec[0]
	if FRONTIER.DATA.has(style):return build_frontier(style,color)
	body=MeshInstance3D.new()
	body.name=style
	body.mesh=shapes[style]
	add_child(body)
	for i in body.mesh.get_surface_count():
		var mat=body.mesh.surface_get_material(i)
		if mat.resource_name not in ["Enamel","Stop","Lamp"]:continue
		var local=mat.duplicate()
		body.set_surface_override_material(i,local)
		match mat.resource_name:
			"Enamel":
				enamel=local
				enamel.albedo_color=color
			"Stop":stops=local
			"Lamp":beams=local
	if WHEELS[style]=="Spokes":
		crank=MeshInstance3D.new()
		crank.mesh=shapes.Crank
		crank.position.y=.32
		add_child(crank)
	for side in ([1.] if spec[1]==0 else [-1.,1.]):
		for axle in spec[3]:
			var hub=Node3D.new()
			hub.position=Vector3(spec[1]*side,spec[2],-axle)
			hub.scale=Vector3.ONE*(spec[2]/.344)
			add_child(hub)
			var wheel=MeshInstance3D.new()
			wheel.mesh=shapes[WHEELS[style]]
			hub.add_child(wheel)
			if side<0:wheel.rotation.y=PI
			wheels.append(wheel)
			if axle==spec[3][0]:hubs.append(hub)
	for light in [stops,beams]:
		light.emission_enabled=true
		light.emission=light.albedo_color
	animate(0.,0.,false,false)
	return self

func build_frontier(style,color):
	mode=mode_of(style)
	frontier=true
	body=frontier_root.find_child(style,false,false).duplicate()
	body.name=style
	body.transform=Transform3D.IDENTITY
	add_child(body)
	var locals={}
	for node in [body]+body.find_children("*","MeshInstance3D",true,false):
		for i in node.mesh.get_surface_count():
			var mat=node.mesh.surface_get_material(i)
			if not mat or mat.resource_name not in ["Enamel","Stop","Lamp","Flux"]:continue
			if not locals.has(mat.resource_name):locals[mat.resource_name]=mat.duplicate()
			node.set_surface_override_material(i,locals[mat.resource_name])
	enamel=locals.get("Enamel")
	if enamel:enamel.albedo_color=color
	stops=locals.get("Stop")
	beams=locals.get("Lamp")
	for light in [stops,beams]:
		if light:
			light.emission_enabled=true
			light.emission=light.albedo_color
	if locals.has("Flux"):
		locals.Flux.emission_enabled=true
		locals.Flux.emission=locals.Flux.albedo_color
		locals.Flux.emission_energy_multiplier=1.6
	for node in body.find_children("*","Node3D",true,false):
		var n:=String(node.name)
		var entry={"node":node,"base":node.basis,"angle":0.}
		if "_Wheel_" in n:
			entry.axis=Vector3.RIGHT
			entry.side=1. if node.position.x>=0 else -1.
			wheels.append(node)
			var tag:=n.get_slice("_Wheel_",1)
			if tag=="F" or tag.substr(1,1)=="F":steered.append(entry)
			spinners.append(entry)
		elif "_Fan_" in n or n.ends_with("_Prop"):
			entry.axis=Vector3.UP if style=="Skylark" else Vector3.FORWARD
			spinners.append(entry)
		elif "_Leg_" in n:
			entry.phase=0. if n.ends_with("FL") or n.ends_with("BR") else PI
			legs.append(entry)
		elif "_Flame" in n:
			flames.append(entry)
	animate(0.,0.,false,false)
	return self

func animate_frontier(distance,steer,dt):
	var radius:float=maxf(spec[2],.3)*scale.x
	phase=wrapf(phase-distance/radius,-PI,PI)
	var running:=airborne or mode in ["dive","hover","amphibious"]
	for entry in spinners:
		if "side" in entry:
			var turn:=Basis.IDENTITY
			if entry in steered:turn=Basis(Vector3.UP,-steer*.39)
			entry.node.basis=turn*entry.base*Basis(Vector3.RIGHT,phase*entry.side)
		else:
			entry.angle=wrapf(entry.angle+dt*(38. if running else 6.)+absf(distance)*2.,-PI,PI)
			entry.node.basis=entry.base*Basis(entry.axis,entry.angle)
	stride+=absf(distance)*1.15
	for entry in legs:
		var swing:=sin(stride+entry.phase)*.32*smoothstep(0.,.02,absf(distance))
		entry.node.basis=entry.base*Basis(Vector3.RIGHT,swing)
	for entry in flames:
		var heat:=burn if mode=="balloon" else (.35+burn*.65 if airborne else 0.)
		entry.node.visible=heat>.05
		entry.node.scale=Vector3(1,maxf(heat,.05),1)

func animate(distance,steer,brake,dark,speed:=0.,dt:=0.):
	if frontier:
		animate_frontier(distance,steer,dt)
		if stops:stops.emission_energy_multiplier=2.8 if brake else (.55 if dark else .08)
		if beams:beams.emission_energy_multiplier=2.4 if dark else .08
		if rider and mode=="road":rotation.z=lerpf(rotation.z,-.41*steer*smoothstep(.3,5.,absf(speed)),1.-exp(-dt*11.))
		return

	if crank:crank.rotation.x-=distance*.89
	if rider:
		rotation.z=lerpf(rotation.z,-.41*steer*smoothstep(.3,5.,absf(speed)),1.-exp(-dt*11.))
		if crank:
			for i in 2:
				var angle=crank.rotation.x+PI*i
				var down:float=spec[5]-1.02+.064-.32+.139*cos(angle)
				var reach:=.19-.139*sin(angle)
				var bend:=acos(clampf(Vector2(down,reach).length()/(.77*rider.hips.scale.y),0.,1.))
				rider.thighs[i].rotation.x=atan2(reach,down)+bend
				rider.shins[i].rotation.x=-2.*bend
	phase=wrapf(phase-distance/(spec[2]*scale.x),-PI,PI)
	for hub in hubs:hub.rotation.y=-steer*.39
	for wheel in wheels:wheel.rotation.x=phase*(1. if wheel.get_parent().position.x>=0 else -1.)
	stops.emission_energy_multiplier=2.8 if brake else (.55 if dark else .08)
	beams.emission_energy_multiplier=2.4 if dark else .08

func advance(dark):
	var travel=prev.distance_to(position) if prev.is_finite() else 0.
	prev=position
	animate(travel,0.,travel<.001,dark)

func mount(person):
	rider=person
	add_child(rider)
	var standing=spec[2]<.2
	if standing:
		rider.pose(0.,0.)
		rider.position=Vector3(0,.2,.07)
		if mode=="jet":
			rider.position=Vector3(0,0,-.17)
			body.position.y=.55
		elif mode=="balloon":rider.position=Vector3(.2,.06,.2)
	else:
		rider.sit()
		rider.position=Vector3(0,spec[5]-1.02+.064-rider.hips.position.y,.19)
		rider.chest.rotation.x=-.24
	for i in 2:
		var side=2*i-1
		rider.arms[i].rotation.x=1.03 if standing else 1.31
		rider.elbows[i].rotation.x=.53
		rider.arms[i].rotation.z=side*.12
		if standing:
			rider.thighs[i].rotation.x=.28*side
		else:
			rider.thighs[i].rotation.z=side*(.16 if crank else .39)
			rider.thighs[i].rotation.x=1.13
			rider.shins[i].rotation.x=-1.53
	animate(0.,0.,false,false)
