extends SceneTree
## The voxel side wing (data/advanced/voxel_wing.json) sits clear of every
## authored chamber and passage of the expedition cave, its gate is on the
## Pump Room wall, and VoxelEdit refuses digs outside it.

const Chart = preload("res://scripts/expedition/cave_chart.gd")
const VoxelEdit = preload("res://scripts/world/advanced/voxel_edit.gd")

var failed := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		print("FAIL ", what)


func v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _init() -> void:
	var wing: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/advanced/voxel_wing.json"))
	var box := AABB(v3(wing.bounds.min), v3(wing.bounds.size))
	var clear: float = wing.keep_clear
	var chart := Chart.new()
	check(Chart.ROOMS.has(wing.joins), "joins a real chamber")
	var nearest := INF
	for id in Chart.ROOMS:
		var c := Chart.center(id)
		var r := Chart.radius(id)
		var closest := c.clamp(box.position, box.end)
		var d := closest.distance_to(c) - r
		nearest = minf(nearest, d)
		check(d >= clear, "chamber %s is %.1f m from the wing" % [id, d])
	var worst := INF
	for path in chart.paths:
		for k in path.points.size():
			var p: Vector3 = path.points[k]
			var d := p.clamp(box.position, box.end).distance_to(p) - float(path.widths[k])
			worst = minf(worst, d)
	check(worst >= clear, "passages stay %.1f m clear of the wing (nearest %.1f m)" % [clear, worst])
	var gate := v3(wing.gate)
	var room := Chart.center(wing.joins)
	check(absf(gate.distance_to(room) - Chart.radius(wing.joins)) < 1.0, "gate is on the %s wall" % wing.joins)
	check(gate.z < box.position.z and box.position.z - gate.z < 20.0, "gate leads straight into the wing")
	check(nearest < 20.0, "wing is close to the cave (%.1f m)" % nearest)
	# VoxelEdit bounds in voxel-local space: the wing's own box, nothing forbidden inside.
	var edit := VoxelEdit.new()
	edit.allowed = AABB(Vector3.ZERO, box.size)
	check(edit.permits(box.size * 0.5, 1.0), "dig in the middle of the wing is allowed")
	check(not edit.permits(Vector3(0.5, 15, 25), 1.0), "dig at the wing wall is refused")
	check(not edit.permits(box.size * 0.5, 3.0), "oversize dig is refused")
	print(("PASS" if failed == 0 else "FAIL") + " voxel wing %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)
