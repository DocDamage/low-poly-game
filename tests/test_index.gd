extends Node
## Headless indexing test: godot --headless --path . tests/test_index.tscn -- --lib <dir> --only a,b,c
var t0 := 0

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var lib := ""
	var only := []
	var force := false
	for i in args.size():
		if args[i] == "--lib": lib = args[i + 1]
		if args[i] == "--only": only = Array(args[i + 1].split(",", false))
		if args[i] == "--force": force = true
	Settings.set_value("asset_root", "F:/dev/lowpoly world", false)
	Settings.set_value("library_dir", lib, false)
	Settings.set_value("blender_path", "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe", false)
	Catalog.open_library(lib)
	Indexer.log_line.connect(func(t, l): print("[%s] %s" % [l, t]))
	Indexer.finished.connect(_done)
	t0 = Time.get_ticks_msec()
	if not Indexer.start({"only": only, "force": force}):
		print("INDEXER DID NOT START"); get_tree().quit(1)
	get_tree().create_timer(1500).timeout.connect(func(): print("TIMEOUT"); get_tree().quit(2))

func _done(summary: Dictionary) -> void:
	print("SUMMARY ", summary)
	var cats := {}
	for id in Catalog.assets:
		var e: Dictionary = Catalog.get_asset(id)
		var key: String = e["source_id"] + " / " + e["category"]
		cats[key] = cats.get(key, 0) + 1
	var keys := cats.keys(); keys.sort()
	for k in keys: print("  ", k, ": ", cats[k])
	for sid in Catalog.sources:
		var s: Dictionary = Catalog.sources[sid]
		print("SOURCE ", sid, " status=", s.get("status"), " assets=", s.get("assets"), " prefabs=", s.get("prefabs"), " excluded=", s.get("excluded"), " ", s.get("message", ""))
	get_tree().quit()
