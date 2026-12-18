class_name CombatRules
extends RefCounted
## The rules of a fight, free of bodies and scenes so they can be tested alone:
## health and regeneration, what a blow does against a defender (hit, blocked,
## parried, dodged), combo chains per style, and which moves a style has.
## Tuning: data/combat/combat_styles.json. Design: docs/player-character-combat-decisions.md (Combat).

const DATA := "res://data/combat/combat_styles.json"

static var _data: Dictionary = {}


## The tuning, loaded once.
static func data() -> Dictionary:
	if _data.is_empty():
		_data = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _data


## A move's numbers (damage, reach, hit_at, arc, stagger, heavy, knockdown, grab).
static func move(clip: String) -> Dictionary:
	return data().moves.get(clip, {})


static func style(id: String) -> Dictionary:
	return data().styles.get(id, data().styles.street)


## The clip for the next press of button ("light" or "heavy") at combo step
## (0 = first press). Light chains run through the style's light list; heavy
## finishes the chain with the heavy move at that depth.
static func combo_clip(style_id: String, button: String, step: int) -> String:
	var s := style(style_id)
	var chain: Array = s.get(button, s.light)
	if chain.is_empty():
		return ""
	if button == "heavy":
		return String(chain[clampi(step - 1, 0, chain.size() - 1)]) if step > 0 else String(chain[0])
	return String(chain[step % chain.size()])


## What one blow does. defender keys:
##   invulnerable (bool)  - dodging or sidestepping inside the i-frames
##   blocking (bool)      - guard held
##   block_age (float)    - seconds since the guard went up (for parries)
##   parry_bonus (float)  - the defender style's extra parry window
##   facing_dot (float)   - cos of the angle between the defender's facing and the blow's direction back toward the attacker (1 = facing it)
## Returns {result: "dodged"|"parried"|"blocked"|"hit", damage, stagger, knockdown}.
static func resolve(clip: String, defender: Dictionary, damage_scale := 1.0) -> Dictionary:
	var m := move(clip)
	var d: Dictionary = data().defence
	var dmg := float(m.get("damage", 0.0)) * damage_scale
	var out := {"result": "hit", "damage": dmg, "stagger": float(m.get("stagger", 0.3)), "knockdown": bool(m.get("knockdown", false))}
	if defender.get("invulnerable", false):
		out.merge({"result": "dodged", "damage": 0.0, "stagger": 0.0, "knockdown": false}, true)
		return out
	var guarded: bool = defender.get("blocking", false) and float(defender.get("facing_dot", 1.0)) > 0.2
	if guarded and not m.get("grab", false):
		var window := float(d.parry_window_s) + float(defender.get("parry_bonus", 0.0))
		if float(defender.get("block_age", 99.0)) <= window:
			out.merge({"result": "parried", "damage": 0.0, "stagger": 0.0, "knockdown": false}, true)
			return out
		var share := float(d.guard_break) if m.get("heavy", false) else float(d.block_damage)
		out.merge({"result": "blocked", "damage": dmg * share, "stagger": float(out.stagger) * (0.5 if m.get("heavy", false) else 0.0), "knockdown": false}, true)
	return out


## True when target (relative position from the attacker, in the attacker's
## space: -Z forward) is inside the move's reach and arc.
static func in_reach(clip: String, local: Vector3, extra := 0.0) -> bool:
	var m := move(clip)
	var flat := Vector2(local.x, -local.z)
	if flat.length() > float(m.get("reach", 1.2)) + extra or flat.length() < 0.001:
		return flat.length() < 0.001
	var angle := rad_to_deg(absf(atan2(flat.x, flat.y)))
	return angle <= float(m.get("arc", 45.0))


## Health after dt with regeneration (no regen within regen_delay_s of the last hit).
static func regen(health: float, since_hit: float, dt: float, max_health := -1.0) -> float:
	var h: Dictionary = data().health
	var top := float(h.max) if max_health < 0.0 else max_health
	if since_hit < float(h.regen_delay_s) or health <= 0.0:
		return health
	return minf(top, health + float(h.regen_per_s) * dt)
