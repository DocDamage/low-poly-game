extends Node3D
## Bounded, gameplay-only physics zone (plan A2). Editor picking stays on
## PlacedObject.PICK_LAYER (layer value 2, bit 1); these layers never touch it.
## Mount only through an owning district/expedition lifecycle and free with
## queue_free on unload; no RIDs are kept. Nothing here is saved.

const WORLD := 1 << 0
const DYNAMIC := 1 << 2
const LIMIT := 64
const MAX_CELLS := 64

var bodies: Array[RigidBody3D] = []
var floor_body: StaticBody3D

## Builds a static concave floor from a height sampler (e.g. world.terrain.height_at).
## Coordinates are parent-local; under an identity parent they are world x/z.
func install_floor(heights: Callable, origin: Vector2, cells: int, stride: float) -> StaticBody3D:
	if cells < 2 or cells > MAX_CELLS or stride <= 0.0 or not heights.is_valid():
		push_error("physics_zone: bad floor request")
		return null
	if is_instance_valid(floor_body):
		floor_body.queue_free()
	var vertices := PackedVector3Array()
	for z in range(cells):
		for x in range(cells):
			var p := origin + Vector2(x, z) * stride
			var q := p + Vector2.ONE * stride
			var a := Vector3(p.x, float(heights.call(p)), p.y)
			var b := Vector3(q.x, float(heights.call(Vector2(q.x, p.y))), p.y)
			var c := Vector3(p.x, float(heights.call(Vector2(p.x, q.y))), q.y)
			var d := Vector3(q.x, float(heights.call(q)), q.y)
			vertices.append_array(PackedVector3Array([a, b, c, b, d, c]))
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(vertices)
	shape.backface_collision = true
	var body := StaticBody3D.new()
	body.name = "ZoneFloor"
	body.collision_layer = WORLD
	body.collision_mask = DYNAMIC
	var col := CollisionShape3D.new()
	col.shape = shape
	body.add_child(col)
	add_child(body)
	floor_body = body
	return body

## Spawns a capped dynamic box. Returns null when the cap is reached.
func spawn_box(at: Vector3, size: Vector3, kg: float, impulse: Vector3, visual: Node3D = null) -> RigidBody3D:
	prune()
	if bodies.size() >= LIMIT or not is_inside_tree():
		return null
	var body := RigidBody3D.new()
	body.mass = maxf(kg, 0.1)
	body.collision_layer = DYNAMIC
	body.collision_mask = WORLD | DYNAMIC
	body.continuous_cd = true
	var box := BoxShape3D.new()
	box.size = size
	var col := CollisionShape3D.new()
	col.shape = box
	body.add_child(col)
	if visual:
		body.add_child(visual)
	add_child(body)
	body.global_position = at
	body.apply_central_impulse(impulse)
	bodies.append(body)
	return body

func prune() -> void:
	bodies = bodies.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion())

func live_count() -> int:
	prune()
	return bodies.size()

## Frees every dynamic body; the floor stays until the zone itself is freed.
func clear_bodies() -> void:
	for b in bodies:
		if is_instance_valid(b):
			b.queue_free()
	bodies.clear()
