class_name TerrainMap
extends RefCounted
## The height of the ground: an N × N grid of heights (metres) over a square of
## `span` metres centred on the origin, sampled bilinearly between cell centres
## (the shaders do the same with texelFetch, so what you see is what objects sit on).
## All 0 is the flat ground of a new world.

signal changed

const N := 512
const MAX_HEIGHT := 400.0

var span := 1000.0
var data := PackedFloat32Array()   # N × N heights, row by row (z), each row x
var texture: ImageTexture          # FORMAT_RF, for the shaders
var flat := true                   # every height is 0
var lo := 0.0                      # lowest and highest height
var hi := 0.0
var version := 0
var changed_rect := Rect2i(0, 0, N, N)   # cells the last change touched (all of them after a load)


func _init(p_span: float = 1000.0) -> void:
	span = p_span
	data.resize(N * N)
	data.fill(0.0)
	rebuild()


func cell_size() -> float:
	return span / N


## The cell coordinates (fractional, cell centres at i + 0.5) of a world point.
func cell_of(p: Vector2) -> Vector2:
	return (p / span + Vector2(0.5, 0.5)) * N


func world_of(c: Vector2) -> Vector2:
	return (c / N - Vector2(0.5, 0.5)) * span


func _at(x: int, y: int) -> float:
	return data[clampi(y, 0, N - 1) * N + clampi(x, 0, N - 1)]


## Height at a world point (bilinear between cell centres, clamped at the edge).
func height_at(p: Vector2) -> float:
	if flat:
		return 0.0
	var c := cell_of(p) - Vector2(0.5, 0.5)
	var ix := floori(c.x)
	var iy := floori(c.y)
	var fx := c.x - ix
	var fy := c.y - iy
	var a := lerpf(_at(ix, iy), _at(ix + 1, iy), fx)
	var b := lerpf(_at(ix, iy + 1), _at(ix + 1, iy + 1), fx)
	return lerpf(a, b, fy)


## Height and slope at p: (height, dh/dx, dh/dz), sampled like height_at (the
## slope is that of the bilinear patch the point is in).
func height_grad(p: Vector2) -> Vector3:
	if flat:
		return Vector3.ZERO
	var c := cell_of(p) - Vector2(0.5, 0.5)
	var ix := floori(c.x)
	var iy := floori(c.y)
	var fx := c.x - ix
	var fy := c.y - iy
	var h00 := _at(ix, iy)
	var h10 := _at(ix + 1, iy)
	var h01 := _at(ix, iy + 1)
	var h11 := _at(ix + 1, iy + 1)
	var a := lerpf(h00, h10, fx)
	var b := lerpf(h01, h11, fx)
	var inv := N / span
	# Outside the grid the heights are clamped, so the ground is level there.
	var gx := lerpf(h10 - h00, h11 - h01, fy) * inv if c.x >= 0.0 and c.x <= N - 1 else 0.0
	var gz := (b - a) * inv if c.y >= 0.0 and c.y <= N - 1 else 0.0
	return Vector3(lerpf(a, b, fy), gx, gz)


## Surface normal at p.
func normal_at(p: Vector2) -> Vector3:
	if flat:
		return Vector3.UP
	var e := cell_size()
	var dx := height_at(p + Vector2(e, 0)) - height_at(p - Vector2(e, 0))
	var dz := height_at(p + Vector2(0, e)) - height_at(p - Vector2(0, e))
	return Vector3(-dx, 2.0 * e, -dz).normalized()


## The cells under a world rectangle.
func cells_of(r: Rect2) -> Rect2i:
	var a := cell_of(r.position)
	var b := cell_of(r.end)
	var x0 := clampi(floori(a.x), 0, N)
	var y0 := clampi(floori(a.y), 0, N)
	var x1 := clampi(ceili(b.x), 0, N)
	var y1 := clampi(ceili(b.y), 0, N)
	return Rect2i(x0, y0, x1 - x0, y1 - y0)


## Lowest height over a rectangle (its corners, edge midpoints and centre).
func lowest_in(r: Rect2) -> float:
	if flat:
		return 0.0
	var m := INF
	for fy in [0.0, 0.5, 1.0]:
		for fx in [0.0, 0.5, 1.0]:
			m = minf(m, height_at(r.position + r.size * Vector2(fx, fy)))
	return m


## Where a ray first meets the ground raised by `lift`, or null.
func ray_hit(from: Vector3, dir: Vector3, lift := 0.0) -> Variant:
	if flat:
		if absf(dir.y) < 0.00001:
			return null
		var tp := (lift - from.y) / dir.y
		if tp<0.0:return null
		var hit_point:=from+dir*tp
		hit_point.y=lift
		return hit_point
	from.y -= lift
	var hit: Variant = _march(from, dir)
	if hit != null:
		hit.y += lift
	return hit


func _march(from: Vector3, dir: Vector3) -> Variant:
	if absf(dir.y) < 0.00001 and (from.y > hi or from.y < lo):
		return null
	# Walk from where the ray enters the band [lo, hi] to where it leaves it below
	# the lowest ground (so the last step always lands under it), then halve the step
	# that crossed the ground.
	var t0 := 0.0
	var t1 := 20000.0
	if absf(dir.y) > 0.00001:
		var ta := (hi + 0.01 - from.y) / dir.y
		var tb := (lo - 0.5 - from.y) / dir.y
		t0 = maxf(0.0, minf(ta, tb))
		t1 = maxf(ta, tb)
		if t1 < 0.0:
			return null
	var base_step := maxf(cell_size() * 0.5, 0.25)
	var t := t0
	var prev_t := t0
	if (from + dir * t0).y < height_at(_xz(from + dir * t0)):
		return null if t0 == 0.0 else from + dir * t0     # starts under the ground
	for _n in 20000:
		var q := from + dir * t
		if q.y < height_at(_xz(q)):
			var a := prev_t
			var b := t
			for _i in 24:
				var m := (a + b) * 0.5
				var qm := from + dir * m
				if qm.y < height_at(_xz(qm)):
					b = m
				else:
					a = m
			var hit := from + dir * b
			return Vector3(hit.x, height_at(_xz(hit)), hit.z)
		if t >= t1:
			break
		prev_t = t
		t = minf(t + maxf(base_step, (t - t0) * 0.004), t1)
	return null


static func _xz(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


# --- editing ------------------------------------------------------------------------------

## Brush falloff: 1 in the middle to 0 at the edge.
static func falloff(d: float, r: float) -> float:
	if d >= r:
		return 0.0
	return 0.5 + 0.5 * cos(PI * d / r)


## One dab of the sculpt brush. Modes: raise, lower (by `amount` metres at the
## centre), smooth, flatten (toward `target`, `amount` 0–1 of the way per dab).
## Returns the cells changed (Rect2i, size 0 if none).
func sculpt(center: Vector2, radius: float, mode: String, amount: float, target := 0.0, limit := Rect2()) -> Rect2i:
	var c := cell_of(center)
	var r := radius / cell_size()
	var x0 := maxi(0, floori(c.x - r))
	var x1 := mini(N - 1, ceili(c.x + r))
	var y0 := maxi(0, floori(c.y - r))
	var y1 := mini(N - 1, ceili(c.y + r))
	if x1 < x0 or y1 < y0:
		return Rect2i()
	var src := data
	if mode == "smooth":
		src = data.duplicate()
	var touched := false
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var cp := Vector2(x + 0.5, y + 0.5)
			var w := falloff(cp.distance_to(c), r)
			if w <= 0.0:
				continue
			if limit.size != Vector2.ZERO and not limit.has_point(world_of(cp)):
				continue
			var i := y * N + x
			var h := data[i]
			match mode:
				"raise":
					h += amount * w
				"lower":
					h -= amount * w
				"flatten":
					h = lerpf(h, target, clampf(amount * w, 0.0, 1.0))
				"smooth":
					var avg := 0.0
					for dy in range(-1, 2):
						for dx in range(-1, 2):
							avg += src[clampi(y + dy, 0, N - 1) * N + clampi(x + dx, 0, N - 1)]
					h = lerpf(h, avg / 9.0, clampf(amount * w, 0.0, 1.0))
			h = clampf(h, -MAX_HEIGHT, MAX_HEIGHT)
			if h != data[i]:
				data[i] = h
				_widen(h)
				touched = true
	if not touched:
		return Rect2i()
	return Rect2i(x0, y0, x1 - x0 + 1, y1 - y0 + 1)


## An edit wrote h: the height range can only have grown (a full rebuild() rescans).
func _widen(h: float) -> void:
	lo = minf(lo, h)
	hi = maxf(hi, h)
	if h != 0.0:
		flat = false


## Levels the ground under a rectangle (a road) to `height`, blending back to the
## ground around it over `blend` metres. Returns the cells changed.
func level_rect(rect: Rect2, height: float, blend: float) -> Rect2i:
	var g := rect.grow(blend)
	var a := cell_of(g.position)
	var b := cell_of(g.end)
	var x0 := maxi(0, floori(a.x))
	var x1 := mini(N - 1, ceili(b.x))
	var y0 := maxi(0, floori(a.y))
	var y1 := mini(N - 1, ceili(b.y))
	var touched := false
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var p := world_of(Vector2(x + 0.5, y + 0.5))
			var dx := maxf(0.0, maxf(rect.position.x - p.x, p.x - rect.end.x))
			var dz := maxf(0.0, maxf(rect.position.y - p.y, p.y - rect.end.y))
			var d := Vector2(dx, dz).length()
			var w := 1.0 if d <= 0.0 else (1.0 - smoothstep(0.0, blend, d))
			if w <= 0.0:
				continue
			var i := y * N + x
			var h := lerpf(data[i], height, w)
			if absf(h - data[i]) > 0.0001:
				data[i] = h
				_widen(h)
				touched = true
	if not touched:
		return Rect2i()
	return Rect2i(x0, y0, x1 - x0 + 1, y1 - y0 + 1)


## Makes room for a flat lake at `base` (the land height it belongs to) painted as
## a disc: ground in the disc higher than that is dug down to it, and around the
## disc the ground is cut back (1:1) where it is higher or banked up (1:2) where
## it is lower, so the water is held in. `keep(p)` says which points to leave
## alone (other water). Returns the cells changed.
func shape_lake(center: Vector2, radius: float, lake_base: float, keep: Callable) -> Rect2i:
	var width := clampf(radius, 4.0, 16.0)
	var c := cell_of(center)
	var r1 := (radius + width) / cell_size()
	var x0 := maxi(0, floori(c.x - r1))
	var x1 := mini(N - 1, ceili(c.x + r1))
	var y0 := maxi(0, floori(c.y - r1))
	var y1 := mini(N - 1, ceili(c.y + r1))
	var touched := false
	for y in range(y0, y1 + 1):
		for x in range(x0, x1 + 1):
			var p := world_of(Vector2(x + 0.5, y + 0.5))
			var d := p.distance_to(center)
			if d > radius + width:
				continue
			var i := y * N + x
			var h := data[i]
			var nh := h
			if d <= radius:
				nh = minf(h, lake_base)
			elif not keep.call(p):
				var out := d - radius
				nh = clampf(h, lake_base - out * 0.5, lake_base + out)
			if nh != h:
				data[i] = nh
				_widen(nh)
				touched = true
	if not touched:
		return Rect2i()
	return Rect2i(x0, y0, x1 - x0 + 1, y1 - y0 + 1)


## The heights in r (for undo).
func region(r: Rect2i) -> Dictionary:
	return region_of(data, r)


## The heights in r of a copy of `data` (taken before a stroke).
static func region_of(heights: PackedFloat32Array, r: Rect2i) -> Dictionary:
	r = r.intersection(Rect2i(0, 0, N, N))
	if r.size.x <= 0 or r.size.y <= 0:
		return {}
	var out := PackedFloat32Array()
	for y in range(r.position.y, r.end.y):
		out.append_array(heights.slice(y * N + r.position.x, y * N + r.end.x))
	return {"rect": r, "data": out}


## Puts back heights taken with region(), then rebuilds.
func set_region(d: Dictionary) -> void:
	if d.is_empty():
		return
	var r: Rect2i = d["rect"]
	var src: PackedFloat32Array = d["data"]
	for y in r.size.y:
		for x in r.size.x:
			data[(r.position.y + y) * N + r.position.x + x] = src[y * r.size.x + x]
	rebuild(true, r)


func clear() -> void:
	data.fill(0.0)
	rebuild()


## Recomputes the texture after the heights changed. With `scan`, also the height
## range (edits that went through sculpt() and the like keep it up to date already).
## `area`: the cells that changed (for redrawing only those parts).
func rebuild(scan := true, area := Rect2i(0, 0, N, N)) -> void:
	changed_rect = area
	if scan:
		lo = INF
		hi = -INF
		for y in N:
			var row := data.slice(y * N, (y + 1) * N)
			var sorted := row.duplicate()
			sorted.sort()
			lo = minf(lo, sorted[0])
			hi = maxf(hi, sorted[N - 1])
		flat = lo == 0.0 and hi == 0.0
	var img := Image.create_from_data(N, N, false, Image.FORMAT_RF, data.to_byte_array())
	if texture == null:
		texture = ImageTexture.create_from_image(img)
	else:
		texture.update(img)
	version += 1
	changed.emit()


## Heights in a chunk's square (cells), for deciding how finely to draw it.
func range_in(r: Rect2i) -> Vector2:
	var a := INF
	var b := -INF
	r = r.intersection(Rect2i(0, 0, N, N))
	for y in range(r.position.y, r.end.y):
		var row := data.slice(y * N + r.position.x, y * N + r.end.x)
		for v in row:
			a = minf(a, v)
			b = maxf(b, v)
	return Vector2(a, b)


# --- saving ------------------------------------------------------------------------------------

func to_dict() -> Dictionary:
	if flat:
		return {}
	var raw := data.to_byte_array()
	return {"n": N, "span": span, "heights": Marshalls.raw_to_base64(raw.compress(FileAccess.COMPRESSION_ZSTD)), "size": raw.size()}


## Reads what to_dict() wrote; `world_span` is the current world's size.
func from_dict(d: Dictionary, world_span: float) -> void:
	span = maxf(10.0, world_span)
	data.fill(0.0)
	var b64 := String(d.get("heights", ""))
	if b64 != "" and int(d.get("n", 0)) == N:
		var raw := Marshalls.base64_to_raw(b64).decompress(int(d.get("size", N * N * 4)), FileAccess.COMPRESSION_ZSTD)
		if raw.size() == N * N * 4:
			data = raw.to_float32_array()
			var saved := float(d.get("span", span))
			if not is_equal_approx(saved, span):
				var keep := span
				span = saved
				rebuild()
				set_span(keep)
				return
	rebuild()


## The world was resized: keeps the hills where they are on the ground.
func set_span(new_span: float) -> void:
	new_span = maxf(10.0, new_span)
	if is_equal_approx(new_span, span):
		return
	if not flat:
		var old := data.duplicate()
		var old_span := span
		span = new_span
		for y in N:
			for x in N:
				var p := world_of(Vector2(x + 0.5, y + 0.5))
				var c := (p / old_span + Vector2(0.5, 0.5)) * N - Vector2(0.5, 0.5)
				if c.x < -0.5 or c.y < -0.5 or c.x > N - 0.5 or c.y > N - 0.5:
					data[y * N + x] = 0.0
					continue
				var ix := floori(c.x)
				var iy := floori(c.y)
				var fx := c.x - ix
				var fy := c.y - iy
				var g := func(i: int, j: int) -> float: return old[clampi(j, 0, N - 1) * N + clampi(i, 0, N - 1)]
				data[y * N + x] = lerpf(lerpf(g.call(ix, iy), g.call(ix + 1, iy), fx), lerpf(g.call(ix, iy + 1), g.call(ix + 1, iy + 1), fx), fy)
	span = new_span
	rebuild()

func highest_in(r: Rect2) -> float:
	if flat: return 0.0
	var m:=-INF
	for fy in [0.0,0.5,1.0]:
		for fx in [0.0,0.5,1.0]:
			m=maxf(m,height_at(r.position+r.size*Vector2(fx,fy)))
	var cells:=cells_of(r)
	for y in range(cells.position.y,cells.end.y):
		for x in range(cells.position.x,cells.end.x):
			if r.has_point(world_of(Vector2(x+0.5,y+0.5))):
				m=maxf(m,data[y*N+x])
	return m
