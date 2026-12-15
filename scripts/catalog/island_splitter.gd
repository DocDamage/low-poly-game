class_name IslandSplitter
extends RefCounted
## Splits meshes that hold several separate objects (Sketchfab/Collada/SketchUp
## exports merge geometry per material, so one mesh can span a whole showcase)
## into one sibling MeshInstance3D per spatially separate piece.
##
## 1. connected pieces: triangles sharing a vertex position belong together
## 2. pieces whose bounds touch (small tolerance) are merged (an item's parts)
## 3. each resulting piece becomes a sibling node "<name>#<k>" with the same
##    transform and its own sub-mesh; the grouper then clusters pieces across
##    meshes into items. Ordering is deterministic so keys are stable on rescans.

const MAX_PIECES := 4000


static func split_scene(root: Node) -> int:
	var count := 0
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		if mi.get_child_count() == 0 and split_instance(mi):
			count += 1
	return count


static func split_instance(mi: MeshInstance3D) -> bool:
	var mesh := mi.mesh as ArrayMesh
	if mesh == null or mesh.get_blend_shape_count() > 0:
		return false
	var surfaces := []      # per surface: {arrays, tri_piece: PackedInt32Array}
	var boxes := []         # piece AABBs (across all surfaces)
	for s in mesh.get_surface_count():
		if mesh.surface_get_primitive_type(s) != Mesh.PRIMITIVE_TRIANGLES:
			return false
		var arrays := mesh.surface_get_arrays(s)
		var info := _islands(arrays, boxes)
		info["arrays"] = arrays
		info["material"] = mesh.surface_get_material(s)
		surfaces.append(info)
	if boxes.size() < 2 or boxes.size() > 200000:
		return false
	var cluster := _cluster(boxes)
	var n_clusters := 0
	for c in cluster:
		n_clusters = maxi(n_clusters, c + 1)
	if n_clusters < 2 or n_clusters > MAX_PIECES:
		return false
	# Deterministic order: by cluster bounds (x, z, y).
	var cbox := []
	cbox.resize(n_clusters)
	for i in boxes.size():
		var c: int = cluster[i]
		cbox[c] = boxes[i] if cbox[c] == null else (cbox[c] as AABB).merge(boxes[i])
	var order := range(n_clusters)
	order.sort_custom(func(a, b):
		var pa: Vector3 = cbox[a].position
		var pb: Vector3 = cbox[b].position
		if not is_equal_approx(pa.x, pb.x):
			return pa.x < pb.x
		if not is_equal_approx(pa.z, pb.z):
			return pa.z < pb.z
		return pa.y < pb.y)
	var rank := PackedInt32Array()
	rank.resize(n_clusters)
	for i in n_clusters:
		rank[order[i]] = i
	# Build one ArrayMesh per cluster.
	var meshes := []
	for i in n_clusters:
		meshes.append(ArrayMesh.new())
	for sinfo in surfaces:
		var tri_piece: PackedInt32Array = sinfo["tri_piece"]
		var by_cluster := {}
		for t in tri_piece.size():
			var c: int = rank[cluster[tri_piece[t]]]
			if not by_cluster.has(c):
				by_cluster[c] = []
			by_cluster[c].append(t)
		for c in by_cluster:
			var sub := _subset(sinfo["arrays"], sinfo["indices"], by_cluster[c])
			var am: ArrayMesh = meshes[c]
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, sub)
			am.surface_set_material(am.get_surface_count() - 1, sinfo["material"])
	var parent := mi.get_parent()
	var extras: Dictionary = mi.get_meta("extras", {})
	var base_name := String(extras.get("wb_name", mi.name))
	var idx := mi.get_index()
	for i in n_clusters:
		var part := MeshInstance3D.new()
		part.name = "%s#%d" % [mi.name, i]
		part.mesh = meshes[i]
		part.transform = mi.transform
		part.material_override = mi.material_override
		var ex := extras.duplicate()
		ex["wb_name"] = "%s#%d" % [base_name, i]
		part.set_meta("extras", ex)
		parent.add_child(part)
		parent.move_child(part, idx + 1 + i)
	parent.remove_child(mi)
	mi.free()
	return true


## Connected pieces of one surface. Appends piece AABBs to boxes and returns
## {tri_piece: piece index (global) per triangle, indices}.
static func _islands(arrays: Array, boxes: Array) -> Dictionary:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	if indices.is_empty():
		indices.resize(verts.size())
		for i in verts.size():
			indices[i] = i
	var n := verts.size()
	var parent := PackedInt32Array()
	parent.resize(n)
	for i in n:
		parent[i] = i
	# Weld identical positions (UV/normal seams split vertices).
	var first := {}
	for i in n:
		var v := verts[i]
		var f: int = first.get(v, -1)
		if f < 0:
			first[v] = i
		else:
			parent[i] = f
	for t in range(0, indices.size() - 2, 3):
		var a := _find(parent, indices[t])
		var b := _find(parent, indices[t + 1])
		var c := _find(parent, indices[t + 2])
		if b != a:
			parent[b] = a
		if c != a and c != b:
			parent[c] = a
	var piece_of_root := {}
	var tri_piece := PackedInt32Array()
	tri_piece.resize(indices.size() / 3)
	for t in tri_piece.size():
		var r := _find(parent, indices[t * 3])
		var p: int = piece_of_root.get(r, -1)
		var tri_box := AABB(verts[indices[t * 3]], Vector3.ZERO).expand(verts[indices[t * 3 + 1]]).expand(verts[indices[t * 3 + 2]])
		if p < 0:
			p = boxes.size()
			piece_of_root[r] = p
			boxes.append(tri_box)
		else:
			boxes[p] = (boxes[p] as AABB).merge(tri_box)
		tri_piece[t] = p
	return {"tri_piece": tri_piece, "indices": indices}


static func _find(parent: PackedInt32Array, i: int) -> int:
	var r := i
	while parent[r] != r:
		r = parent[r]
	while parent[i] != r:
		var nx := parent[i]
		parent[i] = r
		i = nx
	return r


## Union pieces whose (slightly grown) bounds overlap. Returns cluster id per piece.
static func _cluster(boxes: Array) -> PackedInt32Array:
	var n := boxes.size()
	var parent := PackedInt32Array()
	parent.resize(n)
	var grown := []
	grown.resize(n)
	for i in n:
		parent[i] = i
		var b: AABB = boxes[i]
		grown[i] = b.grow(0.002 + 0.01 * maxf(b.size.x, maxf(b.size.y, b.size.z)))
	var order := range(n)
	order.sort_custom(func(a, b): return grown[a].position.x < grown[b].position.x)
	for ii in n:
		var i: int = order[ii]
		var bi: AABB = grown[i]
		var max_x := bi.end.x
		for jj in range(ii + 1, n):
			var j: int = order[jj]
			var bj: AABB = grown[j]
			if bj.position.x > max_x:
				break
			if bi.intersects(bj):
				var ri := _find(parent, i)
				var rj := _find(parent, j)
				if ri != rj:
					parent[rj] = ri
	var ids := {}
	var out := PackedInt32Array()
	out.resize(n)
	for i in n:
		var r := _find(parent, i)
		if not ids.has(r):
			ids[r] = ids.size()
		out[i] = ids[r]
	return out


## Arrays containing only the given triangles (vertices remapped).
static func _subset(arrays: Array, indices: PackedInt32Array, tris: Array) -> Array:
	var remap := {}
	var new_idx := PackedInt32Array()
	new_idx.resize(tris.size() * 3)
	var used := PackedInt32Array()
	for k in tris.size():
		var t: int = tris[k]
		for c in 3:
			var v := indices[t * 3 + c]
			var nv: int = remap.get(v, -1)
			if nv < 0:
				nv = used.size()
				remap[v] = nv
				used.append(v)
			new_idx[k * 3 + c] = nv
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	for a in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_COLOR]:
		var src: Variant = arrays[a]
		if src == null or src.size() == 0:
			continue
		var dst: Variant = src.duplicate()
		dst.resize(used.size())
		for i in used.size():
			dst[i] = src[used[i]]
		out[a] = dst
	var tan: Variant = arrays[Mesh.ARRAY_TANGENT]
	if tan is PackedFloat32Array and tan.size() > 0:
		var dt := PackedFloat32Array()
		dt.resize(used.size() * 4)
		for i in used.size():
			for c in 4:
				dt[i * 4 + c] = tan[used[i] * 4 + c]
		out[Mesh.ARRAY_TANGENT] = dt
	out[Mesh.ARRAY_INDEX] = new_idx
	return out
