extends Node3D
## Overdue Island • Extinction Pending Safari Park, 650 m off the south shore.
## Art and layout: tools/blender/prehistoric.py (Prehistoric.glb, Dinosaurs.glb, Prehistoric.json).
## Local coordinates: x east, z south, origin at Sites.ORIGIN.isle. The island streams in the shared
## world (like the wildlife trails), so it keeps city time, wallet and the wildlife journal.
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const Life=preload("res://scripts/world/citizen_life.gd")
const View=preload("res://scripts/quad/parks/isle_view.gd")
const FEE:=25
const EXPEDITIONS:=[
	["headcount","Headcount","Log all nine island species in the wildlife journal.",150],
	["clutch","Clutch check","Inspect the three nests in Fern Gully.",120],
	["relay","Tower relay","Take a reading from the deck of every observation tower.",100],
	["tracks","Night tracks","After dark, read the tyrant's five tracks, then watch from the blind.",200]]
static var plan:Dictionary
static var grid:=PackedFloat32Array()
var area:="isle"
var host
var cam
var residents:=[]
var fliers:=[]
var tour_truck:Node3D
var hint:=""
var shown:=""
var remaining:=0.
var clock:=0.
var last:=-1.
var focus:=""
var near_animal
var view_point:=Vector3.ZERO
var labels:={}

static func layout()->Dictionary:
	if plan.is_empty():
		plan=Animal.library().isle
		grid=PackedFloat32Array(plan.grid.h)
	return plan

static func inside(q:Vector2)->bool:
	return absf(q.x)<638. and absf(q.y)<458.

## Ground height at local q, the same two triangles per cell as the exported terrain.
static func height(q:Vector2)->float:
	var g:Dictionary=layout().grid
	var nx:=int(g.nx)
	var u:=(q.x-float(g.x0))/float(g.step)
	var w:=(q.y-float(g.z0))/float(g.step)
	var i:=clampi(floori(u),0,nx-2)
	var j:=clampi(floori(w),0,int(g.nz)-2)
	var fu:=clampf(u-i,0.,1.)
	var fw:=clampf(w-j,0.,1.)
	var a:=grid[j*nx+i]
	var b:=grid[j*nx+i+1]
	var c:=grid[(j+1)*nx+i]
	var d:=grid[(j+1)*nx+i+1]
	if fu>fw:return a+(b-a)*fu+(d-b)*fw
	return a+(c-a)*fw+(d-c)*fu

static func v3(row)->Vector3:
	return Vector3(row[0],row[1],row[2])

func build(root:Node3D,phone)->void:
	root.add_child(self)
	name="Isle"
	host=phone
	cam=phone.cam
	Animal.prepare()
	var data:=layout()
	add_child(load("res://data/locations/Prehistoric.glb").instantiate())
	scenery(data.lots)
	var rng:=RandomNumberGenerator.new()
	rng.seed=1066
	for title in data.ranges:
		var r:Dictionary=data.ranges[title]
		for row in r.residents:
			for k in int(row[1]):
				var a:=rng.randf()*TAU
				var d:=sqrt(rng.randf())*.55
				var q:=Vector2(r.center[0]+cos(a)*r.radii[0]*d,r.center[2]+sin(a)*r.radii[1]*d)
				var beast=Animal.new().spawn(self,row[0],Vector3(q.x,height(q),q.y),residents.size())
				beast.set_meta("range",title)
				beast.rotation.y=rng.randf()*TAU
				if k>0 and row[0]=="Tyrannosaurus":beast.scale=Vector3.ONE*.62
				elif k>0:beast.scale=Vector3.ONE*rng.randf_range(.82,1.05)
				residents.append(beast)
	var springs:=v3(data.places.springs)
	for i in 6:
		var flier=Animal.new().spawn(self,"Pteranodon",springs+Vector3(0,40,0),100+i)
		flier.set_meta("orbit",[80.+i*16.,96.+i*5.,.07+.012*i*(1 if i%2 else -1),i*1.1])
		fliers.append(flier)
	for i in 2:
		var parked:=truck()
		parked.position=v3(data.places.depot)+Vector3(-6+i*6.5,.02,1.5)
		parked.rotation.y=PI
	tour_truck=truck()
	tour_truck.hide()
	var steam:=CPUParticles3D.new()
	add_child(steam)
	steam.position=springs
	steam.amount=48
	steam.lifetime=5.
	steam.emission_shape=CPUParticles3D.EMISSION_SHAPE_SPHERE
	steam.emission_sphere_radius=11.
	steam.direction=Vector3.UP
	steam.spread=12.
	steam.initial_velocity_min=1.5
	steam.initial_velocity_max=3.
	steam.gravity=Vector3.ZERO
	steam.scale_amount_min=3.
	steam.scale_amount_max=7.
	var puff:=SphereMesh.new()
	puff.radius=.5
	puff.height=1.
	var haze:=StandardMaterial3D.new()
	haze.albedo_color=Color(1,1,1,.16)
	haze.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	haze.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	puff.material=haze
	steam.mesh=puff
	var arch:=v3(data.places.gate)+Vector3(0,0,16)
	arch.y=height(Vector2(arch.x,arch.z))
	sign_at("OVERDUE ISLAND",arch+Vector3(0,9.6,-.6),.02,260.)
	sign_at("EXTINCTION PENDING SAFARI PARK",arch+Vector3(0,8.2,-.6),.009,120.)
	sign_at("FOSSIL FUEL LODGE",v3(data.places.lodge)+Vector3(0,16,-8),.012,180.)
	sign_at("TAR PIT GARAGE  •  SAFARI TOURS",v3(data.places.depot)+Vector3(0,9,-7.6),.009,120.)
	sign_at("FIELD STATION  •  EXPEDITIONS",v3(data.places.station)+Vector3(0,8,-4),.008,90.)
	sign_at("MOUNT ARREARS  •  HOT SPRINGS",springs+Vector3(0,6,0),.012,220.)
	for title in data.towers:
		var t:Array=data.towers[title]
		sign_at(title.to_upper(),Vector3(t[0],t[1]+3.2,t[2]-3.2),.007,80.)
	for title in data.stops:
		var p:=v3(data.route[int(data.stops[title])])
		sign_at(title.to_upper(),p+Vector3(6,3.25,0),.006,70.)
	for title in data.ranges:
		var r:Dictionary=data.ranges[title]
		if r.fenced:sign_at(title.to_upper()+"\nLIVE FENCE  •  KEEP BACK",Vector3(r.center[0],0,r.center[2]-r.radii[1]-2.5)+Vector3(0,height(Vector2(r.center[0],r.center[2]-r.radii[1]-2.5))+3.4,0),.007,70.)

func sign_at(text:String,at:Vector3,px:float,reach:float)->Label3D:
	var sign:=Label3D.new()
	add_child(sign)
	sign.text=text
	sign.position=at
	sign.pixel_size=px
	sign.font_size=64
	sign.outline_size=12
	sign.modulate=Color("fff2cb")
	sign.billboard=BaseMaterial3D.BILLBOARD_FIXED_Y
	sign.visibility_range_end=reach
	labels[text]=sign
	return sign

func truck()->Node3D:
	var node:=Node3D.new()
	add_child(node)
	var body:=MeshInstance3D.new()
	body.mesh=Animal.meshes["SafariTruck"]
	node.add_child(body)
	for w in layout().truck.wheels:
		var wheel:=MeshInstance3D.new()
		wheel.mesh=Animal.meshes["SafariWheel"]
		wheel.position=Vector3(w[0],w[1],w[2])
		wheel.name="Wheel"
		node.add_child(wheel)
	return node

## Plants and rocks: instanced in 120-metre cells so distant cells cull.
func scenery(rows:Array)->void:
	var cells:={}
	for r in rows:
		var cell:=Vector2i(floori(r[1]/120.),floori(r[2]/120.))
		cells.get_or_add(cell,{}).get_or_add(r[0],[]).append(Transform3D(Basis(Vector3.UP,r[5]).scaled(Vector3.ONE*r[3]),Vector3(r[1],r[4],r[2])))
	for cell in cells:
		for key in cells[cell]:
			var batch:=MultiMeshInstance3D.new()
			var mm:=MultiMesh.new()
			mm.transform_format=MultiMesh.TRANSFORM_3D
			mm.mesh=Animal.meshes[key]
			var list:Array=cells[cell][key]
			mm.instance_count=list.size()
			for i in list.size():mm.set_instance_transform(i,list[i])
			batch.multimesh=mm
			batch.visibility_range_end=1600. if key in ["Araucaria","IslandPalm","TreeFern"] else 260.
			if key in ["GroundFern","Horsetail"]:batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(batch)

# --- herds -------------------------------------------------------------------------------------
func meta(a)->Dictionary:
	return Animal.library().dinos.get(a.species,{})

func meta_of(key:String)->Dictionary:
	return Animal.library().dinos.get(key,{})

func species_total()->int:
	return Animal.library().dinos.size()

func fee()->int:
	return FEE

func range_of(a)->Dictionary:
	return layout().ranges[a.get_meta("range")]

## Keeps a point inside the beast's range (fenced ranges keep well clear of the wire).
func keep_in(a,q:Vector2)->Vector2:
	var r:=range_of(a)
	var c:=Vector2(r.center[0],r.center[2])
	var radii:=Vector2(r.radii[0],r.radii[1])*(.78 if r.fenced else .95)
	var rel:=(q-c)/radii
	if rel.length()>1.:rel=rel.normalized()
	return c+rel*radii

func avoid(at:Vector3,_index)->Vector3:
	return at

func asleep(a,hour:float,cycle:float)->bool:
	match String(meta(a).get("active","day")):
		"night":return hour>9. and hour<16. and cycle<40.
		"dusk":return (hour<5. or (hour>12.5 and hour<15.)) and cycle<34.
	return (hour<6. or hour>21.) and cycle<44.

func roam(a,dt:float,hour:float,visitor:Vector3)->void:
	var m:=meta(a)
	var cycle:=fposmod(clock+a.seed_id*11.,54.)
	var speed:=clampf(float(m.get("speed",1.))*a.scale.x,.5,1.9)
	var action:="look"
	var shy:bool=String(m.get("diet",""))=="plants" and a.species in ["Struthiomimus","Parasaurolophus","Triceratops"]
	var dist:=Vector2(a.position.x-visitor.x,a.position.z-visitor.z).length()
	var tracking:bool=a.species=="Tyrannosaurus" and stage()=="tracks" and (hour>=19. or hour<5.)
	if shy and dist<14.:
		var away:=Vector2(a.position.x-visitor.x,a.position.z-visitor.z).normalized()
		var goal:=keep_in(a,Vector2(a.position.x,a.position.z)+away*9.)
		if a.approach(Vector3(goal.x,a.position.y,goal.y),dt,speed*2.6):action="run"
	elif tracking:
		var blind:=v3(layout().blind)
		var goal:=keep_in(a,Vector2(blind.x,blind.z))
		if a.approach(Vector3(goal.x,a.position.y,goal.y),dt,speed):action="walk"
	elif asleep(a,hour,cycle):action="rest"
	elif cycle<26. or cycle>43.:
		var leg:=floorf((clock+a.seed_id*11.+11.)/54.)
		var phi:float=leg*2.4+a.seed_id*1.7
		var r:=range_of(a)
		var goal:=keep_in(a,Vector2(r.center[0]+cos(phi)*r.radii[0]*.7,r.center[2]+sin(phi)*r.radii[1]*.7))
		if a.approach(Vector3(goal.x,a.position.y,goal.y),dt,speed):action="walk"
	elif cycle<37.:action="graze" if String(m.get("diet",""))=="plants" else "look"
	else:action="rest"
	a.position.y=height(Vector2(a.position.x,a.position.z))
	var rate:=clampf(speed/(float(a.spec[0])*1.91),.3,2.1) if action in ["walk","run"] else .26
	a.pose(action,dt,rate*(1.76 if action=="run" else 1.))

func fly(f,dt:float)->void:
	var o:Array=f.get_meta("orbit")
	var springs:=v3(layout().places.springs)
	var t:=clock*float(o[2])+float(o[3])
	var goal:=springs+Vector3(cos(t)*o[0],o[1]-springs.y+12.*sin(t*1.7),sin(t)*o[0])
	goal.y=maxf(goal.y,height(Vector2(goal.x,goal.z))+30.)
	var ahead:=Vector3(-sin(t),0,cos(t))*signf(o[2])
	f.position=f.position.lerp(goal,1.-exp(-dt*2.))
	f.rotation.y=atan2(-ahead.x,-ahead.z)
	f.pose("glide" if fposmod(t,2.)<1.3 else "fly",dt,2.)

# --- the visitor ---------------------------------------------------------------------------------
func player()->Dictionary:
	return host.main.life.trade.player()

func book()->Dictionary:
	return player().get_or_add("overdue",{"done":[],"active":"","nests":[],"towers":[],"tracks":0})

func stage()->String:
	return String(book().active)

func journal()->Dictionary:
	return player().get_or_add("wildlife_log",{})

func species_logged()->int:
	var n:=0
	for key in Animal.library().dinos:
		if journal().has(key):n+=1
	return n

func record(key:String,task:String)->void:
	journal()[key]=[task,cam.hour,"isle"]
	host.hud.ed.history.mark_dirty()
	if host.tale.active():host.tale.dirty()
	progress()

func say(text:String)->void:
	shown=text
	remaining=3.2

## Pays and closes the active expedition once its goal is met.
func progress()->void:
	var b:=book()
	var done:=false
	match String(b.active):
		"headcount":done=species_logged()>=Animal.library().dinos.size()
		"clutch":done=b.nests.size()>=3
		"relay":done=b.towers.size()>=layout().towers.size()
		"tracks":done=int(b.tracks)>5
	if not done:return
	for row in EXPEDITIONS:
		if row[0]==b.active:
			b.done.append(b.active)
			Life.post(cam.ed.world.city,player(),row[3],"Overdue Island • "+row[1])
			say("%s complete   •   $%d paid by the field station"%[row[1],row[3]])
	b.active=""
	host.hud.ed.history.mark_dirty()

func next_expedition()->Array:
	for row in EXPEDITIONS:
		if row[0] not in book().done:return row
	return []

func objective()->String:
	var b:=book()
	match String(b.active):
		"headcount":return "Headcount   •   %d / %d species logged"%[species_logged(),Animal.library().dinos.size()]
		"clutch":
			var best:=1e9
			for i in layout().nests.size():
				if i not in b.nests:best=minf(best,view_point.distance_to(v3(layout().nests[i])))
			return "Clutch check   •   %d / 3 nests   •   nearest %d m"%[b.nests.size(),best]
		"relay":return "Tower relay   •   %d / %d decks"%[b.towers.size(),layout().towers.size()]
		"tracks":
			if int(b.tracks)>=5:return "Night tracks   •   Watch from the blind   •   %d m"%view_point.distance_to(v3(layout().blind))
			var night:bool=cam.hour>=19. or cam.hour<5.
			return "Night tracks   •   %d / 5 tracks%s"%[b.tracks,"" if night else "   •   wait for 19:00"]
	return ""

func tick(p_cam,dt:float)->void:
	cam=p_cam
	view_point=to_local(cam.current)
	var viewing=cam.activity is View
	if viewing:view_point=cam.activity.eye_local()
	var now:float=(float(cam.ed.world.city.get("day",0))*24.+cam.hour)*75.
	if last<0:clock=now
	var elapsed:=0. if cam.paused else maxf(0.,now-last) if cam.cycle else dt
	if last<0:elapsed=0.
	clock+=elapsed
	last=now
	var step:=minf(elapsed,.12)
	remaining-=dt
	near_animal=null
	var best:=40.
	for a in residents:
		var d:float=Vector2(a.position.x-view_point.x,a.position.z-view_point.z).length()
		var big:float=float(a.spec[0])>2.
		a.visible=d<(520. if big else 300.)
		if not a.visible:continue
		roam(a,step,cam.hour,view_point)
		if d<best*(1.5 if big else 1.):
			best=d
			near_animal=a
	for f in fliers:
		f.visible=view_point.distance_to(f.position)<900.
		if f.visible:fly(f,step)
	if tour_truck and not viewing:tour_truck.hide()
	focus=""
	hint=""
	if cam.mode!="Walk" or viewing:return
	var data:=layout()
	var b:=book()
	var at:=Vector2(view_point.x,view_point.z)
	if at.distance_to(Vector2(data.places.depot[0],data.places.depot[2]))<12.:
		focus="safari"
		hint="Safari tour   /   $%d   •   1.8 km past every range"%FEE
	elif at.distance_to(Vector2(data.places.station[0],data.places.station[2]))<10.:
		focus="station"
		var row:=next_expedition()
		if b.active!="":hint="Field station   /   "+objective()
		elif row:hint="Field station   /   Start "+row[1]+"   •   $%d"%row[3]
		else:hint="Field station   /   Every expedition complete"
	if not focus:
		for title in data.towers:
			var t:Array=data.towers[title]
			if at.distance_to(Vector2(t[0],t[2]))<6.:
				focus="tower:"+title
				hint=title+"   /   Climb to the deck"
	if not focus and b.active=="clutch":
		for i in data.nests.size():
			if i not in b.nests and view_point.distance_to(v3(data.nests[i]))<4.:
				focus="nest:%d"%i
				hint="Nest %d   /   Inspect the clutch"%(i+1)
	if not focus and b.active=="tracks":
		var k:=int(b.tracks)
		if k<5 and view_point.distance_to(v3(data.tracks[k]))<5.:
			focus="track"
			hint="Track %d   /   Read the trail"%(k+1)
		elif k>=5 and view_point.distance_to(v3(data.blind))<6.:
			focus="blind"
			hint="Blind   /   Watch the hollow"
	if not focus and near_animal:
		focus="log"
		hint="Log "+String(meta(near_animal).get("title",near_animal.species))+"   /   "+near_animal.task
	if not focus and b.active!="":hint=objective()
	if remaining>0.:hint=shown

func use()->bool:
	if not hint:return false
	var data:=layout()
	var b:=book()
	if focus=="safari":
		View.new().open(cam,self,"safari","")
		return true
	if focus.begins_with("tower:"):
		var title:=focus.trim_prefix("tower:")
		View.new().open(cam,self,"tower",title)
		if b.active=="relay" and title not in b.towers:
			b.towers.append(title)
			progress()
		return true
	match focus:
		"station":
			if b.active=="":
				var row:=next_expedition()
				if row:
					b.active=row[0]
					say(row[1]+"   •   "+row[2])
					host.hud.ed.history.mark_dirty()
					progress()
				else:say("Every expedition is complete. The field station thanks you.")
			else:say(objective())
		"track":
			var night:bool=cam.hour>=19. or cam.hour<5.
			if not night:say("The tracks only show under the lamps after 19:00.")
			else:
				b.tracks=int(b.tracks)+1
				say("Track %d   •   %s"%[b.tracks,["Fresh, heading south","Pressed deep: something heavy","Turning along the fence","Mud still wet","It is close: the blind is ahead"][int(b.tracks)-1]])
		"blind":
			b.tracks=6
			if not journal().has("Tyrannosaurus"):record("Tyrannosaurus","Watched from the blind")
			progress()
		"log":
			if near_animal:
				record(near_animal.species,near_animal.task)
				say("%s   •   %s   •   %d / %d island species"%[meta(near_animal).get("title",near_animal.species),meta(near_animal).get("fact",""),species_logged(),Animal.library().dinos.size()])
		_:
			if focus.begins_with("nest:"):
				b.nests.append(int(focus.trim_prefix("nest:")))
				say("Nest %d   •   Six eggs, warm, the parents nearby   •   %d / 3"%[b.nests[-1]+1,b.nests.size()])
				progress()
			else:return false
	host.hud.ed.history.mark_dirty()
	return true
