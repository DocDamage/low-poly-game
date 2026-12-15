extends SceneTree
const ROOT="res://tools/blender/StreetSource/"
func _initialize():
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(ROOT+"Landmarks.glb",state)!=OK:
		quit(1)
		return
	var entries:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(ROOT+"landmarks.json"))
	var scene:=doc.generate_scene(state)
	DirAccess.make_dir_recursive_absolute("res://scenes/landmarks")
	for child in scene.get_children():
		var box:AABB=child.get_aabb()
		var item:Dictionary=entries[child.name]
		item.size=[box.size.x,box.size.y,box.size.z]
		item.origin=[-box.get_center().x,-box.position.y,-box.get_center().z]
		print(child.name," ",box)
		if ResourceSaver.save(child.mesh,"res://scenes/landmarks/"+child.name+".res")!=OK:
			quit(1)
			return
	var file:=FileAccess.open("res://scripts/world/landmark_catalog.gd",FileAccess.WRITE)
	file.store_string("extends RefCounted\n# Exported by tools/import_landmarks.gd\nconst ENTRIES="+JSON.stringify(entries,"\t",false)+"\n")
	file.close()
	scene.free()
	quit()