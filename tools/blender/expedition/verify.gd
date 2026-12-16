## Run from the project root with
## godot --headless --path tools/blender/expedition --script verify.gd
## This deliberately loads the binary scenes directly, without imported resources.
extends SceneTree

func _initialize() -> void:
	await process_frame
	GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
	var failed := false
	for prop in ["cave_mouth", "pavilion", "apizza", "wreck", "buoy", "memorial", "cherry"]:
		if not verify(prop):
			failed = true
	quit(1 if failed else 0)

func verify(prop: String) -> bool:
	var source := ProjectSettings.globalize_path("res://").path_join("../../../assets/expedition").simplify_path()
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(source.path_join(prop + ".glb"), state) != OK:
		push_error("Failed to decode " + prop)
		return false
	var root_node := doc.generate_scene(state)
	if root_node == null:
		return false
	var mesh_node: MeshInstance3D = root_node as MeshInstance3D
	if mesh_node == null:
		mesh_node = root_node.find_child("*", true, false) as MeshInstance3D
	if mesh_node == null:
		push_error("No mesh for " + prop)
		root_node.free()
		return false
	var mesh := mesh_node.mesh
	var invalid := 0
	var blocked := 0
	var tris := 0
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if mesh.surface_get_material(surface) == null:
			invalid += 1
		for i in range(0,indices.size(),3):
			var a := points[indices[i]]
			var b := points[indices[i+1]]
			var c := points[indices[i+2]]
			var n := normals[indices[i]]
			var face := (c-a).cross(b-a).normalized()
			if not face.is_finite() or face.dot(n) < 0.99:
				invalid += 1
			if prop == "cave_mouth":
				for x in [-3., -1.5, 0., 1.5, 3.]:
					for y in [0.15, 1., 2.]:
						var hit: Variant = Geometry3D.segment_intersects_triangle(Vector3(x,y,8),Vector3(x,y,-1.9),a,b,c)
						if hit != null:
							print("Blocked at ", hit)
							blocked += 1
			tris += 1
	print(prop, " ", mesh.get_aabb(), " ", tris, " triangles, ", invalid, " invalid, ", blocked, " blocked.")
	root_node.free()
	return invalid == 0 and blocked == 0 and tris > 0
