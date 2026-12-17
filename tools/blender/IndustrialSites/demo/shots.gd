extends Node
## Saves named views for review: -- quarry --shots pit,plant .

const VIEWS := {
	"pit": [[-340, -60, 70], [140, 60, -110], 60], "plant": [[-300, -330, 48], [-120, -450, 4], 55], "freight": [[60, -600, 26], [230, -540, 0], 60], "floor": [[70, 20, -138], [150, 66, -146], 60], "lake": [[-395, 60, 34], [-510, 190, -10], 65], "offices": [[-585, -440, 14], [-575, -360, 2], 65],
	"mine": [[120, 290, -88], [120, 330, -88.6], 70], "station": [[130, 525, -88.5], [155, 525, -88], 75], "over": [[-700, -800, 620], [60, 0, -60], 55], "deck": [[-345, 60, 10], [120, 50, -90], 70],
	"dam": [[40, -560, 120], [0, -20, 80], 60], "crest": [[-196, -84, 184], [60, -10, 172], 65], "reservoir": [[-420, -160, 300], [100, 900, 160], 65], "hall": [[-108, -108, 26], [0, -98, 13], 72], "gallery": [[-36, 248, 0], [0, 0, 0], 70], "yard": [[-112, -240, 60], [-20, -100, 20], 62], "village": [[-590, 640, 140], [-460, 712, 130], 70], "spill": [[60, -300, 40], [60, -60, 100], 62], "switch": [[60, -400, 50], [170, -330, 18], 60], "marina": [[-330, 190, 186], [-420, 290, 172], 65], "lab": [[240, -335, 16.8], [300, -335, 16.4], 70], "overdam": [[900, -900, 800], [0, 300, 100], 55],
	"pitnight": [[-340, -60, 70], [140, 60, -110], 60], "yardside": [[110, -575, 14], [260, -525, 0], 65],
	"spillrun": [[-20, -330, 34], [55, -60, 95], 62], "night": [[20, -340, 44], [-20, -60, 80], 70], "sunken": [[-520, 640, 134], [-450, 720, 126], 70], "gates": [[10, 40, 186], [80, -22, 172], 60], "dig": [[95, 20, -139], [130, 60, -146], 60]}
var want := []
var w := 0.0


## roomN looks at the furniture of the Nth room from its doorway side.
func _room(world: Node3D, n: int) -> Array:
	var q: Dictionary = world.lay.rooms[n]
	var mid := Vector3.ZERO
	var count := 0.0
	for it in world.lay.items:
		var at := Vector3(it[1], it[2], it[3])
		var d := Vector2(at.x - q.at[0], at.y - q.at[1]).length()
		if d < 7.0 and d > .5 and absf(at.z - q.at[2]) < 1.5:
			mid += at
			count += 1
	var a := Vector3(q.at[0], q.at[1], q.at[2] + 1.75)
	var to := mid / count if count else a + Vector3(0, 3, 0)
	print("ROOM %d %s in %s" % [n, q.name, q.of])
	var back := (Vector2(a.x, a.y) - Vector2(to.x, to.y)).normalized() * .8
	return [[a.x + back.x, a.y + back.y, a.z], [to.x, to.y, q.at[2] + .9], 80]


func _ready() -> void:
	var world: Node3D = get_parent().world
	for i in 5:
		await get_tree().process_frame
	world.photo = true
	world.hud.visible = false
	world.player.process_mode = Node.PROCESS_MODE_DISABLED
	var at := Vector3.ZERO
	for name in want:
		if name == "spillrun":
			world.sys.hydro.set_gates(1.0)
			await get_tree().create_timer(12.0).timeout
		world.sky.hour = 21.5 if name in ["night", "pitnight"] else 10.5
		var v: Array = VIEWS[name].duplicate(true) if VIEWS.has(name) else _room(world, int(name.substr(4)))
		if name == "gallery":
			var a := deg_to_rad(-6 * 2.2645)
			v = [[251 * sin(a), -260 + 252.4 * cos(a), 93.6], [253 * sin(a + .1), -260 + 253 * cos(a + .1), 93.2], 75]
		var eye := Vector3(v[0][0], v[0][2], -v[0][1])
		world.cam.look_at_from_position(eye, Vector3(v[1][0], v[1][2], -v[1][1]))
		world.cam.fov = v[2]
		var t0 := Time.get_ticks_msec()
		while Time.get_ticks_msec() - t0 < 25000:
			world.streamer.update(eye, true)
			await get_tree().process_frame
			if world.streamer.settled():
				break
		for i in 40:
			await get_tree().process_frame
		var frames := Engine.get_frames_drawn()
		var t1 := Time.get_ticks_usec()
		for i in 30:
			await get_tree().process_frame
		print("SHOT %s: %.1f ms a frame, %d draw calls, %dk tris, %s" % [name, (Time.get_ticks_usec() - t1) / 30000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, world.streamer.stats])
		get_viewport().get_texture().get_image().save_png("user://%s.png" % name)
	print("SHOTS ", OS.get_user_data_dir())
	get_parent().quit()
