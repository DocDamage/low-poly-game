extends SceneTree
## Retargets skeletal animations from FBX/GLB files (Mixamo, UE5 Mannequin and
## similar humanoid skeletons) onto the game's 11-joint body and writes them as
## clips the ClipLibrary merges in (data/animation/imported_clips.json).
##
##   godot --headless --path . --script tools/animation/import_fbx_clips.gd -- \
##       --src "<folder or file>" [--src ...] [--top "<folder, no subfolders>"] [--prefix Mx_] [--only text] [--out res://data/animation/imported_clips.json]
##
## Method: the torso (hips, chest, head) copies each source bone's rotation away
## from its rest pose. Limbs are aimed: each upper limb points along the source
## shoulder->elbow (hip->knee) line and turns so its hinge matches the plane the
## source limb bends in; the forearm/shin then bends about that hinge. Facing is
## detected from the source shoulders, so +Z and -Z facing skeletons both work.
## Hip height is scaled by the ratio of hip heights. Root travel is stripped
## (the game moves bodies itself) and recorded in meta as root_motion_m.
## The source files are licensed to the owner (Mixamo, Fab). Nothing is copied
## into the project except the sampled joint rotations.

const FPS := 20.0
const HIP := 0.798
const BONES := {
	"Hips": ["hips", "pelvis"],
	"Chest": ["spine2", "spine_05", "spine_04", "spine_03", "spine1"],
	"Head": ["head"],
	"Arm_L": ["leftarm", "upperarm_l"], "Hand_L": ["leftforearm", "lowerarm_l"], "Wrist_L": ["lefthand", "hand_l"],
	"Arm_R": ["rightarm", "upperarm_r"], "Hand_R": ["rightforearm", "lowerarm_r"], "Wrist_R": ["righthand", "hand_r"],
	"Thigh_L": ["leftupleg", "thigh_l"], "Calf_L": ["leftleg", "calf_l"], "Foot_L": ["leftfoot", "foot_l"],
	"Thigh_R": ["rightupleg", "thigh_r"], "Calf_R": ["rightleg", "calf_r"], "Foot_R": ["rightfoot", "foot_r"],
}
const LOOPS := ["idle", "walk", "run", "loop", "swimming", "floating", "flying", "paddling", "sneak", "hang", "wobbling", "jog", "strafe", "shimmy"]

var rest_q := {}            # our joints' rest rotations (from the clip library)
var out_path := "res://data/animation/imported_clips.json"


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var srcs: Array = []
	var prefix := "Mx_"
	var only := ""
	var args := OS.get_cmdline_user_args()
	var i := 0
	while i < args.size():
		match args[i]:
			"--src": srcs.append(args[i + 1]); i += 1
			"--top": srcs.append("top:" + args[i + 1]); i += 1
			"--prefix": prefix = args[i + 1]; i += 1
			"--only": only = args[i + 1].to_lower(); i += 1
			"--out": out_path = args[i + 1]; i += 1
		i += 1
	var base: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/animation/humanoid_clips.json"))
	for j in base.rest:
		var r: Array = base.rest[j]
		rest_q[j] = Quaternion.from_euler(Vector3(r[0], r[1], r[2]))
	var doc := {"notes": ["Clips retargeted from licensed FBX/GLB animations (Mixamo, Fab) by tools/animation/import_fbx_clips.gd. Same format as humanoid_clips.json; ClipLibrary merges both."], "clips": {}, "meta": {}}
	if FileAccess.file_exists(out_path):
		doc = JSON.parse_string(FileAccess.get_file_as_string(out_path))
	var files: Array = []
	for s in srcs:
		_collect(String(s), files)
	var ok := 0
	var failed: Array = []
	for f in files:
		if only != "" and not String(f).get_file().to_lower().contains(only):
			continue
		var made := _import(String(f), prefix, doc)
		if made > 0:
			ok += made
		else:
			failed.append(String(f).get_file())
	var fa := FileAccess.open(out_path, FileAccess.WRITE)
	fa.store_string(JSON.stringify(doc))
	fa.close()
	print("imported %d clips (%d in file); skipped %d: %s" % [ok, doc.clips.size(), failed.size(), ", ".join(failed.slice(0, 20))])
	quit()


## Adds animation files under path (a "top:" prefix: only the folder itself, no subfolders).
func _collect(path: String, into: Array) -> void:
	var deep := not path.begins_with("top:")
	path = path.trim_prefix("top:")
	if FileAccess.file_exists(path):
		into.append(path)
		return
	var d := DirAccess.open(path)
	if d == null:
		return
	for f in d.get_files():
		if f.get_extension().to_lower() in ["fbx", "glb", "gltf"]:
			into.append(path.path_join(f))
	if deep:
		for sub in d.get_directories():
			_collect(path.path_join(sub), into)


func clip_name(prefix: String, file: String, anim: String, count: int) -> String:
	var n := file.get_basename()
	if count > 1 and not anim.to_lower().contains("mixamo.com"):
		n += "_" + anim
	n = n.replace("_ue5", "").replace(" - ", "_").replace(",", "")
	var out := ""
	for ch in n:
		out += ch if (ch >= "a" and ch <= "z") or (ch >= "A" and ch <= "Z") or (ch >= "0" and ch <= "9") else "_"
	while out.contains("__"):
		out = out.replace("__", "_")
	return prefix + out.strip_edges().trim_suffix("_").trim_prefix("_")


func _import(path: String, prefix: String, doc: Dictionary) -> int:
	var state
	var gen: Node
	if path.get_extension().to_lower() == "fbx":
		var fd := FBXDocument.new()
		state = FBXState.new()
		if fd.append_from_file(path, state) != OK:
			return 0
		gen = fd.generate_scene(state)
	else:
		var gd := GLTFDocument.new()
		state = GLTFState.new()
		if gd.append_from_file(path, state) != OK:
			return 0
		gen = gd.generate_scene(state)
	if gen == null:
		return 0
	root.add_child(gen)
	var skel: Skeleton3D = _find(gen, "Skeleton3D")
	var player: AnimationPlayer = _find(gen, "AnimationPlayer")
	var made := 0
	if skel and player:
		var map := {}
		for j in BONES:
			map[j] = _bone(skel, BONES[j])
		if not -1 in map.values():
			_frame = _upright(skel, map)
			var anims := player.get_animation_list()
			for a in anims:
				var name := clip_name(prefix, path.get_file(), String(a), anims.size())
				var c := _sample(skel, player, String(a), map, path.get_file())
				if not c.is_empty():
					doc.clips[name] = c.clip
					doc.meta[name] = c.meta
					made += 1
	gen.queue_free()
	return made


## The skeleton's frame in the world. Some exports (Human Animations/exported-model.fbx)
## hang an already Y-up skeleton under a mesh node rotated for Z-up: then the parent
## rotation would lay the body on its side, so only the scale is kept.
var _frame := Transform3D.IDENTITY
func _upright(skel: Skeleton3D, map: Dictionary) -> Transform3D:
	var hips: int = map.Hips
	var head: int = map.Head
	var g := skel.global_transform
	var up_world := (g.basis * (skel.get_bone_global_rest(head).origin - skel.get_bone_global_rest(hips).origin)).normalized()
	var up_local := (skel.get_bone_global_rest(head).origin - skel.get_bone_global_rest(hips).origin).normalized()
	if up_world.y < 0.7 and up_local.y > 0.7:
		var sc := g.basis.get_scale()
		return Transform3D(Basis.from_scale(sc), g.origin)
	return g


func _find(n: Node, cls: String) -> Node:
	if n.is_class(cls):
		return n
	for c in n.get_children():
		var f := _find(c, cls)
		if f:
			return f
	return null


func _bone(skel: Skeleton3D, names: Array) -> int:
	for want in names:
		for b in skel.get_bone_count():
			var n := skel.get_bone_name(b).to_lower()
			if n.contains(":"):
				n = n.get_slice(":", 1)
			for pre in ["mixamorig_", "mixamorig1_", "mixamorig"]:
				n = n.trim_prefix(pre)
			if n == want:
				return b
	return -1


## World transform of bone b in the current pose (rest = true: the rest pose).
func _world(skel: Skeleton3D, b: int, rest := false) -> Transform3D:
	return _frame * (skel.get_bone_global_rest(b) if rest else skel.get_bone_global_pose(b))


func _sample(skel: Skeleton3D, player: AnimationPlayer, anim: String, map: Dictionary, file: String) -> Dictionary:
	var a := player.get_animation(anim)
	if a == null or a.length < 0.05:
		return {}
	# facing: character right = right shoulder - left shoulder; forward = up x right; turn it to -Z
	var right := _world(skel, map.Arm_R, true).origin - _world(skel, map.Arm_L, true).origin
	right.y = 0.0
	var fwd := Vector3.UP.cross(right.normalized())
	var turn := Basis(Vector3.UP, PI - atan2(fwd.x, fwd.z))
	var rest_hip := _world(skel, map.Hips, true).origin
	var foot_y := minf(_world(skel, map.Foot_L, true).origin.y, _world(skel, map.Foot_R, true).origin.y)
	var hip_h := maxf(0.00001, rest_hip.y - foot_y)   # rigs come in metres or centimetres x 0.01: no larger floor
	var rest_w := {}
	for j in ["Hips", "Chest", "Head"]:
		rest_w[j] = turn * _world(skel, map[j], true).basis.orthonormalized()
	var n := maxi(2, int(ceil(a.length * FPS)) + 1)
	var keys := {}
	for j in rest_q:
		keys[j] = []
	var hips := []
	var loop := false
	for w in LOOPS:
		if file.to_lower().contains(w) or anim.to_lower().contains(w):
			loop = true
	player.play(anim)
	# Units differ between rigs (metres, centimetres, rest and animation at different
	# scales), so measure in the animation itself: leg length from the first frame,
	# and the ground as the lowest the feet reach in the whole clip.
	var leg_rest := _leg(skel, map, true)
	var lowest := INF
	for f in n:
		player.seek(minf(a.length, f / FPS), true)
		lowest = minf(lowest, minf((turn * _world(skel, map.Foot_L).origin).y, (turn * _world(skel, map.Foot_R).origin).y))
	player.seek(0.0, true)
	var scale := _leg(skel, map, false) / maxf(0.0000001, leg_rest)
	hip_h = maxf(0.0000001, hip_h * scale)
	foot_y = lowest
	var start := Vector3.ZERO
	var end := Vector3.ZERO
	var hinge_prev := {}
	for f in n:
		var t := minf(a.length, f / FPS)
		player.seek(t, true)
		var g := {}          # our joints' world bases this frame
		for j in ["Hips", "Chest", "Head"]:
			var cur: Basis = turn * _world(skel, map[j]).basis.orthonormalized()
			var delta: Basis = cur * (rest_w[j] as Basis).inverse()
			g[j] = delta * _rest_world(j)
		for side in ["L", "R"]:
			_limb(skel, map, turn, g, "Arm_" + side, "Hand_" + side, "Wrist_" + side, "Chest", false, hinge_prev)
			_limb(skel, map, turn, g, "Thigh_" + side, "Calf_" + side, "Foot_" + side, "Hips", true, hinge_prev)
		var parent := {"Hips": Basis(), "Chest": g.Hips, "Head": g.Chest, "Arm_L": g.Chest, "Arm_R": g.Chest, "Hand_L": g.Arm_L, "Hand_R": g.Arm_R,
			"Thigh_L": g.Hips, "Thigh_R": g.Hips, "Calf_L": g.Thigh_L, "Calf_R": g.Thigh_R}
		for j in rest_q:
			var local: Basis = (parent[j] as Basis).inverse() * (g[j] as Basis)
			var e := local.orthonormalized().get_rotation_quaternion().get_euler()
			keys[j].append([snappedf(t, 0.001), snappedf(e.x, 0.0001), snappedf(e.y, 0.0001), snappedf(e.z, 0.0001)])
		var hp := turn * _world(skel, map.Hips).origin
		if f == 0:
			start = hp
		end = hp
		# height the retargeted legs reach down from the hips (stance leg on the ground)
		var reach := 0.0
		for side in ["L", "R"]:
			reach = maxf(reach, 0.5 * (g["Thigh_" + side] as Basis).y.y + 0.5 * (g["Calf_" + side] as Basis).y.y)
		hips.append([snappedf(t, 0.001), snappedf((hp.y - foot_y) / hip_h * HIP, 0.0001), 0.0, snappedf(reach * HIP, 0.0001)])
	# hip height from translation, unless the rig's translation units are unusable
	var bad := 0
	for k in hips:
		if float(k[1]) < -0.15 or float(k[1]) > 2.6:
			bad += 1
	var by_legs := bad > hips.size() / 4
	for k in hips:
		if by_legs:
			k[1] = k[3]
		k.resize(3)
	var travel := end - start
	return {"clip": {"length": snappedf(a.length, 0.001), "loop": loop, "rot": keys, "hips": hips},
		"meta": {"layer": "imported", "source": file, "anim": anim, "root_motion_m": [0.0, 0.0] if by_legs else [snappedf(travel.x / hip_h * HIP, 0.01), snappedf(travel.z / hip_h * HIP, 0.01)],
			"hip_height": "legs" if by_legs else "translation"}}


## Thigh plus shin length of the source skeleton (rest or current pose).
func _leg(skel: Skeleton3D, map: Dictionary, rest: bool) -> float:
	return _world(skel, map.Thigh_L, rest).origin.distance_to(_world(skel, map.Calf_L, rest).origin) \
		+ _world(skel, map.Calf_L, rest).origin.distance_to(_world(skel, map.Foot_L, rest).origin)


## Our joint's world basis in the standing rest pose (rest rotations chained).
func _rest_world(j: String) -> Basis:
	var chain := {"Hips": ["Hips"], "Chest": ["Hips", "Chest"], "Head": ["Hips", "Chest", "Head"],
		"Arm_L": ["Hips", "Chest", "Arm_L"], "Arm_R": ["Hips", "Chest", "Arm_R"],
		"Thigh_L": ["Hips", "Thigh_L"], "Thigh_R": ["Hips", "Thigh_R"]}
	var b := Basis()
	for k in chain[j]:
		b = b * Basis(rest_q[k])
	return b


## Aims an upper limb and its lower limb. Our limbs hang along local -Y; an
## elbow bends forward about +X, a knee backward about -X.
func _limb(skel: Skeleton3D, map: Dictionary, turn: Basis, g: Dictionary, upper: String, lower: String, end: String, parent: String, leg: bool, prev: Dictionary) -> void:
	var p0: Vector3 = turn * _world(skel, map[upper]).origin
	var p1: Vector3 = turn * _world(skel, map[lower]).origin
	var p2: Vector3 = turn * _world(skel, map[end]).origin
	var a := (p1 - p0).normalized()
	var b := (p2 - p1).normalized()
	var bend := a.cross(b)
	if leg:
		bend = -bend
	# default hinge: the parent's X carried along with the limb's swing
	var pb: Basis = g[parent]
	var hinge_default := (pb.x - a * a.dot(pb.x)).normalized()
	var hinge: Vector3 = prev.get(upper, hinge_default)
	var s := bend.length()
	if s > 0.05:
		hinge = hinge.lerp(bend.normalized(), clampf((s - 0.05) / 0.25, 0.0, 1.0))
	else:
		hinge = hinge.lerp(hinge_default, 0.1)
	hinge = (hinge - a * a.dot(hinge)).normalized()
	prev[upper] = hinge
	var y := -a
	var x := hinge
	g[upper] = Basis(x, y, x.cross(y)).orthonormalized()
	var y2 := -b
	var x2 := (hinge - b * b.dot(hinge)).normalized()
	g[lower] = Basis(x2, y2, x2.cross(y2)).orthonormalized()
