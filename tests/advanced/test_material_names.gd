extends SceneTree
## Plan A3 gate: the Material Maker export naming must group cleanly in the
## existing TextureLibrary before any texture set is exported.
## Run: godot --headless --path . --script tests/advanced/test_material_names.gd
const FIRST_TWELVE := ["weathered_asphalt", "concrete_slab", "painted_steel", "rust_steel",
	"brick", "timber", "quarry_granite", "shale", "wet_concrete", "pool_tile",
	"glass_framing", "rubber"]

var failures := 0

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
	print("PASS " if ok else "FAIL ", label)

func _initialize() -> void:
	for id in FIRST_TWELVE:
		var names := []
		for suffix in ["Color", "NormalGL", "Roughness", "ORM"]:
			names.append("data/advanced/materials/%s/%s_1K_%s.png" % [id, id, suffix])
		var c: Dictionary = TextureLibrary.classify(String(names[0]).get_file())
		check(c["type"] == "color" and c["base"] == id and c["res"] == 1024, "%s colour name parses" % id)
		check(not TextureLibrary.classify(String(names[1]).get_file())["dx"], "%s normal is OpenGL" % id)
		var sets: Array = TextureLibrary.build_sets(names, id)
		var ok: bool = sets.size() == 1
		if ok:
			var maps: Dictionary = sets[0]["maps"]
			ok = maps.has("color") and maps.has("normal") and maps.has("rough") and not sets[0]["normal_dx"]
		check(ok, "%s groups into one set with colour, normal and roughness" % id)
	print("MATERIAL_NAMES ", "PASS" if failures == 0 else "FAILURES %d" % failures)
	quit(1 if failures else 0)
