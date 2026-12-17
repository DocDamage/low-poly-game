class_name WaterMap
extends RefCounted
## Where the world has water, and the lake bed under it.
##
## The Water tool paints a mask: one byte per cell over a square that covers the
## world (N × N cells, centred on the origin). The bed follows from the mask: it
## deepens with the distance from the shore, read from blurred copies of the mask
## (its mip levels), so a pond stays shallow and the middle of a big lake reaches
## the full depth. The GPU computes the same bed from the same mip levels
## (WaterShaders.FIELD), so a rock placed here rests on the bed you see.
##
## Heights: every water cell remembers `base`, the height of the land it was
## painted into (0 on flat ground, the ground under the brush for a river, the
## height at the stroke's start for a lake). The surface is `level` (a little
## below 0) under that; the bed is the ground (TerrainMap) less bed_depth(p).

signal changed

const N := 1024
const DEFAULTS := {
	"level": -0.35,        # the water surface, relative to the land it was painted into (m)
	"depth": 6.0,          # depth in the middle of a big lake (m)
	"wind": 0.3,           # 0 calm … 1 storm
	"wind_dir": 35.0,      # degrees, the direction the wind blows towards (0 = +X, 90 = +Z)
	"shallow": [0.12, 0.62, 0.56],
	"deep": [0.015, 0.10, 0.17],
	"clarity": 0.55,       # 0 murky … 1 clear
	"rain": 0.0,           # 0 dry … 1 downpour
}
## Wave set: wavelength factors, direction offsets (degrees) and shares of the steepness.
const WAVE_LEN := [1.0, 0.61, 0.43, 0.29, 0.19, 0.12]
const WAVE_DIR := [0.0, 27.0, -33.0, 52.0, -64.0, 81.0]
const WAVE_SHARE := [0.30, 0.24, 0.18, 0.12, 0.09, 0.07]

var span := 1000.0                 # metres the mask covers (a square centred on the origin)
var mask: Image                    # L8, N × N, 255 = water (only ever 0 or 255)
var base := PackedFloat32Array()   # N × N: the land height each water cell belongs to (0 where dry)
var base_texture: ImageTexture     # `base` with all its mip levels (half floats), for the shaders
var has_base := false              # some water cell has a base other than 0
var terrain: TerrainMap            # the ground's heights (null: flat at 0)
var settings := DEFAULTS.duplicate(true)
var texture: ImageTexture          # the mask with all its mip levels, for the shaders
var empty := true
var version := 0                   # bumped on every change of the mask

var _levels: Array = []            # Image per mip level (0 = mask), for sampling on the CPU
## A charted seabed (optional, see tools/bathymetry): LA8, L = sqrt(bed depth / bathy_max),
## A = where the chart applies. Where it applies it replaces the mask-based bed.
var bathy: Image
var bathy_texture: ImageTexture
var bathy_max := 0.0
var has_bathy := false
var _bathy_b64 := ""
var bathy_rev := 0
var _base_dirty := true


func _init(p_span: float = 1000.0) -> void:
	span = maxf(10.0, p_span)
	mask = Image.create(N, N, false, Image.FORMAT_L8)
	base.resize(N * N)
	base.fill(0.0)
	_base_dirty = true
	set_bathymetry("", 0.0)
	rebuild()


func cell_size() -> float:
	return span / float(N)


## World xz → mask uv (0..1).
func uv_of(p: Vector2) -> Vector2:
	return p / span + Vector2(0.5, 0.5)


func setting(key: String) -> Variant:
	return settings.get(key, DEFAULTS[key])


## The surface relative to the land the water belongs to (-bank).
func level() -> float:
	return float(setting("level"))


func ground_h(p: Vector2) -> float:
	return terrain.height_at(p) if terrain else 0.0


## Height of the water surface at p (where there is water; near it, the closest water's).
func level_at(p: Vector2) -> float:
	return base_at(p) + level()


## The land height the water at p belongs to: an average over the water cells
## next to p (the shader's level_at() does the same).
func base_at(p: Vector2) -> float:
	if not has_base:
		return 0.0
	var c := uv_of(p) * N - Vector2(0.5, 0.5)
	var ix := floori(c.x)
	var iy := floori(c.y)
	var fx := c.x - ix
	var fy := c.y - iy
	var sw := 0.0
	var sb := 0.0
	for j in 2:
		for i in 2:
			var x := clampi(ix + i, 0, N - 1)
			var y := clampi(iy + j, 0, N - 1)
			if mask.get_pixel(x, y).r > 0.5:
				var w := (fx if i == 1 else 1.0 - fx) * (fy if j == 1 else 1.0 - fy)
				sw += w
				sb += w * base[y * N + x]
	if sw > 0.0001:
		return sb / sw
	# No water right here: the nearest water cell around (a few metres).
	var best := INF
	var val := 0.0
	var cx := clampi(roundi(c.x), 0, N - 1)
	var cy := clampi(roundi(c.y), 0, N - 1)
	for r in range(1, 9):
		for y in range(maxi(0, cy - r), mini(N - 1, cy + r) + 1):
			for x in range(maxi(0, cx - r), mini(N - 1, cx + r) + 1):
				if maxi(absi(x - cx), absi(y - cy)) != r or mask.get_pixel(x, y).r < 0.5:
					continue
				var d := Vector2(x - cx, y - cy).length_squared()
				if d < best:
					best = d
					val = base[y * N + x]
		if best < INF:
			return val
	return 0.0


# --- painting ----------------------------------------------------------------------------

## Paints (or erases) a disc of water. Cells outside `limit` (the world area) are
## left dry. `base_of`: the land height the new water belongs to, a number (a lake)
## or a Callable(world point) -> height (a river). Returns the changed cells'
## rectangle (empty when nothing changed). Call rebuild() afterwards (once per
## frame is enough).
func paint(center: Vector2, radius: float, water: bool, limit: Rect2, base_of: Variant = 0.0) -> Rect2i:
	var cs := cell_size()
	var c := uv_of(center) * N
	var r := radius / cs
	var lim_a := uv_of(limit.position) * N
	var lim_b := uv_of(limit.end) * N
	var y0 := maxi(maxi(floori(c.y - r), ceili(lim_a.y - 0.001)), 0)
	var y1 := mini(mini(ceili(c.y + r), floori(lim_b.y + 0.001) - 1), N - 1)
	var col := Color(1, 1, 1) if water else Color(0, 0, 0)
	var box := Rect2i()
	for y in range(y0, y1 + 1):
		var dy := float(y) + 0.5 - c.y
		var h2 := r * r - dy * dy
		if h2 < 0.0:
			continue
		var h := sqrt(h2)
		var x0 := maxi(maxi(ceili(c.x - h - 0.5), ceili(lim_a.x - 0.001)), 0)
		var x1 := mini(mini(floori(c.x + h - 0.5), floori(lim_b.x + 0.001) - 1), N - 1)
		if x1 < x0:
			continue
		var row := Rect2i(x0, y, x1 - x0 + 1, 1)
		mask.fill_rect(row, col)
		if not water:
			for x in range(x0, x1 + 1):
				base[y * N + x] = 0.0
		elif base_of is Callable:
			for x in range(x0, x1 + 1):
				base[y * N + x] = float(base_of.call((Vector2(x + 0.5, y + 0.5) / N - Vector2(0.5, 0.5)) * span))
		else:
			var b := float(base_of)
			for x in range(x0, x1 + 1):
				base[y * N + x] = b
		box = row if box.size == Vector2i.ZERO else box.merge(row)
	if box.size != Vector2i.ZERO:
		_base_dirty = true
	return box


## The mask cells in `r` and their bases (for undo).
func region(r: Rect2i) -> Dictionary:
	return region_of(mask, base, r)


## The same, of copies taken before a stroke.
static func region_of(m: Image, b_all: PackedFloat32Array, r: Rect2i) -> Dictionary:
	r = r.intersection(Rect2i(0, 0, N, N))
	if r.size.x <= 0 or r.size.y <= 0:
		return {}
	var b := PackedFloat32Array()
	for y in range(r.position.y, r.end.y):
		b.append_array(b_all.slice(y * N + r.position.x, y * N + r.end.x))
	return {"rect": r, "data": m.get_region(r).get_data(), "base": b}


## Puts back cells taken with region(), then rebuilds.
func set_region(d: Dictionary) -> void:
	if d.is_empty():
		return
	var r: Rect2i = d["rect"]
	var img := Image.create_from_data(r.size.x, r.size.y, false, Image.FORMAT_L8, d["data"])
	mask.blit_rect(img, Rect2i(Vector2i.ZERO, r.size), r.position)
	var b: PackedFloat32Array = d.get("base", PackedFloat32Array())
	for y in r.size.y:
		for x in r.size.x:
			base[(r.position.y + y) * N + r.position.x + x] = b[y * r.size.x + x] if b.size() == r.size.x * r.size.y else 0.0
	_base_dirty = true
	rebuild()


## Puts back a mask and bases copied before a stroke (cancelling it).
func restore(m: Image, b: PackedFloat32Array) -> void:
	mask = m
	base = b
	_base_dirty = true
	rebuild()


## Is the cell under p painted as water?
func has_water_cell(p: Vector2) -> bool:
	var c := Vector2i((uv_of(p) * N).floor())
	if c.x < 0 or c.y < 0 or c.x >= N or c.y >= N:
		return false
	return mask.get_pixel(c.x, c.y).r > 0.5


func clear() -> void:
	set_bathymetry("", 0.0)
	mask.fill(Color(0, 0, 0))
	base.fill(0.0)
	_base_dirty = true
	rebuild()


## Recomputes the mip levels and the texture after the mask changed.
func rebuild() -> void:
	_levels = [mask]
	var chain := mask.get_data()
	var img := mask
	while img.get_width() > 1:
		img = img.duplicate()
		img.shrink_x2()
		_levels.append(img)
		chain.append_array(img.get_data())
	var full := Image.create_from_data(N, N, true, Image.FORMAT_L8, chain)
	if texture == null:
		texture = ImageTexture.create_from_image(full)
	else:
		texture.update(full)
	empty = mask.get_data().count(0) == N * N
	if _base_dirty:
		_base_dirty = false
		var had := has_base
		var raw := base.to_byte_array()
		has_base = raw.count(0) != raw.size()
		if has_base or had or base_texture == null:
			var bi := Image.create_from_data(N, N, false, Image.FORMAT_RF, raw)
			bi.convert(Image.FORMAT_RH)
			bi.generate_mipmaps()
			if base_texture == null:
				base_texture = ImageTexture.create_from_image(bi)
			else:
				base_texture.update(bi)
	version += 1
	changed.emit()


## Mip level `lv` as a small image (16 × 16 at level 6).
func level_image(lv: int) -> Image:
	return _levels[clampi(lv, 0, _levels.size() - 1)]


## Which of the n × n squares the map divides into have any water (n a power of two).
func occupied(n: int) -> Dictionary:
	var out := {}
	if empty:
		return out
	var lv := 3                        # 128 × 128: even a small dab still shows here
	var img: Image = _levels[lv]
	var w := img.get_width()
	var data := img.get_data()
	var per := maxi(1, w / n)
	for y in w:
		var row := data.slice(y * w, (y + 1) * w)
		if row.count(0) == w:
			continue
		for x in w:
			if row[x] > 0:
				out[Vector2i(x / per, y / per)] = true
	return out


# --- what floats, what sinks ------------------------------------------------------------------

## Layers that go down to the lake bed when placed in water.
const SINK_LAYERS := ["nature", "prop", "terrain", "furniture"]
static var _boat_re: RegEx
static var _sea_re: RegEx
static var _bed_re: RegEx
static var _deep_re: RegEx
static var _high_re: RegEx


## Does this catalog entry float? The asset's own *On water* setting decides;
## without one, boats and ships are found by name (or by tag, among vehicles).
static func is_boat(e: Dictionary) -> bool:
	return behaviour(e, String(e.get("layer", ""))) == "float"


## What water does to an object of this asset: "float" (boats), "swim" (fish and
## other sea animals, under the surface), "sink" (rocks, plants, props, and crabs,
## lobsters and urchins, go down to the bed) or "none" (stays at ground height).
## The asset's "water" setting (Properties ▸ Asset corrections ▸ On water) wins.
static func behaviour(e: Dictionary, layer: String) -> String:
	var set := String(e.get("water", ""))
	if set in ["float", "sink", "none", "swim"]:
		return set
	if looks_like_boat(e):
		return "float"
	if is_sea_life(e):
		return "sink" if _matches(e, _bed()) else "swim"
	return "sink" if SINK_LAYERS.has(layer) else "none"


## An animal that lives in water: in the Animals category, tagged as sea life or
## fish, or named like one (shark, squid, turtle...). Fish in the Food category
## (on a market stall) are not.
static func is_sea_life(e: Dictionary) -> bool:
	if String(e.get("category", "")) != "Animals":
		return false
	var tags: Array = e.get("tags", [])
	if tags.has("sea-life") or tags.has("fish"):
		return true
	if _sea_re == null:
		# Whole words ("Shark_02", "Sea urchin"), and any word ending in fish ("Goldfish").
		_sea_re = RegEx.create_from_string("(?i)(?<![a-z])(shark|squid|octopus|turtle|whale|dolphin|eel|ray|seal|crab|lobster|shrimp|urchin|starfish|seahorse|manta|orca)s?(?![a-z])|fish(es)?(?![a-z])")
	return _matches(e, _sea_re)


static func _bed() -> RegEx:
	if _bed_re == null:
		_bed_re = RegEx.create_from_string("(?i)(lobster|crab|urchin|starfish|sea ?star|coral|clam|oyster|mussel|snail|anemone|sponge|shell)")
	return _bed_re


static func _matches(e: Dictionary, re: RegEx) -> bool:
	var id := String(e.get("id", ""))
	return re.search(String(e.get("name", "")) + " " + (id.get_slice("::", 1) if id.contains("::") else id)) != null


## How far down a swimming animal keeps its middle, as a share of the water's depth:
## bottom fish (flatfish, groupers, deep-sea fish) near the bed, fast open-water fish
## (flying fish, marlin, mackerel) near the surface, the rest about halfway.
static func swim_depth(e: Dictionary) -> float:
	if _deep_re == null:
		_deep_re = RegEx.create_from_string("(?i)(deep ?sea|flounder|halibut|grouper|coelacanth|sturgeon|rock ?fish|paddlefish|catfish|(?<![a-z])ray(?![a-z])|napoleon|lionfish)")
		_high_re = RegEx.create_from_string("(?i)(flying|sunfish|mahi|sailfish|marlin|swordfish|tuna|mackerel|sardine|barracuda|baracuda)")
	if _matches(e, _deep_re):
		return 0.8
	if _matches(e, _high_re):
		return 0.25
	return 0.5


## Which way a model faces (its head), in its own axes: the pack's "forward" rule,
## else along its longer side.
static func forward_of(e: Dictionary) -> Vector3:
	match String(e.get("forward", "")):
		"+x": return Vector3.RIGHT
		"-x": return Vector3.LEFT
		"+z": return Vector3.BACK
		"-z": return Vector3.FORWARD
	var size := WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE)
	return Vector3.RIGHT if size.x >= size.z else Vector3.BACK


## Where a swimming animal (asset e at scale s) keeps its bottom at p: its middle
## at its swim depth, wholly under the surface and above the bed. null where the
## water is too shallow to swim in (it lies on the bed there).
func swim_y(p: Vector2, e: Dictionary, s: float) -> Variant:
	var size := WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE)
	var h := size.y * s
	var lv := level_at(p)
	var bed := bed_y(p)
	var d := lv - bed
	if d < h + 0.15:
		return null
	var mid := lv - clampf(swim_depth(e) * d, h * 0.5 + 0.08, d - h * 0.5 - 0.05)
	return mid - h * 0.5


## Name, id or (for vehicles) tags say boat or ship.
static func looks_like_boat(e: Dictionary) -> bool:
	if _boat_re == null:
		# Whole words, where "_" and digits count as gaps: "Ship_001", "Boat_A", "Ships & Boats".
		_boat_re = RegEx.create_from_string("(?i)(?<![a-z])(boat|ship|yacht|canoe|kayak|ferry|dinghy|sailboat|rowboat|tugboat|barge|catamaran|gondola|raft)s?(?![a-z])")
	var id := String(e.get("id", ""))
	if _boat_re.search(String(e.get("name", "")) + " " + (id.get_slice("::", 1) if id.contains("::") else id)) != null:
		return true
	if String(e.get("category", "")) == "Vehicles":
		for t in e.get("tags", []):
			if String(t).to_lower() in ["boat", "boats", "ship", "ships", "yacht", "canoe", "kayak", "ferry", "sailboat"]:
				return true
	return false


## How deep a boat of this size sits in the water.
static func draft_of(e: Dictionary, s: float) -> float:
	var size := WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]), Vector3.ONE)
	return clampf(size.y * s * 0.1, 0.12, 2.5)


## Where an object of this kind comes to rest at p when placed on the ground: on
## the bed (rocks, plants, props), afloat (boats), or null where water does not
## change it (dry land, and roads, buildings and vehicles, which stay level).
func rest_y(p: Vector2, e: Dictionary, layer: String, s: float) -> Variant:
	if empty:
		return null
	var bd := bed_depth(p)
	if bd <= 0.02:
		return null
	var bed := ground_h(p) - bd
	match behaviour(e, layer):
		"float":
			var draft := draft_of(e, s)
			var lv := level_at(p)
			return lv - draft if lv - bed > draft * 1.2 else bed
		"sink":
			return bed
		"swim":
			var sy: Variant = swim_y(p, e, s)
			return bed if sy == null else sy
	return null


# --- the bed -------------------------------------------------------------------------------

## 0 at the shore (b = 0.5) to 1 well inside the water, smooth (as wramp() in the shader).
static func _ramp(b: float) -> float:
	return smoothstep(0.5, 1.0, b)


## B-spline weights (the GPU's fast bicubic uses the same ones).
static func _bw(t: float) -> Array:
	var t2 := t * t
	var t3 := t2 * t
	return [(1.0 - t) * (1.0 - t) * (1.0 - t) / 6.0, (3.0 * t3 - 6.0 * t2 + 4.0) / 6.0,
		(-3.0 * t3 + 3.0 * t2 + 3.0 * t + 1.0) / 6.0, t3 / 6.0]


## Smooth (cubic B-spline) sample of mip level `lv` at uv, 0..1.
func sample(lv: int, uv: Vector2) -> float:
	var img: Image = _levels[lv]
	var sz := img.get_width()
	var x := uv.x * sz - 0.5
	var y := uv.y * sz - 0.5
	var ix := floori(x)
	var iy := floori(y)
	var wx := _bw(x - ix)
	var wy := _bw(y - iy)
	var s := 0.0
	for j in 4:
		var py := clampi(iy - 1 + j, 0, sz - 1)
		var row := 0.0
		for i in 4:
			row += float(wx[i]) * img.get_pixel(clampi(ix - 1 + i, 0, sz - 1), py).r
		s += float(wy[j]) * row
	return s


## How far below the ground the bed is at p, in metres (0 on dry land).
## Same formula as bed_depth() in WaterShaders.FIELD.
func bed_depth(p: Vector2) -> float:
	if empty:
		return 0.0
	var uv := uv_of(p)
	if uv.x < 0.0 or uv.y < 0.0 or uv.x > 1.0 or uv.y > 1.0:
		return 0.0
	var b1 := sample(1, uv)
	if b1 <= 0.5:
		return 0.0
	var s := _ramp(b1)
	if has_bathy:
		var c := _bathy_at(uv)
		if c.a > 0.5:
			return c.r * c.r * bathy_max
	var g := 0.25 + 0.2 * _ramp(sample(3, uv)) + 0.25 * _ramp(sample(5, uv)) + 0.3 * _ramp(sample(6, uv))
	return float(setting("depth")) * s * g


## Bilinear sample of the charted seabed (as the GPU's linear filter).
func _bathy_at(uv: Vector2) -> Color:
	var w := bathy.get_width()
	var x := clampf(uv.x * w - 0.5, 0.0, w - 1.0)
	var y := clampf(uv.y * w - 0.5, 0.0, w - 1.0)
	var ix := mini(int(x), w - 2)
	var iy := mini(int(y), w - 2)
	var fx := x - ix
	var fy := y - iy
	var top := bathy.get_pixel(ix, iy).lerp(bathy.get_pixel(ix + 1, iy), fx)
	var low := bathy.get_pixel(ix, iy + 1).lerp(bathy.get_pixel(ix + 1, iy + 1), fx)
	return top.lerp(low, fy)


## The deepest the bed goes anywhere (for culling boxes).
func max_depth() -> float:
	return maxf(float(setting("depth")), bathy_max if has_bathy else 0.0)


## Loads a charted seabed (base64 PNG from tools/bathymetry), or clears it ("").
func set_bathymetry(b64: String, deepest: float) -> void:
	_bathy_b64 = b64
	has_bathy = false
	var img := Image.create(2, 2, false, Image.FORMAT_LA8)
	if b64 != "" and deepest > 0.0:
		var loaded := Image.new()
		if loaded.load_png_from_buffer(Marshalls.base64_to_raw(b64)) == OK and loaded.get_width() >= 2:
			loaded.convert(Image.FORMAT_LA8)
			img = loaded
			has_bathy = true
	bathy = img
	bathy_max = deepest if has_bathy else 0.0
	if bathy_texture == null:
		bathy_texture = ImageTexture.create_from_image(img)
	else:
		bathy_texture.set_image(img)


## How open the water is around p: 0 in a pond or a narrow river, 1 out on a big lake.
func openness(p: Vector2) -> float:
	return _ramp(sample(6, uv_of(p))) if not empty else 0.0


## Height of the bed at p (the ground where it is dry).
func bed_y(p: Vector2) -> float:
	return ground_h(p) - bed_depth(p)


## Depth of water over the bed at p (0 on land or on a bank above the water).
func water_depth(p: Vector2) -> float:
	var bd := bed_depth(p)
	if bd <= 0.0:
		return 0.0
	return maxf(0.0, level_at(p) - (ground_h(p) - bd))


## Downhill slope of the water surface at p (0 on a lake; a river runs this way).
func flow_at(p: Vector2) -> Vector2:
	if not has_base:
		return Vector2.ZERO
	var e := 1.5
	return -Vector2(base_at(p + Vector2(e, 0)) - base_at(p - Vector2(e, 0)), base_at(p + Vector2(0, e)) - base_at(p - Vector2(0, e))) / (2.0 * e)


func is_water(p: Vector2, least := 0.05) -> bool:
	return water_depth(p) > least


# --- waves (the shader gets the same numbers) -----------------------------------------------

## The six Gerstner waves for the current wind: [Vector4(dir.x, dir.z, k, amplitude),
## Vector4(omega, phase, 0, wavelength)] per wave.
func waves() -> Array:
	var wind := clampf(float(setting("wind")), 0.0, 1.0)
	var base := lerpf(1.6, 24.0, pow(wind, 1.3))
	var steep := lerpf(0.06, 0.55, wind)
	var out := []
	for i in WAVE_LEN.size():
		var L: float = base * float(WAVE_LEN[i])
		var k := TAU / L
		var a := deg_to_rad(float(setting("wind_dir")) + float(WAVE_DIR[i]))
		var amp := steep * float(WAVE_SHARE[i]) / k
		out.append([Vector4(cos(a), sin(a), k, amp), Vector4(sqrt(9.81 * k), float(i) * 1.7, 0.0, L)])
	return out


## Wave height and slope at p and time t (with the same damping near the shore
## and in small ponds as the shader). Returns Vector3(height, d/dx, d/dz).
func wave_at(p: Vector2, t: float) -> Vector3:
	var depth := water_depth(p)
	var att := smoothstep(0.0, 2.0, depth) * lerpf(0.3, 1.0, openness(p)) * (1.0 - smoothstep(0.01, 0.06, flow_at(p).length()))
	var h := 0.0
	var dx := 0.0
	var dz := 0.0
	for w in waves():
		var a: Vector4 = w[0]
		var b: Vector4 = w[1]
		var ph := a.z * (a.x * p.x + a.y * p.y) - b.x * t + b.y
		h += a.w * sin(ph)
		var c := a.w * a.z * cos(ph)
		dx += a.x * c
		dz += a.y * c
	return Vector3(h, dx, dz) * att


# --- saving ------------------------------------------------------------------------------------

func to_dict() -> Dictionary:
	var d := {}
	for k in DEFAULTS:
		if settings.get(k) != DEFAULTS[k]:
			d[k] = settings[k]
	if not empty:
		d["span"] = span
		d["mask"] = Marshalls.raw_to_base64(mask.save_png_to_buffer())
		if has_base:
			var raw := base.to_byte_array()
			d["base"] = Marshalls.raw_to_base64(raw.compress(FileAccess.COMPRESSION_ZSTD))
			d["base_size"] = raw.size()
		if has_bathy:
			d["bathymetry"] = _bathy_b64
			d["bed_max"] = bathy_max
			d["bathy_rev"] = bathy_rev
	return d


## Reads what to_dict() wrote; `world_span` is the current world's size.
func from_dict(d: Dictionary, world_span: float) -> void:
	settings = DEFAULTS.duplicate(true)
	for k in DEFAULTS:
		if d.has(k):
			settings[k] = d[k]
	span = maxf(10.0, world_span)
	set_bathymetry(String(d.get("bathymetry", "")), float(d.get("bed_max", 0.0)))
	bathy_rev = int(d.get("bathy_rev", 1))
	mask.fill(Color(0, 0, 0))
	base.fill(0.0)
	_base_dirty = true
	var b64 := String(d.get("mask", ""))
	if b64 != "":
		var img := Image.new()
		if img.load_png_from_buffer(Marshalls.base64_to_raw(b64)) == OK:
			img.convert(Image.FORMAT_L8)
			if img.get_width() != N or img.get_height() != N:
				img.resize(N, N, Image.INTERPOLATE_NEAREST)
			mask = img
			_binarize()
			var bb := String(d.get("base", ""))
			if bb != "":
				var raw := Marshalls.base64_to_raw(bb).decompress(int(d.get("base_size", N * N * 4)), FileAccess.COMPRESSION_ZSTD)
				if raw.size() == N * N * 4:
					base = raw.to_float32_array()
			var saved := float(d.get("span", span))
			if not is_equal_approx(saved, span):
				var keep := span
				span = saved
				rebuild()
				set_span(keep)
				return
	rebuild()


## The world was resized: keeps the water where it is on the ground.
func set_span(new_span: float) -> void:
	new_span = maxf(10.0, new_span)
	if is_equal_approx(new_span, span):
		return
	if not empty:
		var sz := int(round(N * span / new_span))
		var off := (N - sz) / 2
		var fit := func(src: Image, fmt: int) -> Image:
			var old := src.duplicate()
			old.resize(maxi(1, sz), maxi(1, sz), Image.INTERPOLATE_NEAREST)
			var fresh := Image.create(N, N, false, fmt)
			if sz <= N:
				fresh.blit_rect(old, Rect2i(0, 0, sz, sz), Vector2i(off, off))
			else:
				fresh.blit_rect(old, Rect2i(-off, -off, N, N), Vector2i.ZERO)
			return fresh
		mask = fit.call(mask, Image.FORMAT_L8)
		var bi: Image = fit.call(Image.create_from_data(N, N, false, Image.FORMAT_RF, base.to_byte_array()), Image.FORMAT_RF)
		base = bi.get_data().to_float32_array()
		_base_dirty = true
	set_bathymetry("", 0.0)    # the chart was drawn for the old size
	span = new_span
	rebuild()


## Mask cells are water (255) or not (0), nothing between (older saves had grey edges).
func _binarize() -> void:
	var data := mask.get_data()
	if data.count(0) + data.count(255) == data.size():
		return
	for i in data.size():
		data[i] = 255 if data[i] >= 128 else 0
	mask = Image.create_from_data(N, N, false, Image.FORMAT_L8, data)
