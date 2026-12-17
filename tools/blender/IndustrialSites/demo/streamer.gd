extends Node3D
## Streams terrain chunks on worker threads and placed assets as MultiMeshes, choosing one of four LODs for each group.

const Library := preload("res://library.gd")
const TERRAIN := [330.0, 620.0, 1250.0, 1e9]
var lib: RefCounted
var motion: RefCounted
var lay := {}
var dir := ""
var groups := []
var chunks := []
var eye := Vector3.ZERO
var cursor := 0
var jobs := 0
var mutex := Mutex.new()
var arrived := []                                           # finished loads waiting for the main thread
var stats := {"groups": 0, "bodies": 0, "chunks": 0}


func setup(l: RefCounted, m: RefCounted, layout: Dictionary, folder: String) -> void:
	lib = l
	motion = m
	lay = layout
	dir = folder
	var table := {}
	for it in lay.items:
		var asset: String = lay.assets[int(it[0])]
		var rad: float = lib.info[asset].rad * it[5]
		var size := 40.0 if rad < 1.5 else 90.0 if rad < 7 else 200.0
		var key := "%s|%d|%d" % [asset, floori(it[1] / size), floori(it[2] / size)]
		if not table.has(key):
			table[key] = {"asset": asset, "rad": rad, "tf": [], "nodes": [], "lod": -1, "body": RID()}
			groups.append(table[key])
		table[key].rad = maxf(table[key].rad, rad)
		table[key].tf.append(Transform3D(Basis(Vector3.UP, it[4]).scaled(Vector3.ONE * it[5]), Vector3(it[1], it[3], -it[2])))
	for g in groups:
		var box := AABB(g.tf[0].origin, Vector3.ZERO)
		for t in g.tf:
			box = box.expand(t.origin)
		g.at = box.get_center()
		g.half = box.size.length() / 2
		g.ends = Library.lods(g.rad)
	var nx := ceili(lay.size[0] * lay.cell / lay.chunk)
	var ny := ceili(lay.size[1] * lay.cell / lay.chunk)
	for j in ny:
		for i in nx:
			var o := Vector3(lay.origin[0] + i * lay.chunk, 0, -(lay.origin[1] + j * lay.chunk))
			chunks.append({"file": "%d_%d" % [i, j], "at": o, "mid": o + Vector3(lay.chunk / 2, 0, -lay.chunk / 2), "lod": -1, "node": null, "keep": {}, "busy": false, "body": null})
	var far := MeshInstance3D.new()
	far.mesh = lib.dress(Library.scan(dir.path_join("far.glb")).far)
	far.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(far)


func flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func update(at: Vector3, all := false) -> void:
	eye = at
	var n := groups.size() if all else mini(groups.size(), 260)
	for k in n:
		cursor = (cursor + 1) % groups.size()
		_group(groups[cursor])
	_terrain()


func _group(g: Dictionary) -> void:
	var d := maxf(0.0, eye.distance_to(g.at) - g.half)
	var lod := -1
	for k in 4:
		if d < g.ends[k] * (1.06 if g.lod == k else 1.0):
			lod = k
			break
	if lod != g.lod:
		_show(g, lod)
	var near: bool = d < (70.0 if g.rad < 1.5 else 120.0 if g.rad < 7 else 260.0)
	if near != g.body.is_valid():
		_solid(g, near)


func _show(g: Dictionary, lod: int) -> void:
	for q in g.nodes:
		motion.drop(q)
		q.queue_free()
	g.nodes = []
	g.lod = lod
	if lod < 0:
		return
	var parts: Dictionary = lib.meshes.get(g.asset, {})
	for p in parts:
		var mesh: Mesh = parts[p][lod]
		if mesh == null:
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = g.tf.size()
		var off := Library.v3(lib.info[g.asset].parts[p].pivot)
		for i in g.tf.size():
			mm.set_instance_transform(i, g.tf[i] * Transform3D(Basis(), off))
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		if lod > 1 and g.rad < 3:
			node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)
		g.nodes.append(node)
		if lod < 3:
			motion.add(node, g.asset, p, mesh)


func _solid(g: Dictionary, on: bool) -> void:
	if not on:
		PhysicsServer3D.free_rid(g.body)
		g.body = RID()
		stats.bodies -= 1
		return
	var s: Shape3D = lib.shape(g.asset)
	if s == null:
		return
	g.body = PhysicsServer3D.body_create()
	PhysicsServer3D.body_set_mode(g.body, PhysicsServer3D.BODY_MODE_STATIC)
	PhysicsServer3D.body_set_collision_layer(g.body, 1)
	for t in g.tf:
		PhysicsServer3D.body_add_shape(g.body, s.get_rid(), t)
	PhysicsServer3D.body_set_space(g.body, get_world_3d().space)
	stats.bodies += 1


func _terrain() -> void:
	mutex.lock()
	var done := arrived
	arrived = []
	mutex.unlock()
	for q in done:
		jobs -= 1
		q.c.busy = false
		if q.c.has("task"):
			WorkerThreadPool.wait_for_task_completion(q.c.task)
			q.c.erase("task")
		for k in q.meshes:
			q.c.keep[int(k.substr(1))] = lib.dress(q.meshes[k])
		if q.c.body == null and q.shape:
			q.c.shape = q.shape
	for c in chunks:
		var d := maxf(0.0, flat(eye, c.mid) - 120.0)
		var lod := 0
		while d > TERRAIN[lod]:
			lod += 1
		if not c.keep.has(lod) and not c.busy and jobs < 6:
			c.busy = true
			jobs += 1
			if Library.serial:
				_load(c, lod)
			else:
				c.task = WorkerThreadPool.add_task(_load.bind(c, lod))
		if c.lod != lod and c.keep.has(lod):
			if c.node == null:
				c.node = MeshInstance3D.new()
				c.node.position = c.at
				add_child(c.node)
				stats.chunks += 1
			c.node.mesh = c.keep[lod]
			c.lod = lod
			if lod > 1:                                     # fine meshes are read again if the player returns
				c.keep.erase(0)
				c.keep.erase(1)
		var solid: bool = d < 170.0 and c.has("shape")
		if solid and c.body == null:
			c.body = StaticBody3D.new()
			var cs := CollisionShape3D.new()
			cs.shape = c.shape
			c.body.add_child(cs)
			c.body.position = c.at
			add_child(c.body)
		elif c.body and d > 260.0:
			c.body.queue_free()
			c.body = null


func _load(c: Dictionary, lod: int) -> void:
	var got := Library.scan(dir.path_join("chunks/%s.glb" % c.file))
	var shape: ConcavePolygonShape3D = null
	if lod < 2:
		shape = got.L0.create_trimesh_shape()
		shape.backface_collision = true
	else:
		got.erase("L0")
		got.erase("L1")
	mutex.lock()
	arrived.append({"c": c, "meshes": got, "shape": shape})
	mutex.unlock()


func settled() -> bool:
	return jobs == 0 and chunks.all(func(c): return c.lod >= 0)


func _exit_tree() -> void:
	for c in chunks:
		if c.has("task"):
			WorkerThreadPool.wait_for_task_completion(c.task)
	for g in groups:
		if g.body.is_valid():
			PhysicsServer3D.free_rid(g.body)
