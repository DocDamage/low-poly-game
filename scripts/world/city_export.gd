extends RefCounted


## Bake world transforms and terrain into portable geometry. Editor nodes,
## physics, overlays, weather and camera-dependent effects stay in the editor.
static func write(ed: WorldEditor, path: String) -> Error:
	if ed.avenues.dirty:
		ed.avenues.rebuild()
	ed.world.bends.flush()
	var root := Node3D.new()
	root.name = "City"
	for o in ed.world.objects.values():
		if not o.visible:
			continue
		if not o.loaded:
			root.free()
			return ERR_UNAVAILABLE
		var parent := Node3D.new()
		parent.name = o.name
		parent.transform = o.transform
		root.add_child(parent)
		for source in o.find_children("*", "MeshInstance3D", true, false):
			if source.mesh == null or not source.visible:
				continue
			var mesh := MeshInstance3D.new()
			mesh.mesh = source.mesh
			mesh.transform = WBUtil.xform_to(source, o)
			for i in mesh.mesh.get_surface_count():
				var mat: Material = source.get_active_material(i)
				if mat is StandardMaterial3D and o.extra.has("variant"):
					mat = mat.duplicate()
					mat.albedo_color = mat.albedo_color.lerp(Color(o.extra.variant), 0.27)
				if mat:
					mesh.set_surface_override_material(i, mat)
			parent.add_child(mesh)
	if ed.avenues.surface.mesh:
		var road := MeshInstance3D.new()
		road.mesh = ed.avenues.surface.mesh
		root.add_child(road)
	_surface(ed, root, false)
	if not ed.world.water.empty:
		_surface(ed, root, true)
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_scene(root, state)
	if err == OK:
		err = doc.write_to_filesystem(state, path)
	root.free()
	return err


static func _surface(ed: WorldEditor, root: Node3D, water: bool) -> void:
	var w := ed.world
	var canvas := ed.landscape.canvas
	var n := 256 if not w.terrain.flat or not w.water.empty or w.cover_png != "" else 2
	var vertices := PackedVector3Array()
	var indices := PackedInt32Array()
	var colors := PackedColorArray()
	var wet := PackedByteArray()
	var base := SurfaceFinish.GROUND_COLOR
	if w.ground.has("color") and w.ground.color.size() == 3:
		var c: Array = w.ground.color
		base = Color(c[0], c[1], c[2])
	for y in n + 1:
		for x in n + 1:
			var p := (Vector2(x, y) / n - Vector2.ONE * 0.5) * w.world_size
			var on_water := w.water.has_water_cell(p)
			var h := w.terrain.height_at(p)
			if water:
				h = w.water.level_at(p)
			elif on_water:
				h = w.water.bed_y(p)
			elif not ed.avenues.routes.is_empty() and not w.terrain.flat:
				var cut := Vector2i((p / w.terrain.span + Vector2.ONE * 0.5) * 1024).clamp(
					Vector2i.ZERO, Vector2i.ONE * 1023
				)
				if ed.avenues.cutting.get_pixelv(cut).r > 0.5:
					var deck: Variant = ed.avenues.height_at(p)
					if deck != null:
						h = minf(h, float(deck) - 0.15)
			vertices.append(Vector3(p.x, h, p.y))
			wet.append(int(on_water))
			var uv := (p / w.terrain.span + Vector2.ONE * 0.5) * (canvas.get_width() - 1)
			var ink := canvas.get_pixelv(Vector2i(uv))
			var color := base.lerp(ink, ink.a)
			color.a = 1
			colors.append(Color("338fae") if water else color)
			if x > 0 and y > 0:
				var k := vertices.size() - 1
				if not water or wet[k] + wet[k - 1] + wet[k - n - 1] + wet[k - n - 2] >= 2:
					indices.append_array(PackedInt32Array([k - n - 2, k - n - 1, k, k - n - 2, k, k - 1]))
	if indices.is_empty():
		return
	var mesh := ArrayMesh.new()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_INDEX] = indices
	arrays[Mesh.ARRAY_COLOR] = colors
	var normals := PackedVector3Array()
	for v in vertices:
		normals.append(Vector3.UP if water else w.terrain.normal_at(Vector2(v.x, v.z)))
	arrays[Mesh.ARRAY_NORMAL] = normals
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.name = "Water" if water else "Ground"
	mi.mesh = mesh
	root.add_child(mi)
