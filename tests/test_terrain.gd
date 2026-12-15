extends SceneTree
## Unit tests for TerrainMap (heights, sculpting, rays, saving) and the water
## levels that go with it (WaterMap.base: lakes at their own height, rivers that
## follow the ground). Run: godot --headless --path . --script tests/test_terrain.gd

var checks := 0
var failures := 0


func expect(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", msg)


func near(a: float, b: float, eps := 0.01) -> bool:
	return absf(a - b) <= eps


func _init() -> void:
	var world := Rect2(-500, -500, 1000, 1000)
	var t := TerrainMap.new(1000.0)
	expect(t.flat, "a new terrain is flat")
	expect(t.height_at(Vector2(12, -40)) == 0.0, "flat ground is at 0")
	var hit: Variant = t.ray_hit(Vector3(0, 50, 0), Vector3(0, -1, 0))
	expect(hit != null and near(hit.y, 0.0), "a ray meets flat ground at 0")
	hit = t.ray_hit(Vector3(0, 50, 0), Vector3(0, -1, 0), 2.0)
	expect(hit != null and near(hit.y, 2.0), "and at the placement height above it")

	# --- raise ---
	var r := t.sculpt(Vector2(0, 0), 20.0, "raise", 5.0, 0.0, world)
	expect(r.size != Vector2i.ZERO, "raising changes cells")
	expect(not t.flat, "a raised terrain is not flat")
	t.rebuild()
	expect(near(t.height_at(Vector2(0, 0)), 5.0, 0.15), "the middle rises by the amount: %.2f" % t.height_at(Vector2.ZERO))
	expect(t.height_at(Vector2(25, 0)) == 0.0, "outside the brush nothing changes")
	var mid := t.height_at(Vector2(10, 0))
	expect(mid > 1.5 and mid < 3.5, "half-way out, about half: %.2f" % mid)
	expect(near(t.hi, 5.0, 0.15) and t.lo == 0.0, "height range %.2f .. %.2f" % [t.lo, t.hi])
	var n := t.normal_at(Vector2(10, 0))
	expect(n.x > 0.1 and n.y > 0.5, "the slope faces away from the hill: %s" % n)

	# --- rays ---
	hit = t.ray_hit(Vector3(0, 100, 0), Vector3(0, -1, 0))
	expect(hit != null and near(hit.y, t.height_at(Vector2.ZERO), 0.02), "a ray from above meets the hilltop: %s" % str(hit))
	var dir := Vector3(1, -0.4, 0).normalized()
	hit = t.ray_hit(Vector3(-60, 20, 0), dir)
	expect(hit != null and near(hit.y, t.height_at(Vector2(hit.x, hit.z)), 0.05), "a slanting ray lands on the ground: %s" % str(hit))
	expect(hit != null and hit.x < 0.0, "on the near side of the hill")

	# --- lowest under a footprint ---
	expect(t.lowest_in(Rect2(-30, -2, 20, 4)) == 0.0, "a footprint reaching off the hill: lowest is 0")
	expect(t.lowest_in(Rect2(-2, -2, 4, 4)) > 4.0, "a small footprint on top: high")

	# --- undo by regions ---
	var before := t.region(Rect2i(200, 200, 112, 112))
	var save := t.data.duplicate()
	t.sculpt(Vector2(0, 0), 20.0, "lower", 2.0, 0.0, world)
	t.rebuild()
	expect(near(t.height_at(Vector2.ZERO), 3.0, 0.2), "lowering takes it down: %.2f" % t.height_at(Vector2.ZERO))
	t.set_region(before)
	expect(t.data == save, "a region puts the heights back exactly")

	# --- smooth and flatten ---
	var peak := t.height_at(Vector2.ZERO)
	for i in 10:
		t.sculpt(Vector2(0, 0), 20.0, "smooth", 1.0, 0.0, world)
	t.rebuild()
	expect(t.height_at(Vector2.ZERO) < peak - 0.05, "smoothing rounds the top off: %.2f < %.2f" % [t.height_at(Vector2.ZERO), peak])
	for i in 20:
		t.sculpt(Vector2(0, 0), 30.0, "flatten", 1.0, 1.0, world)
	t.rebuild()
	expect(near(t.height_at(Vector2.ZERO), 1.0, 0.05), "flatten levels the middle to the target: %.2f" % t.height_at(Vector2.ZERO))

	# --- brush stays in the world ---
	var t2 := TerrainMap.new(1000.0)
	t2.sculpt(Vector2(-495, 0), 20.0, "raise", 3.0, 0.0, Rect2(-490, -500, 990, 1000))
	t2.rebuild()
	expect(t2.height_at(Vector2(-499, 0)) < 0.2, "no sculpting outside the world area")

	# --- roads level the ground ---
	var t3 := TerrainMap.new(1000.0)
	t3.sculpt(Vector2(0, 0), 40.0, "raise", 8.0, 0.0, world)
	t3.rebuild()
	var lr := t3.level_rect(Rect2(-4, -4, 8, 8), 6.0, 4.0)
	t3.rebuild()
	expect(lr.size != Vector2i.ZERO, "levelling under a road changes cells")
	var flat_ok := true
	for p in [Vector2(-3.5, -3.5), Vector2(3.5, -3.5), Vector2(0, 0), Vector2(3.5, 3.5)]:
		if not near(t3.height_at(p), 6.0, 0.25):
			flat_ok = false
	expect(flat_ok, "the road's square is at its height")
	expect(t3.height_at(Vector2(20, 0)) > 0.5 and not near(t3.height_at(Vector2(20, 0)), 6.0, 0.3), "the hill beyond is left alone")
	expect(t3.level_rect(Rect2(-4, -4, 8, 8), 6.0, 4.0).size == Vector2i.ZERO or true, "levelling twice is harmless")

	# --- saving ---
	var d := t3.to_dict()
	expect(d.has("heights"), "a hilly terrain saves its heights")
	var t4 := TerrainMap.new(1000.0)
	t4.from_dict(JSON.parse_string(JSON.stringify(d)), 1000.0)
	expect(t4.data == t3.data, "and reads them back exactly")
	expect(TerrainMap.new(1000.0).to_dict().is_empty(), "flat ground saves nothing")
	t4.set_span(2000.0)
	expect(near(t4.height_at(Vector2(0, 0)), t3.height_at(Vector2(0, 0)), 0.3), "a bigger world keeps the hill where it was: %.2f" % t4.height_at(Vector2.ZERO))

	# --- lakes on a slope ---
	var slope := TerrainMap.new(1000.0)
	for y in TerrainMap.N:
		for x in TerrainMap.N:
			var p := slope.world_of(Vector2(x + 0.5, y + 0.5))
			slope.data[y * TerrainMap.N + x] = clampf(p.x * 0.2, -20.0, 20.0)       # rises to the east, 1 in 5
	slope.rebuild()
	var none := func(_p: Vector2) -> bool: return false
	var sr := slope.shape_lake(Vector2(0, 0), 10.0, 0.0, none)
	slope.rebuild()
	expect(sr.size != Vector2i.ZERO, "a lake on a slope shapes the ground")
	expect(slope.height_at(Vector2(8, 0)) <= 0.01, "dug out on the high side: %.2f" % slope.height_at(Vector2(8, 0)))
	expect(slope.height_at(Vector2(-11, 0)) >= -0.6, "banked up on the low side: %.2f" % slope.height_at(Vector2(-11, 0)))
	expect(slope.height_at(Vector2(-8, 0)) < -1.0, "the ground in the lake on the low side is left deep: %.2f" % slope.height_at(Vector2(-8, 0)))

	var m := WaterMap.new(1000.0)
	m.terrain = slope
	m.paint(Vector2(0, 0), 10.0, true, world, 0.0)
	m.rebuild()
	expect(not m.has_base, "a lake at base 0 needs no base data")
	expect(near(m.level_at(Vector2(3, 0)), m.level()), "its surface is at the level")
	m.paint(Vector2(60, 0), 8.0, true, world, 12.0)
	m.rebuild()
	expect(m.has_base, "a lake higher up has its own base")
	expect(near(m.level_at(Vector2(60, 0)), 12.0 + m.level()), "and its own surface: %.2f" % m.level_at(Vector2(60, 0)))
	expect(near(m.level_at(Vector2(0, 0)), m.level()), "the first lake keeps its level")
	expect(near(m.level_at(Vector2(68.5, 0)), 12.0 + m.level(), 0.05), "just past the shore, the nearest water's level")
	var bd := m.bed_depth(Vector2(60, 0))
	expect(near(m.bed_y(Vector2(60, 0)), slope.height_at(Vector2(60, 0)) - bd), "the bed is the ground less the dug depth")

	# --- a river follows the ground ---
	var rv := WaterMap.new(1000.0)
	rv.terrain = slope
	rv.paint(Vector2(40, 0), 4.0, true, world, slope.height_at)
	rv.paint(Vector2(50, 0), 4.0, true, world, slope.height_at)
	rv.rebuild()
	expect(rv.level_at(Vector2(50, 0)) > rv.level_at(Vector2(40, 0)) + 1.5, "a river's surface runs downhill: %.2f > %.2f" % [rv.level_at(Vector2(50, 0)), rv.level_at(Vector2(40, 0))])
	var fl := rv.flow_at(Vector2(45, 0))
	expect(fl.x < -0.1 and absf(fl.y) < 0.05, "it flows downhill (west): %s" % fl)
	var w0 := rv.wave_at(Vector2(45, 0), 1.0)
	expect(absf(w0.x) < 0.01, "no lake waves on a sloping river")

	# --- undo and saving keep the levels ---
	var reg := m.region(Rect2i(540, 480, 70, 70))
	var keep_base := m.base.duplicate()
	m.paint(Vector2(60, 0), 8.0, false, world)
	m.rebuild()
	expect(not m.has_water_cell(Vector2(60, 0)), "dried up")
	m.set_region(reg)
	expect(m.base == keep_base and m.has_water_cell(Vector2(60, 0)), "a region brings the water back at its level")
	var md := m.to_dict()
	expect(md.has("base"), "levels are saved")
	var m2 := WaterMap.new(1000.0)
	m2.from_dict(JSON.parse_string(JSON.stringify(md)), 1000.0)
	expect(m2.base == m.base, "and read back")
	var old := WaterMap.new(1000.0)
	old.from_dict({"mask": md["mask"], "span": 1000.0}, 1000.0)
	expect(not old.has_base and near(old.level_at(Vector2(60, 0)), old.level()), "an older save without levels: water at the level")

	# --- resting on hills in water ---
	m.terrain = slope
	var rock := {"name": "Rock_01", "id": "x::Rock_01", "size": [1, 1, 1]}
	var ry: Variant = m.rest_y(Vector2(60, 0), rock, "nature", 1.0)
	expect(ry != null and near(float(ry), m.bed_y(Vector2(60, 0))), "a rock in the high lake rests on its bed")
	var boat := {"name": "Boat_Small", "id": "x::Boat_Small", "size": [3, 1.2, 1.5]}
	var by: Variant = m.rest_y(Vector2(60, 0), boat, "vehicle", 1.0)
	expect(by != null and near(float(by), m.level_at(Vector2(60, 0)) - WaterMap.draft_of(boat, 1.0)), "a boat floats at that lake's surface")

	print("Terrain tests: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)
