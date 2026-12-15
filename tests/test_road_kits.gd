extends SceneTree
## Unit tests for RoadKits (road autotiling). Run:
## godot --headless --path . --script tests/test_road_kits.gd

var failures := 0
var checks := 0
const N := RoadKits.N
const E := RoadKits.E
const S := RoadKits.S
const W := RoadKits.W


func expect(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", msg)


func cells(list: Array) -> Dictionary:
	var d := {}
	for c in list:
		d[c] = true
	return d


func _init() -> void:
	# Turning +90° about Y carries N to W, E to N, S to E, W to S.
	expect(RoadKits.rotate_mask(N, 1) == W, "N +90 = W")
	expect(RoadKits.rotate_mask(E, 1) == N, "E +90 = N")
	expect(RoadKits.rotate_mask(S, 1) == E, "S +90 = E")
	expect(RoadKits.rotate_mask(W, 1) == S, "W +90 = S")
	expect(RoadKits.rotate_mask(N | E, 1) == (N | W), "NE +90 = NW")
	expect(RoadKits.rotate_mask(N | E, 4) == (N | E), "four turns = none")
	expect(RoadKits.rotate_mask(N | E, -1) == (E | S), "-90 = +270")
	# The same rule as Basis(UP, +90°): +X (east) goes to -Z (north).
	var b := Basis(Vector3.UP, deg_to_rad(90.0))
	expect((b * Vector3(1, 0, 0)).distance_to(Vector3(0, 0, -1)) < 0.001, "Basis +90 turns east to north")
	# Kinds for every mask
	var want := {0: "single", N: "end", E: "end", N | S: "straight", E | W: "straight", N | E: "corner",
		S | W: "corner", N | E | S: "t", E | S | W: "t", 15: "cross"}
	for m in want:
		expect(RoadKits.kind_of(m) == want[m], "kind of %d = %s, got %s" % [m, want[m], RoadKits.kind_of(m)])
	expect(RoadKits.mask_of("nesw") == 15 and RoadKits.mask_of("NS") == (N | S), "mask_of")

	# The shipped kits are well formed.
	var kits := RoadKits.load_kits("")
	expect(kits.size() >= 1, "data/road_kits.json lists kits")
	for k in kits:
		expect(String(k["problem"]) == "", "kit %s: %s" % [k["id"], k["problem"]])
	var street: Dictionary = kits[0]

	# Every neighbour pattern gets a piece that connects exactly to those neighbours.
	var steps := RoadKits.STEP
	for m in 16:
		var roads := {Vector2i.ZERO: true}
		for side in RoadKits.SIDES:
			if m & side:
				roads[steps[side]] = true
		var k := street.duplicate(true)
		k["pieces"].erase("approach")
		var p := RoadKits.choose(k, Vector2i.ZERO, roads)
		expect(p["kind"] == RoadKits.kind_of(m), "mask %d kind %s" % [m, p["kind"]])
		if m != 0:
			var piece: Dictionary = k["pieces"][p["kind"]]
			var got := RoadKits.rotate_mask(piece["mask"], int(p["rot"]) / 90)
			expect(got == m, "mask %d: %s turned %d° connects %d" % [m, p["kind"], int(p["rot"]), got])

	# A straight next to a junction gets the crosswalk piece, crosswalk facing it.
	# T at (0,0) with arms west, east and south; (0,1) is a straight N-S whose
	# north neighbour is the junction.
	var t_roads := cells([Vector2i(0, 0), Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(0, 2)])
	var a := RoadKits.choose(street, Vector2i(0, 1), t_roads)
	expect(a["kind"] == "approach", "straight beside a T = approach, got %s" % a["kind"])
	var ap: Dictionary = street["pieces"]["approach"]
	var q := int(a["rot"]) / 90
	expect(RoadKits.rotate_mask(ap["mask"], q) == (N | S), "approach runs N-S")
	expect(RoadKits.rotate_mask(ap["zebra_mask"], q) == N, "approach zebra faces the junction (N)")
	expect(RoadKits.choose(street, Vector2i(0, 0), t_roads)["kind"] == "t", "junction stays a T")
	var e := RoadKits.choose(street, Vector2i(0, 2), t_roads)
	expect(e["kind"] == "end", "far end = end")
	expect(RoadKits.rotate_mask(street["pieces"]["end"]["mask"], int(e["rot"]) / 90) == N, "end opens north")
	# East arm (1,0): an end, not an approach (it has one neighbour).
	expect(RoadKits.choose(street, Vector2i(1, 0), t_roads)["kind"] == "end", "1-tile arm = end")
	# Lone tile
	expect(RoadKits.choose(street, Vector2i(5, 5), {Vector2i(5, 5): true})["kind"] == "single", "lone tile = single")

	# Strokes: an L along the longer axis first, then the other; rectangles fill.
	var l := RoadKits.stroke_cells(Vector2i(0, 0), Vector2i(3, 1), false)
	expect(l == [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(3, 0), Vector2i(3, 1)], "L x-first: %s" % [l])
	l = RoadKits.stroke_cells(Vector2i(0, 0), Vector2i(-1, -3), false)
	expect(l == [Vector2i(0, 0), Vector2i(0, -1), Vector2i(0, -2), Vector2i(0, -3), Vector2i(-1, -3)], "L z-first: %s" % [l])
	expect(RoadKits.stroke_cells(Vector2i(2, 2), Vector2i(2, 2), false) == [Vector2i(2, 2)], "click = one cell")
	expect(RoadKits.stroke_cells(Vector2i(0, 0), Vector2i(2, -1), true).size() == 6, "3x2 area = 6 cells")

	# Traced paths: the road follows the drag, gaps are filled, retracing shortens.
	var path := [Vector2i(0, 0)]
	for c in [Vector2i(1, 0), Vector2i(2, 0), Vector2i(2, 1), Vector2i(2, 2), Vector2i(1, 2)]:
		RoadKits.extend_path(path, c)
	expect(path == [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(2, 1), Vector2i(2, 2), Vector2i(1, 2)], "path follows every step: %s" % [path])
	RoadKits.extend_path(path, Vector2i(2, 2))
	RoadKits.extend_path(path, Vector2i(2, 1))
	expect(path == [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(2, 1)], "stepping back takes cells off: %s" % [path])
	RoadKits.extend_path(path, Vector2i(2, 1))
	expect(path.size() == 4, "same cell = no change")
	path = [Vector2i(0, 0)]
	RoadKits.extend_path(path, Vector2i(4, 0))
	expect(path.size() == 5 and path[-1] == Vector2i(4, 0), "fast move along a row is filled in: %s" % [path])
	RoadKits.extend_path(path, Vector2i(6, 2))
	expect(path.slice(5) == [Vector2i(5, 0), Vector2i(6, 0), Vector2i(6, 1), Vector2i(6, 2)], "diagonal jump keeps heading east first: %s" % [path.slice(5)])
	RoadKits.extend_path(path, Vector2i(5, 3))
	expect(path.slice(9) == [Vector2i(6, 3), Vector2i(5, 3)], "diagonal jump keeps heading south first: %s" % [path.slice(9)])
	path = [Vector2i(0, 0)]
	RoadKits.extend_path(path, Vector2i(3, 0))
	RoadKits.extend_path(path, Vector2i(3, -3))
	expect(path == [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(3, 0), Vector2i(3, -1), Vector2i(3, -2), Vector2i(3, -3)], "jump onto the same line as a straight run: %s" % [path])
	# A loop that crosses itself keeps both passes: the crossing cell becomes a junction.
	path = [Vector2i(0, 1)]
	for c in [Vector2i(2, 1), Vector2i(2, 0), Vector2i(1, 0), Vector2i(1, 2)]:
		RoadKits.extend_path(path, c)
	expect(path.count(Vector2i(1, 1)) == 2, "self-crossing cell visited twice: %s" % [path])
	var loop := {}
	for c in path:
		loop[c] = true
	expect(RoadKits.choose(street, Vector2i(1, 1), loop)["kind"] == "cross", "self-crossing becomes a crossing")
	# Several bends in one drag: every bend is a corner, the ends are ends.
	path = [Vector2i(0, 0)]
	for c in [Vector2i(3, 0), Vector2i(3, 2), Vector2i(0, 2), Vector2i(0, 4)]:
		RoadKits.extend_path(path, c)
	var s_road := {}
	for c in path:
		s_road[c] = true
	var kinds := []
	for c in [Vector2i(0, 0), Vector2i(3, 0), Vector2i(3, 2), Vector2i(0, 2), Vector2i(0, 4)]:
		kinds.append(RoadKits.choose(street, c, s_road)["kind"])
	expect(kinds == ["end", "corner", "corner", "corner", "end"], "winding drag: ends and corners %s" % [kinds])
	expect(path.size() == 11, "winding drag lays 11 tiles (%d)" % path.size())

	# Lattice: cells count from the grid origin, tile-sized.
	expect(RoadKits.cell_of(Vector3(-0.1, 0, 11.9), 12.0, Vector2.ZERO) == Vector2i(-1, 0), "cell_of negative")
	expect(RoadKits.cell_center(Vector2i(-1, 0), 12.0, Vector2.ZERO) == Vector2(-6, 6), "cell centre")

	# Bad definitions are reported; only the straight is required.
	var bad := RoadKits._prepare({"id": "x", "tile": 4, "pieces": {"straight": {"asset": "a", "open": "NE"},
		"corner": {"asset": "a", "open": "NE"}, "cross": {"asset": "a", "open": "NESW"}},
		"curves": [{"size": 1, "asset": "c", "open": "NE"}, {"size": 3, "asset": "c", "open": "NS"}]})
	expect("straight piece" in String(bad["problem"]), "wrong straight reported: %s" % bad["problem"])
	expect("curve size" in String(bad["problem"]) and "not a corner" in String(bad["problem"]), "bad curves reported: %s" % bad["problem"])
	expect(not ("end" in String(bad["problem"])), "end piece is optional: %s" % bad["problem"])
	expect(String(RoadKits._prepare({"id": "y", "tile": 4, "pieces": {}})["problem"]).contains("no straight piece"), "straight required")

	# Kits without some pieces: an end uses the straight, a missing junction is reported.
	var bare := RoadKits._prepare({"id": "b", "tile": 6, "pieces": {"straight": {"asset": "s", "open": "EW"}}})
	expect(bare["problem"] == "", "straight-only kit is valid: %s" % bare["problem"])
	var end_p := RoadKits.choose(bare, Vector2i(0, 0), cells([Vector2i(0, 0), Vector2i(0, 1)]))
	expect(end_p["kind"] == "end" and end_p["asset"] == "s" and RoadKits.rotate_mask(RoadKits.E | RoadKits.W, int(end_p["rot"]) / 90) & S, "end falls back to a straight toward its neighbour: %s" % [end_p])
	var t_p := RoadKits.choose(bare, Vector2i(0, 0), cells([Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1)]))
	expect(t_p.get("missing", false) and t_p["kind"] == "t", "missing T reported: %s" % [t_p])

	# Parts: a piece made of several assets keeps their offsets.
	var hw := RoadKits._prepare({"id": "h", "tile": 24, "pieces": {"straight": {"open": "NS", "parts": [
		{"asset": "l", "at": [-6, -6]}, {"asset": "r", "at": [6, 6], "rot": 90}]}}})
	var parts: Array = hw["pieces"]["straight"]["parts"]
	expect(hw["problem"] == "" and parts.size() == 2 and parts[1]["at"] == Vector2(6, 6) and parts[1]["rot"] == 90.0, "parts parsed: %s" % [parts])
	expect(RoadKits.turn(Vector2(1, 0), 1) == Vector2(0, -1) and RoadKits.turn(Vector2(-6, -6), 2) == Vector2(6, 6), "turn vectors like Basis")

	# Curves. An L with arms of 1 cell fits a size-2 curve; the block is 2x2.
	var bend := cells([Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 1)])   # corner (0,1): arms N and E
	expect(RoadKits.curve_fits(Vector2i(0, 1), N | E, 2, bend), "2x2 curve fits a 1-cell-arm L")
	expect(not RoadKits.curve_fits(Vector2i(0, 1), N | E, 3, bend), "3x3 curve needs longer arms")
	var cc := RoadKits.curve_cells(Vector2i(0, 1), N | E, 2)
	expect(cc["block"] == Rect2i(0, 0, 2, 2) and cc["inner"] == [Vector2i(1, 0)] and cc["l"].size() == 3, "curve cells: %s" % [cc])
	var bend_in := bend.duplicate()
	bend_in[Vector2i(1, 0)] = true
	expect(not RoadKits.curve_fits(Vector2i(0, 1), N | E, 2, bend_in), "road inside the bend stops a curve")
	var branch := bend.duplicate()
	branch[Vector2i(-1, 0)] = true
	expect(not RoadKits.curve_fits(Vector2i(0, 1), N | E, 2, branch), "a side road on an arm stops a curve")
	var longer := bend.duplicate()
	longer[Vector2i(0, -1)] = true
	longer[Vector2i(2, 1)] = true
	expect(RoadKits.curve_fits(Vector2i(0, 1), N | E, 2, longer), "arms may carry on past the curve")
	# A 4x4 curve: arms of 3 cells, nothing inside the 3x3 bend.
	var big := {}
	for k in 4:
		big[Vector2i(0, k)] = true
		big[Vector2i(k, 3)] = true
	expect(RoadKits.curve_fits(Vector2i(0, 3), N | E, 4, big), "4x4 curve fits")
	expect(RoadKits.curve_cells(Vector2i(0, 3), N | E, 4)["inner"].size() == 9, "4x4 curve has 9 inner cells")
	# Planning: new curves only where the drag added cells, kept ones stay.
	var street_c: Dictionary = kits[0]
	var plan := RoadKits.plan_curves(street_c, big, [], 4, {Vector2i(3, 3): true})
	expect(plan.size() == 1 and plan[0]["corner"] == Vector2i(0, 3) and plan[0]["n"] == 4, "plan makes the 4x4 curve: %s" % [plan])
	expect(RoadKits.plan_curves(street_c, big, [], 4, {}).is_empty(), "no new curve away from the drag")
	expect(RoadKits.plan_curves(street_c, big, [], 2, {Vector2i(3, 3): true}).is_empty(), "arms of 3 cells do not fit a 2x2 curve")
	var kept := RoadKits.plan_curves(street_c, big, [{"corner": Vector2i(0, 3), "mask": N | E, "n": 4, "uid": "u1"}], 2, {Vector2i(5, 5): true})
	expect(kept.size() == 1 and kept[0]["uid"] == "u1", "existing curve kept while it fits")
	var cut := big.duplicate()
	cut.erase(Vector2i(2, 3))
	expect(RoadKits.plan_curves(street_c, cut, [{"corner": Vector2i(0, 3), "mask": N | E, "n": 4, "uid": "u1"}], 4, {}).is_empty(), "a cut arm drops the curve")
	# Two bends sharing cells: neither becomes a curve.
	var s_bend := cells([Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(2, 1)])
	var fresh_all := s_bend.duplicate()
	expect(RoadKits.plan_curves(street_c, s_bend, [], 2, fresh_all).is_empty(), "overlapping curves are both left tight")
	# curve_at finds the bend back from a placed piece, in all four turns.
	var shape := RoadKits.curve_shape(street_c, 2)
	expect(not shape.is_empty(), "street kit has a 2x2 curve")
	for m in [N | E, E | S, S | W, W | N]:
		for corner in [Vector2i(3, -2), Vector2i(-5, 7)]:
			var rot := RoadKits.curve_rot(shape, m)
			var ctr := RoadKits.curve_center(corner, m, 2, 12.0, Vector2(1, 2))
			var back := RoadKits.curve_at(shape, ctr, rot, 12.0, Vector2(1, 2))
			expect(back.get("corner") == corner and back.get("mask") == m, "curve_at round trip %d %s: %s" % [m, corner, back])
	expect(RoadKits.curve_at(shape, Vector2(3, 3), 0.0, 12.0, Vector2.ZERO).is_empty(), "off-grid curve is not a road curve")

	# Decoration: every 2nd cell along the road, both sides turned to face it.
	var deco := RoadKits._prepare({"id": "d", "tile": 12, "pieces": {"straight": {"asset": "s", "open": "NS"}},
		"decor": {"items": [{"asset": "lamp", "every": 2, "phase": 0, "side": "both", "at": [4, 0], "rot": 180, "y": 0.5},
			{"asset": "bench", "every": 4, "phase": 1, "side": "a", "at": [5.4, 0], "rot": 270}]}})
	var d0 := RoadKits.decor_for(deco, Vector2i(3, 0), 0.0)
	expect(d0.size() == 2 and d0[0]["at"] == Vector2(4, 0) and d0[0]["rot"] == 180.0 and d0[1]["at"] == Vector2(-4, 0) and d0[1]["rot"] == 0.0, "N-S road: lamps both sides: %s" % [d0])
	expect(RoadKits.decor_for(deco, Vector2i(3, 1), 0.0).map(func(i): return i["asset"]) == ["bench"], "odd cell: the bench")
	var d_ew := RoadKits.decor_for(deco, Vector2i(2, 9), 90.0)
	expect(d_ew.size() == 2 and d_ew[0]["at"] == Vector2(0, -4) and d_ew[0]["rot"] == 270.0, "E-W road: lamps turned with it: %s" % [d_ew])
	expect(RoadKits.decor_for(deco, Vector2i(1, 9), 90.0).map(func(i): return i["asset"]) == ["bench"], "E-W road counts cells along x")

	# The shipped kits: street has curves and decoration, dirt bends wide, the highway
	# has no junctions.
	var by_id := {}
	for k in kits:
		by_id[k["id"]] = k
	expect(by_id.has("lpr_dirt6") and by_id["lpr_dirt6"]["default_bend"] == 2, "dirt kit bends with its curve")
	expect(by_id.has("lpr_highway24") and not by_id["lpr_highway24"]["pieces"].has("t") and by_id["lpr_highway24"]["default_bend"] == 8, "highway kit: straight + 192 m curves")
	expect(street["decor"]["items"].size() == 2 and street["curves"].size() == 2, "street kit has 2 curves and 2 decor items")

	print("road kits: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)
