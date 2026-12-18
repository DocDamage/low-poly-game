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
var _rng := RandomNumberGenerator.new()
var _walk: Dictionary = {}     # CastActor -> {"to": Vector3, "rest": seconds left standing}


## Spawns everyone. Returns how many people were placed.
func build() -> int:
	_cfg = JSON.parse_string(FileAccess.get_file_as_string(VENUES))
	_rng.seed = 1928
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


func _physics_process(dt: float) -> void:
	if not _grounded and not people.is_empty():
		ground()
		return
	_wander(dt)


## Awake people stroll: stand a while doing their routine, then walk with
## their own gait to a spot within wander_m of their venue, turning away when
## a wall or anything solid is in front, keeping their feet on the ground.
func _wander(dt: float) -> void:
	var w: Dictionary = _cfg.get("wander", {})
	var radius := float(w.get("radius_m", 30.0))
	var speed := float(w.get("speed_mps", 1.15))
	var turn := float(w.get("turn_rate", 4.0))
	var rest_min := float(w.get("rest_min_s", 4.0))
	var rest_max := float(w.get("rest_max_s", 14.0))
	var space := get_world_3d().direct_space_state
	for p in people:
		if not p.can_process() or p.fighter != null:
			continue
		var st: Dictionary = _walk.get(p, {})
		if st.is_empty():
			st = {"to": Vector3.INF, "rest": _rng.randf_range(0.0, rest_max)}
			_walk[p] = st
		if st.to == Vector3.INF:
			st.rest -= dt
			if st.rest > 0.0:
				continue
			var c: Vector3 = p.get_meta("centre")
			var ang := _rng.randf() * TAU
			st.to = c + Vector3(cos(ang), 0, sin(ang)) * _rng.randf_range(radius * 0.3, radius)
			p.set_walking(true)
		var to: Vector3 = st.to - p.global_position
		to.y = 0.0
		if to.length() < 0.6:
			_stop(p, st, rest_min, rest_max)
			continue
		# face where they're going (forward is -Z)
		var want := atan2(-to.x, -to.z)
		p.rotation.y = lerp_angle(p.rotation.y, want, minf(1.0, turn * dt))
		var fwd := -p.global_basis.z
		fwd.y = 0.0
		fwd = fwd.normalized()
		var knee := p.global_position + Vector3.UP * 0.5
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(knee, knee + fwd * 1.0))
		if hit:
			_stop(p, st, rest_min, rest_max)  # something in the way: stop and choose again later
			continue
		var next := p.global_position + fwd * speed * dt
		var from := next + Vector3.UP * 1.5
		var down := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 4.0))
		if down:
			next.y = down.position.y
		p.global_position = next


func _stop(p: CastActor, st: Dictionary, rest_min: float, rest_max: float) -> void:
	st.to = Vector3.INF
	st.rest = _rng.randf_range(rest_min, rest_max)
	p.set_walking(false)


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
		var awake := d < active
		if not awake and p.walking:
			p.set_walking(false)
			_walk.erase(p)
		p.process_mode = Node.PROCESS_MODE_INHERIT if awake else Node.PROCESS_MODE_DISABLED
