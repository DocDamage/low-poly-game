class_name ClipLibrary
extends RefCounted
## The shared humanoid clips (data/animation/humanoid_clips.json, written by
## tools/animation/build_humanoid_clips.py) as one Godot AnimationLibrary.
## Tracks address the standard jointed rig every person in the game uses:
##   Hips/Chest/Head, Hips/Chest/Arm_L/Hand_L, Hips/Chest/Arm_R/Hand_R,
##   Hips/Thigh_L/Calf_L, Hips/Thigh_R/Calf_R  (paths relative to the rig root).

const SOURCE := "res://data/animation/humanoid_clips.json"
const IMPORTED := "res://data/animation/imported_clips.json"
const SWAPS := "res://data/animation/clip_swaps.json"
const PATHS := {
	"Hips": "Hips", "Chest": "Hips/Chest", "Head": "Hips/Chest/Head",
	"Arm_L": "Hips/Chest/Arm_L", "Hand_L": "Hips/Chest/Arm_L/Hand_L",
	"Arm_R": "Hips/Chest/Arm_R", "Hand_R": "Hips/Chest/Arm_R/Hand_R",
	"Thigh_L": "Hips/Thigh_L", "Calf_L": "Hips/Thigh_L/Calf_L",
	"Thigh_R": "Hips/Thigh_R", "Calf_R": "Hips/Thigh_R/Calf_R",
}

static var _library: AnimationLibrary
static var _meta: Dictionary = {}
static var _rest: Dictionary = {}


## The library, built once from the JSON and shared by every AnimationPlayer.
static func library() -> AnimationLibrary:
	if _library:
		return _library
	var doc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SOURCE))
	_meta = doc.get("meta", {})
	for j in doc.rest:
		var r: Array = doc.rest[j]
		_rest[j] = Quaternion.from_euler(Vector3(r[0], r[1], r[2]))
	_library = AnimationLibrary.new()
	for clip_name in doc.clips:
		_library.add_animation(StringName(clip_name), _build(doc.clips[clip_name]))
	# clips retargeted from licensed FBX animations (tools/animation/import_fbx_clips.gd)
	if FileAccess.file_exists(IMPORTED):
		var extra: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(IMPORTED))
		_meta.merge(extra.get("meta", {}), true)
		for clip_name in extra.get("clips", {}):
			if not _library.has_animation(StringName(clip_name)):
				_library.add_animation(StringName(clip_name), _build(extra.clips[clip_name]))
		# imported motion played under a hand-made clip's name (data/animation/clip_swaps.json)
		if FileAccess.file_exists(SWAPS):
			var swaps: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SWAPS)).get("swaps", {})
			for clip_name in swaps:
				var src := String(swaps[clip_name])
				if extra.clips.has(src):
					var c: Dictionary = extra.clips[src].duplicate()
					if doc.clips.has(clip_name):
						c.loop = bool(doc.clips.get(clip_name, {}).get("loop", c.loop))
					if _library.has_animation(StringName(clip_name)):
						_library.remove_animation(StringName(clip_name))
					_library.add_animation(StringName(clip_name), _build(c))
	return _library


## Layer, stance and base action of a clip ("action", "sit", "Play_Guitar").
static func info(clip: String) -> Dictionary:
	library()
	return _meta.get(clip, {})


## Standing rest rotation of a joint, used where a clip leaves the joint unkeyed.
static func rest(joint: String) -> Quaternion:
	library()
	return _rest.get(joint, Quaternion.IDENTITY)


static func names() -> PackedStringArray:
	return library().get_animation_list()


static func _build(c: Dictionary) -> Animation:
	var anim := Animation.new()
	anim.length = float(c.length)
	anim.loop_mode = Animation.LOOP_LINEAR if c.loop else Animation.LOOP_NONE
	for joint in c.rot:
		var t := anim.add_track(Animation.TYPE_ROTATION_3D)
		anim.track_set_path(t, NodePath(PATHS[joint]))
		anim.track_set_interpolation_type(t, Animation.INTERPOLATION_CUBIC if c.loop else Animation.INTERPOLATION_LINEAR)
		for k in c.rot[joint]:
			anim.rotation_track_insert_key(t, float(k[0]), Quaternion.from_euler(Vector3(k[1], k[2], k[3])))
	var p := anim.add_track(Animation.TYPE_POSITION_3D)
	anim.track_set_path(p, NodePath("Hips"))
	for k in c.hips:
		anim.position_track_insert_key(p, float(k[0]), Vector3(0.0, float(k[1]), float(k[2])))
	return anim
