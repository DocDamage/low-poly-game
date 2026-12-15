class_name MeshMerger
extends RefCounted
## Batches many static MeshInstance3D nodes into a few meshes: one surface per
## material, split into spatial chunks so frustum culling still works.
## Used for prefabs (complete scenes) and assets made of dozens of small parts.
## The whole asset is still selected and edited as one placed object.

static func merge(root: Node3D, chunk_size: float = 32.0) -> Node3D:
	var out := Node3D.new()
	out.name = root.name
	var buckets := {}        # chunk key -> {material -> SurfaceTool}
	var chunk_aabbs := {}
	var instances: Array = root.find_children("*", "MeshInstance3D", true, false)
	for mi in instances:
		var mesh: Mesh = mi.mesh
		if mesh == null or not (mesh is ArrayMesh):
			continue
		if mi.skeleton != NodePath("") and mi.skin != null:
			continue
		var xf := WBUtil.xform_to(mi, root)
		var box: AABB = xf * mesh.get_aabb()
		var c := box.get_center()
		var ck := Vector3i(floori(c.x / chunk_size), 0, floori(c.z / chunk_size))
		if not buckets.has(ck):
			buckets[ck] = {}
		for s in mesh.get_surface_count():
			if mesh.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var mat: Material = mi.get_surface_override_material(s)
			if mat == null:
				mat = mesh.surface_get_material(s)
			if mi.material_override != null:
				mat = mi.material_override
			var per_mat: Dictionary = buckets[ck]
			if not per_mat.has(mat):
				var st := SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				per_mat[mat] = st
			(per_mat[mat] as SurfaceTool).append_from(mesh, s, xf)
	var keys: Array = buckets.keys()
	keys.sort()
	var idx := 0
	for ck in keys:
		var am := ArrayMesh.new()
		var per_mat: Dictionary = buckets[ck]
		for mat in per_mat:
			var st: SurfaceTool = per_mat[mat]
			st.commit(am)
			am.surface_set_material(am.get_surface_count() - 1, mat)
		if am.get_surface_count() == 0:
			continue
		var node := MeshInstance3D.new()
		node.name = "Chunk_%d" % idx
		idx += 1
		node.mesh = am
		out.add_child(node)
	return out


static func mesh_instance_count(root: Node) -> int:
	return root.find_children("*", "MeshInstance3D", true, false).size() + (1 if root is MeshInstance3D else 0)
