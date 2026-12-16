extends RefCounted
## Outdoor Walk uses the real painted water and the parkour collision scan.
## While swimming, current is the diver's position, not the feet on the bed.
const Space = preload("res://scripts/world/parkour_space.gd")
const EFFECT = preload("res://scripts/world/swim_effect.gdshader")
const CLEARANCE := .86
const DIVE_RATE := 4.25
const RISE_RATE := 5.25
const LOW_AIR := 23.

var active := false
var depth := 0.
var capacity := 0.
var oxygen := 100.
var hint := ""
var recovering := false
var _vertical := 0.
var _phase := 0.
var _wake := 0.
var _veil: MeshInstance3D
var _bubbles: CPUParticles3D
var _lamp: SpotLight3D

func snapshot() -> Dictionary:
	if not active: return {}
	return {"depth":depth, "oxygen":oxygen, "recovering":recovering}

func restore(cam, data: Dictionary):
	reset(cam)
	if data.is_empty() or cam.room: return
	var space: Space = cam.parkour.space
	space.swim_enabled = true
	space.scan(cam, cam.current)
	var column := space.open_depth(cam.current)
	if column < Space.WADE:
		var y := space.ground(cam.current)
		if is_finite(y): cam.current.y = y
		return
	_start(cam, column, false)
	oxygen = clampf(float(data.get("oxygen", 100.)), 0., 100.)
	recovering = bool(data.get("recovering", false)) or oxygen <= 0.
	_position(cam, cam.current, float(data.get("depth", 0.)), column)
	_prompt(cam)

func reset(cam):
	if active:
		cam.parkour.reset(cam.current)
		cam.velocity = Vector3.ZERO
		if is_instance_valid(cam.avatar):
			cam.avatar.hips.rotation = Vector3.ZERO
			cam.avatar.head.rotation.x = 0.
	if is_instance_valid(_veil):
		_veil.hide()
		_lamp.hide()
		_bubbles.emitting = false
		_bubbles.hide()
	active = false
	recovering = false
	capacity = 0.
	depth = 0.
	oxygen = 100.
	_vertical = 0.
	_phase = 0.
	_wake = 0.
	hint = ""

func _start(cam, column: float, splash: bool):
	active = true
	cam.descent = 0.
	cam.crouch = false
	cam.duck = 0.
	cam.jump_y = 0.
	cam.lift = 0.
	cam.velocity = cam.velocity.limit_length(5.8)
	cam.parkour.reset(cam.current)
	cam.parkour.state = "swim"
	_position(cam, cam.current, 0., column)
	if splash:
		cam.ed.world.water_view.splash(cam.current, 1.45)
		cam.pad.pulse(.31, .12)
	_prompt(cam)

func _position(cam, point: Vector3, requested: float, column: float):
	capacity = maxf(0., column - CLEARANCE)
	depth = clampf(requested, 0., capacity)
	if depth <= 0. or depth >= capacity: _vertical = 0.
	point.y = cam.ed.world.water.level_at(Vector2(point.x, point.z)) - depth
	cam.current = point
	cam.parkour.feet = point
	cam.parkour.safe = point

func move(cam, dt: float, target: Vector3, held: bool, running: bool) -> bool:
	var space: Space = cam.parkour.space
	space.swim_enabled = not cam.room
	if active and (cam.room or cam.parkour.feet != cam.current): reset(cam)
	if cam.room: return false
	var point := Vector2(cam.current.x, cam.current.z)
	if not active:
		if not cam.ed.world.water.has_water_cell(point): return false
		# Let a jump cross the water and keep docks, roads and roofs walkable.
		cam.parkour.move(cam, dt, target, held, running)
		var column := space.open_depth(cam.current)
		var at := Vector2(cam.current.x, cam.current.z)
		if column >= Space.WADE and cam.current.y <= cam.ed.world.water.level_at(at) and cam.parkour.state in ["ground", "air"] and cam.lift <= 0.:
			_start(cam, column, true)
		return true
	space.scan(cam, cam.current)
	var down: bool = Input.is_physical_key_pressed(KEY_C) or cam.pad.held.has(JOY_BUTTON_RIGHT_SHOULDER if cam.pad.get("modern") else JOY_BUTTON_LEFT_STICK)
	var count := maxi(1, ceili(dt * 30.))
	for i in count:
		_step(cam, dt / count, target, held, down, running)
		if not active: return true
	_prompt(cam)
	return true

func _step(cam, dt: float, target: Vector3, up: bool, down: bool, running: bool):
	var space: Space = cam.parkour.space
	var wish := target * .7
	var vertical := 0.
	if recovering:
		wish = Vector3.ZERO
		vertical = -RISE_RATE * 1.3
	elif up:
		vertical = -RISE_RATE
	elif down:
		vertical = DIVE_RATE
	_vertical = move_toward(_vertical, vertical, 19. * dt)
	cam.velocity = cam.velocity.move_toward(wish, (13. if wish.is_zero_approx() else 9.) * dt)
	var next: Vector3 = cam.current + cam.velocity * dt
	var base := space.ground(next)
	var column := space.open_depth(next)
	var blocked := not is_finite(base)
	if not blocked and column < Space.WADE:
		# A low deck is a way out only at the surface. Do not teleport a
		# diver up a pier or through a bridge while crossing underwater.
		next.y = base
		blocked = depth > .4 or base > cam.current.y + 1.65 or space.blocker(next) != null
		if not blocked:
			cam.current = next
			reset(cam)
			return
	var requested := depth + _vertical * dt
	if not blocked:
		var top: float = cam.ed.world.water.level_at(Vector2(next.x, next.z))
		var floor_y := top - minf(requested, column - CLEARANCE) - .64
		# Leave a clear path to the air even below moored boats.
		for item in space.solids:
			if item.bottom < top + .4 and item.top > floor_y and item.contains(next, item.radius):
				blocked = true
				break
	if blocked:
		cam.velocity = Vector3.ZERO
		next = cam.current
		column = space.open_depth(next)
		if column < Space.WADE:
			reset(cam)
			return
		requested = minf(requested, depth)
	_position(cam, next, requested, column)
	if depth > .22:
		var previous := oxygen
		oxygen = maxf(0., oxygen - dt * (2.2 if running and cam.velocity.length() > 3. else 1.5))
		if previous > LOW_AIR and oxygen <= LOW_AIR: cam.pad.pulse(.48, .26)
		if oxygen <= 0.: recovering = true
	else:
		oxygen = minf(100., oxygen + 19. * dt)
		if oxygen >= LOW_AIR: recovering = false
		_wake -= dt
		if _wake <= 0. and cam.velocity.length_squared() > .4:
			_wake = .17
			cam.ed.world.water_view.add_drop(Vector2(next.x, next.z), .52, -.04)

func _prompt(cam):
	var pad: bool = cam.pad.active
	var controls := "L3 dive   X rise   A fast   R3 view" if pad else "C dive   Space rise   Shift fast   V view"
	if pad and cam.pad.get("modern"):controls=cam.pad.words("RB dive   A rise   L3 fast   R3 view")
	var label := "Dive" if depth > .22 else "Swim"
	if recovering: controls = "Returning to air" if depth > .22 else "Catching breath"
	elif oxygen <= LOW_AIR: controls = "Low air   " + ((cam.pad.words("Hold A to rise") if cam.pad.get("modern") else "Hold X to rise") if pad else "Hold Space to rise")
	hint = "%s   %.1f / %.1f m   O₂ %d%%   %s" % [label, depth, capacity, roundi(oxygen), controls]

func camera(cam, dt: float, basis: Basis):
	var lens: Camera3D = cam.ed.rig.camera
	var water = cam.ed.world.water
	var pos: Vector3 = cam.current
	var submerged := smoothstep(.04, .64, depth)
	var bob := 0.
	if submerged < 1.:
		var wave: Vector3 = water.wave_at(Vector2(pos.x, pos.z), cam.ed.world.water_view._time)
		bob = clampf(wave.x, -.21, .29)
	var eye := pos + Vector3.UP * (.46 + bob) * (1. - submerged)
	var view := basis.rotated(basis.x, cam.pitch)
	var focus: float = cam.pad.trigger(JOY_AXIS_TRIGGER_LEFT)
	lens.fov = lerpf(lens.fov, cam.saved_fov - 10. * focus, 1. - exp(-dt * 10.))
	var visible := false
	if cam.third_person:
		var offset := view.z * lerpf(3.45, 1.92, focus) + view.x * .37 + Vector3.UP * .31
		var safe := eye
		var space: Space = cam.parkour.space
		for i in range(1, 11):
			var probe := eye + offset * (i * .1)
			var xz := Vector2(probe.x, probe.z)
			if not space.area.has_point(xz): break
			var surface: float = water.level_at(xz)
			if depth < .3: probe.y = maxf(probe.y, surface + .32)
			else: probe.y = minf(probe.y, surface - .18)
			if probe.y < water.bed_y(xz) + .28 or space.blocker(probe - Vector3.UP * .12): break
			safe = probe
		if safe.distance_to(eye) > 1.2:
			visible = true
			eye = safe
	lens.global_transform = Transform3D(view, eye)
	cam.avatar.visible = visible
	_phase += dt * (2.35 + cam.velocity.length() + absf(_vertical) * .55)
	if visible: _stroke(cam, dt, submerged, bob)
	_effects(cam, lens, submerged, pos)

func _stroke(cam, dt: float, submerged: float, bob: float):
	var actor = cam.avatar
	var v: Vector3 = cam.velocity
	var pace := smoothstep(.1, 2.4, v.length() + absf(_vertical))
	var yaw: float = cam.heading if v.length() < .12 else atan2(-v.x, -v.z)
	var facing := lerp_angle(actor.rotation.y, yaw, 1. - exp(-dt * 12.))
	actor.transform = Transform3D(Basis(Vector3.UP, facing), cam.current)
	actor.pose(_phase, 0.)
	var lean := lerpf(-.37, -1.28, pace)
	lean -= submerged * .68 * clampf(_vertical / DIVE_RATE, -1., 1.)
	actor.hips.position.y = lerpf(lerpf(-.55, -.15, pace) + bob, -.04, submerged) + .025 * sin(_phase)
	actor.hips.rotation.x = lean
	actor.hips.rotation.z = .11 * pace * sin(_phase)
	actor.head.rotation.x = -.64 * lean
	for i in 2:
		var t := _phase + PI * i
		var side := -1. if i == 0 else 1.
		actor.arms[i].rotation.x = lerpf(.76 + .25 * sin(t), 1.25 + 1.66 * cos(t), pace)
		actor.arms[i].rotation.z = side * lerpf(1. + .33 * cos(t), .28 + .32 * sin(t), pace)
		actor.elbows[i].rotation.x = .44 + .39 * sin(t)
		actor.thighs[i].rotation.x = .18 + .32 * sin(2. * _phase + PI * i)
		actor.shins[i].rotation.x = -.2 - .38 * maxf(0., cos(2. * _phase + PI * i))

func _effects(cam, lens: Camera3D, amount: float, pos: Vector3):
	if amount <= 0. and not is_instance_valid(_veil): return
	if not is_instance_valid(_veil):
		_veil = MeshInstance3D.new()
		_veil.name = "Underwater"
		_veil.mesh = QuadMesh.new()
		_veil.mesh.size = Vector2(2., 2.)
		_veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_veil.ignore_occlusion_culling = true
		_veil.extra_cull_margin = 10.
		_veil.position.z = -.5
		var mat := ShaderMaterial.new()
		mat.shader = EFFECT
		mat.render_priority = 116
		_veil.material_override = mat
		lens.add_child(_veil)
		_lamp = SpotLight3D.new()
		_lamp.light_color = Color("bbf7ff")
		_lamp.spot_angle = 34.
		_lamp.spot_range = 16.
		_lamp.spot_attenuation = 2.
		lens.add_child(_lamp)
		_bubbles = CPUParticles3D.new()
		_bubbles.amount = 21
		_bubbles.lifetime = 1.75
		_bubbles.direction = Vector3.UP
		_bubbles.spread = 22.
		_bubbles.initial_velocity_min = .38
		_bubbles.initial_velocity_max = .86
		_bubbles.gravity = Vector3.UP * .55
		_bubbles.scale_amount_min = .25
		var bubble:Mesh=preload("res://scripts/story/location_art.gd").mesh("Bubble").duplicate()
		var pearl := StandardMaterial3D.new()
		pearl.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		pearl.albedo_color = Color(.63, .94, 1., .44)
		pearl.roughness = .12
		bubble.surface_set_material(0,pearl)
		_bubbles.mesh = bubble
		_bubbles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		lens.add_child(_bubbles)
	_veil.visible = amount > 0.
	_lamp.visible = amount > 0.
	_lamp.light_energy = amount * (1.5 + 4. * smoothstep(2., 18., depth))
	_bubbles.visible = depth > 1.
	_bubbles.emitting = _bubbles.visible
	_bubbles.global_position = pos - lens.global_basis.z * .75 + lens.global_basis.x * .25 - Vector3.UP * .18
	_veil.material_override.set_shader_parameter("immersion", amount)
	_veil.material_override.set_shader_parameter("metres", depth)
	_veil.material_override.set_shader_parameter("clarity", cam.ed.world.water.setting("clarity"))
	_veil.material_override.set_shader_parameter("low_air", 1. - smoothstep(0., LOW_AIR, oxygen))
