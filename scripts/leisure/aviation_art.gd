extends RefCounted
## Fixed Blender assemblies in metres, forward -Z.
const Art=preload("res://scripts/story/location_art.gd")
const CREAM := "fff1d0"
const RED := "e34627"
const INK := "162d48"
const GOLD := "ffb833"
const MINT := "53fcd0"

static func part(parent:Node3D, at:=Vector3.ZERO) -> Node3D:
	var n := Node3D.new()
	parent.add_child(n)
	n.position = at
	return n

static func plane(parent:Node3D, _host, model:="Plane") -> Node3D:
	var art=preload("res://scripts/story/location_art.gd")
	art.place(parent,model)
	if model=="Meridian" or model in preload("res://scripts/leisure/heron.gd").JETS:return null
	if preload("res://scripts/leisure/rental_fleet.gd").MODELS[model][3]:
		art.place(parent,"TailRotor").position=Vector3(.28,.92,5.19)
		var main=art.place(parent,"MainRotor")
		main.position=Vector3(0,1.69,.21)
		return main
	var rotor=part(parent,Vector3(0,0,-2.99))
	art.place(rotor,"Propeller")
	return rotor

static func ring(parent:Node3D, radius:float, _width:float, tint:String) -> MeshInstance3D:
	var ring_mesh=Art.place(parent,"Ring0" if radius==1. else "Ring1")
	var mat=StandardMaterial3D.new()
	mat.albedo_color=Color(tint)
	ring_mesh.material_override=mat
	return ring_mesh

static func gate(parent:Node3D, radius:float, active:bool) -> Node3D:
	var n=Art.place(parent,"Skygate"+str(int(active)))
	n.scale=Vector3.ONE*radius/39.
	return n

static func canopy(parent:Node3D) -> Node3D:
	var lines=Art.place(parent,"Canopy")
	lines.position.y=1.24
	lines.hide()
	return lines

static func landing_pad(parent:Node3D, center:Vector3, radius:float) -> void:
	var pad=Art.place(parent,"Landing")
	pad.position=center
	pad.scale=Vector3.ONE*radius/34.
