extends RefCounted
## Story scenery streamed independently of the player's editable city.
const NAMES=["Northbank Oval","Winding Pines Circuit","East Fork Raceway","Juneberry Farm","Suncrest Farm","Fort Heron Military Airfield"]
const EAST=[-1620,-960,1650,-480,940,0]
const NORTH=-2570.
var stage
var paths={}
var plans={}
var revision=Vector3i(-1,-1,-1)
var chunks={}
var solids={}
var active=-1
var checkpoint=0
var elapsed=0.
var banner

func setup(owner):
	stage=owner
	if not owner.story.city().get("avalon",false):return
	for id in NAMES.size():
		var path=PackedVector2Array()
		var center=Vector2(EAST[id],NORTH)
		if id<3:
			for i in 64:
				var a=TAU*i/64.
				var p=Vector2(168*sin(a),94*cos(a))
				if id==1:p.y+=30*sin(3*a)*sin(a)
				if id==2:p.y*=1.-.45*pow(sin(2*a),2)
				path.append(center+p)
			path.append(path[0])
		else:path.append(center+Vector2(0,94))
		plans[id]=path
	banner=stage.signpost(stage,"",Vector3.ZERO,.03)
	banner.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	banner.hide()
	refresh()

# A custom road, lot, or changed coastline takes priority over Story scenery.
func refresh():
	if plans.is_empty():return
	var world=stage.story.hud.ed.world
	var version=Vector3i(stage.life.census_version,world.water.version,world.terrain.version)
	if version==revision:return
	revision=version
	for id in plans:
		var main=Rect2(EAST[id]-184,NORTH-134,368,268)
		var drive=Rect2(EAST[id]-6,NORTH+134,12,128)
		if available(world,main) and available(world,drive):
			paths[id]=plans[id]
		else:
			paths.erase(id)
			unload_site(id)
			if active==id:
				active=-1
				banner.hide()

func available(world,area:Rect2):
	if not world.world_rect().encloses(area):return false
	var region=AABB(Vector3(area.position.x,-2,area.position.y),Vector3(area.size.x,40,area.size.y))
	for obj in world.query_aabb(region):
		if obj.layer in ["structure","road","nature","prefab"]:return false
	for route in stage.story.hud.ed.avenues.routes:
		# Clip each segment to the site, including long unsampled straights.
		var box=region.grow(route.width*.5)
		var previous=route.line[0]
		for v in route.line:
			if minf(previous.z,v.z)<=box.end.z and maxf(previous.z,v.z)>=box.position.z:
				if box.intersects_segment(previous,v)!=null:return false
			previous=v
	for x in range(int(area.position.x),int(area.end.x),5):
		for z in range(int(area.position.y),int(area.end.y),5):
			var p=Vector2(x,z)
			if world.water.has_water_cell(p) or absf(world.terrain.height_at(p))>.04:return false
	return true

func unload_site(id):
	if not chunks.has(id):return
	solids.erase(chunks[id])
	chunks[id].queue_free()
	chunks.erase(id)

const Art=preload("res://scripts/story/location_art.gd")
const SITES=["Circuit0","Circuit1","Circuit2","Farm0","Farm1","Airfield"]

func solid(node,x,z,w,d,h):
	var item=[Rect2(node.position.x+x-w*.5,node.position.z+z-d*.5,w,d),h]
	for building in node.get_child(0).get_children():
		if building is Art.SiteBuilding and building.world_aabb().has_point(Vector3(node.position.x+x,1.,node.position.z+z)):
			item.append(building)
			break
	solids[node].append(item)

func stream(id):
	var node=stage.group(stage,Vector3(EAST[id],0,NORTH))
	chunks[id]=node
	solids[node]=[]
	Art.place(node,SITES[id])
	stage.signpost(node,NAMES[id].to_upper(),Vector3(0,5.6,126.19),.018)
	if id<3:
		for s in [-1,1]:
			var sign=stage.signpost(node,"START    /    FINISH",Vector3(s*.35,6.5,94),.022)
			sign.rotation.y=s*PI*.5
		var shift=-25 if id==2 else 0
		for i in 5:solid(node,-48,49-i*2+shift,58,2,1.2+i*1.1)
		for x in [20,36,52,68]:solid(node,x,42+shift,15,14,9.3)
		for x in [-61,-49,-37,-25,25,37,49,61]:solid(node,x,-1 if id==2 else 9,6,.82,2)
		for p in [[-74,5],[-69,12],[-61,10],[-54,17],[-43,14],[-38,22],[-28,16],[-16,26],[-11,18],[18,15],[29,19],[36,14],[45,11],[52,16],[68,9],[76,12]]:
			solid(node,p[0],-p[1],1,1,5)
	elif id<5:
		solid(node,0,23,23,32,8)
		for x in [-9,9]:solid(node,x,-11,8,8,16)
		for i in 5:
			var goat=load("res://scenes/fauna/Goat.scn").instantiate()
			node.add_child(goat)
			goat.position=Vector3(-11+i*5,0,56+sin(i*5)*5)
			goat.rotation.y=i*2.
	else:
		for x in [-125,-65,65,125]:
			solid(node,x,6,46,44,14)
			solid(node,x,80,38,18,10)
		solid(node,0,-8,10,10,24)

func tick(dt):
	refresh()
	if paths.is_empty():return
	var cam=stage.story.cam
	var at=Vector2(cam.current.x,cam.current.z)
	for id in paths:
		var distance=at.distance_to(Vector2(EAST[id],NORTH))
		if distance<550 and not chunks.has(id):stream(id)
		elif distance>650 and chunks.has(id):
			if not cam.arcade_pulse or not cam.arcade_pulse.keeps_loaded(chunks[id]):unload_site(id)
	if cam.mode!="Drive" or absf(at.y-NORTH)>150 or (active>=0 and absf(at.x-EAST[active])>206):
		active=-1
		banner.hide()
		return
	if cam.paused or not stage.story.main.life.running:return
	if active>=0:elapsed+=dt
	if active<0:
		for id in 3:
			if not paths.has(id):continue
			if at.distance_to(paths[id][0])<9 and cam.speed>1:
				active=id
				checkpoint=1
				elapsed=0.
				banner.show()
				break
	if active<0:return
	var path=paths[active]
	var target=path[checkpoint]
	if at.distance_to(target)<10.:
		checkpoint+=1
		if checkpoint==path.size():
			var city=stage.story.city()
			var key=NAMES[active]
			if not city.has("lap_times"):city.lap_times={}
			city.lap_times[key]=minf(elapsed,city.lap_times.get(key,INF))
			stage.story.hud.atlas.gps.message("Lap  %.2f s    •    Best  %.2f s"%[elapsed,city.lap_times[key]])
			stage.story.hud.ed.history.mark_dirty()
			checkpoint=1
			elapsed=0.
		target=path[checkpoint]
	banner.position=Vector3(target.x,3,target.y)
	banner.text="%.1f s   /   %02d of 64\n▼"%[elapsed,checkpoint]
