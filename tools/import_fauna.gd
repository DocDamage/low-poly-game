extends SceneTree
func _initialize():
	DirAccess.make_dir_recursive_absolute("res://scenes/fauna")
	for species in ["Deer","Wolf","Squirrel"]:
		var doc:=GLTFDocument.new()
		var state:=GLTFState.new()
		var src:String="res://build/WildImport/Out/"+species+".glb"
		if doc.append_from_file(src,state)!=OK:
			quit(1)
			return
		var scene:=doc.generate_scene(state)
		var player:AnimationPlayer=scene.find_child("AnimationPlayer",true,false)
		print(species,player.get_animation_list())
		for name in player.get_animation_list():
			player.get_animation(name).loop_mode=Animation.LOOP_LINEAR
		var packed:=PackedScene.new()
		if not player.has_animation("Walk") or packed.pack(scene)!=OK or ResourceSaver.save(packed,"res://scenes/fauna/"+species+".scn",ResourceSaver.FLAG_COMPRESS)!=OK:
			quit(1)
			return
		scene.free()
	quit()
