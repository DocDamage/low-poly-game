extends SceneTree
## Unit tests for GridMath. Run: godot --headless --path . --script tests/test_grid_math.gd

var failures := 0
var checks := 0


func expect(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures += 1
		print("FAIL: ", msg)


func near(a: float, b: float) -> bool:
	return absf(a - b) < 0.0001


func _init() -> void:
	var o := Vector2.ZERO
	var B := Basis.IDENTITY
	# Cell counts with tolerance
	expect(GridMath.cells_for(10.0, 1.0) == 10, "10m at 1m = 10 cells")
	expect(GridMath.cells_for(10.01, 1.0) == 10, "10.01m tolerated as 10 cells")
	expect(GridMath.cells_for(10.2, 1.0) == 11, "10.2m = 11 cells")
	expect(GridMath.cells_for(0.3, 1.0) == 1, "small prop = 1 cell")
	expect(GridMath.cells_for(0.3, 0.1) == 3, "0.3m at 0.1 = 3 cells")
	# Odd footprint snaps to cell centres; even to grid lines
	var r := GridMath.compute(Vector3(2.3, 0, 7.8), Vector3(1, 1, 1), B, 1.0, o, true, 0.0)
	expect(near(r.position.x, 2.5) and near(r.position.z, 7.5), "1x1 -> cell centre (2.5,7.5): %s" % r.position)
	r = GridMath.compute(Vector3(2.3, 0, 7.8), Vector3(2, 1, 2), B, 1.0, o, true, 0.0)
	expect(near(r.position.x, 2.0) and near(r.position.z, 8.0), "2x2 -> grid line (2,8): %s" % r.position)
	# Negative coordinates behave like positive ones (no shift at zero)
	r = GridMath.compute(Vector3(-0.3, 0, -2.7), Vector3(1, 1, 1), B, 1.0, o, true, 0.0)
	expect(near(r.position.x, -0.5) and near(r.position.z, -2.5), "negative odd: %s" % r.position)
	r = GridMath.compute(Vector3(-2.3, 0, -7.6), Vector3(2, 1, 2), B, 1.0, o, true, 0.0)
	expect(near(r.position.x, -2.0) and near(r.position.z, -8.0), "negative even: %s" % r.position)
	r = GridMath.compute(Vector3(-0.49, 0, 0.49), Vector3(2, 1, 2), B, 1.0, o, true, 0.0)
	expect(near(r.position.x, 0.0) and near(r.position.z, 0.0), "even near zero: %s" % r.position)
	# Mixed odd/even: 3x2 building
	r = GridMath.compute(Vector3(5.2, 0, 5.2), Vector3(3, 4, 2), B, 1.0, o, true, 0.0)
	expect(near(r.position.x, 5.5) and near(r.position.z, 5.0), "3x2: %s" % r.position)
	expect(r.cells == Vector2i(3, 2), "3x2 cells")
	expect(r.rect.position.is_equal_approx(Vector2(4, 4)) and r.rect.size.is_equal_approx(Vector2(3, 2)), "3x2 rect %s" % r.rect)
	# Rotation by 90 swaps the footprint
	var rot := Basis(Vector3.UP, deg_to_rad(90))
	r = GridMath.compute(Vector3(5.2, 0, 5.2), Vector3(3, 4, 2), rot, 1.0, o, true, 0.0)
	expect(r.cells == Vector2i(2, 3), "rotated cells %s" % r.cells)
	expect(near(r.position.x, 5.0) and near(r.position.z, 5.5), "rotated 3x2: %s" % r.position)
	# 45 degrees: footprint is the rotated bounding square
	r = GridMath.compute(Vector3(0.2, 0, 0.2), Vector3(2, 1, 2), Basis(Vector3.UP, deg_to_rad(45)), 1.0, o, true, 0.0)
	expect(near(r.footprint.x, 2.0 * sqrt(2.0)), "45deg footprint %s" % r.footprint)
	expect(r.cells == Vector2i(3, 3), "45deg cells %s" % r.cells)
	# Scale updates the footprint
	r = GridMath.compute(Vector3.ZERO, Vector3(1, 1, 1), Basis.IDENTITY.scaled(Vector3(2, 2, 2)), 1.0, o, true, 0.0)
	expect(r.cells == Vector2i(2, 2), "scaled 2x: %s" % r.cells)
	# Fine spacing for small props
	r = GridMath.compute(Vector3(0.43, 0, 0.17), Vector3(0.3, 0.2, 0.2), B, 0.1, o, true, 0.0)
	expect(r.cells == Vector2i(3, 2), "fine cells %s" % r.cells)
	expect(near(r.position.x, 0.45) and near(r.position.z, 0.2), "fine snap %s" % r.position)
	# Height and grid origin
	r = GridMath.compute(Vector3(0.3, 0, 0.3), Vector3(1, 1, 1), B, 1.0, Vector2(0.25, 0.25), true, 3.0)
	expect(near(r.position.x, 0.75) and near(r.position.y, 3.0), "origin+height %s" % r.position)
	# No snap: follows cursor exactly
	r = GridMath.compute(Vector3(1.234, 0, -5.678), Vector3(3, 1, 3), B, 1.0, o, false, 0.0)
	expect(near(r.position.x, 1.234) and near(r.position.z, -5.678), "no snap")
	# Footprint override (modular road piece with overhang)
	r = GridMath.compute(Vector3(0.2, 0, 0.2), Vector3(10.2, 0.2, 10.0), B, 1.0, o, true, 0.0, Vector2(10, 10))
	expect(r.cells == Vector2i(10, 10), "override cells %s" % r.cells)
	# Same input -> same output (preview == commit)
	var a := GridMath.compute(Vector3(-13.7, 0, 22.1), Vector3(4.2, 3, 6.9), Basis(Vector3.UP, deg_to_rad(270)), 0.5, o, true, 1.5)
	var b := GridMath.compute(Vector3(-13.7, 0, 22.1), Vector3(4.2, 3, 6.9), Basis(Vector3.UP, deg_to_rad(270)), 0.5, o, true, 1.5)
	expect(a.position == b.position and a.rect == b.rect, "deterministic")
	# Adjacent road tiles meet: two 10x10 tiles placed one cell-width apart share an edge
	var t1 := GridMath.compute(Vector3(0.1, 0, 0.1), Vector3(10, 0.2, 10), B, 1.0, o, true, 0.0)
	var t2 := GridMath.compute(Vector3(10.1, 0, 0.1), Vector3(10, 0.2, 10), B, 1.0, o, true, 0.0)
	expect(near(t1.rect.end.x, t2.rect.position.x), "tiles meet: %s %s" % [t1.rect, t2.rect])
	print("grid_math: %d checks, %d failures" % [checks, failures])
	quit(1 if failures > 0 else 0)
