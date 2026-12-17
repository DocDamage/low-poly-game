extends Node3D
## Effekseer burst router (plan A7). One per active zone, owned by that zone.
## emit_at returns false whenever the caller's native particles should run,
## so the game is unchanged when the extension or effect files are absent.
## Non-looping effects only; looping weather is managed elsewhere.

const CAP := 32
const SPACING_MS := 120
const FORGET_MS := 1500

var effects := {}
var living: Array[Node3D] = []
var last := {}
var enabled := true

static func available() -> bool:
	return ClassDB.class_exists("EffekseerEmitter3D")

func register(id: String, effect_path: String) -> bool:
	if not available() or not ResourceLoader.exists(effect_path):
		return false
	var effect := load(effect_path)
	if effect == null or not effect.is_class("EffekseerEffect"):
		return false
	effects[id] = effect
	return true

func has_effect(id: String) -> bool:
	return effects.has(id)

## true = handled (played, or intentionally culled/throttled); false = run native.
func emit_at(id: String, point: Vector3, max_range := 90.0) -> bool:
	if not enabled or not effects.has(id) or not is_inside_tree():
		return false
	var camera := get_viewport().get_camera_3d()
	if camera and camera.global_position.distance_to(point) > max_range:
		return true
	var now := Time.get_ticks_msec()
	var key := "%s:%s" % [id, Vector3i((point / 4.0).floor())]
	if now - int(last.get(key, -10000)) < SPACING_MS:
		return true
	for k in last.keys():
		if now - int(last[k]) > FORGET_MS:
			last.erase(k)
	living = living.filter(func(e): return is_instance_valid(e) and not e.is_queued_for_deletion())
	if living.size() >= CAP:
		return true
	var emitter := ClassDB.instantiate("EffekseerEmitter3D") as Node3D
	if emitter == null:
		return false
	emitter.set("effect", effects[id])
	emitter.set("autoplay", false)
	emitter.set("autofree", true)
	add_child(emitter)
	emitter.global_position = point
	emitter.call("play")
	living.append(emitter)
	last[key] = now
	return true

func stop_all() -> void:
	for e in living:
		if is_instance_valid(e):
			e.queue_free()
	living.clear()
	last.clear()
