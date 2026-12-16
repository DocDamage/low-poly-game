extends RefCounted
const INK = Color("0b1521")
const TEXT = Color("f4efe6")
const MINT = Color("38d6c5")
const GOLD = Color("ebc477")
const ROUTE = Color("c192ff")
const SECOND = Color("a6bbcf")
const LAND = Color("25394b")
var g
var grid=AStarGrid2D.new()
var canvas
var target=-1
var path=PackedVector2Array()
var last=Vector2.INF
var center
var factor
var base
var large=false

func setup(game):
	g=game
	grid.region=Rect2i(-77,-110,155,221)
	grid.cell_size=Vector2(2,2)
	grid.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	for i in g.MAP:
		block(Vector2(i[2],i[3]),Vector2(17.4,11.45))
	for i in g.life.STANDS:block(Vector2(i[0],i[1]),Vector2(3,1.7))
	for i in g.life.SEATS:block(Vector2(i[0],i[1]),Vector2(2.6,1.3))
	for side in [-1,1]:block(Vector2(side*82,203),Vector2(77.65,2.8))
	for x in [-153,-91,-47,47,91,153]:
		for y in range(-195,200,27):block(Vector2(x,y),Vector2(1.45,1.45))
	canvas=Control.new()
	g.tour.add_child(canvas)
	canvas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	canvas.mouse_filter=Control.MOUSE_FILTER_IGNORE
	canvas.draw.connect(draw)

func block(p,half):
	var a=Vector2i(((p-half)/2.).ceil())
	var b=Vector2i(((p+half)/2.).floor())
	grid.fill_solid_region(Rect2i(a,b-a+Vector2i.ONE).intersection(grid.region))

func cell(p):
	var c=Vector2i((p/2.).round()).clamp(grid.region.position,grid.region.end-Vector2i.ONE)
	if not grid.is_point_solid(c):return c
	for r in range(1,11):
		for x in range(-r,r+1):
			for y in range(-r,r+1):
				var n=c+Vector2i(x,y)
				if grid.is_in_boundsv(n) and not grid.is_point_solid(n):return n
	return c

func flat(p):return Vector2(p.x,p.z)

func route(a,b):
	var result=grid.get_point_path(cell(a),cell(b))
	if result.size():result.append(b)
	return result

func goal():
	if target>=0:return flat(g.door(target))
	if target==-2:return Vector2(0,200)
	return Vector2.INF

func set_goal(i):
	target=i
	last=Vector2.INF

func update():
	canvas.visible=g.chosen<0 and g.comics.state=="idle" and not g.catalog and not g.life.menu and not g.school.open
	if not canvas.visible:return
	large=g.map_open
	if g.life.relay>=0 and g.here<0:
		var r=g.life.STANDS[g.life.relay]
		var next=Vector2(r[0],r[1]+2)
		if path.is_empty() or path[-1]!=next or last.distance_to(flat(g.pos))>3:
			last=flat(g.pos)
			path=route(last,next)
	elif target!=-1 and g.here<0:
		var pos=flat(g.pos)
		if pos.distance_to(goal())<3.1:
			target=-1
			path.clear()
		elif last.distance_to(pos)>3 or not path or path[-1]!=goal():
			last=pos
			path=route(pos,goal())
	else:path.clear()
	canvas.queue_redraw()

func xy(p):return center+(p-base)*factor

func draw():
	var size=canvas.size
	var inside=g.here>=0
	var extent=Vector2(320,452) if large else Vector2(141,141)
	factor=minf((size.y-193.)/452.,size.x*.46/320.) if large else (9. if inside else 1.26)
	if inside:extent=Vector2(19,17)
	var dims=extent*factor
	center=Vector2(size.x-24-dims.x*.5, size.y*.49 if large else size.y-116-dims.y*.5)
	base=Vector2.ZERO if large or inside else flat(g.pos).clamp(Vector2(-87,-152),Vector2(87,152))
	var rect=Rect2(center-dims*.5,dims)
	canvas.draw_rect(rect.grow(5),INK)
	canvas.draw_rect(rect,LAND)
	if not inside:
		for x in [-145,-95,-46,0,46,95,145]:
			var strip=Rect2(xy(Vector2(x-2.5,-222)),Vector2(5,444)*factor)
			if rect.intersects(strip):canvas.draw_rect(rect.intersection(strip),Color("506778"))
		for y in range(-210,211,42):
			var strip=Rect2(xy(Vector2(-150,y-3)),Vector2(300,6)*factor)
			if rect.intersects(strip):canvas.draw_rect(rect.intersection(strip),Color("506778"))
		for i in g.MAP.size():
			var p=xy(Vector2(g.MAP[i][2],g.MAP[i][3]))
			var tile=Rect2(p-Vector2(16,10)*factor,Vector2(32,20)*factor)
			if not rect.intersects(tile):continue
			var active=g.school.live(i)
			var tint=GOLD if large and g.selected==i else MINT if active else Color("7791a3")
			canvas.draw_rect(tile.intersection(rect),tint)
			if rect.grow(-11).has_point(p):canvas.draw_string(ThemeDB.fallback_font,p+Vector2(-7,5),"%02d"%(i+1),HORIZONTAL_ALIGNMENT_LEFT,-1,12,INK)
		for booth in g.life.STANDS:
			var p=xy(Vector2(booth[0],booth[1]))
			if rect.has_point(p):canvas.draw_circle(p,4,GOLD)
		var preview=route(flat(g.pos),flat(g.door(g.selected))) if large else path
		for i in range(1,preview.size()):
			var a=xy(preview[i-1])
			var b=xy(preview[i])
			if rect.has_point(a) and rect.has_point(b):canvas.draw_line(a,b,ROUTE,4)
		if preview.size():
			canvas.draw_circle(xy(preview[-1]).clamp(rect.position,rect.end),6,ROUTE)
	else:
		for side in [-1,1]:
			for j in 4:canvas.draw_rect(Rect2(xy(Vector2(side*4.5-2.25,-5+j*3)),Vector2(4.5,1)*factor),Color("6e8598"))
		for p in g.school.members:
			if p.body.visible and p.at==g.here:canvas.draw_circle(xy(flat(p.body.position)),3,MINT if p.role=="Student" else GOLD)
		canvas.draw_rect(Rect2(xy(Vector2(-1.,7.)),Vector2(18,6)),ROUTE)
	var pos=xy(flat(g.pos))
	var pts=PackedVector2Array()
	for v in [Vector2(0,-10),Vector2(7,7),Vector2(0,4),Vector2(-7,7)]:pts.append(pos+v.rotated(-g.yaw))
	canvas.draw_colored_polygon(pts,Color.WHITE)
	var label=g.school.time_text()+"    "+("Floor "+str(g.floor_id+1) if inside else "N ↑")
	canvas.draw_string(ThemeDB.fallback_font,rect.position+Vector2(1,-10),label,HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color.WHITE)
