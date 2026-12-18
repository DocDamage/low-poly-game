class_name CastActor
extends Node3D
## One person from an imported cast kit (data/cast/kits/<kit>.scn), animated with
## the shared humanoid clips and doing what their role says
## (data/animation/cast_roles.json): work loops most of the time, the odd
## variation, idling between, walking with their own gait, and reacting when
## startled. Use CastActor.spawn(kit, who).

const ROLES := "res://data/animation/cast_roles.json"
const PROPS := "res://data/animation/clip_props.json"
## Modelled held props (tools/blender/HeldProps), one node per clip_props.json key.
const PROP_MODELS := "res://data/props/held_props.glb"
const KITS := "res://data/cast/kits/"
const BLEND := 0.25

static var _roles: Dictionary = {}
static var _kits: Dictionary = {}
static var _props: Dictionary = {}
static var _models: Node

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
## The prop in this person's hands for the current clip (null when empty-handed).
var prop: Node3D
## Joint handles in the shape scripts/world/resident.gd has, so a combat
## Fighter (PlayerMotion) can drive this body: arms/elbows/thighs/shins are
## [right, left]. Set up in _setup.
var hips: Node3D
var chest: Node3D
var head: Node3D
var arms: Array = []
var elbows: Array = []
var thighs: Array = []
var shins: Array = []
## The Fighter driving this body once to_fighter() is called (null until then).
var fighter: Fighter
var _stance := -1
var _stance_z := 0.0
var _sole := 0.0              # knee height above the soles at rest (see _keep_feet_up)
const SOLE_CLEARANCE := 0.01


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
	var j := func(n: String) -> Node3D: return body.find_child(n, true, false) as Node3D
	hips = j.call("Hips")
	chest = j.call("Chest")
	head = j.call("Head")
	arms = [j.call("Arm_R"), j.call("Arm_L")]
	elbows = [j.call("Hand_R"), j.call("Hand_L")]
	thighs = [j.call("Thigh_R"), j.call("Thigh_L")]
	shins = [j.call("Calf_R"), j.call("Calf_L")]
	# how far below each knee the sole is, at rest (the knee's height off the floor)
	if shins[0]:
		var t := Transform3D.IDENTITY
		var n: Node = shins[0]
		while n and n != body:
			t = (n as Node3D).transform * t
			n = n.get_parent()
		_sole = t.origin.y
	role = roles().roles.get(p_role, roles().roles.citizen)
	player = AnimationPlayer.new()
	player.name = "Clips"
	body.add_child(player)
	player.root_node = NodePath("..")
	player.add_animation_library("", ClipLibrary.library())
	# run after the AnimationPlayer so the hand IK lands on top of the clip's pose
	process_priority = 100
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


## What this person would fight with: {kind, model, damage, reach}, or {} for
## bare hands. In order: the prop in their hands now, a prop their own work
## calls for (a garbage driver's bin bag), then a tool the outfit carries in a
## hand (a wrench, a knight's sword; or any tool at all when the role has
## "fights_with_own_tool", as the dockhand's cargo hook). Carried boxes and
## baskets are not weapons; data/animation/clip_props.json "weapon" says what is.
func weapon_item() -> Dictionary:
	if _props.is_empty():
		_props = JSON.parse_string(FileAccess.get_file_as_string(PROPS))
	if elbows.size() > 0 and Weapon.holding(elbows[0]):
		return {"kind": "own_blade", "model": null, "damage": 1.0, "reach": 0.0}  # a sword built into the model (the knights)
	var kinds: Array = []
	if prop:
		kinds.append(String(prop.get_meta("kind", "")))
	for c in repertoire():
		var spec: Dictionary = _props.clips.get(c, {})
		var k := String(spec.get("roles", {}).get(role_name, spec.get("default", "")))
		if k != "" and not kinds.has(k):
			kinds.append(k)
	for k in kinds:
		var p: Dictionary = _props.props.get(k, {})
		if p.has("weapon") and not (p.get("unless_kit_armed", false) and _kit_armed()):
			return {"kind": k, "model": _prop_mesh(k, p), "damage": float(p.weapon.damage), "reach": float(p.weapon.reach)}
	var tool_rule: Dictionary = _props.get("kit_tool_weapon", {})
	for side in ["Hand_R", "Hand_L"]:
		var h := body.find_child(side, true, false)
		var own := h.get_node_or_null("Prop") as MeshInstance3D if h else null
		if own == null:
			continue
		var sides := [own.get_aabb().size.x, own.get_aabb().size.y, own.get_aabb().size.z]
		sides.sort()
		var length: float = sides[2]
		var width: float = maxf(0.001, sides[1])
		# long and thin: a baton or a sword, not a clipboard or a bag
		if bool(role.get("fights_with_own_tool", false)) or (length >= float(tool_rule.get("min_length", 0.2)) and length / width >= float(tool_rule.get("min_slender", 2.0))):
			return {"kind": "own_tool", "model": own, "damage": float(tool_rule.get("damage", 1.2)),
				"reach": minf(float(tool_rule.get("max_reach", 0.7)), length * float(tool_rule.get("reach_per_m", 0.6)))}
	return {}


## Takes this person's own weapon and shield off (the knights' sword and
## shield): returns {"Blade": node, "Shield": node} for whichever they had,
## detached and still in world position, for the caller to drop, hang up or
## hand to someone. With them gone the person fights bare-handed.
func remove_gear() -> Dictionary:
	var out := {}
	for pair in [[elbows[0], "Blade", "Blade"], [elbows[1], "Shield", "Shield"], [elbows[1], "Blade", "Blade_L"]]:
		var hand: Node3D = pair[0]
		var g := hand.get_node_or_null(String(pair[1])) as Node3D if hand else null
		if g:
			pair[1] = pair[2]
			var at := g.global_transform if g.is_inside_tree() else g.transform
			hand.remove_child(g)
			g.transform = at
			out[pair[1]] = g
	if fighter and not out.is_empty():
		fighter.switch_known("street")
	return out


## Puts a weapon ("Blade") and/or shield back: gear as remove_gear returned it.
func give_gear(gear: Dictionary) -> void:
	for key in gear:
		var hand: Node3D = elbows[0] if key == "Blade" else elbows[1]
		var g: Node3D = gear[key]
		if g.get_parent():
			g.get_parent().remove_child(g)
		g.name = "Blade" if key == "Blade_L" else key
		hand.add_child(g)
		g.transform = Transform3D(Basis.IDENTITY, Weapon.FIST) if g.name == "Blade" else g.get_meta("rest", g.transform)
	if fighter and role.has("fight_style"):
		fighter.switch_known(String(role.fight_style))


## The fighting style this person uses: the role's "fight_style" if it has one,
## else "improvised" when they have something to swing, else "street".
func fight_style() -> String:
	if role.has("fight_style") and (elbows.is_empty() or Weapon.holding(elbows[0])):
		return String(role.fight_style)
	return "improvised" if not weapon_item().is_empty() else "street"


## Stops this person's routine and hands their body to a combat Fighter (added
## as a child), fighting in fight_style() with whatever they carry as a weapon.
## The Fighter is placed at at facing yaw; returns it.
func to_fighter(at := Vector3.ZERO, yaw := 0.0, seed_value := 1) -> Fighter:
	if fighter:
		return fighter
	set_walking(false)
	player.stop()
	if prop:
		prop.queue_free()
		prop = null
	var w := weapon_item()
	var style := fight_style()
	fighter = Fighter.new()
	fighter.name = "Fighter"
	add_child(fighter)
	fighter.display_name = who
	fighter.setup(self, style, at, yaw, seed_value)
	if style == "improvised" and not w.is_empty() and w.model != null:
		Weapon.mount(fighter.motion.joints, w.model)
		fighter.damage_scale = w.damage
		fighter.reach_bonus = w.reach
		_own_tools(false)  # the tool now swings from the fist
	return fighter


static func _prop_mesh(kind: String, p: Dictionary) -> Node3D:
	if _models == null and ResourceLoader.exists(PROP_MODELS):
		_models = (load(PROP_MODELS) as PackedScene).instantiate()
	var src: Node3D = _models.find_child(kind, true, false) as Node3D if _models else null
	if src == null:
		return _make_prop(p)
	var m := src.duplicate() as Node3D
	m.scale = Vector3.ONE * float(p.get("scale", 1.0))
	return m


## Plays a clip now (blended), or false if it is not in the library.
func play(clip: String, seconds := -1.0) -> bool:
	if not player.has_animation(clip):
		return false
	player.play(clip, BLEND)
	_hold_prop(clip)
	var anim := player.get_animation(clip)
	hold = seconds if seconds > 0.0 else (anim.length * float(_rng.randi_range(2, 4)) if anim.loop_mode != Animation.LOOP_NONE else anim.length)
	return true


## Walk with this person's own gait (true) or stop and go back to their routine.
func set_walking(on: bool) -> void:
	if on == walking:
		return
	walking = on
	if on:
		# their own gait, or now and then a walking version of their routine
		var gait := String(role.gait)
		var ways: Array = (role.get("work", []) + role.get("alt", [])).filter(func(c): return is_locomotion(String(c)) and not _SIDEWAYS.search(String(c)) and player.has_animation(String(c)))
		if ways.size() > 0 and _rng.randf() < 0.35:
			gait = String(ways[_rng.randi_range(0, ways.size() - 1)])
		play(gait, 1e9)
		_stance = -1
	else:
		_next()


## Clips that move the feet as if travelling (walks, runs, sneaks, skips,
## skating): played only while the person really moves, never standing still,
## where the feet would step or skate on the spot.
static func is_locomotion(clip: String) -> bool:
	return _LOCO.search(clip) != null


static var _SIDEWAYS := RegEx.create_from_string("(?i)(left|right|back|strafe|side)")
static var _LOCO := RegEx.create_from_string("(?i)(walk|run|jog|sprint|sneak|skip|strafe|skate|_rm$|flying_forward)")


## World position of the sole of the foot this walker has planted, or INF.
func planted_sole() -> Vector3:
	if _stance < 0 or shins.size() < 2 or shins[_stance] == null:
		return Vector3.INF
	return (shins[_stance] as Node3D).global_transform * Vector3(0, -_sole, 0)


## How far the body should move forward this frame so the planted foot stays
## planted: the lowest sole's backward travel relative to the body since last
## frame (forward is -Z). Call once per physics frame while walking.
func stride_step() -> float:
	if shins.is_empty() or shins[0] == null:
		return 0.0
	var inv := body.global_transform.affine_inverse()
	var soles := []
	for sh in shins:
		soles.append(inv * ((sh as Node3D).global_transform * Vector3(0, -_sole, 0)))
	var low := 0 if soles[0].y <= soles[1].y else 1
	# keep the planted foot until the other is clearly lower (crouched walks
	# keep both feet near the floor)
	if _stance >= 0 and low != _stance and (soles[_stance] as Vector3).y - (soles[low] as Vector3).y < 0.015:
		low = _stance
	var step := 0.0
	if low == _stance:
		step = (soles[low] as Vector3).z - _stance_z
	_stance = low
	_stance_z = (soles[low] as Vector3).z
	return clampf(step, 0.0, 0.12)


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
	pool = pool.filter(func(c): return not is_locomotion(String(c)))
	if pool.is_empty():
		pool = role.idle
	play(String(pool[_rng.randi_range(0, pool.size() - 1)]))


func _process(dt: float) -> void:
	_keep_feet_up()
	_follow_hands()
	if walking:
		return
	hold -= dt
	if hold <= 0.0:
		_next()


## Lifts the body when a clip (a crouch, a kneel, a lunge) would push a sole
## below the floor this person stands on (their own origin), and lets it back
## down otherwise. The sole is _sole below the knee along the shin.
func _keep_feet_up() -> void:
	if _sole <= 0.0 or shins.is_empty() or shins[0] == null or not is_inside_tree():
		return
	body.position.y = 0.0
	var floor_y := global_position.y + SOLE_CLEARANCE
	var lift := 0.0
	for s in shins:
		var sole := (s as Node3D).global_transform * Vector3(0, -_sole, 0)
		lift = maxf(lift, floor_y - sole.y)
	body.position.y = lift


## Shows the prop the clip calls for (data/animation/clip_props.json), held at
## the chest or in a hand, or puts the current one away.
func _hold_prop(clip: String) -> void:
	if _props.is_empty():
		_props = JSON.parse_string(FileAccess.get_file_as_string(PROPS))
	var spec: Dictionary = _props.clips.get(clip, {})
	var want := String(spec.get("roles", {}).get(role_name, spec.get("default", "")))
	if prop and String(prop.get_meta("kind", "")) == want:
		return
	if prop:
		prop.queue_free()
		prop = null
	_own_tools(true)
	if want == "" or not _props.props.has(want):
		return
	if _props.props[want].get("unless_kit_armed", false) and _kit_armed():
		return  # the outfit already carries its own sword or shield
	_own_tools(false)
	var spec_p: Dictionary = _props.props[want]
	if spec_p.has("hold"):
		# held in both hands: a holder that follows the fists every frame (_follow_hands)
		prop = Node3D.new()
		prop.name = "Held"
		prop.set_meta("hold", String(spec_p.hold))
		prop.set_meta("along", float(spec_p.get("along", 0.5)))
		var model := _model_prop(want, spec_p)
		model.name = "Model"
		prop.add_child(model)
		prop.set_meta("grips", spec_p.get("grips", {}))
		prop.set_meta("clear", String(spec_p.get("clear", "front")))
		add_child(prop)
	else:
		var joint := body.find_child(String(spec_p.get("joint", "Chest")), true, false) as Node3D
		if joint == null:
			return
		prop = _model_prop(want, spec_p)
		joint.add_child(prop)
	prop.set_meta("kind", want)
	_follow_hands()


## True when the kit already holds a weapon: a long "Prop" (a knight's sword)
## or a forearm mesh much bigger than a fist (a riot shield modelled into the
## arm). Small kit tools on a "Prop" node are hidden instead (_own_tools).
func _kit_armed() -> bool:
	for side in ["Hand_R", "Hand_L"]:
		var h := body.find_child(side, true, false)
		if h == null:
			continue
		var own := h.get_node_or_null("Prop") as MeshInstance3D
		if own and own.get_aabb().get_longest_axis_size() > 0.6:
			return true  # a real weapon of their own (a knight's longsword)
		if h is MeshInstance3D and (h as MeshInstance3D).get_aabb().get_longest_axis_size() > 0.45:
			return true
	return false


## Shows or hides the tool a kit person carries in their own hand (a "Prop"
## node on Hand_R / Hand_L), so it does not clash with a held prop.
func _own_tools(show: bool) -> void:
	for side in ["Hand_R", "Hand_L"]:
		var h := body.find_child(side, true, false)
		if h and h.has_node("Prop"):
			(h.get_node("Prop") as Node3D).visible = show


## Fist positions (world) of the right and left hands; the hand joints are the
## forearms, with the fist 0.25 down each.
func _fists() -> Array:
	var r := body.find_child("Hand_R", true, false) as Node3D
	var l := body.find_child("Hand_L", true, false) as Node3D
	if r == null or l == null:
		return []
	return [r.global_transform * Vector3(0, -0.25, 0), l.global_transform * Vector3(0, -0.25, 0)]


## Moves a held prop with the hands. "both": between the fists, square to the
## body (crates, trays); "upright": at a fist ("along" 0 = right, 1 = left) but
## square to the body (rifle pointing ahead, shield facing out, spear standing). "line": along the line from the right fist to the
## left one, a fraction "along" of the way (rifles, spears, staffs).
func _follow_hands() -> void:
	if not is_inside_tree():
		return  # placed on the first frame in the scene
	if prop == null or not prop.has_meta("hold"):
		return
	var f := _fists()
	if f.is_empty():
		return
	var r: Vector3 = f[0]
	var l: Vector3 = f[1]
	var up := global_transform.basis.y.normalized()
	var at := r.lerp(l, float(prop.get_meta("along")))
	# square to the chest, not the root: some clips turn the hips as they walk
	var b := global_transform.basis.orthonormalized()
	var chest := body.find_child("Chest", true, false) as Node3D
	if chest:
		var fwd := -chest.global_basis.z
		fwd = (fwd - up * fwd.dot(up)).normalized()
		if fwd.length() > 0.5:
			b = Basis.looking_at(fwd, up)
	if String(prop.get_meta("hold")) == "line" and r.distance_to(l) > 0.08:
		var d := (l - r).normalized()
		b = Basis.looking_at(d, up if absf(d.dot(up)) < 0.95 else global_transform.basis.z)
	prop.global_transform = Transform3D(b, at)
	_clear_body()
	var grips: Dictionary = prop.get_meta("grips", {})
	var model := prop.get_node_or_null("Model") as Node3D
	if model:
		var frame := Transform3D(model.global_basis.orthonormalized(), model.global_position)
		for side in grips:
			var g: Array = grips[side]
			_reach(String(side), frame * Vector3(g[0], g[1], g[2]))


## Keeps a held prop out of the torso: "front" props (carries, rifle, shield) are
## moved ahead until their back face clears the chest; "side" props (spear,
## staff) are moved out past the shoulder. The torso box is the Chest mesh's
## bounds, or a default for rigs without one.
func _clear_body() -> void:
	var chest := body.find_child("Chest", true, false) as Node3D
	var model := prop.get_node_or_null("Model") as Node3D
	if chest == null or model == null or String(prop.get_meta("clear", "front")) == "none":
		return
	if not prop.has_meta("half"):
		var box := AABB()
		var first := true
		for mi in model.find_children("*", "MeshInstance3D", true, false):
			var bb: AABB = (model.global_transform.affine_inverse() * (mi as MeshInstance3D).global_transform) * (mi as MeshInstance3D).get_aabb()
			box = bb if first else box.merge(bb)
			first = false
		prop.set_meta("half", box.size * model.scale * 0.5)
	if not chest.has_meta("torso"):
		var t := AABB(Vector3(-0.2, -0.05, -0.15), Vector3(0.4, 0.5, 0.3))
		if chest is MeshInstance3D:
			t = (chest as MeshInstance3D).get_aabb()
		chest.set_meta("torso", t)
	var torso: AABB = chest.get_meta("torso")
	var half: Vector3 = prop.get_meta("half")
	var to_chest := chest.global_transform.affine_inverse()
	var p := to_chest * prop.global_position
	var sc := chest.global_basis.get_scale()
	var margin := 0.03
	var push := Vector3.ZERO
	if String(prop.get_meta("clear", "front")) == "side":
		var r := maxf(half.x, half.z) / sc.x
		var edge := torso.end.x if p.x >= torso.get_center().x else torso.position.x
		var need := edge + signf(p.x - torso.get_center().x) * (r + margin / sc.x)
		if absf(p.x - torso.get_center().x) < absf(need - torso.get_center().x):
			push.x = need - p.x
	else:
		var front := torso.position.z  # forward is -Z
		var back_face := p.z + half.z / sc.z
		var need := front - margin / sc.z
		if back_face > need:
			push.z = need - back_face
	if push != Vector3.ZERO:
		prop.global_position = chest.global_transform * (p + push)


## Two-bone IK: bends one arm (Arm_<side> shoulder, Hand_<side> elbow) so its
## fist lands on target (world), keeping the clip's elbow direction as the pole.
func _reach(side: String, target: Vector3) -> void:
	var arm := body.find_child("Arm_" + side, true, false) as Node3D
	var fore := body.find_child("Hand_" + side, true, false) as Node3D
	if arm == null or fore == null:
		return
	var sh := arm.global_position
	var el := fore.global_position
	var fist := fore.global_transform * Vector3(0, -0.25, 0)
	var l1 := sh.distance_to(el)
	var l2 := el.distance_to(fist)
	var to := target - sh
	var d := clampf(to.length(), absf(l1 - l2) + 0.001, l1 + l2 - 0.001)
	if to.length() < 0.001:
		return
	var dir := to.normalized()
	var pole := (el - sh) - dir * (el - sh).dot(dir)
	if pole.length() < 0.001:
		pole = -global_transform.basis.z
	pole = pole.normalized()
	var a := (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
	var h := sqrt(maxf(0.0, l1 * l1 - a * a))
	var el2 := sh + dir * a + pole * h
	var q1 := Quaternion((el - sh).normalized(), (el2 - sh).normalized())
	arm.global_basis = Basis(q1) * arm.global_basis
	fist = fore.global_transform * Vector3(0, -0.25, 0)
	var e := fore.global_position
	var want := sh + dir * d
	if (fist - e).length() > 0.001 and (want - e).length() > 0.001:
		var q2 := Quaternion((fist - e).normalized(), (want - e).normalized())
		fore.global_basis = Basis(q2) * fore.global_basis


## The modelled prop, placed where the spec says; simple shapes if there is no model.
static func _model_prop(kind: String, p: Dictionary) -> Node3D:
	if _models == null and ResourceLoader.exists(PROP_MODELS):
		_models = (load(PROP_MODELS) as PackedScene).instantiate()
	var src: Node3D = _models.find_child(kind, true, false) as Node3D if _models else null
	if src == null:
		return _make_prop(p)
	var root := Node3D.new()
	root.name = "HeldProp"
	root.position = Vector3(p.at[0], p.at[1], p.at[2])
	if p.has("rot"):
		root.rotation_degrees = Vector3(p.rot[0], p.rot[1], p.rot[2])
	var m := src.duplicate() as Node3D
	m.transform = Transform3D.IDENTITY
	m.scale = Vector3.ONE * float(p.get("scale", 1.0))
	root.add_child(m)
	return root


## A prop from simple shapes: {shape: box|cylinder|sphere, size [x,y,z], color,
## at [x,y,z] on the chest, optional fill (a second colour heaped on top)}.
static func _make_prop(p: Dictionary) -> Node3D:
	var root := Node3D.new()
	root.name = "Prop"
	var sz := Vector3(p.size[0], p.size[1], p.size[2])
	root.position = Vector3(p.at[0], p.at[1], p.at[2])
	if p.has("rot"):
		root.rotation_degrees = Vector3(p.rot[0], p.rot[1], p.rot[2])
	var m := MeshInstance3D.new()
	match String(p.shape):
		"cylinder":
			var c := CylinderMesh.new()
			c.top_radius = sz.x
			c.bottom_radius = sz.x * 0.8
			c.height = sz.y
			m.mesh = c
		"sphere":
			var s := SphereMesh.new()
			s.radius = 0.5
			s.height = 1.0
			m.mesh = s
			m.scale = sz
		_:
			var b := BoxMesh.new()
			b.size = sz
			m.mesh = b
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(String(p.color))
	mat.roughness = 0.85
	m.material_override = mat
	root.add_child(m)
	if p.has("fill"):
		var f := MeshInstance3D.new()
		var s2 := SphereMesh.new()
		s2.radius = 0.5
		s2.height = 1.0
		f.mesh = s2
		f.scale = Vector3(sz.x * 1.6 if p.shape == "cylinder" else sz.x * 0.85, 0.12, sz.z * 1.6 if p.shape == "cylinder" else sz.z * 0.85)
		f.position.y = sz.y * 0.5
		var fm := StandardMaterial3D.new()
		fm.albedo_color = Color(String(p.fill))
		f.material_override = fm
		root.add_child(f)
	return root
