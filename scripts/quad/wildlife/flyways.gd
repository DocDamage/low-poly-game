extends Node3D
## Independent of the streamed scenery. A flock's origin is its home, never the camera.
const Sites=preload("res://scripts/quad/sites.gd")
const Flock=preload("res://scripts/quad/wildlife/flock.gd")
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const TOWN=["Cardinal","BlueJay","Sparrow","Dove","Finch","Robin","Starling","Crow"]
const MARINE=["Tern","Pelican","Gull","Cormorant","Puffin"]
const CANOPY=["Macaw","Toucan","Ibis"]
const SPEED={"Crow":14.,"Starling":15.,"Dove":14.,"Macaw":13.,"Gull":13.,"Tern":14.,"Pelican":15.,"Cormorant":16.,"Puffin":18.}
var world
var stations={}
var groups=[]
var trees=[]
var roofs=[]
var canopy=[]
var skyline={}
var dirty=true
var last=-1.
var clock=0.
var observer=Vector3.ZERO
var enabled=true

func index_land():
	trees.clear()
	roofs.clear()
	skyline.clear()
	for obj in world.objects.values():
		if not obj.visible:continue
		var tree="tree" in obj.display_name.to_lower() or "pine" in obj.display_name.to_lower()
		if not tree and obj.layer!="structure":continue
		var box=obj.world_aabb()
		if box.size.y<2.:continue
		var at=box.get_center()
		at.y=box.end.y+.1
		if tree:trees.append(at)
		elif box.size.y<42 and box.size.x>5 and box.size.z>5:roofs.append(at)
		var lo=(Vector2(box.position.x,box.position.z)/32.).floor()
		var hi=(Vector2(box.end.x,box.end.z)/32.).floor()
		for x in range(lo.x,hi.x+1):
			for z in range(lo.y,hi.y+1):
				var cell=Vector2i(x,z)
				skyline[cell]=maxf(skyline.get(cell,0.),at.y)
	dirty=false

func changed():dirty=true

func site(center,offset,kinds,sea=false,forest=false,free=false):
	var at=Vector3(center.x,.065,center.y)+offset
	var group=Flock.new()
	group.sky=self
	group.serial=groups.size()
	group.build(self,at,kinds,sea,forest,free)
	groups.append(group)
	if not free:stations.get_or_add(center,[]).append(group)
	return group

func setup(parent,source):
	parent.add_child(self)
	world=source
	world.objects_changed.connect(changed)
	index_land()
	Animal.prepare()
	for r in Animal.library().lots.jungle:
		if r[0]=="Crown1":canopy.append(Vector3(Sites.ORIGIN.jungle.x+r[1],14.*r[3],Sites.ORIGIN.jungle.y+r[2]))
	site(Sites.ORIGIN.gardens,Vector3.ZERO,TOWN)
	site(Sites.ORIGIN.coast,Vector3.ZERO,MARINE,true)
	for row in Sites.EXTRA_BIRDS:
		var sea=row[0]=="coast"
		site(Vector2(row[1],row[2]),Vector3.ZERO,MARINE if sea else TOWN,sea)
	site(Sites.ORIGIN.zoo,Vector3(0,0,-27),["Finch","BlueJay","Dove","Sparrow"])
	for key in ["jungle","reserve"]:
		for offset in [Vector3(-6,0,249),Vector3(22,0,-3),Vector3(-147,0,-206)]:
			site(Sites.ORIGIN[key],offset,CANOPY if key=="jungle" else ["Dove","Finch","Starling"],false,true)
	# Distribute urban families across actual trees and rooftops, including downtown.
	var occupied={}
	for urban in [false,true]:
		var pool=roofs if urban else trees
		var count=0
		for at in pool:
			var cell=Vector2i((Vector2(at.x,at.z)/520.).floor())
			if occupied.has(cell) or at.y>34.:continue
			occupied[cell]=true
			var types=["Starling","Crow","Dove"] if urban else TOWN
			var species=types[count%types.size()]
			site(Vector2(at.x,at.z),Vector3.UP*(at.y-.065),[species],false,false,true)
			count+=1
			if count>=18:break

func ground(p):
	return world.terrain.height_at(Vector2(p.x,p.z))

func clearance(at,goal,sea):
	var vector=goal-at
	vector.y=0
	var heading=vector.normalized()
	var high=ground(at)+(6. if sea else 13.)
	for step in [0.,16.,40.,72.,108.]:
		var probe=at+heading*minf(vector.length(),step)
		var point=Vector2(probe.x,probe.z)
		var cell=Vector2i((point/32.).floor())
		high=maxf(high,skyline.get(cell,0.)+4.)
		if point.distance_to(Sites.ORIGIN.dizzy)<370:high=maxf(high,104.)
		if point.distance_to(Sites.ORIGIN.campus)<218:high=maxf(high,45.)
		if point.distance_to(Sites.ORIGIN.jungle)<595 or point.distance_to(Sites.ORIGIN.reserve)<520:high=maxf(high,33.)
	return high

func destination(group,species,origin,rng):
	var sea=group.sea
	var range_m=1500. if sea or species in ["Starling","Crow","Ibis"] else 850. if species in ["Dove","Macaw","BlueJay"] else 430.
	var home=group.global_position
	var fresh=species=="Ibis"
	if sea or fresh:
		for attempt in 60:
			var p=Vector2(home.x,home.z)+Vector2.RIGHT.rotated(rng.randf_range(0,TAU))*rng.randf_range(190,range_m)
			if not world.world_rect().grow(-20.).has_point(p):continue
			if sea and p.y<850 and species!="Gull":continue
			if not world.water.has_water_cell(p) or world.water.water_depth(p)<.24:continue
			if Vector2(origin.x,origin.z).distance_to(p)<135:continue
			return [Vector3(p.x,world.water.level_at(p)+.09,p.y),"Fish"]
	var pool=trees
	if species in ["Macaw","Toucan"]:pool=canopy
	elif species in ["Starling","Crow","Dove"] and roofs and rng.randf()<.54:pool=roofs
	if not sea and pool:
		var start=rng.randi_range(0,pool.size()-1)
		for j in pool.size():
			var candidate=pool[(start+j)%pool.size()]
			if candidate.distance_to(home)>range_m or candidate.distance_to(origin)<105.:continue
			if species in ["Robin","Sparrow","Finch","Crow","Dove"] and rng.randf()<.64:
				var lawn=candidate+Vector3(5.,0,4.)
				var q=Vector2(lawn.x,lawn.z)
				if not world.water.has_water_cell(q) and world.query_aabb(AABB(Vector3(q.x-1,0,q.y-1),Vector3(2,4,2))).is_empty():
					lawn.y=ground(lawn)+.04
					return [lawn,"Forage"]
			return [candidate,"Perch"]
	# An edited level can remove all reachable trees. Search dry ground instead.
	for j in 24:
		var p=home+Vector3.RIGHT.rotated(Vector3.UP,rng.randf_range(0,TAU))*rng.randf_range(120.,range_m)
		var q=Vector2(p.x,p.z)
		if sea or not world.world_rect().grow(-5.).has_point(q) or world.water.has_water_cell(q):continue
		p.y=ground(p)+.05
		if world.query_aabb(AABB(p-Vector3.ONE,Vector3(2,5,2))).is_empty():return [p,"Forage"]
	return [home+Vector3.UP*10,"Return"]

func tick(cam,dt,show_birds):
	if dirty:index_land()
	observer=cam.current
	enabled=show_birds
	visible=enabled
	var now=(float(world.city.get("day",0))*24.+cam.hour)*75.
	if last<0:clock=now
	var elapsed=0. if cam.paused or last<0 else maxf(0.,now-last) if cam.cycle else dt
	last=now
	clock+=elapsed
	if elapsed<=0:return
	for group in groups:
		group.pending+=minf(elapsed,2.)
		if group.distant and group.pending<.42:continue
		var delta=group.pending
		group.pending=0.
		while delta>.5:
			group.step(clock-delta+.5,.5,cam.hour)
			delta-=.5
		group.step(clock,delta,cam.hour)
