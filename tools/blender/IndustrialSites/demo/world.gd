extends Node3D
## One site: wires the streamer to the sky, water, player and every gameplay system.

const Library := preload("res://library.gd")
var site := "quarry"
var lib: RefCounted
var main: Node
var lay := {}
var streamer: Node3D
var motion: RefCounted
var water: Node3D
var sky: Node3D
var player: CharacterBody3D
var cam: Camera3D
var hud: CanvasLayer
var synth: Node
var ledger: RefCounted
var sys := {}                                               # name -> system node
var photo := false
var caves := {}                                             # 10 m cells that are underground


static func v3(a: Array, dz := 0.0) -> Vector3:
	return Vector3(a[0], a[2] + dz, -a[1])


func _ready() -> void:
	var dir: String = Library.root.path_join(site)
	lay = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("layout.json")))
	motion = preload("res://motion.gd").new()
	ledger = preload("res://ledger.gd").new()
	streamer = preload("res://streamer.gd").new()
	add_child(streamer)
	streamer.setup(lib, motion, lay, dir)
	for t in lay.tunnels:
		caves[cave_key(v3(t, 1.5))] = true
	water = preload("res://waters.gd").new()
	add_child(water)
	water.setup(lay.waters)
	synth = preload("res://synth.gd").new()
	add_child(synth)
	sky = preload("res://sky.gd").new()
	sky.world = self
	add_child(sky)
	cam = Camera3D.new()
	cam.far = 6000.0
	cam.near = .08
	cam.fov = 72.0
	add_child(cam)
	cam.make_current()
	player = preload("res://player.gd").new()
	player.world = self
	add_child(player)
	hud = preload("res://hud.gd").new()
	hud.world = self
	add_child(hud)
	for n in ["uses", "fleet", "lifts", "doors", "people", "trains", "jobs", "races", "events", "rescue", "finds", "ropes", "fishing", "cranes", "manager", "nav"] + (["plant", "pitwork"] if site == "quarry" else ["hydro", "cable"]):
		if ResourceLoader.exists("res://%s.gd" % n):
			var s: Node = load("res://%s.gd" % n).new()
			s.name = n
			s.world = self
			sys[n] = s
			add_child(s)
	player.place(v3(lay.spawn))
	streamer.update(player.global_position, true)


func cave_key(p: Vector3) -> Vector3i:
	return Vector3i(roundi(p.x / 10.0), roundi(p.y / 6.0), roundi(p.z / 10.0))


func underground(p: Vector3) -> bool:
	var k := cave_key(p + Vector3.UP * .5)
	for dy in [0, -1]:
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				if caves.has(k + Vector3i(dx, dy, dz)):
					var c := Vector3(k.x + dx, 0, k.z + dz) * 10.0
					if absf(c.x - p.x) < 8 and absf(c.z - p.z) < 8:
						return true
	return false


func _process(dt: float) -> void:
	motion.step(dt)
	if not photo:
		streamer.update(player.focus())


func say(who: String, text: String, secs := 5.0) -> void:
	hud.say(who, text, secs)


func ground(p: Vector3, up := 3.0, down := 400.0) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * up, p + Vector3.DOWN * down, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	return hit.position if hit else p
