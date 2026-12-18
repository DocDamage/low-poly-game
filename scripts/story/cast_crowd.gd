## Puts every animated cast kit person (data/cast/kits, CastActor) into Story
## mode at the spot data/story/cast_venues.json gives their kit, standing in
## rings and acting out their role's repertoire. Only people near the camera
## animate; far ones are hidden, so the whole cast costs little.
class_name CastCrowd
extends Node3D

const VENUES := "res://data/story/cast_venues.json"

var people: Array[CastActor] = []
var _cfg: Dictionary = {}
var _grounded := false


## Spawns everyone. Returns how many people were placed.
func build() -> int:
	_cfg = JSON.parse_string(FileAccess.get_file_as_string(VENUES))
	var spacing := float(_cfg.get("spacing_m", 1.6))
	var roster: Dictionary = CastActor.roles().people
	for kit in _cfg.kits:
		if not roster.has(kit):
			continue
		var a: Array = _cfg.kits[kit].at
		var centre := Vector3(a[0], a[1], a[2])
		var names: Array = roster[kit].keys()
		names.sort()
		for i in names.size():
			var p := CastActor.spawn(String(kit), String(names[i]), i)
			if p == null:
				continue
			# rings of 8, 12, 16... around the spot, facing outwards a little off the centre
			var ring := 0
			var left := i
			while left >= 8 + ring * 4:
				left -= 8 + ring * 4
				ring += 1
			var count := 8 + ring * 4
			var ang := TAU * float(left) / float(count) + ring * 0.3
			var r := spacing * (1.5 + ring)
			add_child(p)
			p.position = centre + Vector3(cos(ang) * r, 0, sin(ang) * r)
			p.rotation.y = -ang + PI * 0.5 + 0.6
			p.set_meta("centre", centre)
			people.append(p)
	return people.size()


## Drops everyone onto the ground below them, once physics has the world.
func ground() -> void:
	var space := get_world_3d().direct_space_state
	for p in people:
		var from := p.global_position + Vector3.UP * 60.0
		var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 160.0)
		var hit := space.intersect_ray(q)
		if hit:
			p.global_position.y = hit.position.y
	_grounded = true


func _physics_process(_dt: float) -> void:
	if not _grounded and not people.is_empty():
		ground()


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var at := cam.global_position
	var active := float(_cfg.get("active_m", 70.0))
	var shown := float(_cfg.get("visible_m", 140.0))
	for p in people:
		var d := p.global_position.distance_to(at)
		p.visible = d < shown
		p.process_mode = Node.PROCESS_MODE_INHERIT if d < active else Node.PROCESS_MODE_DISABLED
