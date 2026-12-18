class_name PlayerMotion
extends Node
## The player's body motion: plays the shared humanoid clips on the player's
## jointed body (scripts/world/resident.gd) instead of posing it by code.
## Lives as a child node named "Motion" of the body, so it survives the body
## being rebuilt by the salon, shops or the character creator. Use
## PlayerMotion.of(body) to get or create it.
##
## Layers: a base clip (locomotion, jump, land, parkour, swim, seated ride) that
## crossfades on change, and an upper-body action layer (photo, fishing, wave...)
## that sits over whatever the legs are doing. Tuning: data/animation/player_motion.json.
## Design: docs/player-character-combat-decisions.md.

const TUNING := "res://data/animation/player_motion.json"
const UPPER := ["Chest", "Head", "Arm_L", "Hand_L", "Arm_R", "Hand_R"]
const ALL := ["Hips", "Chest", "Head", "Arm_L", "Hand_L", "Arm_R", "Hand_R", "Thigh_L", "Calf_L", "Thigh_R", "Calf_R"]

static var _tuning: Dictionary = {}

var body: Node3D
var joints: Dictionary = {}
## Walking clip chosen in the character creator.
var walk_style := "Walk"

var base := ""
var base_time := 0.0
var base_speed := 1.0
var one_shot := false
var _from: Dictionary = {}
var _fade := 0.0
var _fade_len := 0.0
var action := ""
var action_time := 0.0
var action_weight := 0.0
var _action_live := false
var _air := 0.0
var _impact := 0.0
var _last_speed := 0.0
var _still := 0.0
var _fidget := 0
var _tracks: Dictionary = {}
var _scared := ""
var _gesture_left := 0.0
## Full-body emote from the wheel, held until the player moves.
var emote_clip := ""


static func tuning() -> Dictionary:
	if _tuning.is_empty():
		_tuning = JSON.parse_string(FileAccess.get_file_as_string(TUNING))
	return _tuning


## The body's motion node, created on first use.
static func of(actor: Node3D) -> PlayerMotion:
	if actor.has_node("Motion"):
		return actor.get_node("Motion")
	var m := PlayerMotion.new()
	m.name = "Motion"
	m.attach(actor)
	actor.add_child(m)
	return m


func attach(actor: Node3D) -> void:
	body = actor
	var t := tuning()
	walk_style = String(t.walk_style_default)
	if "walk_style" in actor and String(actor.walk_style) in t.walk_styles:
		walk_style = actor.walk_style
	joints = {"Hips": actor.hips, "Chest": actor.chest, "Head": actor.head,
		"Arm_R": actor.arms[0], "Hand_R": actor.elbows[0], "Thigh_R": actor.thighs[0], "Calf_R": actor.shins[0],
		"Arm_L": actor.arms[1], "Hand_L": actor.elbows[1], "Thigh_L": actor.thighs[1], "Calf_L": actor.shins[1]}
	actor.set_process(false)          # the body's own idle sway would fight the clips
	actor.chest.position = Vector3.ZERO
	play(String(t.idle.clip), 0.0)


## Switches the base clip (crossfading over blend seconds) unless it is already playing.
func play(clip: String, blend: float, speed := 1.0, shot := false) -> void:
	base_speed = speed
	if clip == base:
		return
	if not ClipLibrary.library().has_animation(clip):
		push_warning("PlayerMotion: no clip " + clip)
		return
	_from = _snapshot()
	_fade_len = blend
	_fade = blend
	base = clip
	base_time = 0.0
	one_shot = shot


## True while a one-shot base clip (landing, vault, stop...) still has time to run.
func busy() -> bool:
	if not one_shot:
		return false
	return base_time < _anim(base).length


## Upper-body action over the current base, at progress t (0..1 for one-shots),
## for this frame. The old code-posed gestures (photo, spell, fish, wave, reach,
## water) map to clips here.
func perform(kind: String, t: float, power := 0.0) -> void:
	var map: Dictionary = tuning().actions
	var clip := String(map.get(kind, kind))
	if kind == "fish" and power <= 0.0 and map.has("fish_wait"):
		clip = map.fish_wait
	if not ClipLibrary.library().has_animation(clip):
		return
	var anim := _anim(clip)
	action = clip
	action_time = t * anim.length if anim.loop_mode == Animation.LOOP_NONE else t * anim.length * 4.0
	_action_live = true


## Plays an upper-body action through once (or for seconds when it loops),
## without being asked every frame: photo flashes, waves, nods.
func gesture(kind: String, seconds := -1.0) -> void:
	perform(kind, 0.0)
	if action == "":
		return
	var anim := _anim(action)
	_gesture_left = seconds if seconds > 0.0 else anim.length


## Starts a full-body emote (a clip from the wheel). Moving, jumping or another
## base clip ends it.
func emote(clip: String) -> bool:
	if not ClipLibrary.library().has_animation(clip):
		return false
	emote_clip = clip
	base = ""
	play(clip, tuning().blend.gait, 1.0, _anim(clip).loop_mode == Animation.LOOP_NONE)
	return true


## A named interaction from player_motion.json "interactions" (talk, enter, pick_up).
func interact(kind: String) -> void:
	gesture(String(tuning().get("interactions", {}).get(kind, kind)))


## One frame on foot. ctx: speed (m/s), running, crouch (0..1), state (parkour
## state), vertical (m/s), roll (0..1 progress or -1), phase (vault/mantle 0..1),
## climb_rate (m/s), landed (bool).
func ground(dt: float, ctx: Dictionary) -> void:
	var t := tuning()
	var blend: Dictionary = t.blend
	var speed: float = ctx.get("speed", 0.0)
	var state: String = ctx.get("state", "ground")
	var vertical: float = ctx.get("vertical", 0.0)
	match state:
		"vault", "mantle":
			var clip := "Vault" if state == "vault" else "Mantle"
			play(clip, blend.one_shot, 0.0, true)
			base_time = clampf(float(ctx.get("phase", 0.0)), 0.0, 1.0) * _anim(clip).length
		"climb":
			var rate: float = ctx.get("climb_rate", 0.0)
			play("Climb_Wall", blend.one_shot, clampf(rate / 1.6, -1.5, 1.5))
		"air":
			_air += dt
			_impact = minf(_impact, vertical)
			if _air < float(t.jump_start_s) and vertical > 0.0:
				play("Jump_Start", blend.one_shot, 1.0, true)
			elif vertical < -float(t.fall_speed):
				play("Fall", blend.gait)
			elif not busy() or base != "Jump_Start":
				play("Jump_Air", blend.one_shot)
		_:
			if emote_clip != "":
				if speed > 0.6 or base != emote_clip or (one_shot and not busy()):
					emote_clip = ""
				else:
					_last_speed = speed
					_advance(dt)
					return
			var roll: float = ctx.get("roll", -1.0)
			if _air > 0.0:
				var hit := -_impact
				_air = 0.0
				_impact = 0.0
				if roll >= 0.0 or hit > float(t.roll_landing_speed):
					play("Land_Roll", blend.land, 1.0, true)
				elif hit > float(t.heavy_landing_speed):
					play("Land_Heavy", blend.land, 1.0, true)
				elif hit > 1.0:
					play("Land_Light", blend.land, 1.0, true)
			if roll >= 0.0 and base == "Land_Roll":
				base_time = roll * _anim(base).length
			elif busy() and not (speed > 1.0 and base in ["Land_Light", "Walk_Stop", "Run_Stop"]):
				pass                                   # let the landing or stop finish
			else:
				_locomotion(dt, speed, ctx.get("running", false), float(ctx.get("crouch", 0.0)), float(ctx.get("slope", 0.0)), float(ctx.get("rain", 0.0)))
	_last_speed = speed
	_advance(dt)


func _locomotion(dt: float, speed: float, running: bool, crouch: float, slope := 0.0, rain := 0.0) -> void:
	var t := tuning()
	var blend: Dictionary = t.blend
	if crouch > 0.5:
		var c: Dictionary = t.crouch
		if speed < 0.15:
			play(String(c.idle), blend.gait)
		elif speed < float(c.run_from):
			play(String(c.walk), blend.gait, speed * _anim(String(c.walk)).length / float(c.walk_cycle_m))
		else:
			play(String(c.run), blend.gait, speed * _anim(String(c.run)).length / float(c.run_cycle_m))
		return
	if speed < 0.15:
		if _last_speed > float(t.run_stop_speed):
			play("Run_Stop", blend.land, 1.0, true)
			return
		if _last_speed > 0.6 and base != "Run_Stop":
			play("Walk_Stop", blend.one_shot, 1.0, true)
			return
		_still += dt
		var idle: Dictionary = t.idle
		if _still > float(idle.fidget_after_s) and not busy():
			_still = 0.0
			_fidget = (_fidget + 1) % idle.fidgets.size()
			play(String(idle.fidgets[_fidget]), blend.gait, 1.0, _anim(String(idle.fidgets[_fidget])).loop_mode == Animation.LOOP_NONE)
		elif not busy() or base in ["Walk_Stop", "Run_Stop"] and not busy():
			var w: Dictionary = t.get("weather", {})
			play(String(w.idle) if not w.is_empty() and rain >= float(w.rain_from) else String(idle.clip), blend.gait)
		return
	_still = 0.0
	if _last_speed < 0.5 and speed > float(t.run_start_speed) and running:
		play("Run_Start", blend.one_shot, 1.0, true)
		return
	var pick: Dictionary = t.gaits[0]
	for g in t.gaits:
		if speed >= float(g.from):
			pick = g
	var clip := walk_style if pick.clip == "walk_style" else String(pick.clip)
	if pick.clip == "walk_style":
		var g: Dictionary = t.get("terrain", {})
		var w: Dictionary = t.get("weather", {})
		if not g.is_empty() and absf(slope) >= float(g.stairs_from):
			clip = String(g.stairs_up if slope > 0.0 else g.stairs_down)
		elif not g.is_empty() and absf(slope) >= float(g.slope_from):
			clip = String(g.up if slope > 0.0 else g.down)
		elif not w.is_empty() and rain >= float(w.rain_from):
			clip = String(w.walk)
	play(clip, blend.gait, speed * _anim(clip).length / float(pick.cycle_m))


## One frame in the water: pace 0..1, vertical (m/s, negative = diving down),
## sprint held. The swim code keeps the body's depth and facing.
func swim(dt: float, pace: float, vertical: float, sprint: bool) -> void:
	var s: Dictionary = tuning().swim
	var blend: float = tuning().blend.swim
	_air = 0.0
	if vertical < float(s.dive_rate):
		play(String(s.dive), blend)
	elif pace < float(s.stroke_from):
		play(String(s.tread), blend)
	else:
		play(String(s.sprint if sprint else s.stroke), blend, lerpf(0.7, 1.3, pace))
	_advance(dt)


## One frame seated (rides, vehicles, benches): clip such as Ride_Hold, Ride_Scare, Drive_Car.
func seated(dt: float, clip := "Ride_Hold") -> void:
	var shot := _anim(clip).loop_mode == Animation.LOOP_NONE if ClipLibrary.library().has_animation(clip) else false
	if busy() and base.begins_with("Ride_"):
		pass
	else:
		play(clip, tuning().blend.gait, 1.0, shot)
	_advance(dt)


## A copy of the player's body for a ride or outing (rides keep their own
## cameras, so the walking body stays where it was left).
static func rider(cam) -> Node3D:
	var actor: Node3D = cam.main.life._person(37, false, cam.ed.world.city.get("player", {}))
	return actor


## One frame on a ride: holds on, looks at whatever is lit (sight is that
## thing's id, "" for none), jumps once at each new scare, cheers when asked.
func ride(dt: float, sight := "", scare := false, cheer := false) -> void:
	var blend: Dictionary = tuning().blend
	if scare and sight != "" and sight != _scared:
		_scared = sight
		play("Ride_Scare", blend.land, 1.0, true)
	elif busy() and base == "Ride_Scare":
		pass
	elif cheer:
		play("Ride_Cheer", blend.gait)
	elif sight != "":
		play("Ride_Look", blend.gait)
	else:
		play("Ride_Hold", blend.gait)
	_advance(dt)


## Any clip as the full-body base (emotes, studio performance, get-ups).
func clip(dt: float, name_: String, speed := 1.0) -> void:
	var anim := _anim(name_)
	play(name_, tuning().blend.one_shot, speed, anim != null and anim.loop_mode == Animation.LOOP_NONE)
	_advance(dt)


func _advance(dt: float) -> void:
	var anim := _anim(base)
	base_time += dt * base_speed
	if anim.loop_mode != Animation.LOOP_NONE:
		base_time = fposmod(base_time, anim.length)
	else:
		base_time = clampf(base_time, 0.0, anim.length)
	var pose := _sample(base, base_time)
	if _fade > 0.0:
		_fade = maxf(0.0, _fade - dt)
		var w := 1.0 - _fade / maxf(0.001, _fade_len)
		w = w * w * (3.0 - 2.0 * w)
		for j in ALL:
			pose[j] = (_from[j] as Quaternion).slerp(pose[j], w)
		pose["_pos"] = (_from["_pos"] as Vector3).lerp(pose["_pos"], w)
	if _gesture_left > 0.0:
		_gesture_left -= dt
		action_time += dt
		_action_live = true
	var target := 1.0 if _action_live else 0.0
	action_weight = move_toward(action_weight, target, dt / maxf(0.01, float(tuning().blend.action)))
	if action != "" and action_weight > 0.0:
		var up := _sample(action, action_time)
		for j in UPPER:
			pose[j] = (pose[j] as Quaternion).slerp(up[j], action_weight)
	elif action_weight <= 0.0:
		action = ""
	_action_live = false
	_apply(pose)


func _apply(pose: Dictionary) -> void:
	for j in ALL:
		(joints[j] as Node3D).quaternion = pose[j]
	var hips: Node3D = joints.Hips
	hips.position = (pose["_pos"] as Vector3) * hips.scale.y


func _snapshot() -> Dictionary:
	var out := {}
	for j in ALL:
		out[j] = (joints[j] as Node3D).quaternion
	var hips: Node3D = joints.Hips
	out["_pos"] = hips.position / maxf(0.01, hips.scale.y)
	return out


func _anim(name_: String) -> Animation:
	var lib := ClipLibrary.library()
	return lib.get_animation(name_) if lib.has_animation(name_) else null


func _sample(name_: String, time: float) -> Dictionary:
	var anim := _anim(name_)
	if not _tracks.has(name_):
		var map := {}
		for i in anim.get_track_count():
			map[String(anim.track_get_path(i)).get_file() + ("#pos" if anim.track_get_type(i) == Animation.TYPE_POSITION_3D else "")] = i
		_tracks[name_] = map
	var tr: Dictionary = _tracks[name_]
	var out := {}
	for j in ALL:
		out[j] = anim.rotation_track_interpolate(tr[j], time) if tr.has(j) else ClipLibrary.rest(j)
	out["_pos"] = anim.position_track_interpolate(tr["Hips#pos"], time) if tr.has("Hips#pos") else Vector3(0, 0.798, 0)
	return out
