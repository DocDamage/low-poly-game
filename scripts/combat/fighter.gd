class_name Fighter
extends Node
## One combatant: a jointed body (scripts/world/resident.gd) driven through
## PlayerMotion clips, with a health pool, a fighting style, combos, guard and
## parry, dodge and sidestep, grabs and throws, hit reactions and a procedural
## ragdoll fall followed by a blended face-up or face-down get-up.
## The player and the AI drive it through the same intent calls (press, guard,
## dodge, sidestep, walk). Rules: scripts/combat/combat_rules.gd.
## Design: docs/player-character-combat-decisions.md (Combat).

signal event(kind: String, fighter: Fighter)   ## parry, counter, grab, hit, blocked, dodged, knockdown, defeated, style

## States and the states each may change to. Anything else is refused.
const TRANSITIONS := {
	"ready": ["attack", "guard", "dodge", "sidestep", "stagger", "down", "switch", "thrown"],
	"attack": ["ready", "stagger", "down", "thrown"],
	"guard": ["ready", "attack", "dodge", "sidestep", "stagger", "down", "thrown"],
	"dodge": ["ready", "attack"],
	"sidestep": ["ready", "attack", "thrown"],
	"switch": ["ready", "stagger", "down", "thrown"],
	"stagger": ["ready", "down", "thrown"],
	"thrown": ["down"],
	"down": ["getup", "defeated"],
	"getup": ["ready"],
	"defeated": ["getup"],
}
const LIMBS := ["Chest", "Head", "Arm_L", "Hand_L", "Arm_R", "Hand_R", "Thigh_L", "Calf_L", "Thigh_R", "Calf_R"]

var body: Node3D
var motion: PlayerMotion
var display_name := ""
var style_id := "street"
var known_styles: Array = ["street"]
var health := 100.0
var max_health := 100.0
var damage_scale := 1.0
## Extra metres of reach from a held item (an improvised weapon).
var reach_bonus := 0.0
## Ground position (feet) and facing (yaw, forward is -Z rotated by yaw).
var pos := Vector3.ZERO
var yaw := 0.0
var state := "ready"
var state_time := 0.0
var clip := ""
var opponents: Array = []
## Where the ring ends (half size, metres): fighters stay inside. 0 = no limit.
var bounds := 0.0

var _clip_len := 1.0
var _struck := false
var _combo := 0
var _combo_left := 0.0
var _queued := ""
var _guard_age := 0.0
var _invulnerable := 0.0
var _since_hit := 99.0
var _counter_left := 0.0
var _move_dir := Vector3.ZERO
var _move_from := Vector3.ZERO
var _move_to := Vector3.ZERO
var _move_len := 0.0
var _scale := 1.0
var _stagger_len := 0.0
var _last_side := 0.0
var _side_left := 0.0
var _is_counter := false
# ragdoll
var _tilt := 0.0
var _tilt_v := 0.0
var _tilt_sign := 1.0
var _slide := Vector3.ZERO
var _limbs: Dictionary = {}
var _face_up := true
var _rng := RandomNumberGenerator.new()
var _face := Vector3.INF
var _fall_dir := Vector3.BACK
# being thrown: the thrower, its move, the frame at the catch, the damage due on landing
var _thrower: Fighter = null
var _throw_clip := ""
var _throw_frame := Transform3D.IDENTITY
var _throw_len := 1.0
var _throw_damage := 0.0
var _pitch := 0.0
## The thrower's victim while a throw is in the air.
var holding: Fighter = null
## Energy waves in flight: {node, pos, dir, left, clip}.
var waves: Array = []
var _air_step := 0
var _juggle := false


static func cfg() -> Dictionary:
	return CombatRules.data()


## Wraps body (already built) as a fighter in style_id at position at, facing yaw_.
func setup(actor: Node3D, style := "street", at := Vector3.ZERO, yaw_ := 0.0, seed := 1) -> void:
	body = actor
	motion = PlayerMotion.of(actor)
	style_id = style
	if not style in known_styles:
		known_styles.append(style)
	pos = at
	yaw = yaw_
	_rng.seed = seed
	max_health = float(cfg().health.max)
	health = max_health
	_scale = actor.hips.scale.y
	Weapon.equip(motion.joints, String(CombatRules.style(style).get("weapon", "")))
	_enter("ready")
	_place()


## True when the state machine allows going from the current state to to.
func can(to: String) -> bool:
	return to in TRANSITIONS.get(state, [])


func alive() -> bool:
	return state != "defeated" and health > 0.0


func forward() -> Vector3:
	return Basis(Vector3.UP, yaw) * Vector3.FORWARD


## Position of p in this fighter's own frame (-Z ahead).
func local(p: Vector3) -> Vector3:
	return Basis(Vector3.UP, yaw).inverse() * (p - pos)


func nearest() -> Fighter:
	var best: Fighter = null
	for o in opponents:
		if is_instance_valid(o) and o.alive() and (best == null or o.pos.distance_to(pos) < best.pos.distance_to(pos)):
			best = o
	return best


## True while the current attack has not yet thrown its blow.
func winding_up() -> bool:
	return state == "attack" and not _struck


## Seconds until this fighter's blow lands (or -1 when not attacking).
func time_to_hit() -> float:
	if state != "attack" or _struck:
		return -1.0
	return float(CombatRules.move(clip).get("hit_at", 0.5)) * _clip_len - state_time


# --- intents -------------------------------------------------------------------------

## Light or heavy attack press. Pressed during an attack it is queued for the combo;
## inside a counter window after a parry it becomes the style's counter.
func press(button: String) -> void:
	if button == "grab":
		_grab()
		return
	if button == "special":
		if state == "attack":
			_queued = button
		else:
			special()
		return
	if button == "light" and state != "attack" and _air_target() != null:
		_attack(_air_clip())
		return
	if state == "attack":
		_queued = button
		return
	if not can("attack"):
		return
	var s := CombatRules.style(style_id)
	if _counter_left > 0.0:
		_counter_left = 0.0
		_attack(String(s.counter), true)
		event.emit("counter", self)
		return
	var step := _combo if _combo_left > 0.0 else 0
	_attack(CombatRules.combo_clip(style_id, button, step))
	_combo = step + 1 if button == "light" else 0


## Holds or releases the guard.
func guard(held: bool) -> void:
	if held and state == "ready":
		_enter("guard")
		_guard_age = 0.0
		_play(String(CombatRules.style(style_id).block), 0.06)
	elif not held and state == "guard":
		_enter("ready")


## Dodge roll along dir (world, flat). Zero dir rolls backwards.
func dodge(dir := Vector3.ZERO) -> void:
	if not can("dodge"):
		return
	var d: Dictionary = cfg().defence
	if dir.length() < 0.1:
		dir = -forward()
	_enter("dodge")
	_invulnerable = float(d.dodge_iframes_s)
	_glide(dir.normalized() * float(d.dodge_m), float(d.dodge_s))
	_play_for(String(cfg().reactions.dodge), float(d.dodge_s))


## Quick step to the side (side < 0 left, > 0 right) keeping the facing.
func sidestep(side: float) -> void:
	if not can("sidestep"):
		return
	var d: Dictionary = cfg().defence
	_enter("sidestep")
	_invulnerable = float(d.sidestep_iframes_s)
	_last_side = signf(side)
	_side_left = float(d.sidestep_s) + 0.3
	var right := Basis(Vector3.UP, yaw) * Vector3.RIGHT
	_glide(right * signf(side) * float(d.sidestep_m), float(d.sidestep_s))
	_play_for(String(cfg().reactions.sidestep_r if side > 0.0 else cfg().reactions.sidestep_l), float(d.sidestep_s))


## Learns style id if needed and switches to it (used when a fighter loses or
## regains their weapon). False when the switch is refused right now.
func switch_known(id: String) -> bool:
	if not id in known_styles:
		known_styles.append(id)
	return id == style_id or switch_style(id)


## Switches style instantly (a short stance clip), if the style is known.
func switch_style(id: String) -> bool:
	if not id in known_styles or id == style_id or not (state == "ready" or state == "guard"):
		return false
	style_id = id
	_combo = 0
	Weapon.equip(motion.joints, String(CombatRules.style(id).get("weapon", "")))
	_enter("switch")
	_play(String(CombatRules.style(id).stance), 0.1)
	event.emit("style", self)
	return true


## Walking input for this frame (world direction, length 0..1) and the point to face (INF = keep facing).
func walk(dir: Vector3, face: Vector3 = Vector3.INF) -> void:
	_move_dir = Vector3(dir.x, 0, dir.z).limit_length(1.0)
	_face = face


# --- receiving --------------------------------------------------------------------------

## A blow from attacker with clip. Returns the result dictionary from CombatRules.resolve.
func receive(clip_: String, attacker: Fighter, scale := 1.0) -> Dictionary:
	if state == "thrown" and _juggle and CombatRules.move(clip_).get("air", false):
		return _air_hit(clip_, attacker, scale)
	if not alive() or state in ["down", "getup", "thrown"]:
		return {"result": "missed"}
	var toward := (attacker.pos - pos)
	toward.y = 0.0
	var dot := forward().dot(toward.normalized()) if toward.length() > 0.01 else 1.0
	var r := CombatRules.resolve(clip_, {
		"invulnerable": _invulnerable > 0.0,
		"blocking": state == "guard",
		"block_age": _guard_age,
		"parry_bonus": float(CombatRules.style(style_id).get("parry_bonus_s", 0.0)),
		"facing_dot": dot}, scale)
	match String(r.result):
		"dodged":
			event.emit("dodged", self)
		"parried":
			_counter_left = float(cfg().defence.counter_window_s)
			_play(String(CombatRules.style(style_id).parry), 0.04, true)
			attacker.stagger(0.55, -toward)
			event.emit("parry", self)
		"blocked":
			_hurt(float(r.damage), attacker)
			if health > 0.0 and float(r.stagger) > 0.0:
				stagger(float(r.stagger), -toward)
			elif health > 0.0:
				_play(String(cfg().reactions.blocked), 0.04, true)
			event.emit("blocked", self)
		"hit":
			if CombatRules.move(clip_).has("path") and can("thrown"):
				_seized(clip_, attacker, float(r.damage))
				event.emit("hit", self)
				return r
			_hurt(float(r.damage), attacker)
			if health <= 0.0 or r.knockdown or CombatRules.move(clip_).get("grab", false):
				knock_down(-toward)
			else:
				stagger(float(r.stagger), -toward)
			event.emit("hit", self)
	return r


## Caught by attacker's throw clip_: the body is carried along the move's path
## (in the thrower's frame at this moment) and lands for damage at its end.
func _seized(clip_: String, attacker: Fighter, damage: float) -> void:
	var m := CombatRules.move(clip_)
	_enter("thrown")
	_juggle = m.get("juggle", false)
	_combo = 0
	_queued = ""
	_thrower = attacker
	attacker.holding = self
	_throw_clip = clip_
	_throw_damage = damage
	_throw_frame = Transform3D(Basis(Vector3.UP, attacker.yaw), attacker.pos)
	var len := ClipLibrary.library().get_animation(clip_).length
	_throw_len = maxf(0.1, (float(m.get("land_at", 0.8)) - float(m.get("hit_at", 0.3))) * len / attacker.motion_speed())
	if _juggle:
		# launched: hurt now, then hang in the air for the aerial combo
		_throw_len = float(m.get("air_s", 1.6))
		_hurt(damage, attacker)
		_throw_damage = 0.0
	_throw_pose(0.0)
	var v := String(m.get("victim", "Thrown_Air"))
	_play_for(v, _throw_len)


## Pose along the throw path at w (0..1): ground position, facing and hips.
func _throw_pose(w: float) -> void:
	var keys: Array = CombatRules.move(_throw_clip).path
	var a: Array = keys[0]
	var b: Array = keys[-1]
	for i in range(keys.size() - 1):
		if w >= float(keys[i][0]) and w <= float(keys[i + 1][0]):
			a = keys[i]
			b = keys[i + 1]
			break
	var span := float(b[0]) - float(a[0])
	var u := clampf((w - float(a[0])) / span, 0.0, 1.0) if span > 0.0 else 1.0
	u = u * u * (3.0 - 2.0 * u)
	var k := []
	for i in range(1, 6):
		k.append(lerpf(float(a[i]), float(b[i]), u))
	var p := _throw_frame * Vector3(k[0], 0.0, k[2])
	pos = Vector3(p.x, 0.0, p.z)
	yaw = _throw_frame.basis.get_euler().y + float(k[4])
	_pitch = float(k[3])
	var hips: Node3D = motion.joints.Hips
	hips.quaternion = Quaternion(Vector3.RIGHT, _pitch)
	hips.position = Vector3(0, float(k[1]), 0) * _scale


## Hits the floor at the end of a throw: the damage lands and the ragdoll takes over
## from the lying pose, with no jump (the ragdoll pivots about the feet).
func _land() -> void:
	var lie := wrapf(_pitch, -PI, PI)
	if _thrower and is_instance_valid(_thrower) and _thrower.holding == self:
		_thrower.holding = null
	_thrower = null
	_hurt(_throw_damage, null)
	var hips: Node3D = motion.joints.Hips
	var waist := pos + Basis(Vector3.UP, yaw) * hips.position
	_enter("down")
	_face_up = lie >= 0.0
	_tilt_sign = 1.0 if _face_up else -1.0
	_tilt = clampf(lie, -PI * 0.5, PI * 0.5)
	_tilt_v = 0.0
	_slide = Vector3.ZERO
	var off := Basis(Vector3.UP, yaw) * (Basis(Vector3.RIGHT, _tilt) * Vector3(0, 0.798, 0) * _scale)
	pos = Vector3(waist.x - off.x, 0.0, waist.z - off.z)
	_fall_dir = Vector3(off.x, 0, off.z).normalized()
	_limbs.clear()
	for j in LIMBS:
		var q: Quaternion = (motion.joints[j] as Node3D).quaternion
		_limbs[j] = [q.get_euler(), Vector3(_rng.randf_range(-3, 3), 0, _rng.randf_range(-3, 3))]
	_ragdoll(0.0)
	event.emit("knockdown", self)


## Playback speed of the current clip (1 unless a move was sped up).
func motion_speed() -> float:
	return 1.0


## Stunned for seconds, reeling away along push (world).
func stagger(seconds: float, push := Vector3.ZERO) -> void:
	if not can("stagger"):
		return
	_enter("stagger")
	_stagger_len = seconds
	_combo = 0
	_queued = ""
	var lp := local(pos + push)
	var reacts: Dictionary = cfg().reactions
	var c := String(reacts.front)
	if absf(lp.x) > absf(lp.z):
		c = String(reacts.right if lp.x < 0.0 else reacts.left)
	elif lp.z < 0.0:
		c = String(reacts.back)
	if seconds > 0.5:
		c = String(reacts.stagger)
	_play_for(c, maxf(seconds, 0.35))
	if push.length() > 0.01:
		_glide(push.normalized() * minf(0.6, seconds), maxf(0.2, seconds))


## Falls down limp along push (world): the procedural ragdoll.
func knock_down(push := Vector3.ZERO) -> void:
	if not can("down"):
		return
	_enter("down")
	_combo = 0
	_queued = ""
	var k: Dictionary = cfg().knockdown
	var dir := push.normalized() if push.length() > 0.01 else -forward()
	# Pushed backwards = falls on the back, face up.
	_face_up = dir.dot(forward()) <= 0.0
	_tilt_sign = 1.0 if _face_up else -1.0
	_tilt = 0.0
	_tilt_v = float(k.spin) * _tilt_sign
	_slide = dir * float(k.launch_mps)
	_fall_dir = dir
	_limbs.clear()
	for j in LIMBS:
		var q: Quaternion = (motion.joints[j] as Node3D).quaternion
		var v := Vector3(_rng.randf_range(-6, 6), _rng.randf_range(-3, 3), _rng.randf_range(-6, 6))
		_limbs[j] = [q.get_euler(), v]
	event.emit("knockdown", self)


# --- frame --------------------------------------------------------------------------------

## Advances the fighter by dt: moves, plays clips, lands blows on opponents.
func step(dt: float) -> void:
	state_time += dt
	_invulnerable = maxf(0.0, _invulnerable - dt)
	_since_hit += dt
	_counter_left = maxf(0.0, _counter_left - dt)
	_combo_left = maxf(0.0, _combo_left - dt)
	_side_left = maxf(0.0, _side_left - dt)
	_guard_age += dt
	if alive():
		health = CombatRules.regen(health, _since_hit, dt, max_health)
	_fly_waves(dt)
	match state:
		"ready", "guard", "switch":
			if state == "switch" and state_time > 0.35:
				_enter("ready")
			if _face != Vector3.INF:
				var to := _face - pos
				if Vector2(to.x, to.z).length() > 0.05:
					yaw = lerp_angle(yaw, atan2(-to.x, -to.z), 1.0 - exp(-float(cfg().movement.turn_rate) * dt))
			var speed := float(cfg().movement.walk_mps) * (0.5 if state == "guard" else 1.0)
			pos += _move_dir * speed * dt
			if state != "guard":
				if _move_dir.length() > 0.1:
					_play(String(cfg().reactions.move), 0.15, false, _move_dir.length() * 1.2)
				else:
					_play(String(CombatRules.style(style_id).stance), 0.15)
		"attack":
			var m := CombatRules.move(clip)
			if m.has("dash_m"):
				var w := inverse_lerp(float(m.dash_from), float(m.dash_to), state_time / _clip_len)
				pos = _move_from.lerp(_move_to, clampf(w, 0.0, 1.0))
			else:
				_glide_step(dt)
			if not _struck and state_time >= float(m.get("hit_at", 0.5)) * _clip_len:
				_struck = true
				_strike()
			if state_time >= _clip_len:
				var q := _queued
				_queued = ""
				_combo_left = float(cfg().combo_window_s)
				if m.get("air", false):
					_air_step += 1
				if m.get("self_down", false):
					knock_down(forward())
				elif m.has("turn"):
					# the thrower ends turned round: the root turns and the hips come back, no spin
					yaw += float(m.turn)
					_enter("ready")
					motion.base = ""
					motion.play(String(CombatRules.style(style_id).stance), 0.0, 1.0, false)
				else:
					_enter("ready")
					if q != "":
						press(q)
		"thrown":
			var w := state_time / _throw_len
			var held := _thrower != null and is_instance_valid(_thrower) and _thrower.state == "attack" and _thrower.clip == _throw_clip
			held = held or _juggle
			if w >= 1.0 or not held:
				_land()
				if not held and w < 1.0:
					_slide = -forward() * 1.5
			else:
				motion._advance(dt)
				_throw_pose(w)
				_place()
				return
		"dodge", "sidestep":
			_glide_step(dt)
			if state_time >= _move_len:
				_enter("ready")
		"stagger":
			_glide_step(dt)
			if state_time >= _stagger_len:
				_enter("ready")
		"down", "defeated":
			_ragdoll(dt)
			if state == "down" and state_time >= float(cfg().knockdown.down_s) and absf(_tilt_v) < 0.5:
				if health <= 0.0:
					_enter("defeated")
					event.emit("defeated", self)
				else:
					get_up()
		"getup":
			if not motion.busy():
				_enter("ready")
	if not (state == "attack" and CombatRules.move(clip).has("dash_m")):
		_keep_apart()
	if bounds > 0.0:
		pos.x = clampf(pos.x, -bounds, bounds)
		pos.z = clampf(pos.z, -bounds, bounds)
	if state != "down" and state != "defeated":
		motion._advance(dt)
	_place()


## Gets up from lying down (also used to revive a defeated fighter with health).
func get_up() -> void:
	if not can("getup"):
		return
	_enter("getup")
	motion.base = ""
	var c := String(cfg().reactions.getup_up if _face_up else cfg().reactions.getup_down)
	motion.play(c, float(cfg().knockdown.getup_blend_s), 1.0, true)


## Restores health (pickups, waking up after a defeat).
func heal(amount: float) -> void:
	health = minf(max_health, health + amount)


# --- internals ---------------------------------------------------------------------------

func _enter(s: String) -> void:
	state = s
	state_time = 0.0


func _play(c: String, blend: float, shot := false, speed := 1.0) -> void:
	if c == "" or not ClipLibrary.library().has_animation(c):
		return
	if shot:
		motion.base = ""
	motion.play(c, blend, speed, shot)


## Plays a one-shot so it fits in seconds.
func _play_for(c: String, seconds: float) -> void:
	if not ClipLibrary.library().has_animation(c):
		return
	var len := ClipLibrary.library().get_animation(c).length
	motion.base = ""
	motion.play(c, 0.06, len / maxf(0.05, seconds), true)


func _attack(c: String, counter := false) -> void:
	if c == "" or not ClipLibrary.library().has_animation(c):
		return
	_enter("attack")
	clip = c
	_struck = false
	_is_counter = counter
	_clip_len = ClipLibrary.library().get_animation(c).length
	var t := nearest()
	if t:
		var to := t.pos - pos
		yaw = atan2(-to.x, -to.z)
	var m := CombatRules.move(c)
	if m.has("dash_m"):
		_move_from = pos
		var far := float(m.dash_m)
		if t:
			far = minf(far, pos.distance_to(t.pos) + 1.6)   # end just beyond the foe
		_move_to = pos + forward() * far
		_invulnerable = (float(m.dash_to) - float(m.dash_from)) * _clip_len + 0.1
	elif m.get("air", false) and t:
		_glide((t.pos - forward() * 1.0) - pos, _clip_len * 0.4)   # stay under the launched foe
	else:
		_glide(forward() * 0.25, _clip_len * 0.5)
	_play(c, 0.06, true)


func _grab() -> void:
	if not can("attack"):
		return
	var c := String(CombatRules.style(style_id).grab)
	if state == "sidestep" or _side_left > 0.0:
		c = "Sidestep_Throw"
	_attack(c)
	event.emit("grab_try", self)


func _strike() -> void:
	var scale := damage_scale * (float(cfg().defence.counter_damage) if _is_counter else 1.0)
	var m := CombatRules.move(clip)
	if m.has("wave"):
		_launch_wave(m.wave)
		return
	for o in opponents:
		if not is_instance_valid(o) or (not o.alive() and o.state != "thrown"):
			continue
		var near := CombatRules.in_reach(clip, local(o.pos), reach_bonus)
		if m.has("dash_m"):
			near = Geometry3D.get_closest_point_to_segment(o.pos, _move_from, pos).distance_to(o.pos) <= float(m.reach)
		if near:
			var r: Dictionary = o.receive(clip, self, scale)
			if CombatRules.move(clip).get("grab", false) and String(r.get("result", "")) == "hit":
				event.emit("grab", self)


## The special button: one free special picked from the situation (see the
## "specials" notes in the data). Returns the clip started, or "".
func special() -> String:
	var sp: Dictionary = CombatRules.style(style_id).get("specials", {})
	if sp.is_empty() or not can("attack"):
		return ""
	var c := ""
	var t := nearest()
	var rules: Dictionary = cfg().specials
	if _air_target() != null:
		c = _air_clip()
	elif t and t.health <= t.max_health * float(rules.finisher_below) and pos.distance_to(t.pos) <= float(rules.finisher_range_m):
		c = String(sp.finisher)
	elif _move_dir.length() >= float(rules.dash_when_moving):
		c = String(sp.dash)
	elif t and pos.distance_to(t.pos) >= float(rules.wave_from_m):
		c = String(sp.wave)
	else:
		c = String(sp.launch)
	_attack(c)
	if c == String(sp.get("launch", "")):
		_air_step = 0
	event.emit("finisher" if c == String(sp.finisher) else "special", self)
	return c


## An opponent hanging in the air from this fighter's launcher, if any.
func _air_target() -> Fighter:
	if CombatRules.style(style_id).get("specials", {}).is_empty():
		return null
	for o in opponents:
		if is_instance_valid(o) and o.state == "thrown" and o._juggle and o._thrower == self:
			return o
	return null


func _air_clip() -> String:
	var chain: Array = CombatRules.style(style_id).specials.air
	return String(chain[mini(_air_step, chain.size() - 1)])


## A strike on this fighter while it hangs in the air: damage, and it hangs a
## little longer, unless the move slams it down.
func _air_hit(clip_: String, attacker: Fighter, scale: float) -> Dictionary:
	var m := CombatRules.move(clip_)
	var dmg := float(m.get("damage", 0.0)) * scale
	_hurt(dmg, attacker)
	var hang := float(cfg().specials.air_hang_s)
	if m.get("slam", false):
		state_time = maxf(state_time, _throw_len * 0.86)
	else:
		state_time = clampf(state_time - hang, minf(state_time, _throw_len * 0.35), _throw_len * 0.7)
	event.emit("hit", self)
	event.emit("air_hit", attacker)
	return {"result": "hit", "damage": dmg, "stagger": 0.0, "knockdown": false}


func _launch_wave(w: Dictionary) -> void:
	var node := Weapon.wave(float(w.width_m))
	var parent := body.get_parent()
	if parent == null:
		return
	parent.add_child(node)
	var at := pos + forward() * 0.8
	node.position = at
	node.rotation.y = yaw
	waves.append({"node": node, "pos": at, "dir": forward(), "left": float(w.range_m), "speed": float(w.speed_mps), "width": float(w.width_m), "clip": clip})


## Moves energy waves on and hits whoever they pass through.
func _fly_waves(dt: float) -> void:
	for wv in waves.duplicate():
		var stepm: float = wv.speed * dt
		var from: Vector3 = wv.pos
		wv.pos = from + (wv.dir as Vector3) * stepm
		wv.left -= stepm
		var gone: bool = wv.left <= 0.0
		for o in opponents:
			if gone or not is_instance_valid(o) or not o.alive():
				continue
			var near := Geometry3D.get_closest_point_to_segment(o.pos, from, wv.pos)
			if near.distance_to(o.pos) <= float(wv.width) * 0.5:
				o.receive(String(wv.clip), self, damage_scale)
				gone = true
		if is_instance_valid(wv.node):
			(wv.node as Node3D).position = wv.pos
		if gone:
			if is_instance_valid(wv.node):
				(wv.node as Node3D).queue_free()
			waves.erase(wv)


func _hurt(amount: float, _attacker) -> void:
	health = maxf(0.0, health - amount)
	_since_hit = 0.0


func _glide(offset: Vector3, seconds: float) -> void:
	_move_from = pos
	_move_to = pos + offset
	_move_len = maxf(0.01, seconds)


func _glide_step(_dt: float) -> void:
	if _move_len <= 0.0:
		return
	var w := clampf(state_time / _move_len, 0.0, 1.0)
	pos = _move_from.lerp(_move_to, 1.0 - (1.0 - w) * (1.0 - w))


func _keep_apart() -> void:
	var gap := float(cfg().movement.keep_apart_m)
	for o in opponents:
		if not is_instance_valid(o) or o.state in ["down", "defeated", "thrown"] or state in ["down", "defeated", "thrown"] or o == holding:
			continue
		var d: Vector3 = pos - o.pos
		d.y = 0.0
		if d.length() < gap:
			pos += (d.normalized() if d.length() > 0.001 else Vector3.RIGHT) * (gap - d.length()) * 0.5


## The ragdoll: the body tips about the feet under gravity until it lies flat,
## slides with the blow, and every limb swings on a damped spring toward a limp pose.
func _ragdoll(dt: float) -> void:
	var k: Dictionary = cfg().knockdown
	var lie := PI * 0.5
	var g := float(k.gravity) / 0.9
	_tilt_v += g * sin(absf(_tilt)) * _tilt_sign * dt
	_tilt += _tilt_v * dt
	if absf(_tilt) >= lie:
		_tilt = lie * _tilt_sign
		_tilt_v = -_tilt_v * 0.22
		if absf(_tilt_v) < 0.6:
			_tilt_v = 0.0
		# the floor knocks the limbs about a little on impact (knock_jolt, rad/s)
		var jolt := float(k.get("knock_jolt", 1.5))
		for j in _limbs:
			_limbs[j][1] += Vector3(_rng.randf_range(-jolt, jolt), 0, _rng.randf_range(-jolt, jolt))
	pos += _slide * dt
	_slide = _slide.move_toward(Vector3.ZERO, 6.0 * dt)
	if bounds > 0.0:
		# the whole lying body stays inside the ring, not just the feet
		var head := pos + _fall_dir * 1.6
		pos.x -= maxf(0.0, absf(head.x) - bounds) * signf(head.x)
		pos.z -= maxf(0.0, absf(head.z) - bounds) * signf(head.z)
	var hips: Node3D = motion.joints.Hips
	var axis := Vector3.RIGHT
	hips.quaternion = Quaternion(axis, _tilt)
	var p := Basis(axis, _tilt) * Vector3(0, 0.798, 0)
	p.y = maxf(p.y, 0.16)
	hips.position = p * _scale
	var spring := float(k.limb_spring)
	var damp := float(k.limb_damping)
	var limp := {"Chest": Vector3.ZERO, "Head": Vector3(-0.15 * _tilt_sign, 0.3, 0), "Arm_L": Vector3(0.4, 0, 1.2), "Arm_R": Vector3(0.6, 0, -1.0),
		"Hand_L": Vector3(0.4, 0, 0), "Hand_R": Vector3(0.9, 0, 0), "Thigh_L": Vector3(0.15, 0, 0.2), "Thigh_R": Vector3(0.45, 0, -0.15),
		"Calf_L": Vector3(-0.2, 0, 0), "Calf_R": Vector3(-0.7, 0, 0)}
	# while toppling the knees buckle and the waist folds, so the body crumples
	# rather than falling like a plank; flat on the floor they straighten out again
	var fall := clampf(absf(_tilt) / lie, 0.0, 1.0)
	var buckle := float(k.get("buckle", 0.9)) * sin(fall * PI)
	limp.Thigh_L += Vector3(buckle * 0.8, 0, 0)
	limp.Thigh_R += Vector3(buckle * 0.7, 0, 0)
	limp.Calf_L += Vector3(-buckle * 1.2, 0, 0)
	limp.Calf_R += Vector3(-buckle * 1.1, 0, 0)
	limp.Chest += Vector3(buckle * 0.35 * _tilt_sign, 0, 0)
	for j in _limbs:
		var a: Vector3 = _limbs[j][0]
		var v: Vector3 = _limbs[j][1]
		v += ((limp[j] as Vector3) - a) * spring * dt - v * damp * dt
		a += v * dt
		_limbs[j] = [a, v]
		(motion.joints[j] as Node3D).quaternion = Quaternion.from_euler(a)
	_rest_on_floor()


## Lifts the hips so no part of the limp body sinks through the floor:
## the head (round, big) and the hand and foot tips keep a little clearance.
func _rest_on_floor() -> void:
	var hips: Node3D = motion.joints.Hips
	var floor_y := body.global_position.y if body else 0.0
	var sink := 0.0
	var probes := {"Head": [Vector3(0, 0.18, 0), 0.2], "Chest": [Vector3.ZERO, 0.12], "Hips": [Vector3.ZERO, 0.1],
		"Hand_L": [Vector3(0, -0.25, 0), 0.04], "Hand_R": [Vector3(0, -0.25, 0), 0.04],
		"Calf_L": [Vector3(0, -0.42, 0), 0.04], "Calf_R": [Vector3(0, -0.42, 0), 0.04]}
	for j in probes:
		var n: Node3D = motion.joints[j]
		var at: Vector3 = n.global_transform * ((probes[j][0] as Vector3) * _scale)
		sink = maxf(sink, floor_y + float(probes[j][1]) * _scale - at.y)
	if sink > 0.0:
		hips.position.y += sink / maxf(0.01, body.global_transform.basis.get_scale().y if body else 1.0)


func _place() -> void:
	if body:
		body.position = pos
		body.rotation = Vector3(0, yaw, 0)
