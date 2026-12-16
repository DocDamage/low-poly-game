extends RefCounted
## Parts use metres and face -Z, like the street resident. All meshes are
## generated once when entering the sport and owned by the activity scene.
const CREAM := "fff1d0"
const RED := "e34627"
const INK := "162d48"
const GOLD := "ffb833"
const MINT := "53fcd0"

static func part(parent:Node3D, at:=Vector3.ZERO) -> Node3D:
	var n := Node3D.new()
	parent.add_child(n)
	n.position = at
	return n

static func mesh_part(parent:Node3D, mesh:Mesh, at:Vector3, tint:String, beacon:=false) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	item.mesh = mesh
	item.position = at
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(tint)
	paint.roughness = .42
	if beacon:
		paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.disable_fog = true
		item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	item.material_override = paint
	parent.add_child(item)
	return item

## Loft a set of elliptical stations along local Z. Each row gives distance,
## horizontal and vertical radii, height and the paint up to the next station.
static func loft(parent:Node3D, at:Vector3, rows:Array) -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var prev := PackedVector3Array()
	for i in rows.size():
		var row:Array = rows[i]
		var edge := PackedVector3Array()
		for k in 12:
			var angle := (k + .5) * TAU / 12.
			edge.append(Vector3(row[1] * cos(angle), row[3] + row[2] * sin(angle), row[0]))
		if i:
			var color := Color(rows[i-1][4])
			for k in 12:
				var j := (k + 1) % 12
				for point in [prev[k], edge[k], edge[j], prev[k], edge[j], prev[j]]:
					tool.set_color(color)
					tool.add_vertex(point)
		prev = edge
	tool.generate_normals()
	var panel := mesh_part(parent, tool.commit(), at, "ffffff")
	panel.material_override.vertex_color_use_as_albedo = true
	panel.material_override.vertex_color_is_srgb = true
	return panel

static func disc(parent:Node3D, at:Vector3, radius:float, depth:float, tint:String, lit:=false) -> MeshInstance3D:
	var shape := CylinderMesh.new()
	shape.height = depth
	shape.radial_segments = 48 if radius > 1. else 16
	shape.top_radius = radius
	shape.bottom_radius = radius
	return mesh_part(parent, shape, at, tint, lit)

static func cable(parent:Node3D, a:Vector3, b:Vector3, width:float, tint:String) -> void:
	var shape := BoxMesh.new()
	shape.size = Vector3(width, width, a.distance_to(b))
	var line := mesh_part(parent, shape, (a+b)*.5, tint)
	line.basis = Basis.looking_at(b-a, Vector3.RIGHT)

static func plane(parent:Node3D, host) -> Node3D:
	loft(parent, Vector3.ZERO, [
		[-2.96,.001,.001,0,INK],[-2.9,.52,.55,0,GOLD],[-2.76,.61,.65,0,RED],
		[-2.18,.65,.68,0,INK],[-2.1,.66,.69,0,CREAM],[-1.94,.67,.7,0,RED],
		[-.5,.72,.76,.03,RED],[.9,.61,.63,.04,CREAM],[1.2,.56,.59,.07,INK],
		[1.33,.54,.56,.08,RED],[3.52,.17,.21,.24,GOLD],[3.78,.001,.001,.25]])
	# Faceted cockpit glass and narrow frame.
	loft(parent, Vector3.ZERO, [
		[-1.66,.01,.01,.57,"295774"],[-.97,.5,.49,.67,"397fa0"],
		[-.52,.55,.59,.69,INK],[-.44,.55,.59,.69,"28617b"],
		[.38,.51,.58,.61,"1d4058"],[1.32,.02,.02,.46]])
	loft(parent, Vector3(0,-.17,-.4), [
		[-5.18,.001,.001,.45,INK],[-5.,.59,.09,.42,RED],[-4.36,.75,.11,.34,CREAM],
		[-4.07,.78,.12,.31,INK],[-3.86,.8,.13,.29,GOLD],[-3.24,.89,.14,.23,RED],
		[0,1.09,.18,0,RED],[3.24,.89,.14,.23,GOLD],[3.86,.8,.13,.29,INK],
		[4.07,.78,.12,.31,CREAM],[4.36,.75,.11,.34,RED],[5.,.59,.09,.42,INK],
		[5.18,.001,.001,.45]]).rotation.y = PI/2.
	loft(parent, Vector3(0,.28,2.96), [
		[-2.,.001,.001,0,INK],[-1.83,.31,.075,0,CREAM],[-1.58,.38,.1,0,RED],
		[0,.65,.12,0,RED],[1.58,.38,.1,0,CREAM],[1.83,.31,.075,0,INK],
		[2.,.001,.001,0]]).rotation.y = PI/2.
	var fin := loft(parent, Vector3(0,.22,3.), [
		[0,.87,.13,0,INK],[.66,.55,.105,0,CREAM],[.89,.49,.09,0,RED],
		[1.24,.39,.076,0,GOLD],[1.42,.01,.01,0]])
	fin.basis = Basis(Vector3.UP, PI/2.) * Basis(Vector3.RIGHT, -PI/2.)
	fin.rotate_x(.22)
	for s in [-1,1]:
		var x:float = s
		# Roundels, wingtip lights and main undercarriage.
		disc(parent, Vector3(x*2.45,.168,-.42), .49, .032, CREAM).rotation.z = x*.08
		disc(parent, Vector3(x*2.45,.19,-.42), .32, .034, INK).rotation.z = x*.08
		disc(parent, Vector3(x*2.45,.21,-.42), .145, .035, GOLD).rotation.z = x*.08
		host.block(parent,Vector3(.14,.13,.35),Vector3(x*5.08,.29,-.39),"ff5350" if s<0 else MINT,true)
		cable(parent,Vector3(x*.38,-.31,-1.),Vector3(x*.92,-1.16,-.97),.105,INK)
		disc(parent,Vector3(x*.94,-1.17,-.97),.29,.18,"142130").rotation.z = PI/2.
		disc(parent,Vector3(x*.94,-1.17,-.97),.14,.2,CREAM).rotation.z = PI/2.
	var rotor := part(parent,Vector3(0,0,-2.99))
	for i in 3:
		var blade := part(rotor)
		blade.rotation.z = TAU*i/3.
		host.block(blade,Vector3(.17,1.13,.06),Vector3(0,.65,0),INK)
		host.block(blade,Vector3(.17,.15,.06),Vector3(0,1.29,0),GOLD)
	loft(rotor,Vector3.ZERO,[[-.49,.001,.001,0,GOLD],[-.27,.21,.21,0,RED],[.11,.27,.27,0]])
	return rotor

static func ring(parent:Node3D, radius:float, width:float, tint:String) -> MeshInstance3D:
	var hoop := TorusMesh.new()
	hoop.rings = 64
	hoop.ring_segments = 8
	hoop.inner_radius = radius
	hoop.outer_radius = radius + width
	return mesh_part(parent, hoop, Vector3.ZERO, tint, true)

static func gate(parent:Node3D, radius:float, active:bool) -> Node3D:
	var n := part(parent)
	ring(n,radius,3.2 if active else 1.4,GOLD if active else MINT).rotation.x = PI/2.
	if active:
		ring(n,radius+3.2,.9,INK).rotation.x = PI/2.
		var stripe := BoxMesh.new()
		stripe.size = Vector3(3.8,6.,4.2)
		for i in 12:
			var a := i*TAU/12.
			var p := Vector3(cos(a),sin(a),0)*(radius+1.6)
			mesh_part(n,stripe,p,CREAM if i%3 else INK,true).rotation.z = a
	return n

static func canopy(parent:Node3D) -> Node3D:
	var lines := part(parent,Vector3(0,1.24,0))
	var stations := []
	var cells := [INK,MINT,CREAM,RED,GOLD,RED,CREAM,MINT,INK]
	for i in 10:
		var x := (i - 4.5)*.75
		var y := 4.15 - x*x*.092
		stations.append([x,1.1,.22,y,cells[mini(i,8)]])
		if i<9:
			var mid := x+.375
			stations.append([mid,1.23,.37,4.15-mid*mid*.092,cells[i]])
		for s in [-1,1]:
			cable(lines,Vector3(signf(x)*.25,0,0),Vector3(x,y-.16,.78*s),.018,INK)
	stations.push_front([-3.41,.001,.001,3.1,INK])
	stations.append([3.41,.001,.001,3.1])
	loft(lines,Vector3.ZERO,stations).rotation.y = PI/2.
	lines.hide()
	return lines

static func landing_pad(parent:Node3D, center:Vector3, radius:float) -> void:
	var pad := part(parent,center)
	# One continuous target avoids depth flicker between layers at jump height.
	var mat := SurfaceTool.new()
	mat.begin(Mesh.PRIMITIVE_TRIANGLES)
	var edges := [radius,radius-2.,17.,14.,5.,0.]
	for i in 5:
		var tint := Color([INK,MINT,CREAM,RED,GOLD][i])
		for j in 64:
			var a := Vector3.RIGHT.rotated(Vector3.UP,j*TAU/64.)
			var b := Vector3.RIGHT.rotated(Vector3.UP,(j+1)*TAU/64.)
			var start:Vector3 = a*edges[i]
			var end:Vector3 = b*edges[i+1]
			for vertex in [start,a*edges[i+1],end, start,end,b*edges[i]]:
				mat.set_color(tint)
				mat.set_normal(Vector3.UP)
				mat.add_vertex(vertex)
	var target := mesh_part(pad,mat.commit(),Vector3.UP*.17,"ffffff",true)
	target.material_override.vertex_color_use_as_albedo = true
	target.material_override.vertex_color_is_srgb = true
	for i in 4:
		var p := Vector3(cos(PI*.5*i),0,sin(PI*.5*i))*(radius+1.)
		disc(pad,p+Vector3.UP*1.5,.15,3.,INK)
		disc(pad,p+Vector3.UP*3.1,.31,.4,GOLD,true)
