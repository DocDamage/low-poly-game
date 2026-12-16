extends Node3D
## Local sidewalk activity supplements residents with actual home/work schedules.
## Paths are partitioned at junctions. Only occupied streets near the player have actors.
const CELL=96.
const RADIUS=102.
var life
var revision=-1
var cells={}
var groups={}
var scan=0.
var clock=0.
var vintage=false
var late=false
var wet=false
var game

func cell(p:Vector3):
	return Vector2i(floori(p.x/CELL),floori(p.z/CELL))

func register(p,axis,length,side):
	var key=Vector2i(roundi(p.x*10),roundi(p.z*10))
	var seed_id=absi(hash(key))
	var entry={"key":key,"at":p,"axis":axis,"side":side,"length":length,"id":seed_id}
	cells.get_or_add(cell(p),[]).append(entry)

func clear():
	for g in groups.values():g.root.queue_free()
	groups.clear()

func rebuild():
	clear()
	cells.clear()
	revision=life.census_version
	for r in life.ed.avenues.routes:
		if not r.options.walks or int(r.options.kind) not in [0,1] or r.options.points.size()!=2 or r.line.size()<2:continue
		var start:Vector3=r.line[0]
		var end:Vector3=r.line[-1]
		var axis=(end-start).normalized()
		var length=end.distance_to(start)-34.
		if length<9. or absf(axis.y)>.025:continue
		var count=maxi(1,roundi(length/23.))
		var span=length/count
		for i in count:
			var p=start+axis*(17.+(i+.5)*span)+Vector3.UP*.18
			for s in [-1.,1.]:
				var side=axis.cross(Vector3.UP)*s
				register(p+side*(r.width*.5+.9),axis,span*.47,side)
	for tile in life.ground_roads:
		if tile.extra.get("road_kit","")!="lpr_street12" or not tile.asset_id.ends_with("::Road1"):continue
		var axis=tile.basis.z.normalized()
		for s in [-1.,1.]:
			var side=axis.cross(Vector3.UP)*s
			register(tile.position+Vector3.UP*.39+side*5.05,axis,5.2,side)
	scan=0.

func free_at(p):
	var flat=Vector2(p.x,p.z)
	if not life.w.world_rect().has_point(flat) or life.w.water.has_water_cell(flat) or not game.ops.walkable(p):return false
	if absf(p.y-life.w.terrain.height_at(flat)-.36)>.14:return false
	if vintage and not game.hud.phone.tale.stage.street_clear(flat):return false
	var exp=game.hud.phone.expeditions
	if exp.enabled() and not exp.lots.road_clear(p):return false
	for obj in life.w.query_aabb(AABB(p-Vector3(.47,.1,.47),Vector3(.94,2.2,.94))):
		if obj.visible and obj.layer in ["structure","vehicle","nature","furniture","prop"]:return false
	return true

func populate(entry,focus):
	# Use the longest unobstructed part of a block. Never steer around a tree into traffic.
	var start=-entry.length
	var a=0.
	var b=0.
	var t=start
	while t<=entry.length:
		if not free_at(entry.at+entry.axis*t):start=t+.8
		elif t-start>b-a:
			a=start
			b=t
		t+=.8
	if b-a<3.:return
	var origin=entry.at+entry.axis*((a+b)*.5)
	if focus.distance_to(origin)<2.:return
	var id=entry.id
	var kind="stroll"
	if id%5==0 and not late and not wet:kind="chat"
	elif id%4==0 and not wet:kind="jog"
	elif id%3==0 and not late and not wet:kind="browse"
	var root=Node3D.new()
	root.position=origin
	add_child(root)
	var actors=[]
	for i in (2 if kind=="chat" else 1):
		var actor=life._person(8000+(id%6000)*2+i)
		root.add_child(actor)
		actors.append(actor)
		if wet:
			var umbrella=MeshInstance3D.new()
			umbrella.mesh=preload("res://scripts/story/location_art.gd").mesh("Umbrella")
			var cloth=StandardMaterial3D.new()
			cloth.albedo_color=Color.from_hsv((id%21)/21.,.55,.82)
			umbrella.material_override=cloth
			actor.add_child(umbrella)
			umbrella.position.y=2.34
			life._box(actor,Vector3(.023,1.2,.023),Vector3(.28,1.63,0),Color("302735"))
	var distance=(b-a)*.5-.34
	groups[entry.key]={"root":root,"actors":actors,"kind":kind,"dir":1 if id%2 else -1,"axis":entry.axis,"side":entry.side,"stride":0.,"limit":distance,"offset":distance*sin(id),"wait":0.,"speed":3.1 if kind=="jog" else 1.22+float(id%6)*.1,"phase":float(id%21)}

func survey(focus):
	var center=cell(focus)
	var limit=7 if late else (12 if wet else 24)
	var choices=[]
	for x in range(-2,3):
		for z in range(-2,3):
			for place in cells.get(center+Vector2i(x,z),[]):
				if late and place.id%3!=0:continue
				if place.at.distance_squared_to(focus)<RADIUS*RADIUS:choices.append(place)
	choices.sort_custom(func(a,b):return a.at.distance_squared_to(focus)<b.at.distance_squared_to(focus))
	for key in groups.keys():
		if groups[key].root.position.distance_to(focus)>RADIUS+15.:
			groups[key].root.queue_free()
			groups.erase(key)
	var checked=0
	for entry in choices:
		if groups.size()>=limit or checked>=40:break
		if not groups.has(entry.key):
			checked+=1
			populate(entry,focus)

func animate(g,focus,dt):
	var at=g.root.position
	if g.kind=="chat":
		for i in 2:
			var n=g.actors[i]
			var dir=g.axis*(1 if i==0 else -1)
			n.position=-dir*.77
			n.rotation.y=atan2(-dir.x,-dir.z)
			n.pose(clock,0.)
			var beat=fposmod(clock+g.phase+i*3.6,7.2)
			if beat<2.:n.perform("reach",beat*.5,.4)
		return
	var n=g.actors[0]
	var dir=g.axis*g.dir
	var near=n.global_position.distance_to(focus)<1.8
	g.wait=maxf(0.,g.wait-dt)
	var moving=g.wait<=0 and not near
	if moving:
		g.offset+=dt*g.speed*g.dir
		if absf(g.offset)>=g.limit:
			g.offset=clampf(g.offset,-g.limit,g.limit)
			g.dir=-g.dir
			g.wait=4. if g.kind=="browse" else .3
		g.stride+=dt*g.speed*5.
	n.position=g.axis*g.offset
	if near:dir=(focus-n.global_position).normalized()
	elif g.wait>0. and g.kind=="browse":dir=g.side
	n.rotation.y=lerp_angle(n.rotation.y,atan2(-dir.x,-dir.z),1.-exp(-8.*dt))
	n.pose(g.stride,1. if moving else 0.)
	if near:n.perform("wave",fposmod(clock+g.phase,3.)/3.,1.)
	elif g.kind=="jog" and moving:n.run_stride(g.stride,.6)

func tick(dt,cam,rain):
	game=life.get_tree().current_scene
	var phone=game.hud.phone
	visible=cam.mode in ["Walk","Drive","Follow"] and not cam.room and not cam.activity and not phone.movie and not phone.expeditions.cave and phone.tale.zone=="" and life.population>0
	if not visible:return
	var old=is_instance_valid(phone.tale.stage) and phone.tale.stage.vintage
	var dark=cam.hour<5.5 or cam.hour>22.
	if vintage!=old or late!=dark or wet!=rain:
		vintage=old
		late=dark
		wet=rain
		clear()
		scan=0.
	if revision!=life.census_version:rebuild()
	var focus=life.ed.rig.target if cam.mode=="Follow" else cam.current
	scan-=dt
	clock+=dt
	if scan<=0.:
		scan=.48
		survey(focus)
	for g in groups.values():animate(g,focus,dt)
