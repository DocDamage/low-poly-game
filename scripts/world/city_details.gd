extends RefCounted
static var parts={}
static func place(parent,key,at):
	if parts.is_empty():
		var library=load("res://data/locations/CityDetails.glb").instantiate()
		for item in library.find_children("*","MeshInstance3D",true,false):
			parts[str(item.name)]=item.mesh
		library.free()
	var model=MeshInstance3D.new()
	model.mesh=parts[key]
	parent.add_child(model)
	model.position=at
	return model
