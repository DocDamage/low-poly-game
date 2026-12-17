extends RefCounted
const Kit=preload("res://scripts/world/night_kit.gd")
const Worker=preload("res://scripts/world/trade_worker.gd")
const Trades=preload("res://scripts/world/trades.gd")
var obj
var persistent_case:=""
var completed:=false
var fx
var address
var site
var away=0.
var work=0.
var phase=-1
var crew={}
var queue=[]
var bounds
var world
var scaffolds=[]
var staging
var decks=[]
var parent
var van
var route=PackedVector3Array()
var segment=1
var transit=false
var sign

func dispatch():
	# Travel on the live street network. Isolated sites receive a local crew.
	var life=parent.cam.main.life
	var depot=world.get_object("high_"+Trades.LIST[0][0])
	if not depot or not depot.visible or life.graph.get_point_count()==0:return
	var a=life.graph.get_closest_point(depot.position)
	var b=life.graph.get_closest_point(bounds.get_center())
	if life.graph.get_point_position(b).distance_to(bounds.get_center())>80:return
	route=life.graph.get_point_path(a,b)
	if route.size()<2:return
	van=preload("res://scripts/world/avalon_motor.gd").new().build("Courier",Color("efa132"),5.3)
	parent.add_child(van)
	van.position=route[0]+Vector3.UP*.16
	transit=true

func travel(dt):
	var left=dt*15.
	while segment<route.size() and left>0.:
		var target=route[segment]+Vector3.UP*.16
		var dir=van.position.direction_to(target)
		if absf(dir.x)+absf(dir.z)>.01:van.rotation.y=atan2(-dir.x,-dir.z)
		var distance=target.distance_to(van.position)
		var step=minf(distance,left)
		van.position=van.position.move_toward(target,step)
		van.animate(step,0,false,parent.cam.night,15.,dt)
		left-=step
		if step>=distance:segment+=1
	if segment<route.size():return
	transit=false
	van.position+=van.basis.x*2.6
	van.animate(0.,0.,true,parent.cam.night)
	mobilize()

func complete_phase():
	for i in crew:
		if i<0:continue
		var account=Trades.account(world,i)
		account.completed+=1
		account.last=address
		account.fees+=roundi(110.+bounds.size.x*bounds.size.z*(1.1+.1*i))

func setup(owner,building,debris):
	parent=owner
	world=owner.cam.ed.world
	obj=building
	fx=debris
	bounds=obj.world_aabb()
	address=owner.cam.main.life.title(obj) if obj is PlacedObject else obj.uid
	queue=fx.sections.values()
	queue.sort_custom(func(a,b):return a[5].y<b[5].y)

func mobilize():
	site=Node3D.new()
	site.name="Construction"
	parent.add_child(site,true)
	site.position=bounds.get_center()
	site.position.y=bounds.position.y
	var half=bounds.size*.5
	for side in [-1,1]:
		for axis in 2:
			var span=bounds.size[axis*2]
			var n=maxi(1,ceili(span/4.))
			for i in n:
				var pos=Vector3(span*((i+.5)/n-.5),0,side*(half[2-axis*2]+.59))
				if axis:pos=Vector3(pos.z,0,pos.x)
				var rail=Kit.put(site,"Barrier",pos,PI/2 if axis else 0.)
				rail.scale.x=span/n/3.36
				for floor_index in clampi(ceili(bounds.size.y/4.),1,9):
					var frame=Kit.put(site,"Scaffold",pos+Vector3.UP*4*floor_index,rail.rotation.y)
					frame.scale.x=span/n/4.
					scaffolds.append(frame)
	staging=Node3D.new()
	site.add_child(staging)
	place_yard(half)
	var parallel=staging.get_meta("inline")
	deck(Vector3.ZERO,Vector3(12 if parallel else 6,.57,2.16))
	if not parallel:
		for x in [-2.,2.]:deck(Vector3(x,0,2.51),Vector3(1.62,.57,2.88))
	staging.position.y+=.57
	Kit.panel(staging,Vector3(0,2.82,-.82),Vector3(5.35,.5,.09),"193345")
	for side in [-1,1]:
		Kit.panel(staging,Vector3(side*2.64,1.4,-.82),Vector3(.08,2.8,.08),"dfac3a")
	Kit.panel(staging,Vector3(2.6,2.93,0),Vector3(.105,5.86,.11),"fab133")
	Kit.panel(staging,Vector3(2.,5.82,0),Vector3(1.3,.12,.11),"fab133")
	sign=Label3D.new()
	staging.add_child(sign)
	sign.position=Vector3(0,2.82,-.76)
	sign.pixel_size=.0037
	sign.font_size=46
	sign.outline_size=13
	sign.double_sided=true
	for pair in fx.floor_skins:pair[0].hide()
	shift(0)
	fx.set_process(false)

func deck(offset,size):
	var bay=Kit.put(site,"DeckBay",staging.position+staging.basis*offset,staging.rotation.y)
	bay.scale=Vector3(size.x,2.*size.y,size.z)
	decks.append([bay.global_position,size,staging.basis])

func place_yard(half):
	# Check both loading lanes, benches, and the entire carry path, including
	# street furniture outside the building footprint. Keep the best frontage.
	var best=INF
	for side in 4:
		var axes=Basis(Vector3.UP,side*PI*.5)
		var width=half.x if side%2==0 else half.z
		var depth=half.z if side%2==0 else half.x
		for offset in [0.,-width*.56,width*.56]:
			for inline in [false,true]:
				var shift_x=offset
				var base=site.position+axes*Vector3(shift_x,0,depth+2.17)
				var penalty=1.-axes.z.dot(obj.global_basis.z.normalized())+absf(offset)*.1
				var lanes=[[-2.,1.48,1.93,4.98],[0.,0,1.98,1.57],[3.74,0.,5.,1.51] if inline else [2.,1.48,1.56,4.96]]
				# Salvage uses the left bay during the first shift.
				if inline:lanes[0]=[-3.62,0.,4.95,1.55]
				for lane in lanes:
					var mid=base+axes*Vector3(lane[0],0,lane[1])
					var size=axes.x.abs()*lane[2]+axes.z.abs()*lane[3]+Vector3.UP*2.34
					var region=AABB(mid-size*.5+Vector3.UP*1.25,size)
					for obstacle in world.query_aabb(region.grow(.12)):
						if not obstacle.visible or obstacle==obj:continue
						if obstacle.layer=="road":penalty+=70
						elif obstacle.world_aabb().intersects(region):penalty+=100
					for corner in [mid,region.position,region.end]:
						var xy=Vector2(corner.x,corner.z)
						if not world.world_rect().has_point(xy) or world.water.has_water_cell(xy):penalty+=200
						penalty+=absf(world.terrain.height_at(xy)-mid.y)*10.
				if penalty<best:
					best=penalty
					staging.basis=axes
					staging.position=base-site.position
					staging.set_meta("inline",inline)

func shift(index):
	if phase>=0:complete_phase()
	for worker in crew.values():
		worker.hide()
		worker.queue_free()
	crew.clear()
	phase=index
	sign.text=Trades.LIST[index*2][1]+"   /   "+Trades.LIST[index*2+1][1]
	for i in [2*index,2*index+1,-1]:
		var f=Worker.new()
		staging.add_child(f)
		f.position.x=2. if i<0 else (-2. if i%2==0 else 0.)
		if staging.get_meta("inline") and i in [-1,0]:f.rotation.y=PI/2 if i<0 else -PI/2
		f.setup(parent.cam.main.life,i)
		crew[i]=f

func finish():
	if is_instance_valid(obj) and not obj.extra.get("hidden",false):obj.show()
	if is_instance_valid(fx):fx.queue_free()
	if is_instance_valid(site):site.queue_free()
	if is_instance_valid(van):van.queue_free()
	parent.cam.main.batching.invalidate()

func step(dt,eye):
	if not is_instance_valid(obj) or parent.cam.ed.world!=world or not is_instance_valid(fx):
		finish()
		return true
	var near=bounds.grow(110.).has_point(eye)
	if transit:
		if bounds.grow(1.4).has_point(eye):return false
		travel(dt)
		return false
	if not site:
		away=0. if near else away+dt
		if away<30.:return false
		dispatch()
		if not transit:mobilize()
		return false
	if bounds.grow(.32).has_point(eye):return false
	work=minf(work+dt,96.)
	var next=mini(5,int(work/16.))
	if next!=phase:shift(next)
	if near:
		for i in crew:crew[i].animate(fmod(work,16.) if i>=0 else work)
	for scaffold in scaffolds:scaffold.visible=scaffold.position.y<=2.+bounds.size.y*work/75. and work<95.
	for i in queue.size():
		var s=queue[i]
		var u=(i+.5)/queue.size()
		var cleared=work>u*14.
		var fitted=work>16.+u*64.
		s[0].visible=not cleared or fitted
		if fitted:s[0].global_transform=Transform3D(Basis.IDENTITY,s[5])
	if work<96.:return false
	complete_phase()
	if persistent_case!="":
		# Restore only the exact parcel that this persistent contractor owns.
		if str(obj.extra.get("disaster_case",""))!=persistent_case:
			finish()
			return true
		var record: Dictionary=obj.to_record()
		record.erase("hidden")
		record.erase("disaster_case")
		world.apply_records([record])
	completed=true
	if is_instance_valid(obj) and world.city.get("avalon",false):
		preload("res://scripts/meridian/city_programs.gd").credit(preload("res://scripts/meridian/city_state.gd").state(world.city),"physical_rebuild",address,int(world.city.get("day",0)))
		parent.cam.ed.history.mark_dirty()
	finish()
	return true
