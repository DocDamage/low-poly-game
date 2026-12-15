extends SceneTree
func _initialize():
	var source:="Residents" if "--cast" in OS.get_cmdline_user_args() else "HighStreet"
	if "--fittings" in OS.get_cmdline_user_args():source="ShopFittings"
	if "--harvest" in OS.get_cmdline_user_args():source="HarborHarvest"
	if "--field" in OS.get_cmdline_user_args():source="Field"
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file("res://tools/blender/StreetSource/"+source+".glb",state)!=OK:
		quit(1)
		return
	var scene:=doc.generate_scene(state)
	DirAccess.make_dir_recursive_absolute("res://scenes/street")
	for child in scene.get_children():
		print(child.name)
		if ResourceSaver.save(child.mesh,"res://scenes/street/"+child.name+".res")!=OK:
			quit(1)
			return
	scene.free()
	quit()