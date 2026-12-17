extends RefCounted
## Terrain3D visual mirror (plan A5). TerrainMap stays the single source of truth
## for gameplay and the editor; this only copies samples into a lab Terrain3D node.
## No static Terrain3D types: the addon is optional and not installed by default.

const TOLERANCE := 0.05

func sample_region(height_at: Callable, origin: Vector2, size: int, spacing: float) -> Image:
	if size <= 0 or spacing <= 0.0 or not height_at.is_valid():
		push_error("terrain_bridge: bad region")
		return null
	var img := Image.create_empty(size, size, false, Image.FORMAT_RF)
	for z in range(size):
		for x in range(size):
			var h := float(height_at.call(origin + Vector2(x, z) * spacing))
			if not is_finite(h):
				push_error("terrain_bridge: non-finite height at %s" % [origin + Vector2(x, z) * spacing])
				return null
			img.set_pixel(x, z, Color(h, 0, 0, 1))
	return img

## Fails closed: returns false on any missing capability or sample mismatch.
## Does not roll back plugin data; use a disposable lab node.
func import_region(terrain: Node3D, height_at: Callable, origin: Vector2, size: int, spacing: float) -> bool:
	if not is_instance_valid(terrain) or not terrain.is_class("Terrain3D"):
		return false
	var data: Object = terrain.get("data")
	if not is_instance_valid(data) or not data.has_method("import_images") or not data.has_method("get_height"):
		return false
	var height := sample_region(height_at, origin, size, spacing)
	if height == null:
		return false
	var images: Array[Image] = [height, null, null]
	data.call("import_images", images, Vector3(origin.x, 0, origin.y), 0.0, 1.0)
	return verify(data, height_at, origin, size, spacing)

## Compares corners and an interior grid of samples against the source.
## Points sit on sample vertices: between vertices Terrain3D interpolates its own
## way (measured up to ~0.06 m on Harbor slopes), which is a display difference,
## not an import error. Use off_grid_error() to report that separately.
func verify(data: Object, height_at: Callable, origin: Vector2, size: int, spacing: float) -> bool:
	var last := size - 2
	var points: Array[Vector2] = [origin, origin + Vector2(last, 0) * spacing, origin + Vector2(0, last) * spacing, origin + Vector2.ONE * last * spacing]
	for i in range(1, 4):
		for j in range(1, 4):
			points.append(origin + Vector2(roundi(last * i / 4.0), roundi(last * j / 4.0)) * spacing)
	for p in points:
		var expected := float(height_at.call(p))
		var got := float(data.call("get_height", Vector3(p.x, 0, p.y)))
		if not is_finite(got) or absf(expected - got) > TOLERANCE:
			return false
	return true

## [p95, max] height error at cell centres between vertices, for the promotion gate.
func off_grid_error(data: Object, height_at: Callable, origin: Vector2, size: int, spacing: float, step := 4) -> Array:
	var errs: Array[float] = []
	for z in range(0, size - 2, step):
		for x in range(0, size - 2, step):
			var p := origin + (Vector2(x, z) + Vector2.ONE * 0.5) * spacing
			var got := float(data.call("get_height", Vector3(p.x, 0, p.y)))
			if is_finite(got):
				errs.append(absf(got - float(height_at.call(p))))
	if errs.is_empty():
		return [INF, INF]
	errs.sort()
	return [errs[int(errs.size() * 0.95)], errs[-1]]
