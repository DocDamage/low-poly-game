extends Node3D
const Mover = preload("res://addons/new_avalon_attractions/mechanisms.gd")
const Walker = preload("res://walker.gd")
var world: Node3D
var motor: Node3D
var player: CharacterBody3D
var display: Label
var current := "TH"
const Climate=preload("res://addons/new_avalon_attractions/climate.gd")
const Wildlife=preload("res://addons/new_avalon_attractions/wildlife.gd")
const Navigation=preload("res://addons/new_avalon_attractions/npc_navigation.gd")
const Story=preload("res://addons/new_avalon_attractions/story.gd")
var climate:Node
var wildlife:Node
var navigation:Node
var story:Node
var progress_by_area:Dictionary={}
var message:=""
var message_time:=0.0

func _ready() -> void:
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-55, -30, 0)
	light.shadow_enabled = true
	add_child(light)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.13, 0.18, 0.26)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color(0.75, 0.83, 1)
	env.environment.ambient_light_energy = 0.8
	add_child(env)
	var ui := CanvasLayer.new()
	add_child(ui)
	display = Label.new()
	display.position = Vector2(16, 16)
	ui.add_child(display)
	load_destination("TH")

func load_destination(prefix: String) -> void:
	if is_instance_valid(world):
		progress_by_area[current]=story.progress if is_instance_valid(story) else 0
		remove_child(world)
		world.queue_free()
	current = prefix
	world = Node3D.new()
	add_child(world)
	motor = Mover.new()
	world.add_child(motor)
	var count := 0
	for filename in ResourceLoader.list_directory("res://data"):
		if not filename.begins_with(prefix + "_") or not filename.ends_with(".glb") or "_LOD" in filename:
			continue
		var scene := load("res://data/" + filename) as PackedScene
		if scene:
			world.add_child(scene.instantiate())
			count += 1
	motor.install(world)
	player = Walker.new()
	world.add_child(player)
	var marker_name: String = {"TH":"MARK_TH_Entry", "CT":"MARK_CT_Entry", "EN":"MARK_EN_Entry"}[prefix]
	var marker := world.find_child(marker_name, true, false) as Node3D
	player.position = marker.global_position + Vector3(0, 1, 0) if marker else Vector3(0, 20, 0)
	player.gravity = 9.81
	climate=Climate.new();world.add_child(climate);climate.install(prefix,player)
	climate.fault_changed.connect(sync_fan)
	if prefix=="EN":
		for i in range(8):sync_fan(i,true)
	wildlife=Wildlife.new();world.add_child(wildlife);wildlife.install(prefix,player,climate)
	navigation=Navigation.new();world.add_child(navigation);navigation.install(prefix)
	story=Story.new();world.add_child(story);story.install(prefix,world,climate,progress_by_area.get(prefix,0))
	if prefix=="EN" and story.progress==4:climate.set_operational(7,false)
	display.text = "%s | %d chunks | WASD / mouse / Space | E mechanism | 1–3 destinations | R respawn | Esc mouse" % [prefix,count]
	print("AVD_DESTINATION ", prefix, " chunks=",count," bodies=",world.find_children("*","StaticBody3D",true,false).size())
	if count == 0: push_error("No GLB chunks for "+prefix)

func _unhandled_key_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo: return
	match event.keycode:
		KEY_1: load_destination("TH")
		KEY_2: load_destination("CT")
		KEY_3: load_destination("EN")
		KEY_R: load_destination(current)
		KEY_E:
			var result:String=motor.toggle_nearest(player.global_position)
			announce(result)
			if result.begins_with("MOVE_EN_Fan_"):
				var i:int=int(result.get_slice("_",3).get_slice(" ",0))
				climate.set_operational(i,result.ends_with("1"))
		KEY_C: announce(climate.toggle_near(player.global_position))
		KEY_F: announce(story.interact(player.global_position))
		KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func announce(text:String)->void:
	message=text;message_time=4.0
func _process(delta:float)->void:
	if not is_instance_valid(player) or not is_instance_valid(story):return
	message_time=maxf(0,message_time-delta)
	display.text="%s | WASD / Space jump & climb / Shift sprint & wallrun / Ctrl crouch\nE mechanism | C climate | F investigate | 1–3 switch | R reset\n%s\n%s\nParkour: %s | stamina %.0f\n%s" % [current,climate.status(player.global_position),story.status(player.global_position),player.parkour.mode,player.parkour.stamina,message if message_time>0 else ""]


func sync_fan(index:int,operational:bool)->void:
	for m in motor.motors:
		if String(m.body.name)=="MOVE_EN_Fan_"+str(index):m.goal=1.0 if operational else 0.0
