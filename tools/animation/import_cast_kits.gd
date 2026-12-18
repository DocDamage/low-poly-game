extends SceneTree
## Brings the Blender cast kits into the game (data/cast/kit_sources.json).
## For every jointed person in a kit (a "<Name>_Hips" root) it copies the body,
## renames its joints to the standard rig (Hips, Chest, Head, Arm_L, Hand_L, ...),
## stands it at the origin and saves one scene per kit in data/cast/kits/<kit>.scn,
## each person a child Node3D named after the character. The kit's props,
## vehicles and single-mesh animals are left out.
##   godot --headless --path . --script tools/animation/import_cast_kits.gd

const SOURCES := "res://data/cast/kit_sources.json"
const PALETTES := "res://data/cast/kit_palettes.json"
const BLUSH := 9
const SKIN := 1
const OUT := "res://data/cast/kits/"
const JOINTS := ["Hips", "Chest", "Head", "Arm_L", "Hand_L", "Arm_R", "Hand_R", "Thigh_L", "Calf_L", "Thigh_R", "Calf_R"]


func _init() -> void:
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SOURCES))
	var palettes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PALETTES)).kits
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	var failed := 0
	var roster := {}
	for kit in cfg.kits:
		if cfg.kits[kit].has("skinned"):
			var made := _skinned_kit(String(kit), cfg.kits[kit].skinned, cfg.kits[kit].get("grips", {}))
			if made.is_empty():
				failed += 1
			roster[kit] = made
			continue
		var src := ProjectSettings.globalize_path("res://" + String(cfg.kits[kit].source))
		if not FileAccess.file_exists(src):
			print("MISSING ", kit, " ", src)
			failed += 1
			continue
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		if doc.append_from_file(src, state) != OK:
			print("FAIL load ", kit)
			failed += 1
			continue
		var scene := doc.generate_scene(state)
		var pack := Node3D.new()
		pack.name = kit
		var names: Array = []
		for hips in scene.find_children("*_Hips", "Node3D", true, false):
			var who := String(hips.name).trim_suffix("_Hips")
			var body := Node3D.new()
			body.name = who
			pack.add_child(body)
			var copy: Node3D = hips.duplicate()
			body.add_child(copy)
			_rename(copy, who + "_")
			copy.position = Vector3(0, hips.position.y, 0)
			copy.rotation = Vector3.ZERO
			# Some kits turn the hips round for their gallery layout; with the hips reset
			# every body faces the game's forward (-Z), like the built people.
			var missing := JOINTS.filter(func(j): return j != "Hips" and copy.find_child(j, true, false) == null)
			if missing.size() > 0:
				print("WARN ", kit, "/", who, " lacks ", missing)
			_bake(copy, palettes.get(kit, {}).get(who, {}))
			names.append(who)
		_paint(pack)
		for n in pack.get_children():
			_own(n, pack)
		var packed := PackedScene.new()
		var err := packed.pack(pack)
		if err == OK:
			err = ResourceSaver.save(packed, OUT + kit + ".scn", ResourceSaver.FLAG_COMPRESS)
		print("%s %s: %d people" % ["OK" if err == OK else "FAIL", kit, names.size()])
		if err != OK:
			failed += 1
		roster[kit] = names
		pack.free()
		scene.free()
	var f := FileAccess.open("res://data/cast/kit_people.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"notes": "Written by tools/animation/import_cast_kits.gd: the people in each imported kit.", "kits": roster}, "\t"))
	f.close()
	quit(1 if failed else 0)


## A kit of skinned models (one mesh on an 11-bone skeleton each, as
## tools/blender/KnightRig): each person gets plain joints standing where the
## bones rest (no rotation, like the jointed kits), the model as "Skin", and a
## SkinDriver that copies the joints' pose onto the bones. Their own bone
## attachments (a sword, a shield) become Grip_L / Grip_R. Returns the names.
func _skinned_kit(kit: String, sources: Array, grips: Dictionary = {}) -> Array:
	var pack := Node3D.new()
	pack.name = kit
	var names: Array = []
	for rel in sources:
		var src := ProjectSettings.globalize_path("res://" + String(rel))
		var doc := GLTFDocument.new()
		var state := GLTFState.new()
		if not FileAccess.file_exists(src) or doc.append_from_file(src, state) != OK:
			print("FAIL load ", kit, " ", rel)
			continue
		var scene := doc.generate_scene(state)
		var skel := scene.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var who := String(rel).get_file().get_basename()
		var body := Node3D.new()
		body.name = who
		pack.add_child(body)
		var made := {}
		for b in skel.get_bone_count():
			var j := Node3D.new()
			j.name = skel.get_bone_name(b)
			var p := skel.get_bone_parent(b)
			var at := skel.get_bone_global_rest(b).origin
			if p < 0:
				body.add_child(j)
				j.position = at
			else:
				(made[p] as Node3D).add_child(j)
				j.position = at - skel.get_bone_global_rest(p).origin
			made[b] = j
		for ap in scene.find_children("*", "AnimationPlayer", true, false):
			ap.get_parent().remove_child(ap)
			ap.free()
		for att: BoneAttachment3D in scene.find_children("*", "BoneAttachment3D", true, false):
			att.name = "Grip_" + att.bone_name.right(1)
		# some exports lose the link between a material and the vertex colours
		for m: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
			for i in m.mesh.get_surface_count():
				var mat := m.get_active_material(i) as BaseMaterial3D
				var arr := m.mesh.surface_get_arrays(i)
				if mat and not mat.vertex_color_use_as_albedo and arr[Mesh.ARRAY_COLOR] != null and (arr[Mesh.ARRAY_COLOR] as PackedColorArray).size() > 0:
					mat = mat.duplicate()
					mat.vertex_color_use_as_albedo = true
					m.mesh.surface_set_material(i, mat)
		# what each hand holds (kit_sources "grips"): "blade" goes in the fist
		# along the forearm (Weapon.mount, so clips swing it true), "shield" is
		# strapped on the forearm, "held" keeps the model's own grip as a "Prop"
		for side in ["R", "L"]:
			var grip := scene.find_child("Grip_" + side, true, false) as BoneAttachment3D
			if grip == null or grip.get_child_count() == 0:
				continue
			var item := grip.get_child(0) as Node3D
			var hand := body.find_child("Hand_" + side, true, false) as Node3D
			match String(grips.get(side, "blade" if side == "R" else "shield")):
				"blade":
					Weapon.mount({"Hand_" + side: hand}, item, "Hand_" + side)
				"shield":
					Weapon.strap({"Hand_" + side: hand}, item, "Hand_" + side)
				_:
					var rest := skel.get_bone_global_rest(skel.find_bone(grip.bone_name))
					var keep := item.duplicate() as Node3D
					keep.name = "Prop"
					keep.transform = Transform3D(rest.basis, Vector3.ZERO) * item.transform
					hand.add_child(keep)
			grip.remove_child(item)
			item.free()
		scene.name = "Skin"
		body.add_child(scene)
		var drv := SkinDriver.new()
		drv.name = "SkinDriver"
		body.add_child(drv)
		drv.joints_root = drv.get_path_to(body)
		drv.skeleton_path = drv.get_path_to(skel)
		var missing := JOINTS.filter(func(n): return body.find_child(n, true, false) == null)
		if missing.size() > 0:
			print("WARN ", kit, "/", who, " lacks ", missing)
		names.append(who)
	for n in pack.get_children():
		_own(n, pack)
	var packed := PackedScene.new()
	var err := packed.pack(pack)
	if err == OK:
		err = ResourceSaver.save(packed, OUT + kit + ".scn", ResourceSaver.FLAG_COMPRESS)
	print("%s %s: %d people (skinned)" % ["OK" if err == OK else "FAIL", kit, names.size()])
	pack.free()
	return names if err == OK else []


## The kits write palette slots into vertex colours (alpha < 0.5: red*10 is the slot,
## green the shade) and literal sRGB colours otherwise; Blender coloured them with
## per-person materials. Bake each person's real linear colour into the vertices.
func _bake(root: Node, pal: Dictionary) -> void:
	for m: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false) + ([root] if root is MeshInstance3D else []):
		var src := m.mesh
		var mesh := ArrayMesh.new()
		for i in src.get_surface_count():
			var arr := src.surface_get_arrays(i)
			var cols: PackedColorArray = arr[Mesh.ARRAY_COLOR] if arr[Mesh.ARRAY_COLOR] != null else PackedColorArray()
			for k in cols.size():
				var c := cols[k]
				if c.a < 0.5:
					var slot := int(round(c.r * 10.0))
					var base := Color(0.6, 0.6, 0.6)
					var key := str(SKIN if slot == BLUSH else slot)
					if pal.has(key):
						base = Color(pal[key][0], pal[key][1], pal[key][2])
					if slot == BLUSH:
						base = Color(base.r, base.g * 0.63, base.b * 0.61)
					var g2 := c.g * c.g
					cols[k] = Color(base.r * g2, base.g * g2, base.b * g2, 1.0)
				else:
					cols[k] = Color(pow(c.r, 2.2), pow(c.g, 2.2), pow(c.b, 2.2), 1.0)
			if cols.size() > 0:
				arr[Mesh.ARRAY_COLOR] = cols
			mesh.add_surface_from_arrays(src.surface_get_primitive_type(i), arr)
			mesh.surface_set_material(i, src.surface_get_material(i))
		m.mesh = mesh


## The kits colour their parts with vertex colours and carry no materials of their
## own: give every such surface one shared vertex-colour material.
func _paint(pack: Node) -> void:
	var shared := StandardMaterial3D.new()
	shared.vertex_color_use_as_albedo = true
	shared.vertex_color_is_srgb = false
	shared.roughness = 0.85
	for m: MeshInstance3D in pack.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var mat := m.get_active_material(i)
			var plain: bool = mat == null or (mat is BaseMaterial3D and mat.albedo_texture == null and mat.albedo_color == Color.WHITE)
			var arr := m.mesh.surface_get_arrays(i)
			if plain and arr[Mesh.ARRAY_COLOR] != null and (arr[Mesh.ARRAY_COLOR] as PackedColorArray).size() > 0:
				m.mesh.surface_set_material(i, shared)
				m.set_surface_override_material(i, null)


func _rename(n: Node, prefix: String) -> void:
	var nm := String(n.name)
	if nm.begins_with(prefix):
		n.name = nm.substr(prefix.length())
	for c in n.get_children():
		_rename(c, prefix)


func _own(n: Node, owner_node: Node) -> void:
	n.owner = owner_node
	for c in n.get_children():
		_own(c, owner_node)
