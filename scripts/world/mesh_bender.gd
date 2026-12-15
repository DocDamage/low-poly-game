class_name MeshBender
extends RefCounted
## Bends a model over the ground, for road tiles that follow the hills (BendKeeper).
##
## The ground's height is sampled on a lattice over the object's footprint: a point
## every GRID metre or so from its corner, in the object's own frame. Two tiles side
## by side on the road grid share the points on their common edge. The model is cut
## along the lattice lines (cached per mesh), and every vertex moves straight up or
## down by the lattice's height under it (bilinear) above a base height: a shear, so
## upright faces stay upright, and normals and tangents tilt with the slope. Along
## a lattice line the height is a straight line between two lattice points, so where
## two tiles meet their edges are at exactly the same heights: no gap and no step,
## whatever vertices each model has there. The model's base goes SKIRT metres
## into the ground, so no sliver of light shows under it where the lattice runs a
## little above the ground (in a hollow).

const GRID := 1.0
const SKIRT := 0.1
const MAX_VERTS := 120000          # a bigger model stays rigid
const EPS := 0.0001

static var _cache := {}            # key -> [WeakRef(mesh), ArrayMesh or null]


## Whether a mesh can be bent: triangles only, no skin and no blend shapes.
static func can_bend(mesh: Mesh) -> bool:
	if not mesh is ArrayMesh:
		return false
	var am := mesh as ArrayMesh
	if am.get_blend_shape_count() > 0 or am.get_surface_count() == 0:
		return false
	for i in am.get_surface_count():
		if am.surface_get_primitive_type(i) != Mesh.PRIMITIVE_TRIANGLES:
			return false
		if am.surface_get_format(i) & Mesh.ARRAY_FORMAT_BONES:
			return false
	return true


## The lattice over a footprint (`fp`: x and z in the object's own frame): its
## corner, spacing and size, and the ground's height at each point. `obj_xf` places
## the object in the world. The spacing fits the footprint: 1 m for a 12 m tile.
static func lattice(obj_xf: Transform3D, fp: Rect2, terrain: TerrainMap) -> Dictionary:
	var nx := maxi(1, roundi(fp.size.x / GRID))
	var nz := maxi(1, roundi(fp.size.y / GRID))
	var lat := {"o": fp.position, "gx": fp.size.x / nx, "gz": fp.size.y / nz, "nx": nx, "nz": nz}
	var h := PackedFloat32Array()
	h.resize((nx + 1) * (nz + 1))
	for j in nz + 1:
		for i in nx + 1:
			var p := obj_xf * Vector3(fp.position.x + i * lat["gx"], 0.0, fp.position.y + j * lat["gz"])
			h[j * (nx + 1) + i] = terrain.height_at(Vector2(p.x, p.z))
	lat["h"] = h
	return lat


## `mesh` cut along the lattice lines, cached per mesh and lattice shape. `mesh_xf`
## places the mesh in the object's frame. null if the mesh cannot be bent or would
## grow past MAX_VERTS.
static func fine(mesh: Mesh, mesh_xf: Transform3D, lat: Dictionary) -> ArrayMesh:
	var key := "%d|%s|%s|%.4f|%.4f|%d|%d" % [mesh.get_instance_id(), mesh_xf, lat["o"], lat["gx"], lat["gz"], lat["nx"], lat["nz"]]
	var hit: Array = _cache.get(key, [])
	if not hit.is_empty() and (hit[0] as WeakRef).get_ref() == mesh:
		return hit[1]
	if _cache.size() > 512:
		for k in _cache.keys():
			if (_cache[k][0] as WeakRef).get_ref() == null:
				_cache.erase(k)
	var out: ArrayMesh = slice(mesh, mesh_xf, lat) if can_bend(mesh) else null
	_cache[key] = [weakref(mesh), out]
	return out


## A copy of `mesh` with every face cut along the lattice lines (see fine).
static func slice(mesh: Mesh, mesh_xf: Transform3D, lat: Dictionary) -> ArrayMesh:
	var xs := []
	var zs := []
	for i in int(lat["nx"]) + 1:
		xs.append(lat["o"].x + i * float(lat["gx"]))
	for j in int(lat["nz"]) + 1:
		zs.append(lat["o"].y + j * float(lat["gz"]))
	var out := ArrayMesh.new()
	var total := 0
	for s in mesh.get_surface_count():
		var sl := _Slice.new(mesh.surface_get_arrays(s), mesh_xf)
		if not sl.run(xs, zs, MAX_VERTS - total):
			return null
		total += sl.v.size()
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, sl.arrays())
		out.surface_set_material(s, mesh.surface_get_material(s))
		if mesh is ArrayMesh:
			out.surface_set_name(s, (mesh as ArrayMesh).surface_get_name(s))
	return out


## A copy of `fine_mesh` (placed in the object by `mesh_xf`, the object in the world
## by `obj_xf`) with every vertex moved up by the lattice's height under it minus `base`.
static func bend(fine_mesh: ArrayMesh, mesh_xf: Transform3D, obj_xf: Transform3D, lat: Dictionary, base: float) -> ArrayMesh:
	var out := ArrayMesh.new()
	var xf := obj_xf * mesh_xf
	var bas := xf.basis
	var inv := bas.inverse()
	var up_l := inv * Vector3.UP                    # one metre up in the world, in mesh space
	var nmat := inv.transposed()                    # mesh normals to world normals
	var ax := bas.transposed() * Vector3.RIGHT
	var az := bas.transposed() * Vector3.BACK
	var oi := obj_xf.basis.inverse()                # world x, z -> the object's x, z
	var o: Vector2 = lat["o"]
	var gx: float = lat["gx"]
	var gz: float = lat["gz"]
	var nx: int = lat["nx"]
	var nz: int = lat["nz"]
	var h: PackedFloat32Array = lat["h"]
	var row := nx + 1
	for s in fine_mesh.get_surface_count():
		var arrays := fine_mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL] if arrays[Mesh.ARRAY_NORMAL] != null else PackedVector3Array()
		var tg: PackedFloat32Array = arrays[Mesh.ARRAY_TANGENT] if arrays[Mesh.ARRAY_TANGENT] != null else PackedFloat32Array()
		var has_n := n.size() == v.size()
		var has_t := tg.size() == v.size() * 4
		for k in v.size():
			var q := mesh_xf * v[k]
			var u := (q.x - o.x) / gx
			var w := (q.z - o.y) / gz
			var i := clampi(floori(u), 0, nx - 1)
			var j := clampi(floori(w), 0, nz - 1)
			# A little past the footprint (a kerb that overhangs it) the slope carries on;
			# further out the height stays as it is there.
			var fu := u - i
			var fw := w - j
			var du := 1.0
			var dw := 1.0
			if fu < -1.0 or fu > 2.0:
				fu = clampf(fu, -1.0, 2.0)
				du = 0.0
			if fw < -1.0 or fw > 2.0:
				fw = clampf(fw, -1.0, 2.0)
				dw = 0.0
			var h00 := h[j * row + i]
			var h10 := h[j * row + i + 1]
			var h01 := h[(j + 1) * row + i]
			var h11 := h[(j + 1) * row + i + 1]
			var a := lerpf(h00, h10, fu)
			var b := lerpf(h01, h11, fu)
			var d := lerpf(a, b, fw) - base
			if q.y < 0.01:
				d -= SKIRT                  # the base, into the ground
			var su := lerpf(h10 - h00, h11 - h01, fw) / gx * du     # slope along the object's x
			var sw := (b - a) / gz * dw                             # and z
			var gwx := su * oi.x.x + sw * oi.x.z                    # slope along the world's x
			var gwz := su * oi.z.x + sw * oi.z.z                    # and z
			if has_n:
				# A shear y' = y + d(x, z) turns a normal n into n - grad d * n.y.
				var nl := n[k]
				n[k] = (nl - (ax * gwx + az * gwz) * (nmat * nl).y).normalized()
			if has_t:
				var ti := k * 4
				var tl := Vector3(tg[ti], tg[ti + 1], tg[ti + 2])
				var tw := bas * tl
				var tt := (tl + up_l * (gwx * tw.x + gwz * tw.z)).normalized()
				tg[ti] = tt.x
				tg[ti + 1] = tt.y
				tg[ti + 2] = tt.z
			v[k] = v[k] + up_l * d
		arrays[Mesh.ARRAY_VERTEX] = v
		if has_n:
			arrays[Mesh.ARRAY_NORMAL] = n
		if has_t:
			arrays[Mesh.ARRAY_TANGENT] = tg
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		out.surface_set_material(s, fine_mesh.surface_get_material(s))
	return out


## One surface being cut: its vertex attributes, where each vertex is in the
## object's frame (x, z), and its faces.
class _Slice:
	var v: PackedVector3Array
	var q := PackedVector2Array()   # x, z in the object's frame
	var n := PackedVector3Array()
	var tg := PackedFloat32Array()
	var col := PackedColorArray()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var idx := PackedInt32Array()
	var _cuts := {}                 # Vector4i(lower vertex, higher vertex, axis, line) -> new vertex

	func _init(a: Array, mesh_xf: Transform3D) -> void:
		v = a[Mesh.ARRAY_VERTEX]
		var cnt := v.size()
		if a[Mesh.ARRAY_NORMAL] != null and (a[Mesh.ARRAY_NORMAL] as PackedVector3Array).size() == cnt:
			n = a[Mesh.ARRAY_NORMAL]
		if a[Mesh.ARRAY_TANGENT] != null and (a[Mesh.ARRAY_TANGENT] as PackedFloat32Array).size() == cnt * 4:
			tg = a[Mesh.ARRAY_TANGENT]
		if a[Mesh.ARRAY_COLOR] != null and (a[Mesh.ARRAY_COLOR] as PackedColorArray).size() == cnt:
			col = a[Mesh.ARRAY_COLOR]
		if a[Mesh.ARRAY_TEX_UV] != null and (a[Mesh.ARRAY_TEX_UV] as PackedVector2Array).size() == cnt:
			uv = a[Mesh.ARRAY_TEX_UV]
		if a[Mesh.ARRAY_TEX_UV2] != null and (a[Mesh.ARRAY_TEX_UV2] as PackedVector2Array).size() == cnt:
			uv2 = a[Mesh.ARRAY_TEX_UV2]
		if a[Mesh.ARRAY_INDEX] != null:
			idx = a[Mesh.ARRAY_INDEX]
		else:
			idx.resize(cnt - cnt % 3)
			for i in idx.size():
				idx[i] = i
		q.resize(cnt)
		for i in cnt:
			var p := mesh_xf * v[i]
			q[i] = Vector2(p.x, p.z)

	func arrays() -> Array:
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v
		if not n.is_empty():
			a[Mesh.ARRAY_NORMAL] = n
		if not tg.is_empty():
			a[Mesh.ARRAY_TANGENT] = tg
		if not col.is_empty():
			a[Mesh.ARRAY_COLOR] = col
		if not uv.is_empty():
			a[Mesh.ARRAY_TEX_UV] = uv
		if not uv2.is_empty():
			a[Mesh.ARRAY_TEX_UV2] = uv2
		a[Mesh.ARRAY_INDEX] = idx
		return a

	## Cuts every face along the lines x = xs[i] and z = zs[j]; false past `budget` vertices.
	func run(xs: Array, zs: Array, budget: int) -> bool:
		var out := PackedInt32Array()
		for t in range(0, idx.size(), 3):
			var polys := [PackedInt32Array([idx[t], idx[t + 1], idx[t + 2]])]
			for axis in 2:
				var lines: Array = xs if axis == 0 else zs
				var next := []
				for poly in polys:
					var lo := INF
					var hi := -INF
					for k in poly:
						lo = minf(lo, q[k][axis])
						hi = maxf(hi, q[k][axis])
					var pieces := [poly]
					for li in lines.size():
						var line: float = lines[li]
						if line <= lo + EPS or line >= hi - EPS:
							continue
						var rest: PackedInt32Array = pieces.pop_back()
						var two := _cut(rest, axis, li, line)
						pieces.append(two[0])
						pieces.append(two[1])
					next.append_array(pieces)
				polys = next
			for poly in polys:
				for k in range(1, poly.size() - 1):
					var a: int = poly[0]
					var b: int = poly[k]
					var c: int = poly[k + 1]
					if (v[b] - v[a]).cross(v[c] - v[a]).length_squared() > 1e-14:
						out.append(a)
						out.append(b)
						out.append(c)
			if v.size() > budget:
				return false
		idx = out
		return true

	## Splits a convex polygon by the line (axis = 0: x, 1: z) into the part below and
	## the part above it, both turning the same way as the polygon.
	func _cut(poly: PackedInt32Array, axis: int, li: int, line: float) -> Array:
		var below := PackedInt32Array()
		var above := PackedInt32Array()
		var cnt := poly.size()
		for i in cnt:
			var a := poly[i]
			var b := poly[(i + 1) % cnt]
			var da: float = q[a][axis] - line
			var db: float = q[b][axis] - line
			if da <= EPS:
				below.append(a)
			if da >= -EPS:
				above.append(a)
			if (da < -EPS and db > EPS) or (da > EPS and db < -EPS):
				var m := _cross(a, b, axis, li, line)
				below.append(m)
				above.append(m)
		return [below, above]

	## The vertex where edge a-b crosses the line (one per edge and line).
	func _cross(a: int, b: int, axis: int, li: int, line: float) -> int:
		var key := Vector4i(mini(a, b), maxi(a, b), axis, li)
		var got: int = _cuts.get(key, -1)
		if got >= 0:
			return got
		# Work from the end nearer the origin, so a face with its own copy of this
		# edge (flat shading) gets the very same point.
		if q[b] < q[a]:
			var o := a
			a = b
			b = o
		var t := (line - q[a][axis]) / (q[b][axis] - q[a][axis])
		var k := v.size()
		v.append(v[a].lerp(v[b], t))
		var qq := q[a].lerp(q[b], t)
		qq[axis] = line
		q.append(qq)
		if not n.is_empty():
			var nn := n[a].lerp(n[b], t)
			n.append(nn.normalized() if nn.length_squared() > 1e-10 else n[a])
		if not tg.is_empty():
			var ta := Vector3(tg[a * 4], tg[a * 4 + 1], tg[a * 4 + 2])
			var tb := Vector3(tg[b * 4], tg[b * 4 + 1], tg[b * 4 + 2])
			var w := tg[a * 4 + 3]
			var tt := ta.lerp(tb, t)
			tt = tt.normalized() if tt.length_squared() > 1e-10 else ta
			tg.append(tt.x)
			tg.append(tt.y)
			tg.append(tt.z)
			tg.append(w)
		if not col.is_empty():
			col.append(col[a].lerp(col[b], t))
		if not uv.is_empty():
			uv.append(uv[a].lerp(uv[b], t))
		if not uv2.is_empty():
			uv2.append(uv2[a].lerp(uv2[b], t))
		_cuts[key] = k
		return k
