class_name Weapon
extends RefCounted
## Sword props held in a fighter's fists, and the energy wave projectile.
## A blade grows out of the fist along the forearm's forward axis (-Z of the
## elbow joint), so a level forearm holds it upright. Built from primitive
## meshes in the game's flat low-poly look; no imported assets.
## Design: docs/player-character-combat-decisions.md (Combat, swords).

const FIST := Vector3(0, -0.25, -0.02)
const STEEL := Color("d9dde3")
const GRIP := Color("2a1d17")
const GUARD := Color("b08a3c")
const WAVE := Color("8fe8ff")


## Puts the blades for kind ("katana", "dual" or "") in the body's fists, removing old ones.
static func equip(joints: Dictionary, kind: String) -> void:
	for side in ["Hand_R", "Hand_L"]:
		var hand: Node3D = joints[side]
		var old := hand.get_node_or_null("Blade")
		if old:
			hand.remove_child(old)
			old.queue_free()
	match kind:
		"katana":
			(joints.Hand_R as Node3D).add_child(blade(0.95))
		"dual":
			(joints.Hand_R as Node3D).add_child(blade(0.7))
			(joints.Hand_L as Node3D).add_child(blade(0.7))


## Puts an improvised weapon (any model a townsperson carries) in the right
## fist: its longest side runs along the forearm's forward axis, one end in
## the fist, the way blade() holds a sword. The copy is named "Blade" so the
## rest of combat treats it as a held weapon. Returns its length in metres.
static func mount(joints: Dictionary, model: Node3D) -> float:
	equip(joints, "")
	var hand: Node3D = joints.Hand_R
	var copy := model.duplicate() as Node3D
	copy.visible = true
	var box := AABB()
	var first := true
	for mi in ([copy] if copy is MeshInstance3D else []) + copy.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		var bb: AABB = (Transform3D.IDENTITY if m == copy else _to_root(copy, m)) * m.get_aabb()
		box = bb if first else box.merge(bb)
		first = false
	copy.transform = Transform3D.IDENTITY
	var size := box.size * model.scale
	var axis := 0 if size.x >= size.y and size.x >= size.z else (1 if size.y >= size.z else 2)
	# turn the long axis onto -Z, then slide so its near end sits in the fist
	var b := Basis.IDENTITY
	match axis:
		0: b = Basis(Vector3.UP, PI / 2)
		1: b = Basis(Vector3.RIGHT, -PI / 2)
	copy.basis = b.scaled(model.scale)
	var root := Node3D.new()
	root.name = "Blade"
	root.position = FIST
	root.add_child(copy)
	var lo := b * (box.position * model.scale)
	var hi := b * (box.end * model.scale)
	var near_end := maxf(lo.z, hi.z)
	var grip := 0.12 * minf(1.0, size[axis])  # hold a little way up the handle
	var centre := (lo + hi) * 0.5
	copy.position = Vector3(-centre.x, -centre.y, -(near_end - grip))
	hand.add_child(root)
	return size[axis]


static func _to_root(root: Node3D, n: Node3D) -> Transform3D:
	var t := Transform3D.IDENTITY
	var cur: Node = n
	while cur != root and cur != null:
		t = (cur as Node3D).transform * t
		cur = cur.get_parent()
	return t


## True when the joint holds a blade.
static func holding(joint: Node3D) -> bool:
	return joint.get_node_or_null("Blade") != null


## One sword of the given blade length (metres), handle in the fist.
static func blade(length: float) -> Node3D:
	var root := Node3D.new()
	root.name = "Blade"
	root.position = FIST
	root.add_child(_box(Vector3(0.035, 0.035, 0.24), Vector3(0, 0, 0.02), GRIP))           # handle through the fist
	root.add_child(_box(Vector3(0.09, 0.02, 0.07), Vector3(0, 0, -0.11), GUARD))           # tsuba
	var steel := _box(Vector3(0.018, 0.05, length), Vector3(0, 0, -0.12 - length * 0.5), STEEL)
	(steel.material_override as StandardMaterial3D).metallic = 0.6
	(steel.material_override as StandardMaterial3D).roughness = 0.25
	root.add_child(steel)
	return root


## The energy wave: a glowing crescent standing on edge, facing along its travel.
static func wave(width: float) -> Node3D:
	var root := Node3D.new()
	root.name = "EnergyWave"
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(WAVE, 0.8)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.emission_enabled = true
	mat.emission = WAVE
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var segs := 7
	for i in segs:
		var u := (float(i) / (segs - 1)) * 2.0 - 1.0          # -1..1 across the crescent
		var m := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(width / segs * 1.15, 0.22 * (1.0 - u * u * 0.6), 0.12)
		m.mesh = b
		m.material_override = mat
		m.position = Vector3(u * width * 0.5, 1.0 + 0.25 * (1.0 - u * u), -0.25 * u * u)
		m.rotation.z = -u * 0.5
		root.add_child(m)
	var light := OmniLight3D.new()
	light.light_color = WAVE
	light.light_energy = 2.0
	light.omni_range = 3.5
	light.position = Vector3(0, 1.1, 0)
	root.add_child(light)
	return root


static func _box(size: Vector3, at: Vector3, color: Color) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	m.mesh = b
	m.position = at
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	m.material_override = mat
	return m
