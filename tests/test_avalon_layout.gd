extends SceneTree
const Layout=preload("res://scripts/world/avalon_layout.gd")
func _initialize():
	var args=OS.get_cmdline_user_args()
	if args.is_empty() or not FileAccess.file_exists(args[0]):
		printerr("Supply the original New Avalon save after --")
		quit(2)
		return
	var file=args[0]
	var data=JSON.parse_string(FileAccess.get_file_as_string(file))
	var cash=data.city.player.cash
	print("Legacy map signature ",Layout.fingerprint(data))
	var edited=data.duplicate(true)
	edited.city.paths[0].points[0][0]+=12
	Layout.upgrade(edited)
	Layout.upgrade(data)
	var ok=data.city.get("layout_revision",0)==3 and not edited.city.has("layout_revision") and cash==data.city.player.cash
	print("Migration and custom layout protection ",ok)
	quit(int(not ok))

