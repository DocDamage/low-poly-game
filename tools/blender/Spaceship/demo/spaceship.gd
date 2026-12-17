extends CharacterBody3D
## The Wanderer. Walk in up the ramp, explore both decks, sit down and fly.
##
## Two physics spaces make this steady. The hull moves in the normal world. The person
## aboard walks in a private copy of the interior that never moves, and the camera maps
## that position back into the ship. Turning, climbing and banking cannot shake them off.
##
## Needs Spaceship.glb and Spaceship.layout.json next to it. Ground and buildings need colliders.

signal mode_changed(mode: int)
signal landed
signal took_off

enum { OUTSIDE, ABOARD, PILOT }

@export var model: PackedScene = preload("res://Spaceship.glb")
@export var layout: JSON = preload("res://Spaceship.layout.json")
@export var cruise_speed := 45.0
@export var boost_speed := 110.0
@export var climb_speed := 16.0
@export var turn_rate := 0.85
@export var walk_speed := 3.6
@export var run_speed := 6.2
@export var eye_height := 1.55
@export var start_outside := true

const INSIDE_LAYER := 10           # render layer the cabin lamps shine on
const SILL := 9.9                  # ramp hinge, metres behind the ship's origin
const RAMP_END := 14.05
const FLOOR_LOW := 1.5

var mode := OUTSIDE
var on_ground := true
var ramp_open := true
var ramp := 1.0                    # 0 shut, 1 down
var gear := 1.0
var speed := 0.0
var lift := 0.0
var heading := 0.0
var altitude := 0.0
var thrust := 0.0
var chase_view := true
var room := ""
var override := {}                 # tests and cutscenes: {move, up, boost, run}
var mouse_look := true

var parts := {}
var rest := {}
var doors: Array[Dictionary] = []
var data: Dictionary
var visual: Node3D
var inner: SubViewport
var walker: CharacterBody3D        # inside the private copy, ship coordinates
var outsider: CharacterBody3D      # in the world
var ramp_inner: CollisionShape3D
var ramp_outer: CollisionShape3D
var cam: Camera3D
var label: Label
var prompt: Label
var yaw := 0.0
var pitch := 0.0
var was := Transform3D.IDENTITY
var walker_was := Vector3.ZERO
var outsider_was := Vector3.ZERO
var bank := 0.0
var nose := 0.0
var tilt := 0.0
var clock := 0.0


static func point(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -a[1])


func _ready() -> void:
	motion_mode = MOTION_MODE_FLOATING
	data = layout.data
	visual = model.instantiate()
	add_child(visual)
	visual.top_level = true
	for n in visual.find_children("*", "MeshInstance3D", true, false):
		parts[String(n.name)] = n
		rest[String(n.name)] = n.transform
		if not (String(n.name).begins_with("Hull") or String(n.name).begins_with("Nacelle") or String(n.name).begins_with("Gear")):
			n.set_layer_mask_value(INSIDE_LAYER, true)
	_build_colliders()
	for d in data.doors:
		doors.append({at = point(d.at), axis = Vector3.RIGHT if d.axis == "x" else Vector3.FORWARD, travel = float(d.travel), open = 0.0,
			a = "Door_%s_A" % d.name, b = "Door_%s_B" % d.name})
	for q in data.lights:
		var lamp := OmniLight3D.new()
		lamp.position = point(q.at) - Vector3(0, .3, 0)
		lamp.light_color = Color(q.color)
		lamp.light_energy = q.energy * .75
		lamp.omni_range = q.range
		lamp.light_cull_mask = 1 << (INSIDE_LAYER - 1)
		lamp.shadow_enabled = false
		visual.add_child(lamp)
	cam = Camera3D.new()
	cam.top_level = true
	cam.near = .06
	cam.far = 4000
	add_child(cam)
	cam.make_current()
	_build_hud()
	heading = rotation.y
	was = global_transform
	if start_outside:
		_go_outside(Vector3(0, .1, 19))
	else:
		_go_aboard(point(data.points.inside) + Vector3.UP * .1)
	yaw = heading if start_outside else 0.0
	_pose(0.0)


func _build_colliders() -> void:
	inner = SubViewport.new()
	inner.own_world_3d = true
	inner.size = Vector2i(2, 2)
	inner.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(inner)
	var fixed := StaticBody3D.new()
	inner.add_child(fixed)
	for n in parts.keys():
		if not n.begins_with("COL_"):
			continue
		var shape := CollisionShape3D.new()
		var mesh: Mesh = parts[n].mesh
		if n == "COL_Interior":
			shape.shape = mesh.create_trimesh_shape()
			fixed.add_child(shape)
		else:
			shape.shape = mesh.create_convex_shape()
			add_child(shape)
		parts[n].queue_free()
		parts.erase(n)
	var ground := CollisionShape3D.new()
	ground.shape = WorldBoundaryShape3D.new()
	ground.position.y = -.02
	fixed.add_child(ground)
	ramp_inner = _ramp_shape()
	fixed.add_child(ramp_inner)
	ramp_outer = _ramp_shape()
	add_child(ramp_outer)
	walker = _person()
	inner.add_child(walker)
	outsider = _person()
	outsider.top_level = true
	add_child(outsider)


func _ramp_shape() -> CollisionShape3D:
	var s := CollisionShape3D.new()
	s.shape = BoxShape3D.new()
	return s


func _person() -> CharacterBody3D:
	var b := CharacterBody3D.new()
	var s := CollisionShape3D.new()
	var c := CapsuleShape3D.new()
	c.radius = .3
	c.height = 1.75
	s.shape = c
	s.position.y = .875
	b.add_child(s)
	b.floor_max_angle = deg_to_rad(50)
	b.floor_snap_length = .35
	return b


# ------------------------------------------------------------------ input
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and mouse_look:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= event.relative.x * .0028
		pitch = clampf(pitch - event.relative.y * .0028, -1.4, 1.4)
	elif event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_ESCAPE: Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			KEY_E, KEY_F: interact()
			KEY_G: toggle_ramp()
			KEY_V:
				chase_view = not chase_view
				yaw = 0.0
				pitch = 0.0


func _axes() -> Dictionary:
	if not override.is_empty():
		return {move = override.get("move", Vector2.ZERO), up = override.get("up", 0.0), boost = override.get("boost", false), run = override.get("run", false)}
	var key := func(k: Key) -> float: return 1.0 if Input.is_physical_key_pressed(k) else 0.0
	var move := Vector2(key.call(KEY_D) - key.call(KEY_A) + key.call(KEY_RIGHT) - key.call(KEY_LEFT),
		key.call(KEY_W) - key.call(KEY_S) + key.call(KEY_UP) - key.call(KEY_DOWN))
	var fast: bool = key.call(KEY_SHIFT) > 0
	return {move = move.limit_length(1.0), up = key.call(KEY_SPACE) - key.call(KEY_C), boost = fast, run = fast}


## What E would do right now, or "".
func offer() -> String:
	if mode == PILOT:
		return "E  stand up"
	if mode == ABOARD:
		if walker.position.distance_to(point(data.seats.pilot.at)) < 1.9 or walker.position.distance_to(point(data.seats.pilot.at) * Vector3(-1, 1, 1)) < 1.9:
			return "E  take the controls"
		if on_ground and walker.position.y < 3.0 and walker.position.z > 6.4:
			return "E  %s the ramp" % ("raise" if ramp_open else "lower")
	elif on_ground:
		var p := visual.global_transform.affine_inverse() * outsider.global_position
		if absf(p.x) < 4.0 and p.z > 9.5 and p.z < 18.0 and not ramp_open:
			return "E  lower the ramp"
	return ""


func interact() -> void:
	var what := offer()
	if what.contains("stand"):
		_go_aboard(point(data.seats.pilot.exit) + Vector3.UP * .1)
		yaw = PI
		pitch = 0.0
	elif what.contains("controls"):
		_set_mode(PILOT)
		yaw = 0.0
		pitch = 0.0
	elif what.contains("ramp"):
		toggle_ramp()


func toggle_ramp() -> void:
	if not on_ground:
		return
	if ramp_open and mode == ABOARD and walker.position.z > 9.2:
		return                                       # nobody gets folded up in it
	ramp_open = not ramp_open


func _set_mode(m: int) -> void:
	mode = m
	mode_changed.emit(m)


func _go_aboard(at: Vector3) -> void:
	walker.position = at
	walker.velocity = Vector3.ZERO
	walker_was = at
	outsider.process_mode = Node.PROCESS_MODE_DISABLED
	outsider.collision_layer = 0
	outsider.global_position = Vector3(0, -500, 0)
	_set_mode(ABOARD)


func _go_outside(local: Vector3) -> void:
	outsider.process_mode = Node.PROCESS_MODE_INHERIT
	outsider.collision_layer = 1
	outsider.global_position = global_transform * local
	outsider.velocity = Vector3.ZERO
	outsider_was = outsider.global_position
	_set_mode(OUTSIDE)


# ------------------------------------------------------------------ movement
func _physics_process(dt: float) -> void:
	was = global_transform
	walker_was = walker.position
	outsider_was = outsider.global_position
	var axes := _axes()
	_fly(dt, axes if mode == PILOT else {move = Vector2.ZERO, up = 0.0, boost = false, run = false})
	_move_ramp(dt)
	if mode == ABOARD:
		_walk(walker, axes, dt)
		if on_ground and ramp > .95 and walker.position.z > RAMP_END:
			_go_outside(walker.position + Vector3(0, .15, .2))
			yaw += heading
		elif walker.position.y < -3.0:               # never strand anyone
			_go_aboard(point(data.points.inside) + Vector3.UP * .1)
	elif mode == OUTSIDE:
		_walk(outsider, axes, dt)
		var p := global_transform.affine_inverse() * outsider.global_position
		if on_ground and ramp > .95 and absf(p.x) < 1.65 and p.z < RAMP_END - .3 and p.z > SILL and absf(p.y) < 2.0:
			_go_aboard(Vector3(p.x, maxf(p.y, _ramp_height(p.z)) + .04, p.z))
			yaw -= heading
	_name_room()


func _walk(body: CharacterBody3D, axes: Dictionary, dt: float) -> void:
	var want := Basis(Vector3.UP, yaw) * Vector3(axes.move.x, 0, -axes.move.y) * (run_speed if axes.run else walk_speed)
	var flat := Vector3(body.velocity.x, 0, body.velocity.z).lerp(want, 1.0 - exp(-dt * 12.0))
	body.velocity = Vector3(flat.x, 0.0 if body.is_on_floor() else body.velocity.y - 14.0 * dt, flat.z)
	body.move_and_slide()


func _ground_below() -> float:
	## Highest ground under the four feet and the belly, in world height.
	var best := -INF
	var space := get_world_3d().direct_space_state
	for q: Vector3 in [Vector3(4, 0, 7.6), Vector3(-4, 0, 7.6), Vector3(4, 0, -3.6), Vector3(-4, 0, -3.6), Vector3.ZERO]:
		var p := global_position + Basis(Vector3.UP, heading) * q
		var ray := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 2.5, p + Vector3.DOWN * 900.0)
		ray.exclude = [get_rid(), outsider.get_rid()]
		var hit := space.intersect_ray(ray)
		if hit:
			best = maxf(best, hit.position.y)
	return best


func _fly(dt: float, axes: Dictionary) -> void:
	var ground := _ground_below()
	altitude = global_position.y - ground if ground > -INF else 900.0
	if on_ground:
		velocity = Vector3.ZERO
		speed = 0.0
		lift = 0.0
		thrust = move_toward(thrust, 0.0, dt)
		if axes.up > .5:
			ramp_open = false                        # seal up first, then lift
			thrust = .35
			if ramp < .02:
				on_ground = false
				took_off.emit()
	if not on_ground:
		var top := boost_speed if axes.boost else cruise_speed
		var target: float = axes.move.y * (top if axes.move.y > 0 else cruise_speed * .35)
		if altitude < 1.2:
			target = clampf(target, -4.0, 4.0)       # no skidding along on the feet
		speed = move_toward(speed, target, dt * (26.0 if axes.boost else 15.0))
		var climb: float = axes.up * climb_speed
		if climb < 0.0:
			climb = maxf(climb, -maxf(altitude * 1.1, .5))   # flare near the ground
		lift = move_toward(lift, climb, dt * 18.0)
		heading -= axes.move.x * turn_rate * dt
		bank = lerpf(bank, -axes.move.x * clampf(.12 + absf(speed) * .006, 0.0, .5), 1.0 - exp(-dt * 2.6))
		nose = lerpf(nose, clampf(lift * .012, -.25, .25) * clampf(absf(speed) / 20.0, 0.0, 1.0) - (target - speed) * .0016, 1.0 - exp(-dt * 2.2))
		var level := clampf((altitude - .2) / 4.0, 0.0, 1.0)
		var wanted := Basis.from_euler(Vector3(nose * level, heading, bank * level))
		global_basis = wanted
		velocity = Basis(Vector3.UP, heading) * Vector3(0, 0, -speed) + Vector3.UP * lift
		move_and_slide()
		if get_slide_collision_count() > 0:          # bumped something: keep only what is left of the motion
			speed = move_toward(speed, -(Basis(Vector3.UP, heading).inverse() * get_real_velocity()).z, dt * 60.0)
		thrust = lerpf(thrust, .35 + .65 * absf(speed) / boost_speed + .25 * absf(lift) / climb_speed, 1.0 - exp(-dt * 4.0))
		ground = _ground_below()
		altitude = global_position.y - ground if ground > -INF else 900.0
		if altitude < 0.0:
			global_position.y = ground
			lift = maxf(lift, 0.0)
		if altitude < .12 and axes.up < 0.0 and absf(speed) < 1.5:
			global_position.y = ground
			global_basis = Basis(Vector3.UP, heading)
			bank = 0.0
			nose = 0.0
			on_ground = true
			landed.emit()
	gear = move_toward(gear, 1.0 if altitude < 12.0 else 0.0, dt * .9)


func _ramp_height(z: float) -> float:
	return lerpf(FLOOR_LOW, 0.0, clampf((z - SILL) / (RAMP_END - SILL), 0.0, 1.0))


func _move_ramp(dt: float) -> void:
	ramp = move_toward(ramp, 1.0 if ramp_open else 0.0, dt * .7)
	var down := deg_to_rad(float(data.ramp.open_degrees))
	for s: CollisionShape3D in [ramp_inner, ramp_outer]:
		var box: BoxShape3D = s.shape
		if ramp > .95:
			box.size = Vector3(3.4, .2, 4.65)
			s.rotation = Vector3(down, 0, 0)
			s.position = Vector3(0, FLOOR_LOW, SILL - .1) + Basis(Vector3.RIGHT, down) * Vector3(0, -.1, 2.325)
		else:
			box.size = Vector3(3.6, 2.7, .3)
			s.rotation = Vector3.ZERO
			s.position = Vector3(0, FLOOR_LOW + 1.3, SILL - .05)


func _name_room() -> void:
	room = ""
	if mode == OUTSIDE:
		return
	var p := walker.position if mode == ABOARD else point(data.seats.pilot.at)
	for r in data.rooms:
		var a := point(r.min)
		var b := point(r.max)
		if p.x >= a.x - .1 and p.x <= b.x + .1 and p.y >= a.y - .3 and p.y <= b.y and p.z <= a.z + .1 and p.z >= b.z - .1:
			room = r.name
			return


# ------------------------------------------------------------------ picture
func _process(dt: float) -> void:
	_pose(dt)


func _pose(dt: float) -> void:
	clock += dt
	var f := Engine.get_physics_interpolation_fraction()
	var ship := was.interpolate_with(global_transform, f)
	visual.global_transform = ship
	var blend := 1.0 - exp(-dt * 3.0)
	# ramp, landing gear, engine pods
	var closed := deg_to_rad(float(data.ramp.closed_degrees))
	var slide := clampf((ramp - .75) / .25, 0.0, 1.0)
	parts.Ramp.rotation.x = lerpf(closed, deg_to_rad(float(data.ramp.open_degrees)), clampf(ramp / .75, 0.0, 1.0))
	parts.Ramp_Ext.position.z = lerpf(.5, 2.5, slide)
	for n in data.gear:
		parts[n].position.y = lerpf(.95, 0.0, smoothstep(0.0, 1.0, gear))
	var up := 0.0 if on_ground else deg_to_rad(90) * (1.0 - clampf(absf(speed) / 24.0, 0.0, 1.0))
	tilt = lerpf(tilt, up, blend)
	for side in ["L", "R"]:
		parts["Nacelle_" + side].rotation.x = tilt
		var flick := 1.0 + .08 * sin(clock * 41.0 + (2.0 if side == "L" else 0.0))
		_flame("Flame_" + side, 0.0 if on_ground else thrust * 1.5 * flick)
		_flame("Flame_Main_" + side, 0.0 if on_ground else clampf(speed / cruise_speed, 0.0, 2.0) * flick)
	parts.Core.rotation.y += dt * (.6 + thrust * 4.0)
	parts.Holo.rotation.y += dt * .5
	parts.Dish.rotation.y += dt * .35
	# doors open for whoever is close
	var me := walker_was.lerp(walker.position, f)
	for d in doors:
		var near: bool = mode == ABOARD and absf(me.y - d.at.y) < 1.5 and Vector2(me.x - d.at.x, me.z - d.at.z).length() < 1.9
		d.open = move_toward(d.open, 1.0 if near else 0.0, dt * 3.2)
		var shift: Vector3 = d.axis * d.travel * smoothstep(0.0, 1.0, d.open)
		parts[d.a].position = rest[d.a].origin - shift
		parts[d.b].position = rest[d.b].origin + shift
	_camera(ship, me, f, dt)
	_hud()


func _flame(n: String, power: float) -> void:
	parts[n].visible = power > .03
	parts[n].scale = Vector3(1, 1, maxf(.05, power))


func _camera(ship: Transform3D, me: Vector3, f: float, dt: float) -> void:
	var look := Basis.from_euler(Vector3(pitch, yaw, 0))
	if mode == ABOARD:
		cam.fov = 78
		cam.global_transform = ship * Transform3D(look, me + Vector3.UP * eye_height)
	elif mode == OUTSIDE:
		cam.fov = 72
		cam.global_transform = Transform3D(look, outsider_was.lerp(outsider.global_position, f) + Vector3.UP * eye_height)
	elif chase_view:
		cam.fov = lerpf(cam.fov, 62.0 + absf(speed) * .14, 1.0 - exp(-dt * 3.0)) if dt > 0 else 62.0
		var ride := Basis.from_euler(Vector3(0, heading + yaw, 0)) * Basis(Vector3.RIGHT, clampf(pitch - .2, -1.3, .5))
		var pivot := ship.origin + Vector3.UP * 5.0
		var to := pivot + ride * Vector3(0, 0, 31)
		var ray := PhysicsRayQueryParameters3D.create(pivot, to)
		ray.exclude = [get_rid(), outsider.get_rid()]
		var hit := get_world_3d().direct_space_state.intersect_ray(ray)
		if hit:
			to = hit.position + hit.normal * .6
		cam.global_transform = Transform3D(ride, to)
	else:
		cam.fov = 80
		cam.global_transform = ship * Transform3D(look, point(data.seats.pilot.eye))


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	label = Label.new()
	label.position = Vector2(28, 22)
	label.add_theme_font_size_override("font_size", 20)
	prompt = Label.new()
	prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	prompt.grow_horizontal = Control.GROW_DIRECTION_BOTH
	prompt.position.y -= 70
	prompt.add_theme_font_size_override("font_size", 26)
	for l: Label in [label, prompt]:
		l.add_theme_color_override("font_outline_color", Color(.08, .1, .14))
		l.add_theme_constant_override("outline_size", 7)
		layer.add_child(l)


func _hud() -> void:
	prompt.text = offer()
	if mode == PILOT:
		var state := "Parked" if on_ground else ("Hover" if absf(speed) < .5 and absf(lift) < .5 else "Flying")
		if on_ground and ramp > .02 and not ramp_open:
			state = "Closing the ramp"
		label.text = "%s   %d km/h   %d m up   %03d°\nSpace up   C down and land   W/S speed   A/D turn   Shift boost   V view   G ramp" % [
			state, roundi(absf(speed) * 3.6), roundi(maxf(altitude, 0)), posmod(roundi(-rad_to_deg(heading)), 360)]
	elif mode == ABOARD:
		label.text = "%s\nWASD walk   Shift run   Mouse look" % room
	else:
		label.text = "Walk up the ramp\nWASD walk   Shift run   Click, then mouse to look"
