extends SceneTree
## Survey the editable level for Blender. Export only the avenue mesh and its paint.
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run():
	for i in 12:await process_frame
	await current_scene.hud.start_role("Citizen")
	for i in 5:await process_frame
	var road=current_scene.editor.avenues
	var surface=road.surface.mesh.surface_get_arrays(0)
	var file=FileAccess.open("res://build/avenue_source.bin",FileAccess.WRITE)
	var vertices:PackedVector3Array=surface[Mesh.ARRAY_VERTEX]
	var paint:PackedColorArray=surface[Mesh.ARRAY_COLOR]
	print("Avenue survey ",vertices.size()," vertices ",road.routes.size()," routes ",road.junctions.size()," junctions ",road.bridge_count," bridge ",road.tunnel_count," tunnel")
	file.store_32(vertices.size())
	file.store_buffer(vertices.to_byte_array())
	file.store_buffer(paint.to_byte_array())
	file.close()
	file=FileAccess.open("res://build/avenue_source.json",FileAccess.WRITE)
	file.store_string(JSON.stringify({"key":road.survey_key(),"bridges":road.bridge_count,"tunnels":road.tunnel_count,"grid":road.w.city.grid_junctions,"flat":road.w.terrain.flat}))
	file.close()
	quit()
