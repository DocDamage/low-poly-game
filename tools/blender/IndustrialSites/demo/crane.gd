extends Node3D
## One crane. A/D travels or slews, W/S runs the trolley or boom, Space hoists, C lowers, R grips and releases.

var world: Node3D
var e := {}
var asset := ""
var parts := {}
var kind := "bridge"
var drop := 2.0                                             # rope paid out
var along := 0.0
var across := 0.0
var held: Node3D = null
var was := false
var start := Vector3.ZERO


func _ready() -> void:
	asset = e.asset
	parts = e.rig.get_meta("parts")
	kind = "bridge" if parts.has("slidey_trolley") else "gantry" if parts.has("slidey_boom") else "boom"
	start = e.node.position
	across = -.35 if kind == "boom" else 0.0


func post() -> Vector3:
	if kind == "bridge":
		return Vector3(e.node.position.x, 15.1, e.node.position.z + 10.5)
	return e.node.global_position + e.node.global_basis * Vector3(3.4, 0, 2.5)


func enter() -> void:
	world.hud.warn("A/D travel   W/S trolley   Space up   C down   R grip and release", 7)


func leave() -> void:
	pass


func gauge() -> String:
	return "%s    hook %.1f m    %s    F leaves" % [e.name, hook().y, "carrying " + str(held.get_meta("what")).replace("_", " ") if held else "empty"]


func hook() -> Vector3:
	return parts.hook.global_position + Vector3.DOWN * .8


func grip() -> void:
	if held:
		var n := held
		held = null
		var floor_at: Vector3 = world.ground(n.global_position + Vector3.UP * .4, .2, 60.0)
		var t := create_tween()
		t.tween_property(n, "global_position", floor_at, clampf(n.global_position.distance_to(floor_at) / 9.0, .05, 1.2)).set_ease(Tween.EASE_IN)
		t.tween_callback(func(): world.sys.cranes.placed(n))
		world.synth.play("clunk", -8)
		return
	held = world.sys.cranes.nearest(hook())
	if held:
		world.synth.play("clang", -14)
		world.sys.uses.event("crane_grip", {"what": held.get_meta("what")})


func move(x: float, y: float, z: float, dt: float) -> void:
	drop = clampf(drop - z * dt * 2.4, .6, 130.0 if kind == "gantry" else 24.0)
	match kind:
		"bridge":
			along = along + x * dt * 3.2
			across = clampf(across - y * dt * 2.2, -10.5, 10.5)
			e.node.position.x = clampf(start.x + along, -108.0, 8.0)
			along = e.node.position.x - start.x
			parts.slidey_trolley.position.z = parts.slidey_trolley.get_meta("pivot").z + across
		"gantry":
			along = clampf(along + x * dt * 1.6, -20.0, 20.0)
			var a: float = along / 257.0 + atan2(start.x, 260.0 - start.z)
			var r := 257.0
			e.node.position = Vector3(sin(a) * r, start.y, 260.0 - cos(a) * r)
			e.node.rotation.y = -a
			across = clampf(across + y * dt * 1.5, -6.0, 3.0)
			parts.slidey_boom.position.z = parts.slidey_boom.get_meta("pivot").z - across
		_:
			along = along - x * dt * .25
			across = clampf(across + y * dt * .12, -.6, .25)
			parts.house.rotation.y = along
			parts.boom.rotation.x = across
	var rope: Node3D = parts.rope
	var tip: float = parts.hook.get_meta("pivot").y - parts.rope.get_meta("pivot").y
	rope.global_rotation = Vector3(0, e.node.global_rotation.y + along * float(kind == "boom"), 0)
	rope.scale = Vector3(1, maxf(.1, drop / maxf(absf(tip), .5)), 1)
	if parts.hook.get_parent() == rope:                     # the hook hangs level whatever the jib does
		parts.hook.scale.y = 1.0 / rope.scale.y
	else:
		parts.hook.global_position = rope.global_position + Vector3.DOWN * drop
	if held:
		held.global_position = hook() + Vector3.DOWN * world.lib.info[held.get_meta("what")].hi[2]


func _physics_process(dt: float) -> void:
	var p: CharacterBody3D = world.player
	if p.ride != self:
		return
	var s = p.stick()
	move(s.x, s.y, float(p.key(KEY_SPACE)) - float(p.key(KEY_C)), dt)
	var r = p.key(KEY_R)
	if r and not was:
		grip()
	was = r
	p.global_position = post()
	global_position = post()
	if not world.photo:
		var b := Basis.from_euler(Vector3(clampf(p.pitch - .25, -1.5, .4), p.yaw, 0))
		world.cam.global_position = hook() + Vector3.UP * 4.0 + b.z * 13.0
		if kind == "bridge":
			world.cam.global_position = world.cam.global_position.clamp(Vector3(-110, 16, 87), Vector3(10, 40, 113))
		world.cam.basis = b
