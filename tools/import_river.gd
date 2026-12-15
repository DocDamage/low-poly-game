extends SceneTree
func _initialize():
	for species in ["Rugs","Horse","Cow","Pig","Goat","Kangaroo","Cat","Rat","Bear","Tabby","Bulldog","Pinscher","Malamute","Shepherd","Labrador"]:
		var doc:=GLTFDocument.new()
		var state:=GLTFState.new()
		if doc.append_from_file("res://build/CritterImport/"+species+".glb",state)!=OK:
			quit(1)
			return
		var scene:=doc.generate_scene(state)
		if species=="Rugs":
			for item in scene.find_children("*","MeshInstance3D",true,false):
				var m:StandardMaterial3D=item.mesh.surface_get_material(0)
				m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				m.alpha_scissor_threshold=.47
				m.cull_mode=BaseMaterial3D.CULL_DISABLED
				print(item.name,item.mesh.get_aabb())
				assert(ResourceSaver.save(item.mesh,"res://scenes/street/"+item.name+".res",ResourceSaver.FLAG_COMPRESS)==OK)
		else:
			var player:AnimationPlayer=scene.find_child("AnimationPlayer",true,false)
			print(species,player.get_animation_list())
			for label in ["Walk","Run","Look","Idle"]:
				assert(player.has_animation(label))
			for label in player.get_animation_list():
				player.get_animation(label).loop_mode=Animation.LOOP_LINEAR
			var packed:=PackedScene.new()
			assert(packed.pack(scene)==OK)
			assert(ResourceSaver.save(packed,"res://scenes/fauna/"+species+".scn",ResourceSaver.FLAG_COMPRESS)==OK)
		scene.free()
	quit()
