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
	_follow_hands()
	if walking:
		return
	hold -= dt
	if hold <= 0.0:
		_next()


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
	if want == "" or not _props.props.has(want):
		return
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
		add_child(prop)
	else:
		var joint := body.find_child(String(spec_p.get("joint", "Chest")), true, false) as Node3D
		if joint == null:
			return
		prop = _model_prop(want, spec_p)
		joint.add_child(prop)
	prop.set_meta("kind", want)
	_follow_hands()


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
	if prop == null or not prop.has_meta("hold"):
		return
	var f := _fists()
	if f.is_empty():
		return
	var r: Vector3 = f[0]
	var l: Vector3 = f[1]
	var up := global_transform.basis.y.normalized()
	var at := r.lerp(l, float(prop.get_meta("along")))
	var b := global_transform.basis.orthonormalized()
	if String(prop.get_meta("hold")) == "line" and r.distance_to(l) > 0.08:
		var d := (l - r).normalized()
		b = Basis.looking_at(d, up if absf(d.dot(up)) < 0.95 else global_transform.basis.z)
	prop.global_transform = Transform3D(b, at)
	var grips: Dictionary = prop.get_meta("grips", {})
	var model := prop.get_node_or_null("Model") as Node3D
	if model:
		var frame := Transform3D(model.global_basis.orthonormalized(), model.global_position)
		for side in grips:
			var g: Array = grips[side]
			_reach(String(side), frame * Vector3(g[0], g[1], g[2]))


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
	root.name = "Prop"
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
