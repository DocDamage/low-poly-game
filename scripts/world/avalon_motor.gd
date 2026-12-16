extends Node3D
## Shared geometry, independent suspension hubs and paint. Local forward is -Z.
const PAINTS={"Cyan":"26b3b5","Blue":"3c64ad","Pink":"d07689","Purple":"7e5f99","Light Pink":"ecb1a9","Orange":"e9733c","Yellow":"eeaf37","Light Yellow":"f7d687","White":"e6e3d7","Red":"ad3033","Magenta":"ad4866"}
const SPECS=preload("res://scripts/world/fleet_specs.gd").DATA
static var BODIES=SPECS.keys()
const WHEELS=preload("res://scripts/world/fleet_specs.gd").WHEELS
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

func animate(distance,steer,brake,dark,speed:=0.,dt:=0.):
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
