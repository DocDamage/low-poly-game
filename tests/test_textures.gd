extends SceneTree
## Texture set tests: map names in the conventions Fab / Megascans, Poly Haven,
## AmbientCG and engine-style packs use, grouping into sets, glTF materials,
## which copy of a set is used, and reading a real zip and folder.
## Run: godot --headless --path . -s tests/test_textures.gd

var fails := 0
var checks := 0
const TMP := "user://test_textures"


func expect(c: bool, msg: String) -> void:
	checks += 1
	if not c:
		fails += 1
		print("FAIL ", msg)


func eq(a: Variant, b: Variant, msg: String) -> void:
	expect(a == b, "%s: got %s, want %s" % [msg, str(a), str(b)])


func _initialize() -> void:
	_names()
	_grouping()
	_gltf()
	_choice()
	_files()
	_megascans()
	print("texture tests: %d checks, %d failures" % [checks, fails])
	quit(1 if fails > 0 else 0)


func _kind(name: String) -> String:
	var c := TextureLibrary.classify(name)
	return "%s|%s|%d%s" % [c["type"], c["base"], c["res"], "|dx" if c["dx"] else ""]


func _names() -> void:
	# Megascans
	eq(_kind("tewhehno_2K_Albedo.jpg"), "color|tewhehno|2048", "megascans albedo")
	eq(_kind("tewhehno_2K_Normal.jpg"), "normal|tewhehno|2048", "megascans normal")
	eq(_kind("tewhehno_2K_Roughness.jpg"), "rough|tewhehno|2048", "megascans roughness")
	eq(_kind("tewhehno_2K_AO.jpg"), "ao|tewhehno|2048", "megascans ao")
	eq(_kind("tewhehno_2K_Displacement.jpg"), "other|tewhehno|2048", "displacement is not used")
	eq(_kind("tewhehno_Preview.png"), "preview|tewhehno|0", "preview")
	eq(_kind("stucco_wall_tewhehno_4k_BaseColor.png"), "color|stucco_wall_tewhehno|4096", "base color, one word")
	eq(_kind("Stucco Wall_Base_Color.png"), "color|stucco_wall|0", "base color, two words")
	# Poly Haven
	eq(_kind("brick_wall_001_diff_2k.jpg"), "color|brick_wall_001|2048", "polyhaven diff")
	eq(_kind("brick_wall_001_nor_gl_2k.jpg"), "normal|brick_wall_001|2048", "polyhaven nor_gl")
	eq(_kind("brick_wall_001_nor_dx_2k.jpg"), "normal|brick_wall_001|2048|dx", "polyhaven nor_dx")
	eq(_kind("brick_wall_001_arm_2k.jpg"), "packed|brick_wall_001|2048", "polyhaven arm")
	eq(_kind("brick_wall_001_rough_2k.jpg"), "rough|brick_wall_001|2048", "polyhaven rough")
	# AmbientCG
	eq(_kind("Bricks076C_1K-PNG_Color.png"), "color|bricks076c|1024", "ambientcg color")
	eq(_kind("Bricks076C_1K-PNG_NormalGL.png"), "normal|bricks076c|1024", "ambientcg normal gl")
	eq(_kind("Bricks076C_1K-PNG_NormalDX.png"), "normal|bricks076c|1024|dx", "ambientcg normal dx")
	eq(_kind("Bricks076C_1K-JPG_AmbientOcclusion.jpg"), "ao|bricks076c|1024", "ambientcg ao")
	# Engine style
	eq(_kind("T_Wall_2K_D.png"), "color|t_wall|2048", "short D")
	eq(_kind("T_Wall_2K_N.png"), "normal|t_wall|2048", "short N")
	eq(_kind("T_Wall_2K_ORDp.png"), "packed|t_wall|2048", "ORDp")
	eq(_kind("Wall_Glossiness.png"), "gloss|wall|0", "gloss")
	# Plain pictures
	eq(_kind("brick.png"), "image|brick|0", "plain picture")
	eq(_kind("variant_a.png"), "image|variant_a|0", "a single letter that is not a map")
	eq(_kind("wall_color_variant.png"), "image|wall_color_variant|0", "map word in the middle")
	eq(TextureLibrary.strip_res("stucco_wall_tewhehno_2k"), "stucco_wall_tewhehno", "strip resolution")


func _set_of(list: Array, key: String) -> Dictionary:
	for s in list:
		if s["key"] == key:
			return s
	return {}


func _grouping() -> void:
	var mega := TextureLibrary.build_sets(["tewhehno_2K_Albedo.jpg", "tewhehno_2K_Normal.jpg", "tewhehno_2K_Roughness.jpg",
		"tewhehno_2K_AO.jpg", "tewhehno_2K_Displacement.jpg", "tewhehno_Preview.png", "tewhehno.json"], "stucco_wall_tewhehno_2k")
	eq(mega.size(), 1, "a Megascans zip is one set")
	var s: Dictionary = mega[0] if not mega.is_empty() else {}
	eq(s.get("key"), "tewhehno", "key from the file names")
	eq(s.get("name"), "Stucco Wall Tewhehno", "name from the zip")
	eq(s.get("res"), 2048, "resolution")
	eq(s.get("maps", {}).keys().size(), 4, "colour, normal, roughness and preview maps")
	eq(s.get("rough_ch"), 0, "separate roughness map: red channel")
	# Unprefixed maps take the container's name.
	var bare := TextureLibrary.build_sets(["Albedo.jpg", "Normal.jpg", "Roughness.jpg"], "stucco_wall_tewhehno_1k")
	eq(bare.size(), 1, "unprefixed maps are one set")
	eq(bare[0]["key"] if bare.size() == 1 else "", "stucco_wall_tewhehno", "unprefixed set keyed by the container")
	# Poly Haven: prefer the OpenGL normal; ARM gives roughness in green.
	var ph := TextureLibrary.build_sets(["brick_wall_001_diff_2k.jpg", "brick_wall_001_nor_dx_2k.jpg", "brick_wall_001_nor_gl_2k.jpg",
		"brick_wall_001_arm_2k.jpg"], "brick_wall_001_2k")
	eq(ph.size(), 1, "poly haven set")
	if ph.size() == 1:
		eq(String(ph[0]["maps"]["normal"]), "brick_wall_001_nor_gl_2k.jpg", "OpenGL normal preferred")
		eq(ph[0]["normal_dx"], false, "not flagged DirectX")
		eq(ph[0]["rough_ch"], 1, "ARM roughness is green")
	var dxonly := TextureLibrary.build_sets(["x_Color.png", "x_NormalDX.png"], "x")
	eq(dxonly[0]["normal_dx"] if dxonly.size() == 1 else null, true, "DirectX-only normal flagged")
	var gloss := TextureLibrary.build_sets(["w_Diffuse.png", "w_Gloss.png"], "w")
	eq(gloss[0]["rough_inv"] if gloss.size() == 1 else null, true, "gloss is inverted roughness")
	# A folder of plain pictures: one set each, named after the file.
	var loose := TextureLibrary.build_sets(["brick.png", "grass.jpg", "notes.txt", "rusted_metal.jpg"], "Textures")
	eq(loose.size(), 3, "three pictures, three sets")
	eq(_set_of(loose, "brick").get("name"), "Brick", "picture named after its file")
	eq(_set_of(loose, "rusted_metal").get("name"), "Rusted Metal", "'metal' in a picture's name is not a metal map")
	var one := TextureLibrary.build_sets(["grass.jpg"], "Textures")
	eq(one[0]["name"] if one.size() == 1 else "", "Grass", "a lone picture is not named after its folder")
	# Two sets in one zip, in subfolders.
	var two := TextureLibrary.build_sets(["a/stone_Albedo.png", "a/stone_Normal.png", "b/moss_Albedo.png"], "pack")
	eq(two.size(), 2, "two sets in one zip")
	eq(_set_of(two, "stone").get("maps", {}).get("normal"), "a/stone_Normal.png", "maps stay with their set")
	# Maps without a colour map are not a set.
	eq(TextureLibrary.build_sets(["x_Normal.png", "x_Roughness.png"], "x").size(), 0, "no colour map, no set")


func _gltf() -> void:
	var g := {"materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 2}},
		"normalTexture": {"index": 1}}], "textures": [{"source": 0}, {"source": 1}, {"source": 2}],
		"images": [{"uri": "tex/T_x_B.png"}, {"uri": "tex/T_x_N.png"}, {"uri": "tex/T_x%20MR.png"}]}
	var sets := TextureLibrary.build_sets(["m/tex/T_x_B.png", "m/tex/T_x_N.png", "m/tex/T_x MR.png"], "surface_x_2k_ue_high",
		{"m/x.gltf": JSON.stringify(g)})
	eq(sets.size(), 1, "glTF set")
	if sets.size() == 1:
		eq(sets[0]["maps"]["color"], "m/tex/T_x_B.png", "glTF colour map")
		eq(sets[0]["maps"].get("normal"), "m/tex/T_x_N.png", "glTF normal map")
		eq(sets[0]["maps"].get("rough"), "m/tex/T_x MR.png", "glTF metal-roughness map (uri decoded)")
		eq(sets[0]["rough_ch"], 1, "glTF roughness is green")
		eq(sets[0]["name"], "Surface X Ue High", "glTF set named after the zip")
	eq(TextureLibrary.sets_from_gltf("{not json", ""), {}, "bad glTF ignored")


func _choice() -> void:
	var r := func(n: int) -> Dictionary: return {"res": n}
	expect(TextureLibrary._better(r.call(1024), r.call(2048)), "1K beats 2K (scaled to 1024 anyway)")
	expect(TextureLibrary._better(r.call(2048), r.call(4096)), "2K beats 4K")
	expect(TextureLibrary._better(r.call(2048), r.call(512)), "2K beats 512")
	expect(not TextureLibrary._better(r.call(512), r.call(1024)), "512 loses to 1K")
	expect(not TextureLibrary._better(r.call(2048), r.call(2048)), "a tie keeps the first")


func _image(w: int, h: int, c: Color) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGB8)
	img.fill(c)
	return img


func _zip(path: String, files: Dictionary) -> void:
	var z := ZIPPacker.new()
	z.open(path)
	for name in files:
		z.start_file(name)
		z.write_file(files[name])
		z.close_file()
	z.close()


func _files() -> void:
	var dir := ProjectSettings.globalize_path(TMP)
	_wipe(dir)
	DirAccess.make_dir_recursive_absolute(dir.path_join("fab"))
	DirAccess.make_dir_recursive_absolute(dir.path_join("fab/plaster_unzipped_2k"))
	var grey := _image(256, 256, Color(0.5, 0.5, 0.5))
	_zip(dir.path_join("fab/plaster_wall_qwertyu_1k.zip"), {
		"qwertyu_1K_Albedo.jpg": grey.save_jpg_to_buffer(0.95),
		"qwertyu_1K_Normal.png": _image(64, 64, Color(0.5, 0.5, 1.0)).save_png_to_buffer(),
		"qwertyu_1K_Roughness.jpg": _image(64, 64, Color(0.8, 0.8, 0.8)).save_jpg_to_buffer(),
		"qwertyu_Preview.png": _image(160, 90, Color(0.9, 0.2, 0.2)).save_png_to_buffer()})
	_zip(dir.path_join("fab/plaster_wall_qwertyu_4k.zip"), {"qwertyu_4K_Albedo.jpg": grey.save_jpg_to_buffer(0.95)})
	_zip(dir.path_join("fab/not_textures.zip"), {"readme.txt": "hello".to_utf8_buffer()})
	_image(3000, 1500, Color(0.2, 0.6, 0.3)).save_png(dir.path_join("fab/plaster_unzipped_2k/big_Albedo.png"))
	_image(32, 32, Color(1, 1, 1)).save_png(dir.path_join("fab/plaster_unzipped_2k/big_Height.png"))
	var lib := TextureLibrary.new()
	lib.scan_folders([dir])
	eq(lib.sets.size(), 2, "two sets found (one zip in two sizes, one folder)")
	var q: Dictionary = lib.sets.get("qwertyu", {})
	eq(String(q.get("container", "")).get_file(), "plaster_wall_qwertyu_1k.zip", "the 1K copy is used")
	eq(q.get("name"), "Plaster Wall Qwertyu", "named after the zip")
	eq(q.get("zip"), true, "read from the zip")
	var imgs := TextureLibrary.load_images(q)
	expect(not imgs.has("error"), "zip set loads (%s)" % imgs.get("error", ""))
	if imgs.has("color"):
		eq((imgs["color"] as Image).get_size(), Vector2i(256, 256), "small colour map kept at its size")
		expect((imgs["color"] as Image).has_mipmaps(), "colour map has mipmaps")
		expect(absf(float(imgs["mean_lum"]) - 0.214) < 0.02, "mean brightness is linear (%.3f)" % float(imgs["mean_lum"]))
		expect(imgs.has("normal") and imgs.has("rough"), "normal and roughness maps loaded")
	var b: Dictionary = lib.sets.get("big", {})
	eq(b.get("zip"), false, "folder set")
	eq(b.get("name"), "Plaster Unzipped", "folder set named after the folder")
	var bi := TextureLibrary.load_images(b)
	if bi.has("color"):
		eq((bi["color"] as Image).get_size(), Vector2i(1024, 512), "large map scaled to 1024, aspect kept")
	else:
		expect(false, "folder set loads (%s)" % bi.get("error", ""))
	var broken := q.duplicate(true)
	broken["maps"]["color"] = "missing.jpg"
	expect(TextureLibrary.load_images(broken).has("error"), "a missing map reports an error")
	_wipe(dir)


func _wipe(dir: String) -> void:
	if not DirAccess.dir_exists_absolute(dir):
		return
	var d := DirAccess.open(dir)
	for f in d.get_files():
		d.remove(f)
	for sub in d.get_directories():
		_wipe(dir.path_join(sub))
	DirAccess.remove_absolute(dir)


func _meta(name: String, id: String, area: String, colors: Array) -> String:
	return JSON.stringify({"name": name, "id": id, "meta": [{"key": "scanArea", "value": area}],
		"semanticTags": {"color": colors}, "maps": []})


## The Epic Games launcher's FabLibrary layout: one folder per material, one
## subfolder per resolution, Megascans names and a JSON file with the real name.
func _megascans() -> void:
	eq(TextureLibrary.scan_size("2x2 m"), 2.0, "scan size 2x2 m")
	eq(TextureLibrary.scan_size("0.5 x 0.5 m"), 0.5, "scan size 0.5 m")
	eq(TextureLibrary.scan_size("large"), 0.0, "no scan size")
	var dir := ProjectSettings.globalize_path(TMP)
	_wipe(dir)
	var px := _image(64, 64, Color(0.6, 0.55, 0.45)).save_jpg_to_buffer()
	var mats := [["Stucco Wall-bc28f709", "stucco_wall_tewhehno", "Stucco_Wall_tewhehno", "Stucco Wall", "tewhehno", "2x2 m", ["tan"]],
		["Wall Paint-3026294c", "wall_paint_vdbkbbg", "Wall_Paint_vdbkbbg", "Wall Paint", "vdbkbbg", "1x1 m", ["azure", "blue"]],
		["Wall Paint-4f707c07", "wall_paint_ue4lfbfa", "Wall_Paint_ue4lfbfa", "Wall Paint", "ue4lfbfa", "2x2 m", ["white", "brown"]]]
	for m in mats:
		for res in ["2k", "4k"]:
			var sub := dir.path_join(m[0]).path_join("%s_%s" % [m[1], res])
			DirAccess.make_dir_recursive_absolute(sub)
			for map in ["BaseColor", "Normal", "Roughness", "Gloss", "AO", "Bump", "Cavity", "Displacement", "Specular"]:
				var f := FileAccess.open(sub.path_join("%s_%s_%s.jpg" % [m[2], res.to_upper(), map]), FileAccess.WRITE)
				f.store_buffer(px)
				f.close()
			var j := FileAccess.open(sub.path_join(m[4] + ".json"), FileAccess.WRITE)
			j.store_string(_meta(m[3], m[4], m[5], m[6]))
			j.close()
	# Megascans metadata without a name: the folder's name without the id.
	var sub := dir.path_join("Metal Blue-6b089123").path_join("industrial_metals_panel_metal_blue_04_xeuscei_2k")
	DirAccess.make_dir_recursive_absolute(sub)
	for map in ["Basecolor", "Normal", "Roughness"]:
		var f := FileAccess.open(sub.path_join("xeuscei_2K_%s.jpg" % map), FileAccess.WRITE)
		f.store_buffer(px)
		f.close()
	var jm := FileAccess.open(sub.path_join("xeuscei.json"), FileAccess.WRITE)
	jm.store_string(JSON.stringify({"id": "xeuscei", "meta": [{"key": "scanArea", "value": "1x1 m"}], "maps": []}))
	jm.close()
	# A model pack's own textures are not offered (lone pictures next to an FBX).
	var rig := dir.path_join("Look Through Window Animation Pack-7bf0a63b").path_join("lookwindow01_fbx")
	DirAccess.make_dir_recursive_absolute(rig.path_join("Rigs/Textures"))
	FileAccess.open(rig.path_join("lookwindow01.fbx"), FileAccess.WRITE).close()
	_image(16, 16, Color.WHITE).save_png(rig.path_join("Rigs/Textures/T_Manny_01_D.png"))
	var lib := TextureLibrary.new()
	lib.scan_folders([dir])
	eq(lib.sets.get("xeuscei", {}).get("name"), "Industrial Metals Panel Metal Blue 04", "name from the folder without the id")
	eq(lib.sets.get("xeuscei", {}).get("tile"), 1.0, "tile size from id-only metadata")
	eq(lib.sets.has("t_manny_01"), false, "a model pack's own texture is not offered")
	lib.sets.erase("xeuscei")
	eq(lib.sets.size(), 3, "three Megascans materials (2K and 4K copies are one set)")
	var st: Dictionary = lib.sets.get("stucco_wall_tewhehno", {})
	eq(st.get("name"), "Stucco Wall", "name from the Megascans JSON")
	eq(st.get("tile"), 2.0, "tile size from the scan area")
	eq(String(st.get("container", "")).get_file(), "stucco_wall_tewhehno_2k", "the 2K copy is used")
	eq(String(st.get("maps", {}).get("rough", "")).get_file(), "Stucco_Wall_tewhehno_2K_Roughness.jpg", "roughness map, not gloss")
	eq(st.get("rough_inv"), false, "roughness not inverted")
	eq(lib.sets.get("wall_paint_vdbkbbg", {}).get("name"), "Wall Paint (azure, blue)", "same names told apart by colour")
	eq(lib.sets.get("wall_paint_ue4lfbfa", {}).get("name"), "Wall Paint (white, brown)", "same names told apart by colour (2)")
	eq(lib.suggested_tile("wall_paint_vdbkbbg", 3.0), 1.0, "suggested tile from the scan area")
	eq(lib.suggested_tile("nope", 3.0), 3.0, "suggested tile falls back")
	_wipe(dir)
