extends RefCounted
static var meshes={}
static func put(parent,key,at:=Vector3.ZERO,yaw:=0.):
	if meshes.is_empty():
		var scene=load("res://data/locations/AfterDark.glb").instantiate()
		for n in scene.find_children("*","MeshInstance3D",true,false):meshes[String(n.name)]=n.mesh
		scene.free()
	var part=MeshInstance3D.new()
	part.mesh=meshes[key]
	part.name=key
	parent.add_child(part,true)
	part.position=at
	part.rotation.y=yaw
	return part

static func panel(parent,pos,size,tint):
	var n=put(parent,"Panel",pos)
	n.scale=size
	var m=StandardMaterial3D.new()
	m.albedo_color=Color(tint)
	n.material_override=m
	return n

static func line(n,a,b):
	var v=b-a
	n.position=(a+b)*.5
	if v.length()>.001:
		n.basis=Basis(Quaternion(Vector3.UP,v.normalized())).scaled_local(Vector3(1,v.length(),1))
