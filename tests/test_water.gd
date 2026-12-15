extends SceneTree
## Unit tests for WaterMap (painting, the lake bed, waves, saving, resizing) and
## where objects rest in water. Run: godot --headless --path . --script tests/test_water.gd

var failures := 0
var checks := 0


func expect(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", msg)


func _init() -> void:
	var world := Rect2(-500, -500, 1000, 1000)
	var m := WaterMap.new(1000.0)
	expect(m.empty, "a new map has no water")
	expect(m.bed_depth(Vector2.ZERO) == 0.0, "no bed without water")
	expect(m.texture != null and m.texture.get_width() == WaterMap.N, "mask texture %s" % m.texture)

	# --- painting and the bed ---
	var before := m.mask.duplicate()
	var r := m.paint(Vector2.ZERO, 100.0, true, world)
	m.rebuild()
	expect(not m.empty, "painted water")
	expect(r.size.x > 190 and r.size.x < 215, "changed cells span the circle: %s" % r)
	var d0 := m.bed_depth(Vector2.ZERO)
	var d50 := m.bed_depth(Vector2(50, 0))
	var d90 := m.bed_depth(Vector2(90, 0))
	var d99 := m.bed_depth(Vector2(99, 0))
	expect(d0 > 1.5 and d0 <= float(m.setting("depth")) + 0.001, "lake centre is deep: %.2f" % d0)
	expect(d0 >= d50 and d50 > d90 and d90 > d99, "deeper away from the shore: %.2f %.2f %.2f %.2f" % [d0, d50, d90, d99])
	expect(m.bed_depth(Vector2(104, 0)) == 0.0, "dry just outside the shore: %.3f" % m.bed_depth(Vector2(104, 0)))
	expect(m.bed_depth(Vector2(300, 300)) == 0.0, "dry far away")
	expect(m.is_water(Vector2(60, 0)) and not m.is_water(Vector2(150, 0)), "is_water inside and outside")
	expect(m.water_depth(Vector2(99.5, 0)) < 0.2, "the water is shallow at the edge: %.3f" % m.water_depth(Vector2(99.5, 0)))
	m.paint(Vector2(300, 300), 6.0, true, world)
	m.rebuild()
	var pond := m.bed_depth(Vector2(300, 300))
	expect(pond > 0.0 and pond < d0 * 0.6, "a pond is shallower than a big lake: %.2f vs %.2f" % [pond, d0])
	expect(m.openness(Vector2.ZERO) > m.openness(Vector2(300, 300)), "the lake is more open than the pond")
	var tiny := WaterMap.new(1000.0)
	tiny.paint(Vector2(-200, 140), 1.0, true, world)
	tiny.rebuild()
	expect(not tiny.empty, "a single small dab counts as water")
	var occ := tiny.occupied(16)
	expect(occ.size() == 1 and occ.has(Vector2i(int((-200.0 / 1000.0 + 0.5) * 16), int((140.0 / 1000.0 + 0.5) * 16))), "its chunk is found: %s" % [occ.keys()])

	# --- the world's edge stops the brush ---
	var small := Rect2(-50, -50, 100, 100)
	var m2 := WaterMap.new(1000.0)
	m2.paint(Vector2(45, 0), 20.0, true, small)
	m2.rebuild()
	expect(m2.mask.get_pixelv(Vector2i(m2.uv_of(Vector2(49, 0)) * WaterMap.N)).r > 0.5, "painted inside the world")
	expect(m2.mask.get_pixelv(Vector2i(m2.uv_of(Vector2(55, 0)) * WaterMap.N)).r < 0.5, "not painted past the world's edge")

	# --- region undo ---
	var tmp := WaterMap.new(1000.0)
	tmp.mask = before
	var grown := r.grow(4)
	var undo := tmp.region(grown)
	var redo := m.region(grown)
	m.set_region(undo)
	expect(m.bed_depth(Vector2.ZERO) == 0.0, "undo takes the lake back out")
	expect(not m.empty, "the pond is still there after undoing the lake")
	m.set_region(redo)
	expect(absf(m.bed_depth(Vector2.ZERO) - d0) < 0.001, "redo puts the lake back")

	# --- drying up ---
	var m3 := WaterMap.new(1000.0)
	m3.paint(Vector2.ZERO, 40.0, true, world)
	m3.paint(Vector2.ZERO, 15.0, false, world)
	m3.rebuild()
	expect(not m3.is_water(Vector2.ZERO), "dried the middle: an island")
	expect(m3.is_water(Vector2(30, 0)), "the ring is still water")

	# --- waves ---
	var ws := m.waves()
	expect(ws.size() == 6, "six waves")
	var amp := 0.0
	for w in ws:
		amp += (w[0] as Vector4).w
	var calm_amp := amp
	var hmax := 0.0
	for i in 200:
		var p := Vector2(randf_range(-80, 80), randf_range(-80, 80))
		hmax = maxf(hmax, absf(m.wave_at(p, randf() * 100.0).x))
	expect(hmax <= amp + 0.0001, "waves stay within their amplitude: %.3f <= %.3f" % [hmax, amp])
	expect(m.wave_at(Vector2(200, 0), 3.0) == Vector3.ZERO, "no waves on land")
	m.settings["wind"] = 1.0
	amp = 0.0
	for w in m.waves():
		amp += (w[0] as Vector4).w
	expect(amp > calm_amp * 5.0, "strong wind makes bigger waves: %.2f vs %.2f" % [amp, calm_amp])
	expect(absf(m.wave_at(Vector2(300, 300), 2.0).x) <= absf(amp * 0.3) + 0.001, "a pond stays calmer")
	var w0: Vector4 = m.waves()[0][1]
	expect(absf(w0.x - sqrt(9.81 * TAU / w0.w)) < 0.0001, "deep-water speed: omega = sqrt(g k)")

	# --- saving ---
	m.settings["clarity"] = 0.9
	var d := m.to_dict()
	expect(d.has("mask") and d.has("wind") and d.has("clarity"), "saves the mask and changed settings: %s" % [d.keys()])
	expect(not d.has("depth"), "default settings are not written")
	var json: Dictionary = JSON.parse_string(JSON.stringify(d))
	var back := WaterMap.new(1000.0)
	back.from_dict(json, 1000.0)
	expect(back.mask.get_data() == m.mask.get_data(), "the mask round-trips")
	expect(float(back.setting("clarity")) == 0.9 and float(back.setting("wind")) == 1.0, "settings round-trip")
	expect(float(back.setting("depth")) == 6.0, "missing settings take their defaults")
	var none := WaterMap.new(1000.0)
	none.from_dict({}, 1000.0)
	expect(none.empty and none.to_dict().is_empty(), "no water writes nothing")

	# --- resizing the world ---
	var m4 := WaterMap.new(1000.0)
	m4.paint(Vector2(100, 0), 25.0, true, world)
	m4.rebuild()
	m4.set_span(2000.0)
	expect(m4.span == 2000.0, "span follows the world")
	expect(m4.is_water(Vector2(100, 0)), "the lake stays where it was")
	expect(not m4.is_water(Vector2(200, 0)) and not m4.is_water(Vector2(-100, 0)), "and does not grow or move")
	var saved := m4.to_dict()
	var m5 := WaterMap.new(1000.0)
	m5.from_dict(saved, 1000.0)
	expect(m5.is_water(Vector2(100, 0)), "a file saved at another size loads in place")

	# --- where objects rest ---
	var boat := {"id": "LowpolyVehicleMegaPack/Ships & Boats::Ship_003", "name": "Ship 003", "size": [6, 4, 14]}
	var boat2 := {"id": "list2_detailed::Boat_A", "name": "Boat A", "size": [2, 1.2, 5]}
	var house := {"id": "x::Shipping_Container", "name": "Shipping container", "size": [6, 3, 2.5]}
	var rock := {"id": "list2_detailed::Rock_A", "name": "Rock A", "size": [8, 6, 8]}
	expect(WaterMap.is_boat(boat) and WaterMap.is_boat(boat2), "boats and ships float")
	expect(not WaterMap.is_boat(house), "a shipping container is not a boat")
	expect(not WaterMap.is_boat({"id": "a::Relationship_Statue", "name": "Relationship statue"}), "word parts are not boats")
	var lake := WaterMap.new(1000.0)
	lake.paint(Vector2.ZERO, 120.0, true, world)
	lake.rebuild()
	var ry: Variant = lake.rest_y(Vector2.ZERO, boat, "vehicle", 1.0)
	expect(ry != null and absf(float(ry) - (lake.level() - WaterMap.draft_of(boat, 1.0))) < 0.0001, "a ship floats at its draft: %s" % ry)
	ry = lake.rest_y(Vector2.ZERO, rock, "nature", 1.0)
	expect(ry != null and absf(float(ry) + lake.bed_depth(Vector2.ZERO)) < 0.0001, "a rock sinks to the bed: %s" % ry)
	expect(lake.rest_y(Vector2.ZERO, {"id": "b::House", "name": "House"}, "building", 1.0) == null, "buildings are not moved by water")
	expect(lake.rest_y(Vector2(300, 0), rock, "nature", 1.0) == null, "on land nothing changes")
	var edge := Vector2(118.0, 0)
	var liner := {"id": "x::Ship_Liner", "name": "Ship liner", "size": [12, 26, 60]}   # 2.5 m draft
	ry = lake.rest_y(edge, liner, "vehicle", 1.0)
	expect(ry != null and absf(float(ry) + lake.bed_depth(edge)) < 0.0001, "a ship too big for the shallows sits on the bed: %s" % ry)

	# --- fish and other sea animals ---
	var trout := {"id": "Low Poly Fish Pack 40/Fish_Trout::file", "name": "Trout", "category": "Animals", "tags": ["fish", "sea-life"], "size": [0.9, 0.29, 0.14], "forward": "+x"}
	var shark := {"id": "Ocean Animals/shark::file", "name": "Shark", "category": "Animals", "tags": ["sea-life"], "size": [2.33, 1.98, 5.34], "forward": "+z"}
	var lobster := {"id": "Ocean Animals/lobster::file", "name": "Lobster", "category": "Animals", "tags": ["sea-life"], "size": [1.09, 0.42, 1.35]}
	var urchin := {"id": "Ocean Animals/sea urchin::file", "name": "Sea urchin", "category": "Animals", "tags": [], "size": [0.37, 0.37, 0.37]}
	var flounder := {"id": "p/Fish_Flounder::file", "name": "Flounder", "category": "Animals", "tags": ["fish"], "size": [0.72, 0.05, 0.34]}
	var market := {"id": "deli::Fish_Fillet", "name": "Fish fillet", "category": "Food", "tags": ["fish"], "size": [0.4, 0.1, 0.2]}
	expect(WaterMap.behaviour(trout, "prop") == "swim" and WaterMap.behaviour(shark, "prop") == "swim", "fish and sharks swim")
	expect(WaterMap.behaviour(lobster, "prop") == "sink" and WaterMap.behaviour(urchin, "prop") == "sink", "lobsters and urchins live on the bed")
	expect(WaterMap.behaviour({"id": "x::Goldfish_2", "name": "Goldfish", "category": "Animals"}, "prop") == "swim", "an animal named ...fish swims without tags")
	expect(WaterMap.behaviour(market, "prop") == "sink" and not WaterMap.is_sea_life(market), "fish on a market stall (Food) do not swim")
	expect(WaterMap.behaviour({"id": "farm::Cow", "name": "Cow", "category": "Animals"}, "prop") == "sink", "a cow is not sea life")
	expect(WaterMap.behaviour(trout.merged({"water": "none"}, true), "prop") == "none", "On water overrides a fish")
	expect(WaterMap.behaviour(market.merged({"water": "swim"}, true), "prop") == "swim", "anything can be told to swim")
	expect(WaterMap.forward_of(trout) == Vector3.RIGHT and WaterMap.forward_of(shark) == Vector3.BACK, "the pack says which way a fish faces")
	expect(WaterMap.forward_of({"size": [0.2, 0.3, 1.5]}) == Vector3.BACK, "without a rule: along its longer side")
	expect(WaterMap.swim_depth(flounder) > WaterMap.swim_depth(trout) and WaterMap.swim_depth({"name": "Flying Fish"}) < WaterMap.swim_depth(trout), "flatfish keep low, flying fish high")
	var mid := Vector2(0, 0)
	var lv := lake.level_at(mid)
	var bed := lake.bed_y(mid)
	ry = lake.rest_y(mid, trout, "prop", 1.0)
	expect(ry != null and float(ry) > bed + 0.05 and float(ry) + 0.29 < lv - 0.05, "a trout swims under the surface, above the bed: %.2f (bed %.2f, surface %.2f)" % [float(ry), bed, lv])
	expect(absf(float(ry) + 0.145 - (lv - 0.5 * (lv - bed))) < 0.01, "halfway down: %.2f" % (float(ry) + 0.145))
	var fl: Variant = lake.rest_y(mid, flounder, "prop", 1.0)
	expect(fl != null and float(fl) < float(ry), "a flounder swims lower than a trout")
	var big: Variant = lake.rest_y(mid, shark, "prop", 2.0)
	expect(big != null and float(big) >= bed - 0.0001 and float(big) + 1.98 * 2.0 <= lv + 0.0001, "a big shark keeps clear of the bed and the surface: %.2f" % float(big))
	ry = lake.rest_y(mid, lobster, "prop", 1.0)
	expect(ry != null and absf(float(ry) - bed) < 0.0001, "a lobster rests on the bed")
	var shore := Vector2(119.5, 0)
	expect(lake.swim_y(shore, shark, 1.0) == null, "too shallow at the shore for a shark: %s" % lake.swim_y(shore, shark, 1.0))
	ry = lake.rest_y(shore, shark, "prop", 1.0)
	expect(ry != null and absf(float(ry) - lake.bed_y(shore)) < 0.0001, "there it lies on the bed")
	expect(lake.rest_y(Vector2(300, 0), trout, "prop", 1.0) == null, "on land a fish is not moved by water")

	# --- the import rules for animal packs ---
	var rules := ImportRules.new()
	rules._setup({"keywords": {"Food": ["fish"]}, "category_priority": ["Food"]})
	var cat := rules.categorize(["Fish Trout"], {"category": "Animals"}, Vector3(0.9, 0.3, 0.14), "asset")
	expect(cat["category"] == "Animals", "a pack's category wins over 'fish' meaning food: %s" % cat["category"])
	expect(rules.categorize(["Fish Trout"], {}, Vector3(0.9, 0.3, 0.14), "asset")["category"] == "Food", "without it, a fish is food")
	var fr := {"rename": [["^Fish (.+)$", "$1"], ["^Legendary (.+)$", "$1 (legendary)"]]}
	expect(ImportRules.rename("Fish Trout", fr) == "Trout" and ImportRules.rename("Legendary Lava Fish", fr) == "Lava Fish (legendary)", "rename rules: %s" % ImportRules.rename("Legendary Lava Fish", fr))
	expect(ImportRules.rename("baracuda", {"rename": [["(?i)^baracuda$", "Barracuda"]]}) == "Barracuda" and ImportRules.rename("black deep sea fish", {"rename": []}) == "Black deep sea fish", "names start with a capital")
	expect(ImportRules.rename("tree a", {}) == "tree a", "names are left alone without rename rules")

	print("Water tests: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)
