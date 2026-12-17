extends Node3D
## Bakes a walking mesh for each staffed area when the player comes near, on a background thread.

const SIZE := 110.0
var world: Node3D
var regions := {}
var busy := false
var baked := 0


func _ready() -> void:
	var map := get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(map, .3)
	NavigationServer3D.map_set_cell_height(map, .2)
	for q in world.lay.lifts:                               # people may use the lifts too
		for k in q.stops.size() - 1:
			var l := NavigationLink3D.new()
			var out := Basis(Vector3.UP, q.rz) * Vector3(0, 0, 2.6)
			l.start_position = Vector3(q.at[0], q.stops[k][0], -q.at[1]) + out
			l.end_position = Vector3(q.at[0], q.stops[k + 1][0], -q.at[1]) + out
			l.travel_cost = 3.0
			add_child(l)


func _process(_dt: float) -> void:
	if busy or world.photo or not world.streamer.settled():
		return
	var eye: Vector3 = world.player.focus()
	for p in world.lay.people:
		var at: Vector3 = world.v3(p.at)
		var key := Vector3i(roundi(at.x / 100.0), roundi(at.y / 40.0), roundi(at.z / 100.0))
		if not regions.has(key) and at.distance_to(eye) < 70.0:
			_bake(key, Vector3(key.x * 100.0, at.y, key.z * 100.0))
			return


func _bake(key: Vector3i, mid: Vector3) -> void:
	busy = true
	var box := AABB(mid - Vector3(SIZE / 2, 10, SIZE / 2), Vector3(SIZE, 22, SIZE))
	var src := NavigationMeshSourceGeometryData3D.new()
	for c in world.streamer.chunks:
		if c.has("shape") and AABB(c.at + Vector3(0, -500, -200), Vector3(200, 1000, 200)).intersects(box):
			var near := PackedVector3Array()                # only the triangles inside the area
			var f: PackedVector3Array = c.shape.get_faces()
			var local := AABB(box.position - c.at, box.size).grow(4)
			for i in range(0, f.size(), 3):
				if local.has_point(f[i]):
					near.append_array([f[i], f[i + 1], f[i + 2]])
			if near.size():
				src.add_faces(near, Transform3D(Basis(), c.at))
	for g in world.streamer.groups:
		if g.rad > .5 and world.lib.shape(g.asset):
			for t in g.tf:
				if box.grow(g.rad).has_point(t.origin):
					src.add_faces(world.lib.shape(g.asset).get_faces(), t)
	var m := NavigationMesh.new()
	m.cell_size = .3
	m.cell_height = .2
	m.agent_radius = .3
	m.agent_height = 1.8
	m.agent_max_climb = .4
	m.agent_max_slope = 42.0
	m.filter_baking_aabb = box
	var r := NavigationRegion3D.new()
	regions[key] = r
	add_child(r)
	NavigationServer3D.bake_from_source_geometry_data_async(m, src, func():
		r.navigation_mesh = m
		busy = false
		baked += 1)
