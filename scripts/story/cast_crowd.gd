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
var _walk: Dictionary = {}
var _venues: Array = []        # every kit's venue, for walks across town
## The town's traffic (life): its "walk" AStar3D is the pedestrian network.
var life     # CastActor -> {"to": Vector3, "rest": seconds left standing}


## Spawns everyone. Returns how many people were placed.
func build(p_life = null) -> int:
	life = p_life
	_cfg = JSON.parse_string(FileAccess.get_file_as_string(VENUES))
	_rng.seed = 1928
	var spacing := float(_cfg.get("spacing_m", 1.6))
	var roster: Dictionary = CastActor.roles().people
	for kit in _cfg.kits:
		if not roster.has(kit):
			continue
		var a: Array = _cfg.kits[kit].at
		var centre := Vector3(a[0], a[1], a[2])
		_venues.append(centre)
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
## The ray starts just above their feet, so tree tops and awnings overhead
## are not taken for the ground.
func ground() -> void:
	for p in people:
		var y := _floor(p.global_position)
		if not is_nan(y):
			p.global_position.y = y
	_grounded = true


## Height of walkable ground under at (from 1.2 m above it), or NAN.
func _floor(at: Vector3) -> float:
	var from := at + Vector3.UP * 1.2
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * 3.0)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit and (hit.normal as Vector3).y > 0.7:
		return (hit.position as Vector3).y
	return NAN


func _ready() -> void:
	process_priority = 150  # after each person's clip has posed them this frame


func _physics_process(_dt: float) -> void:
	if not _grounded and not people.is_empty():
		ground()


## Awake people stroll. Each rests a while doing their routine, then walks
## along the town's sidewalks (the pedestrian network, kept to the pavement
## beside each road) either to another spot near where they are or, now and
## then, to another group's venue across town, where they stay. The body moves
## exactly as far as the planted foot pushes back, so the feet never skate.
func _wander(dt: float) -> void:
	var w: Dictionary = _cfg.get("wander", {})
	var radius := float(w.get("radius_m", 30.0))
	var travel := float(w.get("travel_chance", 0.3))
	var turn := float(w.get("turn_rate", 5.0))
	var rest_min := float(w.get("rest_min_s", 4.0))
	var rest_max := float(w.get("rest_max_s", 14.0))
	var space := get_world_3d().direct_space_state
	for p in people:
		if not p.can_process() or p.fighter != null:
			continue
		var st: Dictionary = _walk.get(p, {})
		if st.is_empty():
			st = {"path": [], "rest": _rng.randf_range(0.0, rest_max), "stuck": 0.0}
			_walk[p] = st
		if (st.path as Array).is_empty():
			st.rest -= dt
			if st.rest > 0.0:
				continue
			st.path = _route(p, radius, travel)
			if (st.path as Array).is_empty():
				st.rest = rest_min
				continue
			p.set_walking(true)
		var goal: Vector3 = st.path[0]
		var to := goal - p.global_position
		to.y = 0.0
		if to.length() < 0.7:
			(st.path as Array).pop_front()
			if (st.path as Array).is_empty():
				if st.has("arrive"):
					p.set_meta("centre", st.arrive)
					st.erase("arrive")
				_stop(p, st, rest_min, rest_max)
			continue
		var want := atan2(-to.x, -to.z)
		# turn about the planted foot, so it doesn't skid round with the body
		var pivot := p.planted_sole()
		p.rotation.y = lerp_angle(p.rotation.y, want, minf(1.0, turn * dt))
		if pivot != Vector3.INF:
			var moved := p.planted_sole() - pivot
			p.global_position -= Vector3(moved.x, 0, moved.z)
		var fwd := -p.global_basis.z
		fwd.y = 0.0
		fwd = fwd.normalized()
		var knee := p.global_position + Vector3.UP * 0.5
		if space.intersect_ray(PhysicsRayQueryParameters3D.create(knee, knee + fwd * 0.8)):
			st.stuck += dt
			if st.stuck > 1.5:  # a wall or something solid: give up this walk
				st.stuck = 0.0
				st.path = []
				_stop(p, st, rest_min, rest_max)
			continue
		st.stuck = 0.0
		var next := p.global_position + fwd * p.stride_step()
		var y := _floor(next)
		if not is_nan(y):
			next.y = y
		p.global_position = next


## A walk for p: waypoints along the sidewalks to a spot within radius of
## their centre, or (chance travel) to another group's venue. Falls back to a
## straight line where the town has no pedestrian network.
func _route(p: CastActor, radius: float, travel: float) -> Array:
	var c: Vector3 = p.get_meta("centre")
	var dest := c
	var arrive := Vector3.INF
	if _rng.randf() < travel and _venues.size() > 1:
		dest = _venues[_rng.randi_range(0, _venues.size() - 1)]
		arrive = dest
	var ang := _rng.randf() * TAU
	dest += Vector3(cos(ang), 0, sin(ang)) * _rng.randf_range(radius * 0.2, radius)
	var path := _sidewalk(p.global_position, dest)
	if path.is_empty():
		path = [dest]
	if arrive != Vector3.INF:
		_walk[p]["arrive"] = arrive
	return path


## Sidewalk waypoints between two points: the pedestrian network's nodes,
## each pushed out from the road centre to the pavement on the walker's right.
func _sidewalk(from: Vector3, to: Vector3) -> Array:
	if life == null or not ("walk" in life) or life.walk.get_point_count() < 2:
		return []
	var net: AStar3D = life.walk
	var a := net.get_closest_point(from)
	var b := net.get_closest_point(to)
	var ids := net.get_id_path(a, b)
	if ids.size() < 2 or net.get_point_position(a).distance_to(from) > 60.0:
		return []
	var out := []
	for i in ids.size():
		var here := net.get_point_position(ids[i])
		var there := net.get_point_position(ids[mini(i + 1, ids.size() - 1)])
		if i == ids.size() - 1:
			there = here + (here - net.get_point_position(ids[i - 1]))
		var dir := there - here
		dir.y = 0.0
		if dir.length() < 0.01:
			continue
		dir = dir.normalized()
		var side := Vector3(-dir.z, 0, dir.x) * float(life.widths.get(ids[i], 4.0))
		out.append(here + side)
	out.append(to)
	return out


func _stop(p: CastActor, st: Dictionary, rest_min: float, rest_max: float) -> void:
	st.path = []
	st.rest = _rng.randf_range(rest_min, rest_max)
	p.set_walking(false)


func _process(dt: float) -> void:
	if _grounded:
		_wander(dt)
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
