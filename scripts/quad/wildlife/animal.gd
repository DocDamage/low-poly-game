extends Node3D
# Blender exports a pivot hierarchy per species and sampled channels for the shared gait library.
static var data={}
static var rigs={}
static var meshes={}
static func library():
	if not data:
		data=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Wildlife.json"))
		# Overdue Island's dinosaurs share the joints and gait clips (tools/blender/prehistoric.py).
		var isle=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Prehistoric.json"))
		data.animals.merge(isle.animals)
		data.dinos=isle.dinos
		data.isle=isle
		# Little Elsewhere's residents use the same joints and clips (tools/blender/elsewhere.py).
		var quarter=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Elsewhere.json"))
		data.animals.merge(quarter.animals)
		data.aliens=quarter.aliens
		data.elsewhere=quarter
	return data
static var venues={}
## Footprints and marks for the walkable venues that are not wildlife (Channel 3½ has no residents).
static func venue_layout(id):
	if id=="elsewhere":return library().elsewhere
	if not venues.has(id):venues[id]=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/"+{"tv":"PublicAccess","haunt":"HappyReturns"}[id]+".json"))
	return venues[id]
static func prepare():
	if rigs:return
	for path in ["res://data/locations/Wildlife.glb","res://data/locations/Dinosaurs.glb","res://data/locations/Aliens.glb"]:
		var source=load(path).instantiate()
		for obj in source.get_children():
			if not obj is MeshInstance3D:continue
			var key=str(obj.name)
			if key.ends_with("Body"):
				for part in obj.find_children("*","MeshInstance3D",true,false):part.owner=obj
				var packed=PackedScene.new()
				packed.pack(obj)
				rigs[key.trim_suffix("Body")]=packed
			else:meshes[key]=obj.mesh
		source.free()
static func prop(parent,key,pos):
	var obj=MeshInstance3D.new()
	obj.mesh=meshes[key]
	parent.add_child(obj)
	obj.position=pos
	return obj

var species
var parts={}
var spec
var bird=false
var task=""
var body
var home
var phase=0.
var seed_id=0
var target
var feeding=false
var current_pose=[]
var carry
func spawn(parent,key,at,i):
	prepare()
	species=key
	spec=library().animals[key]
	bird=spec.size()>4
	seed_id=i
	phase=i*.37
	home=at
	parent.add_child(self)
	position=at
	body=rigs[key].instantiate()
	add_child(body)
	for piece in body.find_children("*","MeshInstance3D",true,false):
		parts[str(piece.name).trim_prefix(key)]=piece
	if bird:
		carry=prop(parts.Head,"Twig",Vector3(0,0,-spec[1]*(.5 if key=="Toucan" else .25)))
		carry.rotation.y=1.57
		carry.hide()
	pose("look",0.,1.)
	return self

func pose(action,dt,rate=1.):
	task=action
	if bird and not visible:return
	phase=fposmod(phase+dt*rate,1.)
	var samples=data.clips[action]
	var frame=phase*32.
	var i=int(frame)
	var raw=samples[i]
	if not current_pose:current_pose=raw.duplicate()
	var a=current_pose
	for j in a.size():
		a[j]=lerpf(a[j],lerpf(raw[j],samples[(i+1)%32][j],frame-i),1.-exp(-dt*16.))
	var hip=spec[0]
	var rest=action=="rest"
	if bird:
		var reach=a[10]+a[3]
		body.position.y=hip+spec[1]*a[2]
		body.rotation.x=-reach*.42
		parts.Head.rotation=Vector3(-reach*.79,a[4],0)
		for side in [-1,1]:
			var suffix="L" if side==-1 else "R"
			var wing=parts["Wing"+suffix]
			wing.rotation=Vector3(0,-side*a[9]*1.32,side*(a[6]+.08))
			parts["Tip"+suffix].rotation=Vector3(0,-side*a[9]*.42,side*a[7])
			parts["Foot"+suffix].rotation.x=-a[8]*1.29
		return
	var squat=.46 if rest else 0.
	var gain=1.-exp(-dt*6.)
	var amplitude=.5 if species in ["Hippo","Rhino","Elephant","Tortoise"] else 1.
	var dino=data.get("dinos",{}).get(species,data.get("aliens",{}).get(species))
	if dino:amplitude=float(dino.amp)
	body.position.y=lerpf(body.position.y,hip*(1.-squat+a[2]*.48-.28*a[0]*a[0]*amplitude),gain)
	var reach=a[10]
	if dino:reach*=float(dino.reach)
	if feeding and action=="graze":
		reach*=.67 if spec[2] else .12 if spec[3] else .42
	if species=="Elephant":reach*=.3
	if species=="Giraffe":reach=minf(1.19,a[10]*1.03)
	if species in ["Tiger","Jaguar","SnowLeopard","Lion"] and feeding:reach=a[10]*.76
	body.rotation.x=-reach*(.09 if spec[2] else .22)+a[3]*.19
	parts.Neck.rotation=Vector3(-reach*(1.54 if spec[2] else .77),a[4]*.46,0.)
	parts.Head.rotation=Vector3(-a[3]-reach*.19,a[4]*.58,0.)
	parts.Tail.rotation.y=a[5]*(1.6 if spec[3] else 1.)
	if parts.has("Trunk"):
		var scoop=sin(phase*TAU)*.62+.34 if feeding else 0.
		parts.Trunk.rotation=Vector3(.47*reach+a[3]+scoop,0,a[5])
	if species=="Caiman":
		body.rotation.y=a[5]*.37
		parts.Tail.rotation.y=a[5]*1.85
	for k in ["FL","FR","BL","BR"]:
		var sign_leg=1. if k in ["FL","BR"] else -1.
		var bend=1 if k.begins_with("F") else -1
		var fold=raw[1] if sign_leg>0 else samples[(i+16)%32][1]
		var knee=amplitude*fold*bend
		parts[k].rotation.x=lerpf(parts[k].rotation.x,sign_leg*a[0]*amplitude+knee*.39+bend*squat*1.74,minf(1.,gain*1.9))
		parts[k+"Foot"].rotation.x=lerpf(parts[k+"Foot"].rotation.x,-knee-bend*squat*3.71,gain)
		var outside=1. if k.ends_with("R") else -1.
		var spread=.41 if spec[3] else reach*.28 if species=="Giraffe" and bend==1 else 0.
		parts[k].rotation.z=outside*spread

func approach(dest,dt,speed):
	var delta=dest-position
	if delta.length()<.08:return false
	rotation.y=lerp_angle(rotation.y,atan2(-delta.x,-delta.z),1.-exp(-dt*6.))
	var next=position.move_toward(dest,dt*speed)
	if not bird and not feeding and get_parent().area!="zoo":
		next=get_parent().avoid(next,seed_id)
	position=next
	return true

func roam(t,dt,hour,radius,visitor):
	var night=hour<6 or hour>19
	var nocturnal=species in ["Tiger","Jaguar","Caiman","Fox","RedPanda","SnowLeopard","Wolf"]
	var cycle=fposmod(t+seed_id*11.,54.)
	var sleeping=night!=nocturnal and cycle<37.
	var slow=species in ["Caiman","Tortoise","Hippo","Elephant"]
	var speed=clampf(spec[1]*.92,.54,1.72)*(.54 if slow else 1.)
	var action="look"
	var dist=position.distance_to(visitor)
	if feeding:
		if approach(target,dt,maxf(1.42,speed)):action="walk"
		else:
			rotation.y=lerp_angle(rotation.y,PI,1.-exp(-dt*5.))
			action="graze" if cycle<40. else "look"
	elif dist<5. and radius>14:
		var away=(position-visitor).normalized()
		var dest=home+(position+away*4.-home).limit_length(radius)
		if approach(dest,dt,speed*2.):action="run"
	elif sleeping:action="rest"
	elif cycle<26 or cycle>43:
		var leg=floor((t+seed_id*11.+11.)/54.)
		var phi=leg*2.4+seed_id*1.7
		var dest=home+Vector3(cos(phi)*radius,0,sin(phi)*radius*.66)
		if radius>14:
			dest.z=clampf(dest.z,-281.,281.)
			if home.x<48.:dest.x=minf(dest.x,44.)
			if home.x>128.:dest.x=maxf(dest.x,130.)
		if approach(dest,dt,speed):action="walk"
	elif cycle<37:action="graze" if species not in ["Lion","Wolf","Jaguar","Tiger","SnowLeopard","Caiman"] else "look"
	else:action="rest"
	var rate=clampf(speed/(spec[0]*1.91),.44,2.1) if action in ["walk","run"] else .26
	pose(action,dt,rate*(1.76 if action=="run" else 1.))
