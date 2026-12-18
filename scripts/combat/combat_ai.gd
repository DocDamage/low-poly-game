class_name CombatAI
extends RefCounted
## Drives a Fighter for an opponent role from data/combat/combat_styles.json
## "enemies": closes in, circles, throws combos in its own style, grabs if its
## role likes to, and reacts to incoming blows with a guard, a timed parry or a
## dodge according to the role's chances. Deterministic for a given seed.
##
## Decision table (one decision every think_s while ready):
##   target out of reach -> approach (or circle when aggression roll fails)
##   target in reach     -> attack light chain | heavy | grab | back off
## Reaction (once per incoming blow, when the target winds up within reach):
##   parry chance -> guard just before the blow lands
##   block chance -> guard now, release after the blow
##   dodge chance -> dodge away

var me: Fighter
var target: Fighter
var role: Dictionary = {}
var rng := RandomNumberGenerator.new()
var _think := 0.0
var _plan := "approach"
var _circle := 1.0
var _reacted_to := -1
var _parry_at := -1.0
var _release_at := -1.0
var _chain := 0
var _swing_id := 0
var _last_state := ""


func _init(fighter: Fighter, foe: Fighter, role_id: String, seed := 7) -> void:
	me = fighter
	target = foe
	role = CombatRules.data().enemies.get(role_id, CombatRules.data().enemies.brawler)
	rng.seed = seed
	me.display_name = String(role.name)
	me.max_health = float(role.health)
	me.health = me.max_health


## One frame: sets the fighter's intents. Call before Fighter.step.
func tick(dt: float) -> void:
	if not me.alive() or not is_instance_valid(target):
		me.walk(Vector3.ZERO)
		return
	if not target.alive():
		me.walk(Vector3.ZERO, target.pos)
		if me.state == "guard":
			me.guard(false)
		return
	_react(dt)
	_think -= dt
	var to := target.pos - me.pos
	to.y = 0.0
	var dist := to.length()
	var reach := 1.2
	if me.state == "guard":
		me.walk(Vector3.ZERO, target.pos)
		return
	if _think <= 0.0 and me.state == "ready":
		_think = float(role.think_s) * rng.randf_range(0.7, 1.3)
		_decide(dist, reach)
	var dir := Vector3.ZERO
	match _plan:
		"approach":
			dir = to.normalized() if dist > reach * 0.9 else Vector3.ZERO
		"circle":
			dir = (to.normalized().cross(Vector3.UP) * _circle * 0.7 + to.normalized() * (0.3 if dist > 2.2 else -0.2)).normalized() * 0.6
		"back":
			dir = -to.normalized() * 0.7
	me.walk(dir * float(role.speed) / float(CombatRules.data().movement.walk_mps), target.pos)
	# keep a chain going
	if me.state == "attack" and me._air_target() != null and me.time_to_hit() < 0.0 and me._queued == "":
		me.press("light")
	elif me.state == "attack" and _chain > 0 and me.time_to_hit() < 0.0:
		_chain -= 1
		me.press("light")


func _decide(dist: float, reach: float) -> void:
	var special := float(role.get("special", 0.0))
	if me._air_target() != null:
		me.press("light")          # keep the launched foe in the air
		return
	if special > 0.0 and rng.randf() < special:
		me.press("special")        # far: energy wave; moving: dash; near: launcher; low foe: finisher
		_plan = "approach"
		return
	if dist > reach + 0.4:
		_plan = "approach" if rng.randf() < 0.55 + float(role.aggression) * 0.45 else "circle"
		_circle = -1.0 if rng.randf() < 0.5 else 1.0
		return
	var roll := rng.randf()
	if roll < float(role.aggression):
		if rng.randf() < float(role.grab):
			me.press("grab")
		elif rng.randf() < 0.3:
			me.press("heavy")
		else:
			_chain = rng.randi_range(0, 2)
			me.press("light")
		_plan = "approach"
	elif roll < float(role.aggression) + 0.2:
		_plan = "back"
	else:
		_plan = "circle"
		_circle = -_circle


## Defence against the target's wind-up: decided once per swing.
func _react(dt: float) -> void:
	if target.state == "attack" and _last_state != "attack" or (target.state == "attack" and target.state_time < dt * 1.5):
		_swing_id += 1
	_last_state = target.state
	var t := target.time_to_hit()
	if _parry_at >= 0.0:
		_parry_at -= dt
		if _parry_at <= 0.0:
			_parry_at = -1.0
			if me.state == "guard":
				me.guard(false)
			me.guard(true)
			_release_at = 0.5
	if _release_at >= 0.0:
		_release_at -= dt
		if _release_at <= 0.0 or target.state != "attack":
			_release_at = -1.0
			me.guard(false)
	if t < 0.0 or _reacted_to == _swing_id:
		return
	var d := target.pos.distance_to(me.pos)
	if d > float(CombatRules.move(target.clip).get("reach", 1.3)) + 0.5:
		return
	_reacted_to = _swing_id
	var roll := rng.randf()
	if roll < float(role.parry):
		_parry_at = maxf(0.0, t - 0.1)
	elif roll < float(role.parry) + float(role.block):
		me.guard(true)
		_release_at = t + 0.35
	elif roll < float(role.parry) + float(role.block) + float(role.dodge):
		me.dodge(me.pos - target.pos)
