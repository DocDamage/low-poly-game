extends RefCounted
## A polyline that can be sampled by distance. Used by trains, trucks, races, boats and the cable car.

var pts := PackedVector3Array()
var run := PackedFloat32Array()
var length := 0.0


func _init(list: Array = []) -> void:
	for p in list:
		push(p if p is Vector3 else Vector3(p[0], p[2], -p[1]))


func push(p: Vector3) -> void:
	if pts.size():
		length += pts[-1].distance_to(p)
	pts.append(p)
	run.append(length)


func at(s: float) -> Vector3:
	s = clampf(s, 0.0, length)
	var i := clampi(run.bsearch(s) - 1, 0, pts.size() - 2)
	return pts[i].lerp(pts[i + 1], clampf((s - run[i]) / maxf(run[i + 1] - run[i], .001), 0, 1))


func loop_at(s: float) -> Vector3:
	return at(fposmod(s, length))


## Transform for a body of half length h centred at s, facing forward (-Z).
func pose(s: float, h: float, looped := true) -> Transform3D:
	var a := loop_at(s + h) if looped else at(s + h)
	var b := loop_at(s - h) if looped else at(s - h)
	if a.distance_to(b) < .01:
		return Transform3D(Basis(), a)
	return Transform3D(Basis.looking_at(a - b), (a + b) / 2)


func nearest(p: Vector3) -> float:
	var best := 1e9
	var out := 0.0
	for i in pts.size() - 1:
		var q := Geometry3D.get_closest_point_to_segment(p, pts[i], pts[i + 1])
		var d := q.distance_squared_to(p)
		if d < best:
			best = d
			out = run[i] + pts[i].distance_to(q)
	return out
