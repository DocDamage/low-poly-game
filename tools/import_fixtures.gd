extends SceneTree
const SRC="res://tools/blender/StreetSource/"
func _initialize():
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(SRC+"Fixtures.glb",state)!=OK:
		quit(1)
		return
	var scene:=doc.generate_scene(state)
	DirAccess.make_dir_recursive_absolute("res://scenes/fixtures")
	for child in scene.get_children():
		if ResourceSaver.save(child.mesh,"res://scenes/fixtures/"+child.name+".res")!=OK:
			quit(1)
			return
	print(scene.get_child_count()," Blender fixtures")
	scene.free()
	quit()

