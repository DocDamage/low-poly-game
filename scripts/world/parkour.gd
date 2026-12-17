extends RefCounted
## The player's real foot position changes height in Walk. No course,
## mission, marker, authored handholds or separate physics body is required.
const Space = preload("res://scripts/world/parkour_space.gd")
const GRAVITY := 12.6
const ROLL_TIME := .42
const CLIMB_SPEED := 3.25

var space := Space.new()
var feet := Vector3.INF
var safe := Vector3.INF
var velocity := Vector3.ZERO
var vertical := 0.
var state := "ground"
var landed := false
var roll := 0.
var stride := 0.
var normal := Vector3.ZERO
var wall := ""
var origin := Vector3.ZERO
var finish := Vector3.ZERO
var crest := 0.
var phase := 0.
var jump_buffer := 0.
var grace := 0.
var detach := 0.
var takeoff := 0.
## Seconds of light gravity left (Gravity Optional's weightless latte, Little Elsewhere).
var low_gravity := 0.

func reset(at := Vector3.INF):
	feet = at
	safe = at
	velocity = Vector3.ZERO
	vertical = 0.
	state = "ground"
	landed = false
	roll = 0.
	stride = 0.
	wall = ""
	phase = 0.
	jump_buffer = 0.
	grace = 0.
	detach = 0.
	takeoff = at.y

func press_jump():
	jump_buffer = .14

func grounded() -> bool:
	return state == "ground"

func resume_position(at: Vector3) -> Vector3:
	if not grounded() and feet == at and safe.is_finite(): return safe
	return at

func move(cam, dt: float, wish: Vector3, held: bool, sprint: bool):
	# Direct travel (trail, jobs, restore) can reposition the same camera.
	if feet != cam.current:
		var queued := jump_buffer
		reset(cam.current)
		jump_buffer = queued
	space.scan(cam, feet)
	advance(dt, wish, held, sprint)
	cam.current = feet
	cam.velocity = velocity
	cam.lift = vertical
	# Retain the legacy jump readout for observers. feet already includes it.
	cam.jump_y = 0. if grounded() else maxf(.01, feet.y - takeoff)
	if landed and space.open_depth(feet) < Space.WADE:
		cam.main.soundscape.foot(feet, space.road)
		cam.pad.pulse(.38 if roll > 0. else .22, .09)

func advance(dt: float, wish: Vector3, held: bool, sprint: bool):
	landed = false
	var count := maxi(1, ceili(dt * 60.))
	for i in count:
		var tick := dt / count
		roll = maxf(0., roll - tick)
		low_gravity = maxf(0., low_gravity - tick)
		detach = maxf(0., detach - tick)
		if state == "climb":
			_climb(tick, wish, held, sprint)
		elif state in ["vault", "mantle"]:
			_cross(tick)
		else:
			_step(tick, wish, held, sprint)
		jump_buffer = maxf(0., jump_buffer - tick)
		grace = maxf(0., grace - tick)
		if grounded(): safe = feet

func _step(dt: float, wish: Vector3, held: bool, sprint: bool):
	if jump_buffer > 0. and (grounded() or grace > 0.):
		takeoff = feet.y
		var running_jump := sprint and velocity.length() > 5.
		vertical = 6.15 if running_jump else 4.45
		if low_gravity > 0.: vertical *= 1.2
		if running_jump: velocity = (velocity * 1.23).limit_length(10.34)
		state = "air"
		roll = 0.
		grace = 0.
		jump_buffer = 0.
	var speed := velocity.length()
	var accel := 36. if wish.is_zero_approx() else 26.
	if not grounded():
		accel = 9. if detach <= 0. else 3.
		# Carry the run-up across the gap while steering in the air.
		if sprint and speed > wish.length() and wish.dot(velocity) > 0.:
			wish = wish.normalized() * speed
		vertical = maxf(-26., vertical - GRAVITY * (.45 if low_gravity > 0. else 1.) * dt)
	velocity = velocity.move_toward(wish, accel * dt)
	var motion := velocity * dt
	var next := feet + motion
	# Ease up to the world boundary as in the driving controller.
	for index in 2:
		var axis := index * 2
		var edge: float = space.area.end[index] if motion[axis] > 0 else space.area.position[index]
		next[axis] = feet[axis] + motion[axis] * smoothstep(0., .25 if is_finite(space.indoor_floor) else 2.5, absf(edge - feet[axis]))
	var base := space.ground(next)
	if not is_finite(base):
		next = feet
		velocity = Vector3.ZERO
		base = space.ground(feet)
		if not is_finite(base): return
	var limit := feet.y + (Space.STEP if grounded() else .0)
	var support := space.floor_at(next, limit, base)
	var probe := next
	probe.y = maxf(feet.y, support)
	var wall_hit := space.blocker(probe)
	if wall_hit and wall_hit.contains(feet, wall_hit.radius) and space.blocker(feet) == wall_hit:
		# A facade can materialize around a player at dawn. Allow them to
		# walk back out of its footprint without phasing through a second wall.
		wall_hit = space.blocker(probe, wall_hit.id)
	if wall_hit:
		var n := wall_hit.normal(feet)
		if held and detach <= 0. and wall_hit.climb and wish.dot(n) < -.4:
			if _grab(wall_hit, n): return
		# Slide along the face. A second face at a corner can stop both axes.
		velocity = velocity.slide(n)
		next = feet + velocity * dt
		base = space.ground(next)
		if not is_finite(base) or space.blocker(next):
			next = feet
			velocity = Vector3.ZERO
			base = space.ground(feet)
		support = space.floor_at(next, limit, base)
	if grounded() and feet.y - support > .43:
		state = "air"
		takeoff = feet.y
		grace = .105
	if grounded():
		next.y = support
	else:
		next.y += vertical * dt
		if vertical > 0. and space.blocker(next):
			next.y = feet.y
			vertical = 0.
		if next.y <= support and vertical <= 0.:
			if vertical < -8. and sprint and velocity.length() > 2.:
				roll = ROLL_TIME
			next.y = support
			vertical = 0.
			state = "ground"
			landed = true
	feet = next

func _grab(item: Space.Solid, n: Vector3) -> bool:
	if n.is_zero_approx() or item.bottom > feet.y + 1.45: return false
	normal = n
	wall = item.id
	var width := item.width(normal)
	# Begin at the near face. Push off from the current side, never from
	# inside the obstacle, even if the player approached on a diagonal.
	var gap := (feet - item.center).dot(n) - width * .5
	var lip := feet - n * gap
	var landing := lip - n * minf(.57, width * .5)
	crest = space.surface(item, landing)
	if crest < feet.y - .1: return false
	var narrow := width <= 1.4
	var vault := narrow and crest - feet.y < 1.48
	if vault:
		landing = lip - n * (width + .5)
		var base := space.ground(landing)
		if not is_finite(base): return false
		landing.y = space.floor_at(landing, crest, base)
		if landing.y < crest - 2. or landing.y > crest: return false
	else:
		landing.y = crest
	if not is_finite(space.ground(landing)) or space.blocker(landing): return false
	# Leave room for both feet and the head along the whole route.
	var high := maxf(crest, feet.y) + (.16 if vault else .06)
	var start := Vector3(feet.x, high, feet.z)
	var end := Vector3(landing.x, high, landing.z)
	if not space.clear_arc(start, end, wall) or not space.clear_arc(end, landing, wall): return false
	if vault and not space.clear_arc(feet, start, wall): return false
	if grounded(): takeoff = feet.y
	finish = landing
	velocity = Vector3.ZERO
	vertical = 0.
	roll = 0.
	grace = 0.
	jump_buffer = 0.
	if vault:
		_begin_cross("vault")
	else:
		state = "climb"
	return true

func _climb(dt: float, wish: Vector3, held: bool, sprint: bool):
	var push := wish.dot(normal)
	if not held or push > .6 or not _wall_exists():
		state = "air"
		detach = .26
		if held and push > .6:
			velocity = normal * 6.2
			vertical = 4.6
		return
	var tangent := wish.slide(normal)
	if tangent.length() > .65:
		_shimmy(tangent.normalized() * dt * 2.25)
	if push > -.4: return # Hold jump without directional input to hang.
	var rise := minf(crest - feet.y, dt * (4.6 if sprint else CLIMB_SPEED))
	var up := feet + Vector3.UP * rise
	if space.blocker(up, wall): return
	feet = up
	stride += rise * 4.5
	if crest - feet.y < .95:
		var high := Vector3(feet.x, crest + .06, feet.z)
		if space.clear_arc(feet, high, wall) and space.clear_arc(high, finish, wall):
			_begin_cross("mantle")

func _shimmy(offset: Vector3):
	# Keep a hand on the same facade and recompute the lip on pitched roofs.
	for item in space.solids:
		if item.id != wall: continue
		var to := finish + offset
		var next := feet + offset
		if not item.contains(to, -.12) or space.blocker(next, wall): return
		to.y = space.surface(item, to)
		if to.y < feet.y or space.blocker(to): return
		if not is_finite(space.ground(next)) or not is_finite(space.ground(to)): return
		feet = next
		finish = to
		crest = to.y
		stride += offset.length() * 5.
		return

func _wall_exists() -> bool:
	for item in space.solids:
		if item.id == wall and item.contains(feet, Space.RADIUS + .25): return true
	return false

func _begin_cross(kind: String):
	origin = feet
	phase = 0.
	state = kind

func _cross(dt: float):
	var vault := state == "vault"
	phase = minf(1., phase + dt / (.44 if vault else .38))
	var high := maxf(crest, origin.y) + (.16 if vault else .06)
	var next := origin.lerp(finish, smoothstep(.26 if vault else .5, .84 if vault else 1., phase))
	next.y = lerpf(origin.y, high, smoothstep(0., .3 if vault else .52, phase))
	next.y = lerpf(next.y, finish.y, smoothstep(.8, 1., phase))
	if (not vault and phase < .5 and not _wall_exists()) or space.blocker(next, wall):
		state = "air"
		detach = .24
		return
	feet = next
	if phase >= 1.:
		feet = finish
		state = "ground"
		landed = true
		velocity = -normal * (4.8 if vault else 1.6)

func pose(actor):
	actor.hips.rotation.x = 0.
	match state:
		"climb":
			actor.chest.rotation.x = -.18
			for i in 2:
				var reach := sin(stride + PI * i)
				actor.arms[i].rotation.x = 2.32 + .47 * reach
				actor.elbows[i].rotation.x = .65 - .48 * reach
				actor.thighs[i].rotation.x = .97 - .37 * reach
				actor.shins[i].rotation.x = -1.34 + .43 * reach
		"vault", "mantle":
			var tuck := sin(PI * phase)
			actor.hips.position.y -= .22 * tuck
			actor.chest.rotation.x = -tuck * (1.05 if state == "vault" else .68)
			for i in 2:
				actor.thighs[i].rotation.x = (.83 if i else 1.48) * tuck
				actor.shins[i].rotation.x = -1.84 * tuck
				actor.arms[i].rotation.x = lerpf(1.86, -.63, phase)
				actor.elbows[i].rotation.x = .48 + .3 * tuck
		"air":
			for i in 2:
				actor.thighs[i].rotation.x = .83 if i else .42
				actor.shins[i].rotation.x = -1.12
				actor.arms[i].rotation.z = .84 if i else -.84
		"ground":
			if roll > 0.:
				var t := 1. - smoothstep(0., ROLL_TIME, roll)
				actor.hips.rotation.x = -TAU * t
				actor.chest.rotation.x = -.81
				for i in 2:
					actor.thighs[i].rotation.x = 1.82
					actor.shins[i].rotation.x = -2.3
					actor.arms[i].rotation.x = 1.66
