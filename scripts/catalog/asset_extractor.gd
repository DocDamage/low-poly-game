class_name AssetExtractor
extends RefCounted
## Builds one standalone scene per group and saves it in the library.
##
## * Showcase offsets are removed: the group is moved so the bottom-center of its
##   bounds sits at the origin. Each part keeps its full transform from the source
##   (inherited rotation/scale included), so relative placement is unchanged.
## * Textures are written once per source as PNG and referenced from materials via
##   metadata; AssetCache binds them at load time (shared in memory, pixel-exact).
## * Complete scenes and assets with many parts are batched by MeshMerger.

const MERGE_THRESHOLD := 32          # mesh instances; above this, parts are batched
const TEXTURE_PARAMS := [
	BaseMaterial3D.TEXTURE_ALBEDO, BaseMaterial3D.TEXTURE_METALLIC, BaseMaterial3D.TEXTURE_ROUGHNESS,
	BaseMaterial3D.TEXTURE_EMISSION, BaseMaterial3D.TEXTURE_NORMAL, BaseMaterial3D.TEXTURE_AMBIENT_OCCLUSION,
	BaseMaterial3D.TEXTURE_ORM, BaseMaterial3D.TEXTURE_DETAIL_ALBEDO, BaseMaterial3D.TEXTURE_DETAIL_NORMAL,
]


## Writes every texture used by the scene to tex_dir (deduplicated by pixel content)
## and replaces texture slots with metadata. Returns number of PNG files written.
static func prepare_textures(scene_root: Node, tex_dir: String) -> int:
	WBUtil.ensure_dir(tex_dir)
	var tex_file := {}     # Texture2D -> file name
	var done := {}         # Material -> true
	var written := 0
	for mi in scene_root.find_children("*", "MeshInstance3D", true, false):
		var mats := []
		if mi.mesh:
			for s in mi.mesh.get_surface_count():
				mats.append(mi.mesh.surface_get_material(s))
				mats.append(mi.get_surface_override_material(s))
		mats.append(mi.material_override)
		for m in mats:
			if m == null or done.has(m) or not (m is BaseMaterial3D):
				continue
			done[m] = true
			var meta := {}
			for p in TEXTURE_PARAMS:
				var t: Texture2D = m.get_texture(p)
				if t == null:
					continue
				if not tex_file.has(t):
					var img := t.get_image()
					if img == null:
						continue
					if img.is_compressed():
						img.decompress()
					var name := _img_hash(img) + ".png"
					var path := tex_dir.path_join(name)
					if not FileAccess.file_exists(path):
						img.save_png(path)
						written += 1
					tex_file[t] = name
				meta[str(p)] = tex_file[t]
				m.set_texture(p, null)
			if not meta.is_empty():
				m.set_meta("wb_tex", meta)
	return written


static func _img_hash(img: Image) -> String:
	var ctx := HashingContext.new()
	ctx.start(HashingContext.HASH_MD5)
	ctx.update(img.get_data())
	return "%s_%dx%d" % [ctx.finish().hex_encode().substr(0, 16), img.get_width(), img.get_height()]


## Builds the asset scene for a group. Returns {node, size, tris, meshes, merged, materials}.
## scale: the pack's size correction (rule "scale"), baked into the saved scene.
static func build(group: Dictionary, model: SceneModel, scale := 1.0) -> Dictionary:
	var included := []           # Obj meshes that end up in the asset
	var dups := []
	for o in group["members"]:
		var dup: Node = o.node.duplicate()
		_prune(o, dup, group.get("skip", {}), included)
		dups.append([o, dup])
	if included.is_empty():
		for pair in dups:
			pair[1].free()
		return {}
	var bounds: AABB = included[0].aabb
	for o in included:
		bounds = bounds.merge(o.aabb)
	var anchor := Vector3(bounds.get_center().x, bounds.position.y, bounds.get_center().z)
	var root := Node3D.new()
	root.name = WBUtil.slugify(String(group["key"]).get_file(), 60)
	var anchor_xf := Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * scale), -anchor * scale)
	for pair in dups:
		var o: SceneModel.Obj = pair[0]
		var dup: Node3D = pair[1]
		dup.transform = anchor_xf * o.xf
		root.add_child(dup)
	var mesh_count := MeshMerger.mesh_instance_count(root)
	var merged := false
	if group["kind"] == "prefab" or mesh_count > MERGE_THRESHOLD:
		var chunk := 32.0 if group["kind"] == "prefab" else 1000000.0
		var batched := MeshMerger.merge(root, chunk)
		root.free()
		root = batched
		merged = true
	_set_owner(root, root)
	var tris := 0
	var mats := {}
	for mi in root.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = mi.mesh
		for s in mesh.get_surface_count():
			var mat := mesh.surface_get_material(s)
			if mat:
				mats[mat.resource_name] = true
			if mesh is ArrayMesh:
				var am := mesh as ArrayMesh
				var idx_len := am.surface_get_array_index_len(s)
				tris += (idx_len if idx_len > 0 else am.surface_get_array_len(s)) / 3
		mi.set_meta("extras", null)
	return {
		"node": root,
		"size": bounds.size * scale,
		"tris": tris,
		"meshes": MeshMerger.mesh_instance_count(root),
		"parts": mesh_count,
		"merged": merged,
		"materials": mats.keys(),
		"included_keys": included.map(func(o): return o.key),
	}


## Removes excluded/skipped descendants from the duplicate (same child order as source).
static func _prune(o: SceneModel.Obj, dup: Node, skip: Dictionary, included: Array) -> void:
	if o.type == "mesh" and not o.excluded and o.has_aabb:
		included.append(o)
	var dup_children := dup.get_children()
	var src_children := o.node.get_children()
	for i in range(src_children.size() - 1, -1, -1):
		var child_obj: SceneModel.Obj = _obj_for(o, src_children[i])
		var dchild: Node = dup_children[i] if i < dup_children.size() else null
		if dchild == null:
			continue
		if child_obj == null or child_obj.excluded or skip.has(child_obj.key):
			dup.remove_child(dchild)
			dchild.free()
		else:
			_prune(child_obj, dchild, skip, included)


static func _obj_for(parent: SceneModel.Obj, node: Node) -> SceneModel.Obj:
	for c in parent.children:
		if c.node == node:
			return c
	return null


static func _set_owner(n: Node, owner: Node) -> void:
	for c in n.get_children():
		c.owner = owner
		_set_owner(c, owner)


static func save(node: Node, path: String) -> Error:
	WBUtil.ensure_dir(path.get_base_dir())
	var ps := PackedScene.new()
	var err := ps.pack(node)
	if err != OK:
		return err
	return ResourceSaver.save(ps, path, ResourceSaver.FLAG_COMPRESS)


## Picks a readable name from material names when object names are meaningless.
static func material_name_hint(materials: Array) -> String:
	var bad := RegEx.create_from_string("(?i)^(color|colour|material|mat|default|image|images|texture|tex|lambert|phong|blinn|standard|merged|drop|wire|universal|metal|plastic|glass|black|white|red|blue|green|grey|gray|dark|light|ctp|showcase|scene)([\\s_\\-.]*[a-z]?\\d*)*")
	for m in materials:
		var s := String(m)
		s = RegEx.create_from_string("[._](\\d{3})$").sub(s, "")
		var letters := 0
		for ch in s:
			if ch.to_lower() != ch.to_upper():
				letters += 1
		if letters < 4:
			continue
		var rm := bad.search(s)
		if rm and rm.get_string().length() >= s.length() - 1:
			continue
		return WBUtil.humanize(s)
	return ""
