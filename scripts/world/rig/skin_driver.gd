class_name SkinDriver
extends Node
## Puts a skinned model (one mesh on an 11-bone Skeleton3D, as the KnightRig
## knights) on the game's jointed rig. Its body keeps plain Node3D joints named
## like the kit people's (Hips, Chest, Head, Arm_L, Hand_L, ...), standing where
## the skeleton's bones rest but with no rotation, so every humanoid clip, the
## hand IK and combat drive them exactly as they drive a kit person. Each frame,
## after those, this copies the joints' pose onto the bones.
##
## The bones rest turned (the arms and legs point their +Y down the limb), the
## joints rest square. With O the bone's rest orientation in model space and q
## the joint's local rotation, the bone's local pose is O_parent^-1 * q * O.
## Built by tools/animation/import_cast_kits.gd (kits with "skinned" sources).

## The joint root (the body holding Hips) and the skinned model's skeleton.
@export var joints_root: NodePath
@export var skeleton_path: NodePath

var _skel: Skeleton3D
var _pairs: Array = []        # [bone, joint Node3D, O (Quaternion), O_parent^-1 (Quaternion)]
var _hips_bone := -1
var _hips: Node3D


func _ready() -> void:
	process_priority = 200    # after the AnimationPlayer, the hand IK and the fighter
	_bind()


func _bind() -> void:
	_skel = get_node_or_null(skeleton_path) as Skeleton3D
	var root := get_node_or_null(joints_root) as Node3D
	_pairs.clear()
	if _skel == null or root == null:
		return
	for b in _skel.get_bone_count():
		var j := root.find_child(_skel.get_bone_name(b), true, false) as Node3D
		if j == null:
			continue
		var o := _skel.get_bone_global_rest(b).basis.orthonormalized().get_rotation_quaternion()
		var p := _skel.get_bone_parent(b)
		var po := Quaternion.IDENTITY if p < 0 else _skel.get_bone_global_rest(p).basis.orthonormalized().get_rotation_quaternion()
		_pairs.append([b, j, o, po.inverse()])
		if _skel.get_bone_parent(b) < 0:
			_hips_bone = b
			_hips = j


func _process(_dt: float) -> void:
	sync()


## Copies the joints' current pose onto the skeleton now.
func sync() -> void:
	if _skel == null:
		_bind()
		if _skel == null:
			return
	for e in _pairs:
		var j: Node3D = e[1]
		_skel.set_bone_pose_rotation(e[0], (e[3] as Quaternion) * j.quaternion * (e[2] as Quaternion))
	if _hips:
		_skel.set_bone_pose_position(_hips_bone, _hips.position)
