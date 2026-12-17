extends Node
## Start menu and command line: -- quarry|dam [--check] [--shots a,b] .

const SITES := {"quarry": "Ironridge Quarry", "dam": "Titan Dam"}
var world: Node3D
var library: RefCounted


func _ready() -> void:
	get_tree().auto_accept_quit = false
	var args := OS.get_cmdline_user_args()
	for a in args:
		if SITES.has(a):
			open(a)
			if "--check" in args:
				add_child(load("res://check.gd").new())
			if "--shots" in args:
				var s: Node = load("res://shots.gd").new()
				s.want = args[args.find("--shots") + 1].split(",")
				add_child(s)
			return
	menu()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		quit()


## Lets background work finish and takes the world apart before the engine stops.
func quit(code := 0) -> void:
	if world:
		for i in 300:
			if not world.sys.nav.busy:
				break
			await get_tree().process_frame
		world.free()
		world = null
	library = null
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().quit(code)


func menu() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var box := VBoxContainer.new()
	box.set_anchors_preset(Control.PRESET_CENTER)
	box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	box.grow_vertical = Control.GROW_DIRECTION_BOTH
	box.add_theme_constant_override("separation", 18)
	add_child(box)
	var t := Label.new()
	t.text = "Choose a site"
	t.add_theme_font_size_override("font_size", 40)
	box.add_child(t)
	for s in SITES:
		var b := Button.new()
		b.text = SITES[s]
		b.custom_minimum_size = Vector2(380, 70)
		b.add_theme_font_size_override("font_size", 26)
		b.pressed.connect(func():
			box.queue_free()
			open(s))
		box.add_child(b)
	(box.get_child(1) as Button).grab_focus()


func open(site: String) -> void:
	if world:
		world.queue_free()
	if library == null:
		library = preload("res://library.gd").new()
	world = preload("res://world.gd").new()
	world.site = site
	world.lib = library
	world.main = self
	add_child(world)
