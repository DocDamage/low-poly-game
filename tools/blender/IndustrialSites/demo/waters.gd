extends Node3D
## Lakes and the river: animated surfaces, wave height, buoyancy, currents and depth limits for divers.

var bodies := []


func setup(list: Array) -> void:
	for q in list:
		var b := {"name": q.name, "level": float(q.level), "base": float(q.level), "depth": float(q.depth), "current": Vector3(q.current[0], 0, -q.current[1]), "push": 1.0, "swell": .07 if q.kind == "poly" else .03}
		var mesh: Mesh
		if q.kind == "lake":
			b.at = Vector2(q.at[0], -q.at[1])
			b.size = Vector2(q.size[0], q.size[1])
			var ring := PackedVector2Array()
			for k in 64:
				ring.append(b.at + b.size * Vector2(cos(TAU * k / 64), sin(TAU * k / 64)))
			b.poly = ring
		else:
			var p := PackedVector2Array()
			for v in q.points:
				p.append(Vector2(v[0], -v[1]))
			b.poly = p
		mesh = _sheet(b.poly)
		var m := ShaderMaterial.new()
		m.shader = preload("res://water.gdshader")
		m.set_shader_parameter("deep", Color(q.colour).darkened(.55))
		m.set_shader_parameter("shallow", Color(q.colour).lightened(.25))
		m.set_shader_parameter("swell", b.swell)
		m.set_shader_parameter("drift", Vector2(b.current.x, b.current.z))
		m.set_shader_parameter("flow", 1.0)
		b.mat = m
		var node := MeshInstance3D.new()
		node.mesh = mesh
		node.material_override = m
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.position.y = b.level
		add_child(node)
		b.node = node
		bodies.append(b)


func _sheet(poly: PackedVector2Array) -> ArrayMesh:
	var tris := Geometry2D.triangulate_polygon(poly)
	assert(tris.size() > 0, "water outline crosses itself")
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	for i in tris:
		v.append(Vector3(poly[i].x, 0, poly[i].y))
		n.append(Vector3.UP)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v
	a[Mesh.ARRAY_NORMAL] = n
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return m


func under(p: Vector3) -> Dictionary:
	for b in bodies:
		if p.y < b.level + 12.0 and Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), b.poly):
			return b
	return {}


func height(b: Dictionary, p: Vector3) -> float:
	var t := Time.get_ticks_msec() / 1000.0
	return b.level + b.swell * (sin(p.x * .35 + t * 1.1) + sin(p.z * .28 - t * .8))


func current(b: Dictionary) -> Vector3:
	return b.current * b.push


func shift(i: int, level: float) -> void:
	bodies[i].level = level
	bodies[i].node.position.y = level


## Four-point buoyancy and drag for a floating body. `draft` is how deep it sits.
func buoy(body: RigidBody3D, half: Vector3, draft: float, grip := 1.0) -> int:
	var wet := 0
	for k in 4:
		var off := body.global_basis * Vector3(half.x * (1 if k % 2 else -1), 0, half.z * (1 if k > 1 else -1))
		var p := body.global_position + off
		var b := under(p)
		if b.is_empty():
			continue
		var dip := height(b, p) + draft - p.y
		if dip <= 0.0:
			continue
		wet += 1
		var lift := body.mass * 9.8 * .25 * clampf(dip / draft, 0.0, 2.2)
		var v := body.linear_velocity + body.angular_velocity.cross(off) - current(b)
		body.apply_force(Vector3.UP * (lift - v.y * body.mass * .55) - Vector3(v.x, 0, v.z) * body.mass * .06 * grip, off)
	return wet
