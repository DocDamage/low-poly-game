extends Node3D
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const Flock=preload("res://scripts/quad/wildlife/flock.gd")
const Sites=preload("res://scripts/quad/sites.gd")
var area
var flocks=[]
var residents=[]
var pens=[]
var clock=0.
var last=-1.
var hint=""
var focus=-1
var feeding={}
var flock_index=-1
var sightings={}
var host
var visitor=Vector3.ZERO
var near_animal
var shown=""
var remaining=0.
func label(title,at,scale_px):
	var sign=Label3D.new()
	add_child(sign)
	sign.text=title
	sign.double_sided=true
	sign.position=at
	sign.font_size=56
	sign.pixel_size=scale_px
	sign.modulate=Color("fff2cb")
	sign.outline_size=6
	sign.visibility_range_end=62
	return sign

func scenery(rows):
	# Instance the static Blender layout in cullable 80-metre sections.
	var chunks={}
	for r in rows:
		var cell=Vector2i(floori(r[1]/80.),floori(r[2]/80.))
		var group=chunks.get_or_add(cell,{}).get_or_add(r[0],[])
		group.append(Transform3D(Basis(Vector3.UP,r[5]).scaled(Vector3.ONE*r[3]),Vector3(r[1],r[4],r[2])))
	for cell in chunks:
		for key in chunks[cell]:
			var batch=MultiMeshInstance3D.new()
			var mm=MultiMesh.new()
			mm.transform_format=MultiMesh.TRANSFORM_3D
			mm.mesh=Animal.meshes[key]
			var transforms=chunks[cell][key]
			mm.instance_count=transforms.size()
			for i in transforms.size():mm.set_instance_transform(i,transforms[i])
			batch.multimesh=mm
			batch.visibility_range_end=410 if key.begins_with("Crown") else 290
			if key=="Bromeliad":batch.visibility_range_end=119
			add_child(batch)

func build(parent,id,phone):
	parent.add_child(self)
	name="Wildlife"
	host=phone
	area=id
	Animal.prepare()
	var catalog=Animal.library()
	sightings=host.main.life.trade.player().get_or_add("wildlife_log",{})
	if area=="gardens":
		flocks.append(Flock.new().build(self,Vector3.ZERO,["Cardinal","BlueJay","Sparrow","Dove","Finch","Robin","Starling","Crow"]))
		return
	if area=="coast":
		flocks.append(Flock.new().build(self,Vector3.ZERO,["Tern","Pelican","Gull","Cormorant","Puffin"],true))
		return
	Animal.prop(self,id.capitalize()+"Ground",Vector3.ZERO)
	scenery(catalog.lots[id])
	if id=="zoo":
		label("C A N O P Y     •     Z O O",Vector3(0,4.32,27.22),.009)
		for row in catalog.zoo:
			var anchor=Vector3(row[1],0,row[2])
			var sign=anchor+Vector3(-4,1.52,22.12)
			label(row[0].capitalize().to_upper(),sign,.005)
			var food="Chow" if row[0] in ["Caiman","Lion","Tiger","Fox","Wolf","SnowLeopard","Jaguar"] else "Greens" if row[0] in ["Giraffe","Elephant","Panda","Zebra","Rhino","Okapi","Deer","Llama","Camel","Gazelle","Tortoise"] else "Treat"
			var treat=Animal.prop(self,food,anchor+Vector3(0,.265,19))
			treat.hide()
			var animals=[]
			for j in 2:
				var animal=Animal.new().spawn(self,row[0],anchor+Vector3(6*j-3,.05,4+j*5),residents.size())
				if j:animal.scale=Vector3.ONE*.82
				animals.append(animal)
				residents.append(animal)
			pens.append([anchor+Vector3(0,0,24),animals,treat])
		flocks.append(Flock.new().build(self,Vector3(0,0,-27),["Finch","BlueJay","Dove","Sparrow"]))
	else:
		label(Sites.TITLE[id].to_upper(),Vector3(0,4.32,294.23),.008)
		var keys=catalog.herds[id]
		var jungle=id=="jungle"
		for row in 5:
			for col in 8:
				var x=[-337,-241,-138,-25,21,174,259,340][col]
				var z=262-row*122
				var key=keys[(row*3+col)%keys.size()] if jungle else keys[col/2]
				for j in (1 if key in ["Jaguar","Tiger"] else 3):
					var pos=Vector3(x+6*j,.04,z-4*j)
					residents.append(Animal.new().spawn(self,key,pos,residents.size()))
		for spot in [Vector3(-6,0,249),Vector3(22,0,-3),Vector3(-147,0,-206)]:
			flocks.append(Flock.new().build(self,spot,["Macaw","Toucan","Ibis"] if jungle else ["Dove","Finch","Starling"],false,true))

func avoid(at,index):
	var point=Vector2(at.x,at.z)
	for obstacle in Sites.obstacles(area,point):
		var offset=point-obstacle[0]
		var gap=obstacle[1]+.62
		if offset.length_squared()<gap*gap:
			point=obstacle[0]+offset.normalized().rotated(.025 if index%2 else -.025)*gap
	return Vector3(point.x,at.y,point.y)

func tick(cam,dt):
	visitor=to_local(cam.current)
	var now=(float(cam.ed.world.city.get("day",0))*24.+cam.hour)*75.
	if last<0:clock=now
	var elapsed=0. if cam.paused else maxf(0.,now-last) if cam.cycle else dt
	if last<0:elapsed=0.
	clock+=elapsed
	var delta=minf(elapsed,.12)
	last=now
	remaining-=dt
	near_animal=null
	focus=-1
	flock_index=-1
	hint=""
	for i in flocks.size():
		var flock=flocks[i]
		var dist=visitor.distance_to(flock.position)
		flock.visible=dist<174
		if not flock.visible:continue
		flock.step(clock,delta,cam.hour)
		if dist<18 and flock.nesting:
			flock_index=i
			hint="Refill seed tray  /  "+str(flock.deliveries)+" nest deliveries"
		elif dist<40 and flock.sea:hint="Log seabird sightings"
		elif dist<30 and flock.tropical:hint="Log canopy birds"
	for i in pens.size():
		var pen=pens[i]
		if visitor.distance_to(pen[0])<6.:
			focus=i
			var species=pen[1][0].species
			hint=species.capitalize()+"   /   "+("Observe at station" if feeding.has(i) else "Start keeper feeding")
		if feeding.has(i) and clock>=feeding[i]:
			feeding.erase(i)
			pen[2].hide()
			for a in pen[1]:a.feeding=false
	var best=34.
	for a in residents:
		var distance=a.position.distance_to(visitor)
		a.visible=distance<148.
		if not a.visible:continue
		if a.bird:
			var center=a.home+Vector3(0,2.7,0)
			var t=clock*.67+a.seed_id
			var goal=a.target if a.feeding else center+Vector3(6*cos(t),sin(t*2),6*sin(t))
			var flying=a.approach(goal,delta,6.)
			a.pose("fly" if flying else "peck",delta,3.)
		else:a.roam(clock,delta,cam.hour,6. if area=="zoo" else 24. if area=="jungle" else 42.,visitor)
		if distance<best:
			best=distance
			near_animal=a
	if not hint and near_animal:
		hint="Log "+near_animal.species.capitalize()+"   /   "+near_animal.task
	if not hint and area in ["zoo","reserve","jungle"] and Sites.nearby(Vector2(cam.current.x,cam.current.z))==area:
		hint="Field notes   /   "+str(sightings.size())+" species"
	if remaining>0:hint=shown

func record(key,task):
	sightings[key]=[task,host.cam.hour,area]
	host.hud.ed.history.mark_dirty()
	if host.tale.active():host.tale.dirty()

func use():
	if not hint:return false
	remaining=3.
	if focus>=0:
		var pen=pens[focus]
		if feeding.has(focus):
			shown=pen[1][0].species.capitalize()+"   /   "+pen[1][0].task
			record(pen[1][0].species,pen[1][0].task)
			return true
		feeding[focus]=clock+36.
		pen[2].show()
		for i in 2:
			var animal=pen[1][i]
			animal.target=pen[2].position+Vector3((i*2-1)*clampf(animal.spec[1]*.5,.46,1.51),-.215,-animal.spec[1]*.86)
			if animal.bird:animal.target.y=.27
			animal.feeding=true
		shown="Keeper station open   /   "+pen[1][0].species.capitalize()
	elif flock_index>=0:
		flocks[flock_index].refill_until=clock+16.
		shown="Seed tray refilled"
		for b in flocks[flock_index].birds:
			if b.position.distance_to(Vector3(0,1.6,4))<5:record(b.species,b.task)
	elif near_animal and not hint.begins_with("Log canopy"):
		record(near_animal.species,near_animal.task)
		shown=near_animal.species.capitalize()+"   /   "+near_animal.task+"   •   "+str(sightings.size())+" logged"
	else:
		for flock in flocks:
			for b in flock.birds:
				if visitor.distance_to(flock.position+b.position)<45:record(b.species,b.task)
		shown="Wildlife journal   /   "+str(sightings.size())+" species   •   Phone → Field trips"
	return true
