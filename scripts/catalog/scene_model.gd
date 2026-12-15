class_name SceneModel
extends RefCounted
## A lightweight object tree built from a loaded GLB scene plus the converter manifest.
## Each Obj maps to one source object (Blender object or glTF node) with its transform
## and bounds in scene-root space, collection membership and exclusion status.

class Obj:
	var key: String = ""          # unique, stable id within the source (Blender name or node path)
	var name: String = ""         # readable original name
	var type: String = "empty"    # mesh | empty | camera | light | other
	var node: Node = null
	var parent: Obj = null
	var children: Array = []
	var xf := Transform3D.IDENTITY # transform relative to the scene root
	var aabb := AABB()            # own mesh bounds (scene-root space)
	var has_aabb := false
	var sub_aabb := AABB()        # including visible descendants
	var has_sub := false
	var collections: PackedStringArray = []
	var hidden := false
	var excluded := false
	var reason := ""
	var collision := ""           # "" | "col" (visible + collision) | "colonly" (collision only)
	var verts := 0

	func display_name() -> String:
		return WBUtil.humanize(name)


var objs: Array = []                # all Obj in depth-first order
var by_key: Dictionary = {}
var roots: Array = []
var root_node: Node = null
var has_manifest := false
var manifest: Dictionary = {}


static func build(scene_root: Node, manifest_data: Dictionary, rules: ImportRules) -> SceneModel:
	var m := SceneModel.new()
	m.root_node = scene_root
	m.manifest = manifest_data
	m.has_manifest = not manifest_data.is_empty()
	for c in scene_root.get_children():
		var o := m._add(c, null, Transform3D.IDENTITY, "")
		if o:
			m.roots.append(o)
	m._apply_exclusions(rules)
	for r in m.roots:
		m._compute_sub(r)
	return m


func _add(n: Node, parent: Obj, parent_xf: Transform3D, parent_path: String) -> Obj:
	var o := Obj.new()
	o.node = n
	o.parent = parent
	var extras: Variant = n.get_meta("extras", {})
	var path := (parent_path + "/" + String(n.name)) if parent_path != "" else String(n.name)
	o.type = _type_of(n)
	if extras is Dictionary and extras.has("wb_name"):
		o.key = String(extras["wb_name"])
		o.name = o.key
		var colls := String(extras.get("wb_colls", ""))
		o.collections = colls.split("|", false)
		o.hidden = float(extras.get("wb_hidden", 0)) > 0.5
		var bt := String(extras.get("wb_type", "")).to_lower()
		if bt == "camera" or bt == "light":
			o.type = bt
	else:
		o.key = path
		o.name = String(n.name)
	if by_key.has(o.key):
		o.key = path   # extremely rare; keep keys unique
	o.xf = parent_xf * ((n as Node3D).transform if n is Node3D else Transform3D.IDENTITY)
	if n is MeshInstance3D and n.mesh != null:
		o.type = "mesh"
		o.aabb = _precise_aabb(n.mesh, o.xf)
		o.has_aabb = true
		o.verts = _vertex_count(n.mesh)
	objs.append(o)
	by_key[o.key] = o
	for c in n.get_children():
		var child := _add(c, o, o.xf, path)
		if child:
			o.children.append(child)
	return o


static func _type_of(n: Node) -> String:
	if n is MeshInstance3D:
		return "mesh"
	if n is Camera3D:
		return "camera"
	if n is Light3D:
		return "light"
	if n is Node3D:
		return "empty"
	return "other"


static func _vertex_count(mesh: Mesh) -> int:
	var total := 0
	if mesh is ArrayMesh:
		for s in mesh.get_surface_count():
			total += (mesh as ArrayMesh).surface_get_array_len(s)
	return total


## Exact bounds for rotated meshes (transformed AABBs overestimate), cheap otherwise.
static func _precise_aabb(mesh: Mesh, xf: Transform3D) -> AABB:
	var b := xf.basis.orthonormalized()
	var axis_aligned := true
	for i in 3:
		var col: Vector3 = b[i]
		var nonzero := 0
		for j in 3:
			if absf(col[j]) > 0.0001:
				nonzero += 1
		if nonzero > 1:
			axis_aligned = false
	if axis_aligned or _vertex_count(mesh) > 60000 or not (mesh is ArrayMesh):
		return xf * mesh.get_aabb()
	var first := true
	var mn := Vector3.ZERO
	var mx := Vector3.ZERO
	for s in mesh.get_surface_count():
		var arrays := (mesh as ArrayMesh).surface_get_arrays(s)
		var verts: PackedVector3Array = xf * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
		for v in verts:
			if first:
				mn = v
				mx = v
				first = false
			else:
				mn = mn.min(v)
				mx = mx.max(v)
	return AABB(mn, mx - mn) if not first else xf * mesh.get_aabb()


func _apply_exclusions(rules: ImportRules) -> void:
	for o: Obj in objs:
		var lname := o.name.to_lower()
		if o.type == "camera" or o.type == "light":
			_exclude(o, o.type)
		elif lname.ends_with("-noimp"):
			_exclude(o, "-noimp suffix (not imported)")
		elif lname.ends_with("-colonly") or lname.ends_with("-convcolonly") or lname.ends_with("-navmesh") or lname.ends_with("-occonly"):
			o.collision = "colonly"
			_exclude(o, "collision/navigation-only mesh (%s)" % lname.substr(lname.rfind("-")))
		elif o.hidden:
			_exclude(o, "hidden in the source file")
		elif rules.is_excluded_name(o.name):
			_exclude(o, "showcase/helper object")
		else:
			for c in o.collections:
				if rules.is_excluded_collection(c):
					_exclude(o, "in helper collection '%s'" % c)
					break
		if not o.excluded and (lname.ends_with("-col") or lname.ends_with("-convcol") or lname.ends_with("-rigid") or lname.ends_with("-occ")):
			o.collision = "col"   # visible mesh that also defines collision; stays visible
	# Empties with nothing visible below them are helpers.
	for r in roots:
		_prune_empty(r)


func _exclude(o: Obj, reason: String) -> void:
	if o.excluded:
		return
	o.excluded = true
	o.reason = reason
	for c in o.children:
		if not c.excluded:
			_exclude(c, "child of excluded '%s'" % o.name)


func _prune_empty(o: Obj) -> bool:
	var has_visible := o.type == "mesh" and not o.excluded
	for c in o.children:
		if _prune_empty(c):
			has_visible = true
	if not has_visible and not o.excluded:
		o.excluded = true
		o.reason = "no visible geometry" if o.type != "mesh" else "empty mesh"
	return has_visible


func _compute_sub(o: Obj) -> void:
	o.has_sub = false
	if o.has_aabb and not o.excluded:
		o.sub_aabb = o.aabb
		o.has_sub = true
	for c in o.children:
		_compute_sub(c)
		if c.has_sub and not c.excluded:
			o.sub_aabb = c.sub_aabb if not o.has_sub else o.sub_aabb.merge(c.sub_aabb)
			o.has_sub = true


func live_children(o: Obj) -> Array:
	return o.children.filter(func(c): return not c.excluded)


## Bounds of a set of Obj (with their descendants).
static func bounds_of(members: Array) -> AABB:
	var out := AABB()
	var first := true
	for o in members:
		if o.has_sub:
			out = o.sub_aabb if first else out.merge(o.sub_aabb)
			first = false
	return out


func count_meshes(o: Obj) -> int:
	var n := 1 if (o.type == "mesh" and not o.excluded) else 0
	for c in o.children:
		n += count_meshes(c)
	return n


func collection_paths() -> Dictionary:
	var out := {}
	for o in manifest.get("objects", []):
		out[o.get("name", "")] = o.get("collection_paths", [])
	return out
