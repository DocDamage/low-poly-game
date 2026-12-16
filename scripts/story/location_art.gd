extends RefCounted
## Keep the imported mesh resources shared while individual sites stream in and out.
class SiteBuilding extends Node3D:
	var uid:String
	var layer="structure"
	var extra={}
	var shell:MeshInstance3D
	func world_aabb()->AABB:
		return shell.global_transform*shell.get_aabb()

static var library={}
static func mesh(key:String)->Mesh:
	if library.is_empty():
		var catalog=load("res://data/locations/AvalonLocations.glb").instantiate()
		for part in catalog.find_children("*","MeshInstance3D",true,false):
			library[String(part.name)]=part.mesh
		catalog.free()
	return library[key]

static func place(parent:Node3D,key:String)->MeshInstance3D:
	var instance=MeshInstance3D.new()
	instance.name=key
	instance.mesh=mesh(key)
	parent.add_child(instance,true)
	var index=0
	while library.has(key+"Building"+str(index)):
		var building=SiteBuilding.new()
		building.uid=key+"Building"+str(index)
		building.name=building.uid
		instance.add_child(building)
		building.add_to_group("breakable_sites")
		building.shell=MeshInstance3D.new()
		building.shell.mesh=library[building.uid]
		building.add_child(building.shell)
		index+=1
	return instance
