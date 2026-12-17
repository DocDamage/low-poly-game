extends CharacterBody3D
## The visitor: walking, swimming, diving, climbing and roping down. Vehicles borrow the camera through `ride`.

const EYE := 1.62
var world: Node3D
var yaw := 0.0
var pitch := 0.0
var mode := "walk"                                          # walk, swim, climb, rope, ride
var ride: Node = null                                       # whatever is being driven
var line := {}                                              # climb or rope in use
var sunk := 0.0                                             # depth of the eyes below the surface
var air := 100.0
var tank := false                                           # hired diving gear
var crush := 45.0
var fall := 0.0
var auto := Vector3.INF                                     # scripted steering, used by tests and AI helpers
var keys := {}                                              # scripted keys
var capsule := CollisionShape3D.new()


func _ready() -> void:
	var c := CapsuleShape3D.new()
	c.radius = .32
	c.height = 1.75
	capsule.shape = c
	capsule.position.y = .875
	add_child(capsule)
	collision_layer = 2
	collision_mask = 1 | 4
	floor_max_angle = deg_to_rad(50)
	floor_snap_length = .45
	if DisplayServer.get_name() != "headless":
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func place(p: Vector3, face := INF) -> void:
	global_position = p
	velocity = Vector3.ZERO
	fall = 0.0
	if face != INF:
		yaw = face


func focus() -> Vector3:
	return ride.global_position if ride else world.cam.global_position if world.photo else global_position


func key(k: Key) -> bool:
	return keys.get(k, false) or (Input.is_physical_key_pressed(k) and not world.hud.busy())


func stick() -> Vector2:
	return Vector2(float(key(KEY_D)) - float(key(KEY_A)), float(key(KEY_W)) - float(key(KEY_S))).limit_length(1.0)


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		yaw -= e.relative.x * .0026
		pitch = clampf(pitch - e.relative.y * .0024, -1.45, 1.4)


func _physics_process(dt: float) -> void:
	var b: Dictionary = world.water.under(global_position + Vector3.UP * .4)
	var level: float = world.water.height(b, global_position) if not b.is_empty() else -1e9
	sunk = maxf(0.0, level - global_position.y - EYE) if mode != "ride" else maxf(0.0, level - world.cam.global_position.y)
	match mode:
		"ride":
			return
		"climb", "rope":
			_hang(dt)
		_:
			if level > global_position.y + 1.1:
				mode = "swim"
			elif mode == "swim" and (is_on_floor() and level < global_position.y + 1.0 or level < global_position.y + .5):
				mode = "walk"
			if mode == "swim":
				_swim(dt, b, level)
			else:
				_walk(dt)
	_breathe(dt, b)
	if not world.photo:
		world.cam.global_position = global_position + Vector3.UP * EYE
		world.cam.rotation = Vector3(pitch, yaw, 0)


func _walk(dt: float) -> void:
	var want := _aim(false) * (8.5 if key(KEY_SHIFT) else 4.6)
	velocity.x = move_toward(velocity.x, want.x, dt * 34)
	velocity.z = move_toward(velocity.z, want.z, dt * 34)
	if is_on_floor():
		if fall < -24.0:                                    # a long drop ends at the first-aid post
			world.say("", "That was a long way down. Someone carried you back.", 4)
			place(v_home())
		velocity.y = 5.0 if key(KEY_SPACE) else -.5
	else:
		velocity.y -= 14.0 * dt
	fall = velocity.y
	if global_position.y < -400:
		place(v_home())
	_step(dt)
	move_and_slide()


## Lifts the body over kerbs and stair treads.
func _step(dt: float) -> void:
	var h := Vector3(velocity.x, 0, velocity.z) * dt
	if not is_on_floor() or h.length() < .001 or not test_move(global_transform, h):
		return
	var up := global_transform.translated(Vector3.UP * .42)
	if not test_move(global_transform, Vector3.UP * .42) and not test_move(up, h * 1.5):
		global_position.y += .42
		apply_floor_snap()


func v_home() -> Vector3:
	return world.v3(world.lay.spawn)


func _aim(three: bool) -> Vector3:
	if auto != Vector3.INF:
		var d := auto - global_position
		if not three:
			d.y = 0
		return d.normalized() if d.length() > .25 else Vector3.ZERO
	var s := stick()
	var b := Basis.from_euler(Vector3(pitch if three else 0.0, yaw, 0))
	return (b.x * s.x - b.z * s.y).limit_length(1.0)


func _swim(dt: float, b: Dictionary, level: float) -> void:
	var want := _aim(true) * (4.4 if key(KEY_SHIFT) else 2.8)
	want.y += 2.4 * (float(key(KEY_SPACE)) - float(key(KEY_C)))
	var top := level - 1.35
	if not tank and global_position.y < level - 5.0:        # without gear you cannot get far down
		want.y = maxf(want.y, 1.0)
	if global_position.y < level - crush:
		want.y = maxf(want.y, 1.6)
		world.hud.warn("Depth limit: %d m" % int(crush))
	if global_position.y > top:
		want.y = minf(want.y, (top - global_position.y) * 3.0)
	velocity = velocity.lerp(want + world.water.current(b), minf(1.0, dt * 3.2))
	move_and_slide()


func _breathe(dt: float, b: Dictionary) -> void:
	if not b.is_empty():
		crush = b.depth
	if sunk > 0.0:
		air -= dt * ((.28 + sunk * .004) if tank else 4.0)
		if air <= 0:
			air = 40.0
			world.say("", "Out of air. The safety diver brings you up.", 4)
			global_position.y = b.level - 1.2
	else:
		air = minf(100.0, air + dt * 25)


## line: {foot, top, out, kind}. W and S move; Space lets go.
func grab(l: Dictionary, at_top := false) -> void:
	line = l
	mode = "rope" if l.get("rope", false) else "climb"
	line.t = 0.0 if not at_top else 1.0
	velocity = Vector3.ZERO


func _hang(dt: float) -> void:
	var len: float = maxf(1.0, line.foot.distance_to(line.top))
	var v := stick().y
	if mode == "rope":
		v = v * 5.5 if v < 0 else v * 1.2
	else:
		v *= 1.5
	line.t += v * dt / len
	var off: Vector3 = line.out * (.55 + (absf(sin(line.t * len * .35)) * 1.1 if mode == "rope" and v < -1 else 0.0))
	global_position = line.foot.lerp(line.top, clampf(line.t, 0, 1)) + off
	if line.t >= 1.0:
		place(line.top - line.out * 1.1 + Vector3.UP * .5)
		mode = "walk"
		world.sys.uses.event("climbed", line)
	elif line.t < 0.0 or key(KEY_SPACE):
		if line.t < 0.0:
			world.sys.uses.event("descended", line)
		mode = "walk"
