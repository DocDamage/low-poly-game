extends SceneTree
## Unit tests for LayoutMath (scatter brush and line tool geometry).
## Run: godot --headless --path . --script tests/test_layout_math.gd

var failures := 0
var checks := 0


func expect(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", msg)


func near(a: float, b: float, eps: float = 0.001) -> bool:
	return absf(a - b) < eps


func vnear(a: Vector2, b: Vector2, eps: float = 0.001) -> bool:
	return a.distance_to(b) < eps


func _init() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 12345

	# --- scatter ---------------------------------------------------------------------
	var pts := LayoutMath.scatter_points(Vector2(10, 10), 5.0, 1.5, [], [], rng)
	expect(pts.size() >= 15, "a 5 m brush at 1.5 m spacing fills up (%d)" % pts.size())
	var inside := pts.all(func(p): return (p as Vector2).distance_to(Vector2(10, 10)) <= 5.0001)
	expect(inside, "every point is inside the brush")
	var apart := true
	for i in pts.size():
		for j in range(i + 1, pts.size()):
			if (pts[i] as Vector2).distance_to(pts[j]) < 1.5 - 1e-4:
				apart = false
	expect(apart, "points keep the spacing from each other")
	# Painting again over the same spot adds little: existing points count.
	var again := LayoutMath.scatter_points(Vector2(10, 10), 5.0, 1.5, pts, [], rng)
	var clash := false
	for p in again:
		for q in pts:
			if (p as Vector2).distance_to(q) < 1.5 - 1e-4:
				clash = true
	expect(not clash, "a second dab keeps its distance from the first (%d added)" % again.size())
	expect(again.size() < pts.size() / 2, "a second dab over a full area adds few (%d)" % again.size())
	# Blocked rectangles stay clear.
	var road := Rect2(5, 8, 10, 4)
	var around := LayoutMath.scatter_points(Vector2(10, 10), 5.0, 1.0, [], [road], rng)
	expect(around.size() > 5 and around.all(func(p): return not road.has_point(p)), "nothing lands on a blocked rectangle")
	expect(LayoutMath.scatter_points(Vector2(10, 10), 5.0, 1.0, [], [], rng, 3).size() == 3, "max_points caps a dab")
	expect(LayoutMath.scatter_points(Vector2.ZERO, 1.0, 1.0, [], [Rect2(-5, -5, 10, 10)], rng).is_empty(), "fully blocked brush paints nothing")

	# --- simplify ---------------------------------------------------------------------
	var wobbly := [Vector2(0, 0), Vector2(1, 0.05), Vector2(2, -0.04), Vector2(3, 0.02), Vector2(4, 0)]
	var s := LayoutMath.simplify(wobbly, 0.2)
	expect(s.size() == 2 and vnear(s[0], Vector2(0, 0)) and vnear(s[1], Vector2(4, 0)), "a wobbly straight becomes one segment: %s" % [s])
	var ell := [Vector2(0, 0), Vector2(2, 0.02), Vector2(4, 0), Vector2(4.03, 2), Vector2(4, 4)]
	s = LayoutMath.simplify(ell, 0.2)
	expect(s.size() == 3 and vnear(s[1], Vector2(4, 0)), "an L keeps its corner: %s" % [s])
	expect(LayoutMath.simplify([Vector2.ZERO, Vector2.ONE], 0.1).size() == 2, "two points stay")
	expect(near(LayoutMath.path_length([Vector2(0, 0), Vector2(3, 0), Vector2(3, 4)]), 7.0), "path length 3 + 4")

	# --- chain (fences) ---------------------------------------------------------------
	var ch := LayoutMath.chain([Vector2(0, 0), Vector2(10, 0)], 2.0)
	expect(ch.size() == 5, "10 m of 2 m fence = 5 pieces (%d)" % ch.size())
	var joined := true
	for i in range(1, ch.size()):
		if not vnear(ch[i][0], ch[i - 1][1]):
			joined = false
	expect(joined, "each piece starts where the last ended")
	expect(ch.all(func(pc): return near((pc[0] as Vector2).distance_to(pc[1]), 2.0)), "a whole number of pieces: each exactly its length")
	expect(vnear(ch[-1][1], Vector2(10, 0)), "the fence ends on the path's end")
	ch = LayoutMath.chain([Vector2(0, 0), Vector2(10.4, 0)], 2.08)
	expect(ch.size() == 5, "10.4 m of 2.08 m pieces = 5 (%d)" % ch.size())
	ch = LayoutMath.chain([Vector2(0, 0), Vector2(8.6, 0)], 2.0)
	expect(ch.size() == 4 and vnear(ch[-1][1], Vector2(8.6, 0)), "8.6 m: the nearest whole number, 4 pieces, ending on the drag's end")
	expect(ch.all(func(pc): return near((pc[0] as Vector2).distance_to(pc[1]), 2.15)), "8.6 m: shares of 2.15 m (pieces stretched 7.5%)")
	ch = LayoutMath.chain([Vector2(0, 0), Vector2(9.4, 0)], 2.0)
	expect(ch.size() == 5 and near((ch[0][0] as Vector2).distance_to(ch[0][1]), 1.88), "9.4 m: 5 pieces squeezed to 1.88 m")
	ch = LayoutMath.chain([Vector2(0, 0), Vector2(4, 0), Vector2(4, 4)], 2.0)
	expect(ch.size() == 4 and vnear(ch[1][1], Vector2(4, 0)) and vnear(ch[3][1], Vector2(4, 4)), "an L of 2 m pieces turns at the corner: %s" % [ch])
	ch = LayoutMath.chain([Vector2(0, 0), Vector2(3, 0), Vector2(3, 3)], 2.0)
	var on_path := ch.all(func(pc): return _on_l(pc[0]) and _on_l(pc[1]))
	expect(ch.size() == 4 and on_path and vnear(ch[1][1], Vector2(3, 0)), "an L with odd legs keeps its corner: %s" % [ch])
	var square := ch.all(func(pc): var d: Vector2 = pc[1] - pc[0]; return near(d.x, 0.0) or near(d.y, 0.0))
	expect(square, "no piece cuts the corner diagonally")
	expect(LayoutMath.chain([Vector2.ZERO], 2.0).is_empty(), "one point: nothing")
	expect(LayoutMath.chain([Vector2.ZERO, Vector2(100, 0)], 0.5, 10).size() == 10, "max pieces caps a chain")

	# --- whole pieces and short legs ------------------------------------------------------
	var sl := LayoutMath.snap_legs([Vector2(0, 0), Vector2(9.4, 0)], 2.0)
	expect(sl.size() == 2 and vnear(sl[1], Vector2(10, 0)), "whole pieces: 9.4 m becomes 10 m (%s)" % [sl])
	sl = LayoutMath.snap_legs([Vector2(0, 0), Vector2(8.6, 0), Vector2(8.6, 5.3)], 2.0)
	expect(vnear(sl[1], Vector2(8, 0)) and near((sl[2] as Vector2).distance_to(sl[1]), 6.0), "whole pieces: an L becomes 8 m + 6 m (%s)" % [sl])
	var whole := LayoutMath.chain(sl, 2.0)
	expect(whole.all(func(pc): return near((pc[0] as Vector2).distance_to(pc[1]), 2.0)), "whole pieces: every piece at its true length")
	sl = LayoutMath.snap_legs([Vector2(0, 0), Vector2(9.4, 0), Vector2(18.8, 0.0), Vector2(28.2, 0.0)], 2.0)
	expect((sl[-1] as Vector2).distance_to(Vector2(28.2, 0)) <= 1.0, "whole pieces: the error never builds up past half a piece (%s)" % [sl])
	var ds := LayoutMath.drop_short_legs([Vector2(0, 0), Vector2(10, 0), Vector2(10.4, 0.3), Vector2(10.4, 8)], 1.0)
	expect(ds.size() == 3 and vnear(ds[1], Vector2(10, 0)), "a twitch at a bend is dropped: %s" % [ds])
	ds = LayoutMath.drop_short_legs([Vector2(0, 0), Vector2(10, 0), Vector2(10.3, 0.4)], 1.0)
	expect(ds.size() == 2 and vnear(ds[1], Vector2(10.3, 0.4)), "a twitch at the end merges into the last leg: %s" % [ds])
	expect(LayoutMath.drop_short_legs([Vector2(0, 0), Vector2(0.5, 0)], 1.0).size() == 2, "a short two-point drag is kept")

	# --- posts -------------------------------------------------------------------------
	ch = LayoutMath.chain([Vector2(0, 0), Vector2(4, 0), Vector2(4, 4)], 2.0)
	var posts := LayoutMath.post_points(ch)
	expect(posts.size() == 3 and vnear(posts[0], Vector2.ZERO) and vnear(posts[1], Vector2(4, 0)) and vnear(posts[2], Vector2(4, 4)),
		"posts at both ends and the corner: %s" % [posts])
	expect(LayoutMath.post_points(LayoutMath.chain([Vector2(0, 0), Vector2(10, 0)], 2.0)).size() == 2, "a straight fence: posts at the ends only")

	# --- spaced ---------------------------------------------------------------------------
	var sp := LayoutMath.spaced([Vector2(0, 0), Vector2(10, 0)], 2.5)
	expect(sp.size() == 5 and vnear(sp[0][0], Vector2(0, 0)) and vnear(sp[4][0], Vector2(10, 0)), "lamps every 2.5 m over 10 m: 5 (%d)" % sp.size())
	sp = LayoutMath.spaced([Vector2(0, 0), Vector2(10.5, 0)], 4.0)
	expect(sp.size() == 4 and vnear(sp[3][0], Vector2(10.5, 0)), "every 4 m over 10.5 m: 0, 4, 8 and the end (2.5 m left > half)")
	sp = LayoutMath.spaced([Vector2(0, 0), Vector2(9, 0)], 4.0)
	expect(sp.size() == 3, "every 4 m over 9 m: 0, 4, 8 (1 m left is not enough)")
	sp = LayoutMath.spaced([Vector2(0, 0), Vector2(4, 0), Vector2(4, 4)], 2.0)
	expect(sp.size() == 5 and vnear(sp[3][0], Vector2(4, 2)) and vnear(sp[3][1], Vector2(0, 1)), "spacing carries round a corner with the new direction")
	expect(LayoutMath.spaced([Vector2(1, 1)], 2.0).size() == 1, "a click places one")

	# --- angles --------------------------------------------------------------------------
	expect(near(LayoutMath.yaw_along(Vector2(1, 0), true), 0.0), "long-X asset along +X: 0°")
	expect(near(LayoutMath.yaw_along(Vector2(0, -1), true), 90.0), "long-X asset along -Z (north): 90°")
	expect(near(LayoutMath.yaw_along(Vector2(0, 1), true), 270.0), "long-X asset along +Z: 270°")
	expect(near(LayoutMath.yaw_along(Vector2(0, 1), false), 0.0), "long-Z asset along +Z: 0°")
	expect(near(LayoutMath.yaw_along(Vector2(1, 0), false), 90.0), "long-Z asset along +X: 90°")
	# The yaw really turns the asset's long axis onto the direction.
	for d in [Vector2(1, 0), Vector2(0.6, -0.8), Vector2(-1, 0), Vector2(0, 1)]:
		var bx := Basis(Vector3.UP, deg_to_rad(LayoutMath.yaw_along(d, true))) * Vector3.RIGHT
		var bz := Basis(Vector3.UP, deg_to_rad(LayoutMath.yaw_along(d, false))) * Vector3.BACK
		expect(vnear(Vector2(bx.x, bx.z), d) and vnear(Vector2(bz.x, bz.z), d), "yaw lines the asset up with %s" % d)
	var snapped := LayoutMath.snap_angle(Vector2.ZERO, Vector2(10, 1), 15.0)
	expect(near(snapped.y, 0.0) and near(snapped.x, Vector2(10, 1).length()), "a nearly flat drag snaps flat: %s" % snapped)
	snapped = LayoutMath.snap_angle(Vector2.ZERO, Vector2(5, 5.4), 15.0)
	expect(near(snapped.x, snapped.y), "a nearly diagonal drag snaps to 45°: %s" % snapped)

	print("layout math: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)


## On the L path (0,0)-(3,0)-(3,3).
func _on_l(p: Vector2) -> bool:
	return (near(p.y, 0.0) and p.x >= -0.001 and p.x <= 3.001) or (near(p.x, 3.0) and p.y >= -0.001 and p.y <= 3.001)
