extends SceneTree
## Cuts imported clips (data/animation/imported_clips.json) into combat moves:
## trims the idle lead-in and the long settle at the end, optionally speeds the
## move up, and measures where the blow lands (the moment the striking hand,
## foot or blade reaches furthest forward), so data/combat/combat_styles.json
## can use the clip with an honest hit_at.
##
##   godot --headless --path . --script tools/animation/cut_combat_clips.gd
##
## Reads data/combat/imported_moves.json: {"cuts": {"New_Name": {"src": clip,
## "speed": 1.0, "limb": optional striking joint, "from"/"to": optional seconds, "keep_end": false}}}.
## Writes the cut clips into imported_clips.json (layer "combat", meta cut_from)
## and prints, for each, length and hit_at (0..1) plus the striking limb.

const SPEC := "res://data/combat/imported_moves.json"
const CLIPS := "res://data/animation/imported_clips.json"
const STEP := 1.0 / 30.0
const ENDS := ["Hand_R", "Hand_L", "Calf_R", "Calf_L"]


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var spec: Dictionary = _read(SPEC)
	var doc: Dictionary = _read(CLIPS)
	if spec.is_empty() or doc.is_empty():
		quit(1)
		return
	var R = load("res://scripts/world/resident.gd")
	var body: Node3D = R.new()
	root.add_child(body)
	body.build(37, false, R.HARBOR.duplicate())
	var motion := PlayerMotion.of(body)
	var report := {}
	for name in spec.cuts:
		var c: Dictionary = spec.cuts[name]
		var src: Dictionary = doc.clips.get(String(c.src), {})
		if src.is_empty():
			print("missing source ", c.src)
			continue
		var length := float(src.length)
		# sample the source: pose change from the first frame and each extremity's reach
		var frames: Array = []
		var t := 0.0
		motion.play(String(c.src), 0.0, 1.0, true)
		motion._advance(0.0)
		var first := _pose(motion)
		var last := {}
		while t <= length + 0.0001:
			var p := _pose(motion)
			frames.append({"t": t, "move": _diff(p, first), "reach": _reach(body, motion)})
			last = p
			motion._advance(STEP)
			t += STEP
		for f in frames:
			f["settle"] = 0.0
		# trim: start just before the pose leaves the opening stance; end after the peak once it settles
		var a := float(c.get("from", -1.0))
		var b := float(c.get("to", -1.0))
		if a < 0.0:
			a = 0.0
			for f in frames:
				if float(f.move) > 0.12:
					a = maxf(0.0, float(f.t) - 0.12)
					break
		var peak := {"t": a, "v": -9.0, "limb": ""}
		for f in frames:
			if float(f.t) < a or (b > 0.0 and float(f.t) > b):
				continue
			for limb in ([String(c.limb)] if c.has("limb") else f.reach.keys()):
				if float(f.reach[limb]) > float(peak.v):
					peak = {"t": float(f.t), "v": float(f.reach[limb]), "limb": limb}
		if b < 0.0:
			b = minf(length, float(peak.t) + 0.55)
			if c.get("keep_end", false):
				b = length
		var speed := float(c.get("speed", 1.0))
		var cut := _slice(src, a, b, speed)
		cut["loop"] = c.get("loop", false)
		# "hips_y": hold the hips at one height (airborne pieces: the game lifts the body itself)
		if c.has("hips_y"):
			for k in cut.hips:
				k[1] = float(c.hips_y)
		doc.clips[name] = cut
		doc.meta[name] = {"layer": String(c.get("layer", "combat")), "cut_from": c.src, "window_s": [snappedf(a, 0.01), snappedf(b, 0.01)], "speed": speed}
		var hit := (float(peak.t) - a) / maxf(0.01, b - a)
		report[name] = {"length": float(cut.length), "hit_at": snappedf(hit, 0.01), "limb": peak.limb, "reach_m": snappedf(float(peak.v), 0.01)}
		print("%-28s len %.2f  hit_at %.2f  %s reach %.2f" % [name, float(cut.length), hit, peak.limb, float(peak.v)])
	var fa := FileAccess.open(CLIPS, FileAccess.WRITE)
	fa.store_string(JSON.stringify(doc))
	fa.close()
	var fr := FileAccess.open("res://data/combat/imported_moves_report.json", FileAccess.WRITE)
	fr.store_string(JSON.stringify(report, "  "))
	fr.close()
	quit()


func _read(path: String) -> Dictionary:
	var j := JSON.new()
	if j.parse(FileAccess.get_file_as_string(path)) != OK:
		push_error("%s: %s (line %d)" % [path, j.get_error_message(), j.get_error_line()])
		return {}
	return j.data


func _pose(m: PlayerMotion) -> Dictionary:
	var out := {}
	for j in m.joints:
		out[j] = (m.joints[j] as Node3D).quaternion
	return out


func _diff(a: Dictionary, b: Dictionary) -> float:
	var s := 0.0
	for j in a:
		s = maxf(s, (a[j] as Quaternion).angle_to(b[j]))
	return s


## How far ahead of the hips (body forward is -Z) each fist and foot is.
func _reach(body: Node3D, m: PlayerMotion) -> Dictionary:
	var hips: Vector3 = (m.joints.Hips as Node3D).global_position
	var out := {}
	for limb in ENDS:
		var j: Node3D = m.joints[limb]
		var tip := j.global_transform * Vector3(0, -0.42 if limb.begins_with("Calf") else -0.27, 0)
		# ahead of the hips counts fully, out to the side half (hooks, roundhouses)
		out[limb] = (hips.z - tip.z) + 0.5 * absf(tip.x - hips.x)
	return out


## The part of clip c between a and b seconds, played speed times faster.
func _slice(c: Dictionary, a: float, b: float, speed: float) -> Dictionary:
	var rot := {}
	for j in c.rot:
		rot[j] = _keys(c.rot[j], a, b, speed, 4)
	return {"length": snappedf((b - a) / speed, 0.001), "loop": false, "rot": rot, "hips": _keys(c.hips, a, b, speed, 3)}


func _keys(keys: Array, a: float, b: float, speed: float, width: int) -> Array:
	var out := []
	var before: Array = keys[0]
	for k in keys:
		var t := float(k[0])
		if t < a:
			before = k
			continue
		if out.is_empty() and t > a:
			var first: Array = before.duplicate()
			first[0] = 0.0
			out.append(first)
		if t > b:
			var endk: Array = k.duplicate()
			endk[0] = snappedf((b - a) / speed, 0.001)
			out.append(endk)
			break
		var nk: Array = k.duplicate()
		nk[0] = snappedf((t - a) / speed, 0.001)
		out.append(nk)
	return out
