extends RefCounted
## One opaque draw per passage / chamber. Flat mineral facets lit by an
## eye-space headlamp, independent of the time of day above ground.
const Chart = preload("res://scripts/expedition/cave_chart.gd")
const MASK := 1 << 18
const UP := Vector3.UP
const ROCK := Color("54525a")
const DARK := Color("393940")
const WOOD := Color("965e38")
const STEEL := Color("384652")
const GOLD := Color("ffb558")
const HEADLIGHT := """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
varying vec3 local;
void vertex() {
	local = VERTEX;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	vec3 view = normalize(-VERTEX);
	float d = length(VERTEX);
	float cone = smoothstep(.59, .975, view.z);
	float incidence = max(.13, abs(dot(n, view)));
	float power = (.32 + 2.65 * cone) * incidence / (1. + .006 * d*d);
	float sky = abs(dot(n, normalize(vec3(.33, .74, .61))));
	float grain = .945 + .055 * sin(local.y * 6. + 1.7 * sin(local.x * .8) + sin(local.z));
	vec3 pigment = pow(max(COLOR.rgb, vec3(.001)), vec3(2.2));
	vec3 light = vec3(.19,.24,.34) * (.6 + sky) + vec3(1.,.915,.71) * power;
	vec3 glow = pigment * (1.8 + .55 * sin(TIME * 1.6 + local.y * .12));
	vec3 c = mix(glow, pigment * light * grain, COLOR.a);
	c = mix(c, vec3(.009,.017,.032), smoothstep(12.,88.,d) * .98);
	ALBEDO = OUTPUT_IS_SRGB ? pow(c, vec3(.454545)) : c;
}
"""
var verts := PackedVector3Array()
var colors := PackedColorArray()
var rng := RandomNumberGenerator.new()
var rock_material := ShaderMaterial.new()
var holder: Node3D
var barriers := {}
var owner_room := ""
var features := {}

func _init(root: Node3D):
	holder = root
	var shader := Shader.new()
	shader.code = HEADLIGHT
	rock_material.shader = shader

func tri(a: Vector3,b: Vector3,c: Vector3,paint: Color):
	verts.append(a)
	verts.append(b)
	verts.append(c)
	for i in 3: colors.append(paint)

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,paint: Color):
	tri(a,b,c,paint)
	tri(c,d,a,paint.darkened(.046))

func bake(id: String):
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_COLOR] = colors
	var instance := MeshInstance3D.new()
	var geom := ArrayMesh.new()
	geom.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	geom.surface_set_material(0, rock_material)
	instance.layers = MASK
	instance.name = id
	instance.mesh = geom
	instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(instance)
	verts.clear()
	colors.clear()

func bright(c: Color) -> Color:
	return Color(c.r, c.g, c.b, 0.)

func sign_at(p: Vector3, words: String, size: float, paint: Color):
	var label := Label3D.new()
	label.layers = MASK
	label.text = words
	label.font_size = 52
	label.pixel_size = size / 52.
	label.modulate = paint
	label.outline_size = 9
	label.outline_modulate = Color("0e141c")
	label.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	label.position = p
	label.visibility_range_end = 32.
	label.visibility_range_end_margin = 2.
	holder.add_child(label)

func beam(a: Vector3, b: Vector3, width: float, paint: Color, depth := -1.):
	var v := (b-a).normalized()
	var x := v.cross(Vector3.FORWARD if absf(v.y) > .99 else UP).normalized()
	var z := x.cross(v) * (.5 * depth if depth > 0. else .5 * width)
	x *= width * .5
	quad(a-x-z,a+x-z,b+x-z,b-x-z,paint)
	quad(a-x+z,a+x+z,b+x+z,b-x+z,paint)
	quad(a+x-z,a+x+z,b+x+z,b+x-z,paint)
	quad(a-x-z,a-x+z,b-x+z,b-x-z,paint)
	quad(a-x-z,a-x+z,a+x+z,a+x-z,paint)
	quad(b-x-z,b-x+z,b+x+z,b+x-z,paint)

func shard(base: Vector3, tip: Vector3, width: float, paint: Color):
	var start := rng.randf() * TAU
	for j in 5:
		var a := base + Vector3.RIGHT.rotated(UP, start + TAU * j / 5.) * width
		var b := base + Vector3.RIGHT.rotated(UP, start + TAU * (j+1) / 5.) * width
		tri(a,b,tip,paint.darkened(.2 * rng.randf()))

func _profile(p: Vector3, right: Vector3, w: float, end: bool) -> PackedVector3Array:
	# Preserve the same six-metre rectangular seam at each portal and shaft.
	var s := 0. if end else 1.
	var base := p
	if w < 1.5:
		w = 9.
		base.y -= 12.
	var h := 6. + rng.randf_range(-1., 2.3) * s
	var z := right * w
	return PackedVector3Array([
		base - z, p - z - right * s * rng.randf() + UP * 1.6,
		p - z - right * s * rng.randf() + UP * 3.3,
		p - z * (1. - .25 * s) + UP * (h - s * 1.1),
		p + UP * h + right * s * rng.randf_range(-.8, .8),
		p + z * (1. - .16 * s) + UP * (h - s * 1.4),
		p + z + right * s * rng.randf() + UP * 3.8,
		p + z + right * s * rng.randf() + UP * 1.6, base + z])

func passage(path: Dictionary):
	rng.seed = 13157 + path.key
	var last := PackedVector3Array()
	var accent := Chart.tint(path.a).lerp(Chart.tint(path.b), .47)
	var base := ROCK.lerp(accent, .16)
	for i in path.points.size():
		var p: Vector3 = path.points[i]
		var x: Vector3 = path.sides[i]
		var w: float = path.widths[i]
		var mouth: bool = i == 0 or i == path.points.size()-1 or (path.lip >= 0 and i in [path.lip, path.lip+1])
		var ring := _profile(p,x,w,mouth)
		if i > 0 and i-1 != path.lip:
			for j in 8:
				var color := base.darkened(rng.randf_range(.02, .29))
				if j in [1,6]: color = color.lerp(accent,.1)
				quad(last[j],last[j+1],ring[j+1],ring[j],color)
			quad(last[0],last[8],ring[8],ring[0],base.darkened(.07))
			var u: float = path.widths[i-1]
			if u < 1.5 or w < 1.5:
				_bridge(path.points[i-1], p, path.sides[i-1]*u, x*w, accent)
		last = ring
		if mouth or w < 1.5: continue
		if i % 3 == 1:
			var k := 1. if i % 2 else -1.
			var post := p + x * k * (w-.22)
			beam(post,post+UP*1.52,.09,STEEL)
			beam(post+UP*1.48,post+UP*1.82,.145,bright(accent))
			beam(post+UP*.8,post+UP*1.,.12,bright(GOLD))
		if i % 4 != 0:
			var down := ring[4] + UP * .55
			shard(down,down - UP * rng.randf_range(1.,2.6),rng.randf_range(.28,.92),base)
		for k: float in [-1.,1.]:
			var foot := p + x * k * (w-.1)
			var mineral := rng.randf() < .23
			shard(foot - UP * .2, foot+UP*rng.randf_range(.3,1.45),.51,
				bright(accent.darkened(.32)) if mineral else DARK)
	if path.lip >= 0: _shaft(path)
	bake("Passage_%02d" % path.key)

func _bridge(a: Vector3,b: Vector3,ax: Vector3,bx: Vector3,accent: Color):
	for j in 9:
		var f := j / 9.
		var g := (j+.91) / 9.
		var w := ax.lerp(bx, f)
		var w2 := ax.lerp(bx, g)
		var p := a.lerp(b,f) + UP * .035
		var q := a.lerp(b,g) + UP * .035
		quad(p-w,p+w,q+w2,q-w2,WOOD.lightened(rng.randf()*.12))
	for k: float in [-1.,1.]:
		var left := a + ax * k
		var right := b + bx * k
		beam(left,right,.19,STEEL)
		beam(left+UP,right+UP,.055,WOOD)
		beam(left,left+UP*1.17,.115,WOOD)
		beam(left+UP*1.09,left+UP*1.22,.135,bright(accent))

func _shaft(path: Dictionary):
	var i: int = path.lip
	var high: Vector3 = path.points[i if path.top_a else i+1]
	var low: Vector3 = path.points[i+1 if path.top_a else i]
	var side: Vector3 = path.sides[i]
	var across := Chart.flat(low-high).normalized()
	var x := side * Chart.MOUTH
	var foot := Vector3(high.x,low.y,high.z)
	var rim := Vector3(low.x,high.y,low.z)
	var ciel := UP * 6.
	var height := high.y - low.y
	quad(high-x+ciel,high+x+ciel,rim+x+ciel,rim-x+ciel,DARK)
	quad(low-x,low+x,foot+x,foot-x,ROCK)
	var n := ceili(height / 2.)
	var rope: bool = path.kind == "rope"
	for j in n:
		var h := height * j / n
		var delta := UP * (height / n)
		var start := foot + UP*h
		var end := low + UP*h + ciel
		var color := ROCK.darkened(.28 * rng.randf())
		quad(start-x,start+x,start+x+delta,start-x+delta,color)
		quad(end-x,end+x,end+x+delta,end-x+delta,color.darkened(.34))
		for k: float in [-1.,1.]:
			var l := start + x*k + across * .05
			var r := l + across * 7.
			quad(l-across*.05,r,r+delta,l-across*.05+delta,color.darkened(.18))
			shard(l+across*2.3,l+across*2.3-side*k*1.4+UP*.4,.49,ROCK)
			if j%3==1: beam(l+across*1.2,l+across*1.2+UP*.22,.16,bright(GOLD))
		if not rope:
			for k in 7:
				var hand := start + side * ((k-3)*.78) + UP * rng.randf_range(.19,1.05)
				beam(hand-side*.24,hand+side*.24,.29, GOLD if k == 3 else Color("a78669"),.22)
	for k: float in [-1.,1.]:
		quad(high+x*k,high+x*k+ciel,rim+x*k+ciel,rim+x*k,DARK)
	if rope:
		var top := high + side * .4 + UP * .86
		var hook := top + across * 1.13
		beam(top-UP*.86,top+UP*.08,.14,STEEL)
		beam(top,hook,.11,STEEL)
		beam(hook,foot+across*1.13+side*.4,.05,bright(GOLD))
		for j in int(height / 2.):
			var knot := hook - UP * (j*2.+.6)
			beam(knot,knot-UP*.15,.086,STEEL)
	for at in [high, low]:
		beam(at-x+UP*.035,at+x+UP*.035,.072,bright(GOLD))
		var words := "FIXED LINE" if rope else "ROCK FACE"
		sign_at(at + UP*2.77, "%s    /    %d m" % [words,roundi(height)],.31,GOLD)

func chamber(id: String, chart):
	rng.seed = hash(id)
	owner_room = id
	barriers[id] = []
	var c := Chart.center(id)
	var r := Chart.radius(id)
	var tint := Chart.tint(id)
	var rays := []
	for target in chart.exits[id]:
		var d := Chart.direction(id,target)
		var x := d.cross(UP)
		var p := c + d*r
		rays.append(atan2(d.z,d.x))
		_dome(c,p-x*Chart.MOUTH,p+x*Chart.MOUTH,tint,true,r)
		for k: float in [-1.,1.]:
			var post := p + x*k*(Chart.MOUTH-.18) - d*.26
			beam(post,post+UP*4.1,.23,WOOD)
			beam(post+UP*1.5,post+UP*2.6,.26,bright(Chart.tint(target)))
		beam(p-x*Chart.MOUTH+UP*3.9,p+x*Chart.MOUTH+UP*3.9,.35,STEEL)
		sign_at(p - d*.65 + UP * 3.58,Chart.title(target).to_upper(),.4,Chart.tint(target))
		for k in 5:
			var at := c.lerp(p,.35 + k*.105) + UP*.075
			beam(at-x*.22,at+x*.22,.048,bright(Chart.tint(target)))
	rays.sort()
	var widest := 0.
	var wall := Vector3.ZERO
	var angle := atan2(Chart.MOUTH,r)
	for j in rays.size():
		var a: float = rays[j] + angle
		var b: float = rays[(j+1)%rays.size()] - angle + (TAU if j == rays.size()-1 else 0.)
		if b-a > widest:
			widest = b-a
			wall = Vector3(cos((a+b)*.5),0,sin((a+b)*.5))
		var slices := ceili((b-a)*r/3.5)
		var old := Vector3.ZERO
		for k in slices+1:
			var t := lerpf(a,b,k/float(slices))
			var span := sqrt(r*r + Chart.MOUTH*Chart.MOUTH) if k in [0,slices] else r+rng.randf_range(.1,2.65)
			var p := c + Vector3(cos(t),0,sin(t))*span
			if k: _dome(c,old,p,tint,false,r)
			old = p
			if k > 0 and k < slices and rng.randf() < .66:
				var root := p.lerp(c,.045)
				shard(root-UP*.4,root+UP*rng.randf_range(1.,4.9),1.2,ROCK)
				shard(root-UP*.2,root+UP*rng.randf_range(.5,2.5),.56,bright(tint.darkened(.27)))
	var focus := c + wall * (r*.67)
	features[id] = focus
	_feature(id,c,focus,wall,wall.cross(UP),tint)
	# Brass survey rosette. The walkable center is the interaction point.
	for i in 16:
		var a := Vector3.RIGHT.rotated(UP, TAU*i/16.)
		var b := Vector3.RIGHT.rotated(UP, TAU*(i+1)/16.)
		var base := c+UP*.072
		quad(base+a*1.1,base+b*1.1,base+b*1.21,base+a*1.21,bright(tint))
		tri(base,base+a*(.98 if i%4==0 else .46),base+b*.4,GOLD)
	sign_at(c+UP*3.14,Chart.title(id),.42,tint)
	bake(id)

func _dome(c: Vector3, a: Vector3, b: Vector3, tint: Color, open: bool, r: float):
	var color := ROCK.lerp(tint,.18)
	var inner_a := c.lerp(a,.41) + UP*.027
	var inner_b := c.lerp(b,.41) + UP*.027
	tri(c,inner_a,inner_b,color.darkened(.05))
	quad(inner_a,inner_b,b,a,color.darkened(.1 + rng.randf()*.12))
	var a1 := a + UP*6.
	var b1 := b + UP*6.
	if not open:
		var m := (a+b)*.5 + UP*rng.randf_range(1.5,4.1)
		m += Chart.flat(m-c).normalized() * rng.randf_range(.35,1.26)
		tri(a,b,m,color.darkened(.17))
		tri(a,m,a1,color)
		tri(b,m,b1,color.darkened(.29))
		tri(a1,b1,m,color.darkened(.12))
	var a2 := c.lerp(a,.68) + UP * (.6*r+3. + sin(a.x)*.68)
	var b2 := c.lerp(b,.68) + UP * (.6*r+3. + sin(b.x)*.68)
	quad(a1,a2,b2,b1,color.darkened(.28))
	tri(a2,b2,c+UP*(r+.7),color.darkened(.41))
	if rng.randf()<.7:
		var root := a2 + UP*.6
		shard(root,root-UP*rng.randf_range(2.,.39*r),rng.randf_range(.5,1.8),color)

func _block(p: Vector3, radius: float):
	barriers[owner_room].append(Vector3(p.x,radius,p.z))

func _feature(id: String, c: Vector3, p: Vector3, n: Vector3, x: Vector3, tint: Color):
	match id:
		"west_gate","east_gate","quarry_gate":
			var exit := p + n*1.8
			features[id] = exit
			for k: float in [-1.,1.]:
				var end := exit+x*k*2.3
				beam(end,end+UP*5.,.46,STEEL)
				_block(end,.36)
			beam(exit-x*2.5+UP*4.77,exit+x*2.5+UP*4.77,.45,STEEL)
			quad(exit-x*2.2,exit+x*2.2,exit+x*2.2+UP*4.7,exit-x*2.2+UP*4.7,bright(Color("ffe4b9")))
			sign_at(exit+UP*3.1-n*.3,"SURFACE",.45,Color.WHITE)
			for i in 6: _block(exit+x*(i-2.5)*.81,.56)
		"bell_pit":
			# Gauging staff and the stain left by the 1928 high water.
			beam(p,p+UP*8.,.54,Color("dfd8b6"))
			_block(p,.44)
			for i in 32:
				var at := p+UP*(.23*i+.24)-n*.3
				beam(at-x*.24,at+x*(.23 if i%4==0 else .03),.066,STEEL)
			for k: float in [-1.,1.]:
				var q := p+x*k*3.
				beam(q,q+UP*6.5,.28,WOOD)
				_block(q,.25)
			beam(p-x*3.4+UP*5.76-n*.37,p+x*3.4+UP*5.76-n*.37,.15,bright(tint))
			sign_at(p+UP*6.44-n*.62,"1928   /   HIGH WATER",.37,tint)
			var bell := p + x*1.87 - n*.75
			beam(p+UP*7.46,bell+UP*7.46,.24,WOOD)
			beam(bell+UP*7.46,bell+UP*3.1,.055,GOLD)
			var profile := [Vector2(.04,4.95), Vector2(.58,4.58), Vector2(.67,3.74), Vector2(1.02,3.45), Vector2(1.04,3.36)]
			for j in 14:
				var a := Vector3.RIGHT.rotated(UP,j*TAU/14.)
				var b := Vector3.RIGHT.rotated(UP,(j+1)*TAU/14.)
				for m in profile.size()-1:
					var h: Vector2 = profile[m]
					var g: Vector2 = profile[m+1]
					quad(bell+a*h.x+UP*h.y,bell+b*h.x+UP*h.y,bell+b*g.x+UP*g.y,bell+a*g.x+UP*g.y,GOLD.darkened(.12*m))
			beam(bell+UP*3.11,bell+UP*3.38,.28,WOOD)
			_pool(p-n*1.72,x,n,4.6,tint)
		"pump_room","iron_chute":
			for k: float in [-1.,1.]:
				var post := p+x*k*2.
				beam(post,post+UP*5.4,.85,Color("994227"))
				beam(post+UP*5.2,post+UP*5.2+n*6.,.85,Color("9a5130"))
				for j in 4:
					beam(post+UP*(j+1),post+UP*(j+1.17),1.,STEEL)
				_block(post,.78)
			beam(p-x*1.26+UP*.84,p+x*1.26+UP*.84,1.4,STEEL)
			beam(p-x+UP*1.62,p+x+UP*1.62,.16,bright(GOLD),.8)
			_block(p,1.42)
			sign_at(p+UP*2.3,"PUMP REGISTER" if id=="pump_room" else "HOIST  04",.33,tint)
		"deep_station":
			for k: float in [-1.,1.]:
				var start := p+n*k*.84
				beam(start-x*9.,start+x*9.,.19,STEEL)
			for i in 17:
				var foot := p+x*(i-8)
				beam(foot-n*1.52,foot+n*1.52,.12,WOOD)
			var platform := p-n*2.86
			features[id] = platform
			beam(platform-x*8.,platform+x*8.,.84,ROCK,2.45)
			beam(platform-x*7.9+UP*.43+n,platform+x*7.9+UP*.43+n,.13,bright(GOLD))
			for i in 9: _block(platform+x*(i-4)*1.78,1.24)
			for k: float in [-1.,1.]:
				var post := platform+x*k*5.
				beam(post,post+UP*4.3,.17,STEEL)
			beam(platform-x*5.1+UP*4.,platform+x*5.1+UP*4.,.38,STEEL)
			sign_at(platform+UP*3.38,"MAIL   /   PLATFORM  7",.46,GOLD)
		"echo_vault":
			for i in 11:
				var q := p+x*(i-5)*1.41
				var h := 5. + 7.*absf(sin(i*.46))
				beam(q,q+UP*h,1.06,STEEL)
				beam(q+UP*(h-.52),q+UP*h,1.1,bright(tint))
				_block(q,.82)
				for j in int(h)-1:
					var shelf := q+UP*(j+.8)-n*.53
					beam(shelf-x*.4,shelf+x*.4,.08,GOLD)
			for j in 3:
				for i in 24:
					var ring := c + UP*(6.+2.*j)
					var v := Vector3.RIGHT*(2.7+1.26*j)
					beam(ring+v.rotated(UP,TAU*i/24.),ring+v.rotated(UP,TAU*(i+1)/24.),.136,bright(tint))
			sign_at(p-n+UP*3.6,"RESONANT ARCHIVE",.5,tint)
		"mirror_pool","brine_lake","black_siphon","chalk_falls":
			_pool(p-n*2.2,x,n,6.7,tint)
			for i in 12:
				var q := p + x*(i-5.5)*.55
				beam(q,q+UP*rng.randf_range(.7,4.1),.49,bright(tint.darkened(.43)))
				_block(q,.38)
		"fossil_hall":
			beam(p-x*6.,p+x*6.,.67,Color("cfb78b"))
			for i in 13:
				var root := p+x*(i-6)
				_block(root,1.18)
				var length := 2. + 3.3*sin(i*PI/12.)
				for k: float in [-1.,1.]:
					var prev := root
					for j in 5:
						var t := (j+1)/5.
						var v := root+UP*t*length+n*k*sin(t*2.8)*length*.34
						beam(prev,v,.28 - .11*t,Color("ffe5ad"))
						prev = v
		"lantern_bridge","signal_cairn","moth_chamber":
			for j in 22:
				var q := c+Vector3.RIGHT.rotated(UP,j*TAU/22.)*rng.randf_range(3.,10.)
				var h := rng.randf_range(4.1,7.1)
				beam(q+UP*h,q+UP*15.,.034,STEEL)
				beam(q+UP*h,q+UP*(h+.65),.37,bright(GOLD))
		_:
			for i in 29:
				var q := p+x*rng.randf_range(-5.,5.) + n*rng.randf_range(-1.8,1.8)
				shard(q,q+UP*rng.randf_range(1.,8.)+x*rng.randf_range(-1.1,1.1),.8,bright(tint.darkened(.25)))
				_block(q,.83)

func _pool(p: Vector3,x: Vector3,n: Vector3,r: float,tint: Color):
	var c := p + UP*.065
	for i in 32:
		var a := TAU * i / 32.
		var b := TAU * (i+1) / 32.
		var left := x*sin(a)*r+n*cos(a)*r*.64
		var right := x*sin(b)*r+n*cos(b)*r*.64
		tri(c,c+left,c+right,bright(tint.darkened(rng.randf_range(.46,.51))))
		if i%3 == 0:
			beam(c+left*.75,c+right*.75,.035,bright(tint.darkened(.22)))
