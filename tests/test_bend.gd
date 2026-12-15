extends SceneTree
## Unit tests for MeshBender (road tiles bent over the ground) and TerrainMap's
## slopes. Run: godot --headless --path . --script tests/test_bend.gd

var checks := 0
var failures := 0


func expect(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", msg)


func near(a: float, b: float, eps := 0.001) -> bool:
	return absf(a - b) <= eps


## A 12 m road-tile-like slab: top at 0.2 m, bottom at 0, four sides; every face has
## its own vertices (flat shaded, like the low poly packs), with normals, tangents
## and UVs (the top's UV runs 0..1 across it).
func slab() -> ArrayMesh:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var tg := PackedFloat32Array()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	var h := 6.0
	var top := 0.2
	var faces := [
		[[Vector3(-h, top, -h), Vector3(h, top, -h), Vector3(h, top, h), Vector3(-h, top, h)], Vector3.UP],
		[[Vector3(-h, 0, h), Vector3(h, 0, h), Vector3(h, 0, -h), Vector3(-h, 0, -h)], Vector3.DOWN],
		[[Vector3(-h, 0, h), Vector3(-h, top, h), Vector3(h, top, h), Vector3(h, 0, h)], Vector3.BACK],
		[[Vector3(h, 0, -h), Vector3(h, top, -h), Vector3(-h, top, -h), Vector3(-h, 0, -h)], Vector3.FORWARD],
		[[Vector3(h, 0, h), Vector3(h, top, h), Vector3(h, top, -h), Vector3(h, 0, -h)], Vector3.RIGHT],
		[[Vector3(-h, 0, -h), Vector3(-h, top, -h), Vector3(-h, top, h), Vector3(-h, 0, h)], Vector3.LEFT],
	]
	for f in faces:
		var base := v.size()
		for p in f[0]:
			v.append(p)
			n.append(f[1])
			var t: Vector3 = Vector3.RIGHT if absf((f[1] as Vector3).x) < 0.5 else Vector3.BACK
			tg.append_array(PackedFloat32Array([t.x, t.y, t.z, 1.0]))
			uv.append(Vector2((p.x + h) / (2 * h), (p.z + h) / (2 * h)))
		# Winding as Godot wants it (clockwise seen from the front).
		idx.append_array(PackedInt32Array([base, base + 2, base + 1, base, base + 3, base + 2]))
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = n
	a[Mesh.ARRAY_TANGENT] = tg
	a[Mesh.ARRAY_TEX_UV] = uv
	a[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	m.surface_set_material(0, StandardMaterial3D.new())
	return m


func hill() -> TerrainMap:
	var t := TerrainMap.new(1000.0)
	for y in TerrainMap.N:
		for x in TerrainMap.N:
			var p := t.world_of(Vector2(x + 0.5, y + 0.5))
			t.data[y * TerrainMap.N + x] = 8.0 * exp(-p.length_squared() / (30.0 * 30.0))
	t.rebuild()
	return t


func up_area(m: Mesh) -> float:
	var total := 0.0
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		for i in range(0, idx.size(), 3):
			if n[idx[i]].y > 0.5:
				var e1 := v[idx[i + 1]] - v[idx[i]]
				var e2 := v[idx[i + 2]] - v[idx[i]]
				total += absf(e1.x * e2.z - e1.z * e2.x) * 0.5
	return total


## World positions of the vertices of a bent mesh placed by xf.
func world_verts(m: Mesh, xf: Transform3D) -> PackedVector3Array:
	var out := PackedVector3Array()
	for s in m.get_surface_count():
		for p in (m.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
			out.append(xf * p)
	return out


func _init() -> void:
	# --- slopes ---
	var t := hill()
	var worst := 0.0
	for p in [Vector2(10, 3), Vector2(-17.3, 22.1), Vector2(31, -8), Vector2(0.4, 0.4)]:
		var g := t.height_grad(p)
		var e := 0.01
		var fx := (t.height_at(p + Vector2(e, 0)) - t.height_at(p - Vector2(e, 0))) / (2 * e)
		var fz := (t.height_at(p + Vector2(0, e)) - t.height_at(p - Vector2(0, e))) / (2 * e)
		worst = maxf(worst, maxf(absf(g.y - fx), absf(g.z - fz)))
		expect(near(g.x, t.height_at(p), 0.00001), "height_grad gives the height at %s" % p)
	expect(worst < 0.01, "and the slope (worst %.4f)" % worst)
	expect(TerrainMap.new(1000.0).height_grad(Vector2(5, 5)) == Vector3.ZERO, "flat ground: no height, no slope")

	# --- cutting along the lattice ---
	var m := slab()
	expect(MeshBender.can_bend(m), "an ArrayMesh of triangles can bend")
	expect(not MeshBender.can_bend(BoxMesh.new()), "a primitive mesh cannot")
	var fp := Rect2(-6, -6, 12, 12)
	var lat := MeshBender.lattice(Transform3D(), fp, t)
	var gn := roundi(12.0 / MeshBender.GRID)
	expect(lat["nx"] == gn and lat["nz"] == gn and near(lat["gx"], MeshBender.GRID) and (lat["h"] as PackedFloat32Array).size() == (gn + 1) * (gn + 1), "a 12 m tile gets a %.0f m lattice: %d x %d points" % [MeshBender.GRID, gn + 1, gn + 1])
	expect(near((lat["h"] as PackedFloat32Array)[(gn / 2) * (gn + 1) + gn / 2], t.height_at(Vector2.ZERO), 0.00001), "with the ground's height at each point")
	var f := MeshBender.slice(m, Transform3D(), lat)
	expect(f != null and f.get_surface_count() == 1, "cut into one surface")
	var a := f.surface_get_arrays(0)
	var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var straddle := 0
	for i in range(0, idx.size(), 3):
		for axis in [0, 2]:
			var lo := INF
			var hi := -INF
			for k in 3:
				lo = minf(lo, v[idx[i + k]][axis])
				hi = maxf(hi, v[idx[i + k]][axis])
			if floori((lo + 6.0) / MeshBender.GRID + 0.0001) != floori((hi + 6.0) / MeshBender.GRID - 0.0001) and hi - lo > 0.001:
				straddle += 1
	expect(straddle == 0, "no triangle crosses a lattice line (%d do)" % straddle)
	expect(idx.size() / 3 > 100, "many more triangles: %d" % (idx.size() / 3))
	expect(near(up_area(f), 144.0, 0.01), "the top still covers 12 x 12 m: %.3f" % up_area(f))
	var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV]
	var n: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
	var uv_bad := 0
	for i in v.size():
		if n[i].y > 0.5 and not (near(uv[i].x, (v[i].x + 6) / 12, 0.00001) and near(uv[i].y, (v[i].z + 6) / 12, 0.00001)):
			uv_bad += 1
	expect(uv_bad == 0, "UVs follow the cuts (%d off)" % uv_bad)
	expect(f.surface_get_material(0) == m.surface_get_material(0), "the material is kept")
	# Every new triangle turns the same way round as the face it came from.
	var oa := m.surface_get_arrays(0)
	var ov: PackedVector3Array = oa[Mesh.ARRAY_VERTEX]
	var on: PackedVector3Array = oa[Mesh.ARRAY_NORMAL]
	var oi: PackedInt32Array = oa[Mesh.ARRAY_INDEX]
	var way := {}
	for i in range(0, oi.size(), 3):
		var nn := (ov[oi[i + 2]] - ov[oi[i]]).cross(ov[oi[i + 1]] - ov[oi[i]])
		way[on[oi[i]]] = signf(nn.dot(on[oi[i]]))
	var winding_bad := 0
	for i in range(0, idx.size(), 3):
		var nn := (v[idx[i + 2]] - v[idx[i]]).cross(v[idx[i + 1]] - v[idx[i]])
		if nn.length() > 0.0001 and signf(nn.dot(n[idx[i]])) != float(way.get(n[idx[i]], 0.0)):
			winding_bad += 1
	expect(winding_bad == 0, "every new triangle turns the same way as its face (%d off)" % winding_bad)
	var side_area := 0.0
	for i in range(0, idx.size(), 3):
		if absf(n[idx[i]].y) < 0.01:
			side_area += (v[idx[i + 1]] - v[idx[i]]).cross(v[idx[i + 2]] - v[idx[i]]).length() * 0.5
	expect(near(side_area, 4 * 12 * 0.2, 0.001), "the sides keep their area: %.3f" % side_area)
	expect(MeshBender.fine(m, Transform3D(), lat) == MeshBender.fine(m, Transform3D(), lat), "the cut mesh is kept for the next tile")

	# --- bending two tiles side by side over a hill ---
	var ca := Vector2(14, 5)
	var cb := Vector2(26, 5)
	var ya := t.height_at(ca)
	var yb := t.height_at(cb)
	var xa := Transform3D(Basis(), Vector3(ca.x, ya, ca.y))
	var xb := Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(cb.x, yb, cb.y))   # turned a quarter
	var la := MeshBender.lattice(xa, fp, t)
	var lb := MeshBender.lattice(xb, fp, t)
	var fine := MeshBender.fine(m, Transform3D(), la)
	expect(MeshBender.fine(m, Transform3D(), lb) == fine, "a turned tile cuts the same way (same mesh kept)")
	var ba := MeshBender.bend(fine, Transform3D(), xa, la, ya)
	var bb := MeshBender.bend(fine, Transform3D(), xb, lb, yb)
	var wa := world_verts(ba, xa)
	var wb := world_verts(bb, xb)
	var va: PackedVector3Array = fine.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var off := 0.0
	var at_nodes := 0.0
	for i in wa.size():
		var up := wa[i].y - va[i].y - t.height_at(Vector2(wa[i].x, wa[i].z))
		if va[i].y < 0.01:
			up += MeshBender.SKIRT          # the base goes a little into the ground
		off = maxf(off, absf(up))
		var lx := va[i].x + 6.0
		var lz := va[i].z + 6.0
		if near(lx / MeshBender.GRID, roundf(lx / MeshBender.GRID), 0.0001) and near(lz / MeshBender.GRID, roundf(lz / MeshBender.GRID), 0.0001):
			at_nodes = maxf(at_nodes, absf(up))
	expect(at_nodes < 0.0005, "at the lattice points every vertex is its own height above the ground (off %.5f)" % at_nodes)
	expect(off < 0.01, "and between them within 1 cm (off %.4f)" % off)
	expect(absf(ya - yb) > 0.5, "the two tiles' middles are at different heights: %.2f / %.2f" % [ya, yb])
	# The shared edge x = 20, along the top and the bottom: every point one tile has
	# there lies on the other tile's edge, at the same height.
	var lines := [[], []]
	for pair in [[wa, va, 0], [wb, va, 1]]:
		var wv: PackedVector3Array = pair[0]
		for i in wv.size():
			if near(wv[i].x, 20.0, 0.0001) and (near(va[i].y, 0.0) or near(va[i].y, 0.2)):
				lines[pair[2]].append([wv[i], va[i].y])
	var edge_worst := 0.0
	var checked := 0
	for side in 2:
		var mine: Array = lines[side]
		var other: Array = lines[1 - side]
		for e in mine:
			var p: Vector3 = e[0]
			# The other edge's height at p.z: between its two nearest points on the same line.
			var lo_p: Variant = null
			var hi_p: Variant = null
			for o in other:
				if not near(float(o[1]), float(e[1])):
					continue
				var op: Vector3 = o[0]
				if op.z <= p.z + 0.00001 and (lo_p == null or op.z > lo_p.z):
					lo_p = op
				if op.z >= p.z - 0.00001 and (hi_p == null or op.z < hi_p.z):
					hi_p = op
			if lo_p == null or hi_p == null:
				continue
			var y_other: float = lo_p.y if absf(hi_p.z - lo_p.z) < 0.00001 else lerpf(lo_p.y, hi_p.y, (p.z - lo_p.z) / (hi_p.z - lo_p.z))
			edge_worst = maxf(edge_worst, absf(y_other - p.y))
			checked += 1
	expect(checked > 20 and edge_worst < 0.0005, "the shared edge meets with no gap or step (%d points, edge_worst %.5f m)" % [checked, edge_worst])
	# Normals tilt with the slope; tangents stay along the surface.
	var na: PackedVector3Array = ba.surface_get_arrays(0)[Mesh.ARRAY_NORMAL]
	var ta: PackedFloat32Array = ba.surface_get_arrays(0)[Mesh.ARRAY_TANGENT]
	var fn: PackedVector3Array = fine.surface_get_arrays(0)[Mesh.ARRAY_NORMAL]
	var nbad := 0
	var tbad := 0
	var tilted := 0
	for i in wa.size():
		if va[i].y > 0.1 and fn[i].y > 0.5:
			var g := t.height_grad(Vector2(wa[i].x, wa[i].z))
			var want := Vector3(-g.y, 1.0, -g.z).normalized()
			if na[i].dot(want) < 0.995:
				nbad += 1
			if na[i].y < 0.995:
				tilted += 1
			if absf(Vector3(ta[i * 4], ta[i * 4 + 1], ta[i * 4 + 2]).dot(na[i])) > 0.001:
				tbad += 1
	expect(nbad == 0, "the top's normals follow the slope (%d off)" % nbad)
	expect(tilted > 20, "and are tilted there (%d)" % tilted)
	expect(tbad == 0, "tangents lie along the bent surface (%d off)" % tbad)
	var nb: PackedVector3Array = bb.surface_get_arrays(0)[Mesh.ARRAY_NORMAL]
	var side_bad := 0
	for i in fn.size():
		if absf(fn[i].y) < 0.01 and absf(nb[i].y) > 0.0001:
			side_bad += 1
	expect(side_bad == 0, "upright sides stay upright (%d)" % side_bad)
	expect(ba.surface_get_material(0) == m.surface_get_material(0), "the bent tile keeps the material")

	# --- level ground ---
	var flat := TerrainMap.new(1000.0)
	var still := MeshBender.bend(fine, Transform3D(), xa, MeshBender.lattice(xa, fp, flat), 0.0)
	var sv: PackedVector3Array = still.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var moved := 0
	for i in sv.size():
		var want := va[i] - Vector3(0, MeshBender.SKIRT, 0) if va[i].y < 0.01 else va[i]
		if not sv[i].is_equal_approx(want):
			moved += 1
	expect(moved == 0, "on level ground nothing moves but the base, %.0f cm into the ground (%d off)" % [MeshBender.SKIRT * 100, moved])

	print("Bend tests: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)
