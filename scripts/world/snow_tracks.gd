extends RefCounted
## A sliding, world-aligned tyre mask shared by all snowy road surfaces.
## Each texel holds the time the snow fills back in, contact height and coverage.
## The shader fades tracks without CPU sweeps or a mesh per tyre.

const SIZE := 512
const SPAN := 72.0
const PIXELS := SIZE / SPAN
const LIFETIME := 24.0
const INTERVAL := 1.0 / 12.0

var mask: Image
var texture: ImageTexture
var center := Vector2.ZERO
var clock := 0.0
var _delay := 0.0
var _previous := {}
var _changed := false


func clear(material: ShaderMaterial) -> void:
	if not mask:
		return
	material.set_shader_parameter("track_region", Vector3.ZERO)
	material.set_shader_parameter("tracks", null)
	mask = null
	texture = null
	_previous.clear()
	clock = 0.0
	_delay = 0.0


func update(dt: float, focus: Vector3, camera, cars: Array, material: ShaderMaterial) -> void:
	clock += dt
	_delay -= dt
	if _delay > 0.0:
		return
	_delay = INTERVAL + maxf(_delay, -INTERVAL)
	_changed = false
	_scroll(Vector2(focus.x, focus.z))
	var current := {}
	if camera.mode == "Drive":
		# The vehicle mesh is hidden in cockpit view. Use the driver's pose.
		var wide: bool = camera.shift.get("duty", "") == "City bus"
		_vehicle(current, -1, camera.current, Basis(Vector3.UP, camera.heading).x, wide)
	for car in cars:
		var node: Node3D = car.node
		if node.visible:
			_vehicle(current, node.get_instance_id(), node.position, node.basis.x, car.length >= 5.8)
	_previous = current
	if _changed:
		if not texture:
			texture = ImageTexture.create_from_image(mask)
			material.set_shader_parameter("tracks", texture)
		else:
			texture.update(mask)
		material.set_shader_parameter("track_region", Vector3(center.x, center.y, SPAN))
	if texture:
		material.set_shader_parameter("track_time", clock)


func _scroll(focus: Vector2) -> void:
	# A quarter-span is an integer number of pixels, so marks never slide on turns.
	var next := focus.snapped(Vector2.ONE * SPAN * 0.25)
	if mask and center == next:
		return
	var old := mask
	mask = Image.create(SIZE, SIZE, false, Image.FORMAT_RGBAH)
	if old and texture:
		var offset := Vector2i(((center - next) * PIXELS).round())
		if absi(offset.x) < SIZE and absi(offset.y) < SIZE:
			mask.blit_rect(old, Rect2i(Vector2i.ZERO, old.get_size()), offset)
		_changed = true
	center = next


func _vehicle(current: Dictionary, id: int, pos: Vector3, right: Vector3, wide: bool) -> void:
	var local := Vector2(pos.x, pos.z) - center
	if maxf(absf(local.x), absf(local.y)) >= SPAN * 0.5 - 2.0:
		return
	var side := right * (0.95 if wide else 0.76)
	current[id] = [pos, side]
	if not _previous.has(id):
		return
	var last: Array = _previous[id]
	var distance := pos.distance_to(last[0])
	# Do not join teleports, spin-in-place or standing vehicles.
	if distance < 0.001 or distance > 5.0 or side.dot(last[1]) < 0.0:
		return
	for signum in [-1.0, 1.0]:
		_stripe(last[0] + last[1] * signum, pos + side * signum)


func _stripe(start: Vector3, end: Vector3) -> void:
	var count := maxi(1, ceili(start.distance_to(end) * PIXELS))
	# Split seconds across two half-floats to retain precision on long drives.
	var expires := clock + LIFETIME
	var stamp := Color(floorf(expires / 64.0), fmod(expires, 64.0), 0.0, 1.0)
	for i in count + 1:
		var point := start.lerp(end, float(i) / count)
		var pixel := (Vector2(point.x, point.z) - center) * PIXELS + Vector2.ONE * SIZE * 0.5
		stamp.b = point.y
		mask.fill_rect(Rect2i(Vector2i(pixel.round()) - Vector2i.ONE, Vector2i(2, 2)), stamp)
	_changed = true
