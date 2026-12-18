class_name CastActor
extends Node3D
## One person from an imported cast kit (data/cast/kits/<kit>.scn), animated with
## the shared humanoid clips and doing what their role says
## (data/animation/cast_roles.json): work loops most of the time, the odd
## variation, idling between, walking with their own gait, and reacting when
## startled. Use CastActor.spawn(kit, who).

const ROLES := "res://data/animation/cast_roles.json"
const KITS := "res://data/cast/kits/"
const BLEND := 0.25

static var _roles: Dictionary = {}
static var _kits: Dictionary = {}

var kit := ""
var who := ""
var role_name := ""
var role: Dictionary = {}
var player: AnimationPlayer
var body: Node3D
var seated := false
## Seconds left on the current clip choice before the next one is picked.
var hold := 0.0
var walking := false
var _rng := RandomNumberGenerator.new()
var _forced := ""


static func roles() -> Dictionary:
	if _roles.is_empty():
		_roles = JSON.parse_string(FileAccess.get_file_as_string(ROLES))
	return _roles


## The role id of a kit person ("police", "PF_Swat_Shield") -> "shield_officer".
static func role_of(p_kit: String, p_who: String) -> String:
	return String(roles().people.get(p_kit, {}).get(p_who, "citizen"))


## A new actor for one kit person, or null if the kit or person does not exist.
static func spawn(p_kit: String, p_who: String, seed_value := 0) -> CastActor:
	if not _kits.has(p_kit):
		var path := KITS + p_kit + ".scn"
		if not ResourceLoader.exists(path):
			return null
		_kits[p_kit] = load(path).instantiate()
	var source: Node = _kits[p_kit].get_node_or_null(NodePath(p_who))
	if source == null:
		return null
	var a := CastActor.new()
	a.kit = p_kit
	a.who = p_who
	a.name = p_who
	a.body = source.duplicate()
	a.body.name = "Body"
	a.add_child(a.body)
	a._rng.seed = hash(p_kit + "/" + p_who) + seed_value
	a._setup(role_of(p_kit, p_who))
	return a


func _setup(p_role: String) -> void:
	role_name = p_role
	role = roles().roles.get(p_role, roles().roles.citizen)
	player = AnimationPlayer.new()
	player.name = "Clips"
	body.add_child(player)
	player.root_node = NodePath("..")
	player.add_animation_library("", ClipLibrary.library())
	player.animation_finished.connect(func(_n): hold = 0.0)
	_next()


## Every clip this person can play: their role's plus the moves everyone shares.
func repertoire() -> PackedStringArray:
	var out := PackedStringArray()
	for k in ["gait", "work", "alt", "idle", "social", "react", "sit"]:
		var v = role.get(k, [])
		for c in ([v] if v is String else v):
			if not out.has(c):
				out.append(c)
	for group in roles().common.values():
		for c in group:
			if not out.has(c):
				out.append(c)
	return out


## Plays a clip now (blended), or false if it is not in the library.
func play(clip: String, seconds := -1.0) -> bool:
	if not player.has_animation(clip):
		return false
	player.play(clip, BLEND)
	var anim := player.get_animation(clip)
	hold = seconds if seconds > 0.0 else (anim.length * float(_rng.randi_range(2, 4)) if anim.loop_mode != Animation.LOOP_NONE else anim.length)
	return true


## Walk with this person's own gait (true) or stop and go back to their routine.
func set_walking(on: bool) -> void:
	if on == walking:
		return
	walking = on
	if on:
		play(String(role.gait), 1e9)
	else:
		_next()


## Something startled them: plays one of their reactions, then carries on.
func react() -> void:
	var r: Array = role.get("react", [])
	if r.size() > 0:
		play(String(r[_rng.randi_range(0, r.size() - 1)]))


## Turns to talk: one of their social clips (seated version when sitting).
func chat() -> void:
	var s: Array = role.get("social", [])
	if s.size() == 0:
		return
	var c := String(s[_rng.randi_range(0, s.size() - 1)])
	if seated and player.has_animation(c + "_Sit"):
		c += "_Sit"
	play(c)


func _next() -> void:
	if walking:
		return
	var roll := _rng.randf()
	var pool: Array
	if seated and role.has("sit"):
		pool = role.sit
	elif roll < 0.62:
		pool = role.work
	elif roll < 0.84:
		pool = role.alt
	else:
		pool = role.idle
	if pool.is_empty():
		pool = role.idle
	play(String(pool[_rng.randi_range(0, pool.size() - 1)]))


func _process(dt: float) -> void:
	if walking:
		return
	hold -= dt
	if hold <= 0.0:
		_next()
