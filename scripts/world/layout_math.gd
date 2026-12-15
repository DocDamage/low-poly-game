class_name LayoutMath
extends RefCounted
## Pure geometry for the scatter brush and the line tool (no scene, no catalog), so
## it can be unit-tested. Points are world XZ as Vector2 (x, z).


# --- scatter -------------------------------------------------------------------------

## Random spots inside a circle, each at least `spacing` from the others and from
## `existing` points, and outside every Rect2 in `blocks`. Dart throwing with a
## spatial hash, so a full brush over a crowded area stays fast.
static func scatter_points(center: Vector2, radius: float, spacing: float, existing: Array, blocks: Array,
		rng: RandomNumberGenerator, max_points: int = 400) -> Array:
	var out := []
	spacing = maxf(spacing, 0.05)
	var cell := spacing
	var grid := {}
	for q in existing:
		_hash_add(grid, q, cell)
	var attempts := clampi(ceili(PI * radius * radius / (spacing * spacing) * 4.0), 6, 4000)
	var s2 := spacing * spacing
	for _i in attempts:
		var a := rng.randf() * TAU
		var p := center + Vector2(cos(a), sin(a)) * sqrt(rng.randf()) * radius
		if _blocked(p, blocks) or _crowded(grid, p, cell, s2):
			continue
		out.append(p)
		_hash_add(grid, p, cell)
		if out.size() >= max_points:
			break
	return out


static func _hash_add(grid: Dictionary, p: Vector2, cell: float) -> void:
	var k := Vector2i(floori(p.x / cell), floori(p.y / cell))
	if not grid.has(k):
		grid[k] = []
	grid[k].append(p)


static func _crowded(grid: Dictionary, p: Vector2, cell: float, s2: float) -> bool:
	var k := Vector2i(floori(p.x / cell), floori(p.y / cell))
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			for q in grid.get(k + Vector2i(dx, dz), []):
				if p.distance_squared_to(q) < s2:
					return true
	return false


static func _blocked(p: Vector2, blocks: Array) -> bool:
	for r in blocks:
		if (r as Rect2).has_point(p):
			return true
	return false


# --- paths ----------------------------------------------------------------------------

## Ramer-Douglas-Peucker: drops points that lie within `eps` of the line between
## their neighbours, so a hand-drawn stroke becomes a few straight runs.
static func simplify(points: Array, eps: float) -> Array:
	if points.size() < 3:
		return points.duplicate()
	var a: Vector2 = points[0]
	var b: Vector2 = points[-1]
	var worst := -1.0
	var at := -1
	for i in range(1, points.size() - 1):
		var d := _dist_to_segment(points[i], a, b)
		if d > worst:
			worst = d
			at = i
	if worst <= eps:
		return [a, b]
	var left := simplify(points.slice(0, at + 1), eps)
	var right := simplify(points.slice(at), eps)
	return left.slice(0, left.size() - 1) + right


static func _dist_to_segment(p: Vector2, a: Vector2, b: Vector2) -> float:
	var d := b - a
	var l2 := d.length_squared()
	if l2 < 1e-12:
		return p.distance_to(a)
	return p.distance_to(a + d * clampf((p - a).dot(d) / l2, 0.0, 1.0))


static func path_length(poly: Array) -> float:
	var total := 0.0
	for i in range(1, poly.size()):
		total += (poly[i] as Vector2).distance_to(poly[i - 1])
	return total


## Fence pieces along a polyline: each straight leg gets the whole number of pieces
## nearest its length, evenly spread from its start to its end, so the line keeps
## its corners and ends where the drag ended. Each is [start, end] of its share of
## the leg; a piece stretched to its share's length (share / length) fills the leg
## exactly, with no overlap and no gap.
static func chain(poly: Array, length: float, max_pieces: int = 2000) -> Array:
	var out := []
	if poly.size() < 2 or length <= 0.0:
		return out
	for i in range(1, poly.size()):
		var a: Vector2 = poly[i - 1]
		var b: Vector2 = poly[i]
		var l := a.distance_to(b)
		if l < 1e-4:
			continue
		var n := maxi(1, roundi(l / length))
		for k in n:
			if out.size() >= max_pieces:
				return out
			out.append([a.lerp(b, float(k) / n), a.lerp(b, float(k + 1) / n)])
	return out


## The same path with every leg a whole number of `length`s long: each leg keeps
## aiming at the point that was dragged, so the corners stay within half a piece
## of it and the error never builds up along the line.
static func snap_legs(poly: Array, length: float) -> Array:
	if poly.size() < 2 or length <= 0.0:
		return poly.duplicate()
	var out := [poly[0]]
	for i in range(1, poly.size()):
		var a: Vector2 = out[-1]
		var d: Vector2 = (poly[i] as Vector2) - a
		var l := d.length()
		if l < 1e-4:
			continue
		out.append(a + d / l * maxi(1, roundi(l / length)) * length)
	return out


## Drops the corners that make a leg shorter than `min_len` (a twitch at a bend or
## at the end of a drag), so no leg needs a squashed piece.
static func drop_short_legs(poly: Array, min_len: float) -> Array:
	if poly.size() < 3:
		return poly.duplicate()
	var out := [poly[0]]
	for i in range(1, poly.size() - 1):
		if (poly[i] as Vector2).distance_to(out[-1]) >= min_len:
			out.append(poly[i])
	var last: Vector2 = poly[-1]
	if out.size() > 1 and last.distance_to(out[-1]) < min_len:
		out[-1] = last
	else:
		out.append(last)
	return out


## Points every `step` metres along a polyline, from its start, with the direction
## of the path there: [[point, direction]]. The end gets one too when the last point
## is more than half a step before it.
static func spaced(poly: Array, step: float, max_points: int = 2000) -> Array:
	var out := []
	if poly.is_empty() or step <= 0.0:
		return out
	if poly.size() == 1:
		return [[poly[0], Vector2.RIGHT]]
	var next := 0.0
	var walked := 0.0
	var last_dir := Vector2.RIGHT
	for i in range(1, poly.size()):
		var a: Vector2 = poly[i - 1]
		var b: Vector2 = poly[i]
		var l := a.distance_to(b)
		if l < 1e-6:
			continue
		last_dir = (b - a) / l
		while next <= walked + l + 1e-6 and out.size() < max_points:
			out.append([a + last_dir * (next - walked), last_dir])
			next += step
		walked += l
	if not out.is_empty() and walked - (next - step) > step * 0.5:
		out.append([poly[-1], last_dir])
	return out


## Joints of a chain where it turns by more than `min_deg`, plus both ends: where
## fence posts go. Returns points.
static func post_points(pieces: Array, min_deg: float = 10.0) -> Array:
	if pieces.is_empty():
		return []
	var out := [pieces[0][0]]
	for i in range(1, pieces.size()):
		var d0: Vector2 = (pieces[i - 1][1] - pieces[i - 1][0]).normalized()
		var d1: Vector2 = (pieces[i][1] - pieces[i][0]).normalized()
		if rad_to_deg(absf(d0.angle_to(d1))) > min_deg:
			out.append(pieces[i][0])
	out.append(pieces[-1][1])
	return out


## Yaw (degrees, about +Y) that turns an asset's long axis along a direction.
## `long_x`: the asset is longest along its own X (else along Z).
static func yaw_along(dir: Vector2, long_x: bool) -> float:
	var deg := rad_to_deg(atan2(-dir.y, dir.x)) if long_x else rad_to_deg(atan2(dir.x, dir.y))
	return fposmod(deg, 360.0)


## A straight drag from `a` toward `b`, its angle snapped to `step_deg`.
static func snap_angle(a: Vector2, b: Vector2, step_deg: float) -> Vector2:
	var d := b - a
	if d.length() < 1e-6:
		return b
	var ang := snappedf(rad_to_deg(d.angle()), step_deg)
	return a + Vector2.from_angle(deg_to_rad(ang)) * d.length()
