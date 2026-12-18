extends SceneTree
## Every imported cast-kit person plays real clips for their role:
## the shared clip library builds; each of the 280 people spawns with a known
## role; every clip in their repertoire exists, really moves their joints away
## from standing idle (except deliberate stillness), keeps them above the floor,
## and their role's work loop is a job-specific clip, not a generic one.

const JOINTS := ["Chest", "Head", "Arm_L", "Hand_L", "Arm_R", "Hand_R", "Thigh_L", "Calf_L", "Thigh_R", "Calf_R"]
const STILL := ["Idle", "Idle_Sit", "Idle_Shift", "Idle_Look", "Statue_Freeze", "Turn_L", "Turn_R"]
const GENERIC := ["Idle", "Idle_Shift", "Idle_Look", "Walk", "Talk_Calm", "Wave", "Point", "Nod"]

var failed := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		if failed < 40:
			print("FAIL ", what)


func pose_of(actor: CastActor, clip: String, t: float) -> Dictionary:
	actor.player.play(clip, 0.0)
	actor.player.seek(t, true)
	var out := {}
	for j in JOINTS:
		var n: Node3D = actor.body.find_child(j, true, false)
		out[j] = n.quaternion if n else Quaternion.IDENTITY
	out["_y"] = (actor.body.get_node("Hips") as Node3D).position.y
	return out


func diff(a: Dictionary, b: Dictionary) -> float:
	var d := 0.0
	for j in JOINTS:
		d = maxf(d, (a[j] as Quaternion).angle_to(b[j]))
	return maxf(d, absf(a._y - b._y) * 4.0)


func _init() -> void:
	var lib := ClipLibrary.library()
	check(lib.get_animation_list().size() >= 400, "library has %d clips" % lib.get_animation_list().size())
	var people: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/cast/kit_people.json")).kits
	var total := 0
	var clips_checked := 0
	var still_clips := {}
	for kit in people:
		for who in people[kit]:
			total += 1
			var a := CastActor.spawn(kit, who)
			check(a != null, "%s/%s spawns" % [kit, who])
			if a == null:
				continue
			root.add_child(a)
			check(a.role_name != "citizen" and CastActor.roles().roles.has(a.role_name), "%s/%s has a role (%s)" % [kit, who, a.role_name])
			var work: Array = a.role.work
			check(work.any(func(c): return not GENERIC.has(c)), "%s/%s work is job-specific %s" % [kit, who, work])
			var idle := pose_of(a, "Idle", 0.0)
			for clip in a.repertoire():
				if not a.player.has_animation(clip):
					check(false, "%s/%s missing clip %s" % [kit, who, clip])
					continue
				var anim := a.player.get_animation(clip)
				var moved := 0.0
				var low := 9.0
				for i in 5:
					var p := pose_of(a, clip, anim.length * i / 4.0)
					moved = maxf(moved, diff(p, idle))
					low = minf(low, p._y)
				clips_checked += 1
				if moved < 0.06 and not STILL.has(clip):
					still_clips[clip] = true
				check(low > 0.05, "%s/%s %s keeps the hips above the floor (%.2f)" % [kit, who, clip, low])
			a.free()
	for clip in still_clips:
		check(false, "%s barely moves from idle" % clip)
	var listed := 0
	for kit in CastActor.roles().people:
		listed += CastActor.roles().people[kit].size()
	check(total == listed and total >= 288, "%d kit people of %d listed" % [total, listed])
	print(("PASS" if failed == 0 else "FAIL") + " cast animation %d/%d (%d people, %d clip plays)" % [checks - failed, checks, total, clips_checked])
	quit(1 if failed else 0)
