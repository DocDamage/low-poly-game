extends Node3D
## Happy Returns Amusement Park, closed since 1963, on New Avalon's western edge. By day it is just
## abandoned rides. After 19:00 the carousel turns by itself, the Sky Wheel lights up, ghosts walk the
## midway and Mr. Jolly leaves his stand: he only moves while you are not looking at him.
## The Avalon Psychical Society's caravan at the gate lends a ghost-hunting kit. Its EMF meter leads to
## anomalies, and E records cold spots, voices and photographs of apparitions for six cases.
## Art and layout: tools/blender/happy_returns.py. The ghost train ride: ghost_train.gd.
const Life=preload("res://scripts/world/citizen_life.gd")
const Train=preload("res://scripts/quad/parks/ghost_train.gd")
## id, title, brief, reward. Evidence for each case is listed in the layout's anomalies and ghosts.
const CASES:=[
	["rider","The Last Rider","A girl was seen on the carousel the night the park closed. It still turns.",120],
	["balloon","Lost Balloon","A boy lost his balloon by the popcorn stand in 1963. He is still looking for it.",100],
	["wheel","Top of the Wheel","Wheel riders report a lady in white in the top car. Nobody sells her a ticket.",150],
	["hurrah","The Last Hurrah","The coaster's operator never clocked off after the storm took the lift hill.",150],
	["reels","Mr. Jolly's Last Show","Find the three reels of the final Jubilee show and run them in the projection booth.",250],
	["train","Grimsby's Ghost Train","Ride the ghost train and photograph all six of its scenes.",100]]
const GHOST_NAMES:={"GhostBoy":"the boy with the balloon","GhostLady":"the lady in white","GhostRider":"the carousel rider","GhostOperator":"the coaster operator","GhostUsher":"the theatre usher"}
const FORTUNES:=[
	"\"You will leave this park. Eventually.\"",
	"\"A tall stranger in a top hat is closer than you think. Do not turn round. Actually, do.\"",
	"\"Your lucky number is three and a half.\"",
	"\"You will find what you seek in the last place you look. Obviously.\"",
	"\"Beware the carousel. It has been going round for sixty years and it is dizzy.\"",
	"\"You will come into money. Then go out of money. That is called shopping.\""]
static var plan:Dictionary
var area:="haunt"
var host
var cam
var hint:=""
var focus:=""
var shown:=""
var remaining:=0.
var clock:=0.
var night:=false
var glow:=0.
var parts:Node3D
var carousel:Node3D
var rotor:Node3D
var gondolas:=[]
var ghosts:={}
var ghost_mat:StandardMaterial3D
var bulbs:=[]
var lamps:=[]
var jolly:Node3D
var jolly_head:Node3D
var jolly_at:=Vector3.ZERO
var verity_head:Node3D
var singers:=[]
var reels:=[]
var blackout:ColorRect
var scare:=0.
var gone:={}
var sing:=0.

static func layout()->Dictionary:
	if plan.is_empty():plan=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/HappyReturns.json"))
	return plan

static func v3(a:Array)->Vector3:
	return Vector3(float(a[0]),float(a[1]),float(a[2]))

func build(root:Node3D,phone)->void:
	root.add_child(self)
	name="Haunt"
	host=phone
	cam=phone.cam
	var data:=layout()
	add_child(load("res://data/locations/HappyReturns.glb").instantiate())
	parts=load("res://data/locations/HauntParts.glb").instantiate()
	parts.hide()
	add_child(parts)
	ghost_mat=StandardMaterial3D.new()
	ghost_mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	ghost_mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	ghost_mat.albedo_color=Color(.78,.96,1.,.5)
	ghost_mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	ghost_mat.no_depth_test=false
	carousel=piece("CarouselTop",v3(data.carousel.center),0.)
	rotor=piece("WheelRotor",v3(data.wheel.center),0.)
	for i in int(data.wheel.gondolas):gondolas.append(piece("Gondola",Vector3.ZERO,0.))
	for row in data.singers:
		piece("SingerBody",Vector3(row[0],row[1],row[2]),float(row[3]))
		var head:=piece("SingerHead",Vector3(row[0],float(row[1])+1.58,row[2]),float(row[3]))
		head.set_meta("rest",float(row[3]))
		singers.append(head)
	var v:Dictionary=data.verity
	piece("VerityBody",v3(v.body),float(v.yaw))
	verity_head=piece("VerityHead",v3(v.body)+Vector3(0,.95,0),float(v.yaw))
	verity_head.set_meta("rest",float(v.yaw))
	jolly_at=v3(data.jolly.home)
	jolly=piece("JollyBody",jolly_at,float(data.jolly.yaw))
	jolly_head=piece("JollyHead",Vector3(0,2.18,0),0.)
	jolly_head.reparent(jolly,false)
	jolly_head.position=Vector3(0,2.18,0)
	jolly_head.rotation=Vector3.ZERO
	for key in GHOST_NAMES:
		var g:=piece(key,Vector3.ZERO,0.)
		for mesh in g.find_children("*","MeshInstance3D",true,false)+([g] if g is MeshInstance3D else []):mesh.material_override=ghost_mat
		g.hide()
		ghosts[key]=g
	var rider:Node3D=ghosts.GhostRider
	rider.reparent(carousel,false)
	rider.position=Vector3(5.6,.05,0)
	rider.rotation.y=-PI/2
	for p in [carousel,rotor]+gondolas:collect_bulbs(p)
	for at in data.lamps:
		var lamp:=OmniLight3D.new()
		lamp.position=Vector3(float(at[0]),float(at[1])-.4,float(at[2]))
		lamp.omni_range=14.
		lamp.light_color=Color("ffd59a")
		lamp.light_energy=0.
		lamp.shadow_enabled=false
		add_child(lamp)
		lamps.append(lamp)
	for i in data.reels.size():
		var reel:=MeshInstance3D.new()
		var tin:=CylinderMesh.new()
		tin.top_radius=.32
		tin.bottom_radius=.32
		tin.height=.08
		var m:=StandardMaterial3D.new()
		m.albedo_color=Color("c9b37a")
		m.metallic=.6
		m.roughness=.35
		m.emission_enabled=true
		m.emission=Color("ffe7a0")
		m.emission_energy_multiplier=.6
		tin.material=m
		reel.mesh=tin
		reel.position=v3(data.reels[i])
		add_child(reel)
		reels.append(reel)
	var layer:=CanvasLayer.new()
	layer.layer=104
	add_child(layer)
	blackout=ColorRect.new()
	blackout.color=Color(0,0,0,0)
	blackout.mouse_filter=Control.MOUSE_FILTER_IGNORE
	blackout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(blackout)

## A moving part from HauntParts.glb, placed in the park.
func piece(key:String,at:Vector3,yaw:float)->Node3D:
	var src:Node3D=parts.find_child(key,true,false)
	var node:Node3D=src.duplicate()
	add_child(node)
	node.position=at
	node.rotation=Vector3(0,yaw,0)
	node.show()
	return node

## The bulb material (cream, f3ead2) on the rides is lit only after dark.
func collect_bulbs(node:Node3D)->void:
	for mesh in node.find_children("*","MeshInstance3D",true,false)+([node] if node is MeshInstance3D else []):
		var mi:MeshInstance3D=mesh
		for s in mi.mesh.get_surface_count():
			var mat=mi.get_active_material(s)
			if not mat is BaseMaterial3D:continue
			var c:Color=mat.albedo_color
			var want:=Color("f3ead2")
			if absf(c.r-want.r)<.03 and absf(c.g-want.g)<.03 and absf(c.b-want.b)<.03:
				var lit:StandardMaterial3D=mat.duplicate()
				lit.emission_enabled=true
				lit.emission=Color("ffd98a")
				lit.emission_energy_multiplier=0.
				mi.set_surface_override_material(s,lit)
				if not lit in bulbs:bulbs.append(lit)

func player()->Dictionary:
	return host.main.life.trade.player()

func book()->Dictionary:
	return player().get_or_add("haunt",{"kit":false,"evidence":[],"photos":[],"done":[],"carried":[],"delivered":[],"train":[],"caught":0,"fortunes":0})

func say(text:String,seconds:=4.5)->void:
	shown=text
	remaining=seconds

func pay(amount:int,label:String)->bool:
	var p:=player()
	if amount<0 and float(p.get("cash",0))<-amount:
		say("Not enough cash for that.")
		return false
	Life.post(cam.ed.world.city,p,amount,"Happy Returns • "+label)
	host.hud.ed.history.mark_dirty()
	if host.tale.active():host.tale.dirty()
	return true

func case_row(id:String)->Array:
	for row in CASES:
		if row[0]==id:return row
	return []

## What a case still needs: anomaly ids, the ghost to photograph, and anything special.
func needs(id:String)->Array:
	var b:=book()
	var out:=[]
	for a in layout().anomalies:
		if a.case==id and not a.id in b.evidence:out.append(String(a.kind))
	for key in layout().ghosts:
		if layout().ghosts[key].case==id and not key in b.photos:out.append("a photograph of "+String(GHOST_NAMES[key]))
	if id=="reels" and b.delivered.size()<3:out.push_front("%d / 3 reels run"%b.delivered.size())
	if id=="train" and b.train.size()<6:out=["%d / 6 scenes photographed"%b.train.size()]
	return out

func check_case(id:String)->void:
	var b:=book()
	if id in b.done or not needs(id).is_empty():return
	b.done.append(id)
	var row:=case_row(id)
	pay(int(row[3]),row[1])
	say("Case closed: %s   •   the Society pays $%d"%[row[1],row[3]],6.)

func cases_open()->String:
	var b:=book()
	var left:=[]
	for row in CASES:
		if not row[0] in b.done:left.append(row[1])
	return "%d / %d cases closed"%[b.done.size(),CASES.size()]+("" if left.is_empty() else "   •   next: "+String(left[0]))

# --- each frame ----------------------------------------------------------------------------------
func tick(p_cam,dt:float)->void:
	cam=p_cam
	clock+=dt
	remaining=maxf(0.,remaining-dt)
	var hour:=float(cam.hour)
	night=hour>=19. or hour<5.
	glow=move_toward(glow,1. if night else 0.,dt*.5)
	var data:=layout()
	var visitor:=to_local(cam.current)
	var inside:=absf(visitor.x)<128. and absf(visitor.z)<118.
	# rides wake up after dark
	carousel.rotation.y+=dt*.28*glow
	rotor.rotation.x+=dt*.06*glow
	var c:Vector3=v3(data.wheel.center)
	var r:=float(data.wheel.radius)
	for i in gondolas.size():
		var a:=float(i)*TAU/gondolas.size()+rotor.rotation.x
		gondolas[i].position=c+Vector3(0,r*sin(a),-r*cos(a))
	for m in bulbs:m.emission_energy_multiplier=glow*(2.2+.4*sin(clock*7.))
	for i in lamps.size():
		var flicker:=1. if fposmod(clock*1.7+i*2.3,9.)>.25 else .15
		lamps[i].light_energy=glow*1.6*flicker
	# ghosts walk at night
	ghost_mat.albedo_color.a=glow*(.42+.12*sin(clock*3.1))
	for key in ghosts:
		var g:Node3D=ghosts[key]
		var away:bool=gone.get(key,0.)>clock
		g.visible=glow>.05 and not away and (key!="GhostUsher" or book().delivered.size()>=3)
		if key=="GhostRider":continue
		var spot=data.ghosts[key].at
		var at:Vector3
		if spot is String:
			at=gondolas[0].position+Vector3(0,-2.4,0) if spot=="wheel" else Vector3.ZERO
		else:
			at=v3(spot)
		g.position=at+Vector3(0,.15+.12*sin(clock*1.3+at.x),0)
		var to:=visitor-g.position
		g.rotation.y=lerp_angle(g.rotation.y,atan2(-to.x,-to.z),dt*2.)
	# the animatronics
	look_at_visitor(verity_head,visitor,dt,15.,false)
	sing=maxf(0.,sing-dt)
	for h in singers:look_at_visitor(h,visitor,dt,40.,true)
	stalk(visitor,dt,inside)
	for i in reels.size():
		reels[i].visible=night and not i in book().carried and not i in book().delivered
		reels[i].rotation.y+=dt
	scare=maxf(0.,scare-dt)
	blackout.color.a=clampf(scare*1.2,0.,1.)
	sense(visitor,data)

## Heads turn to follow you. The Tin Quartet only turn while you are looking away.
func look_at_visitor(head:Node3D,visitor:Vector3,dt:float,reach:float,shy:bool)->void:
	var rest:float=head.get_meta("rest")
	var to:=visitor-head.position
	var want:=rest
	if Vector2(to.x,to.z).length()<reach:
		want=atan2(-to.x,-to.z)
		if absf(wrapf(want-rest,-PI,PI))>1.4:want=rest+signf(wrapf(want-rest,-PI,PI))*1.4
		if shy and watched(head.global_position):want=rest
	if sing>0.:want=rest+sin(clock*4.+head.position.x)*.25
	head.rotation.y=lerp_angle(head.rotation.y,want,dt*(9. if shy else 2.5))

func watched(at:Vector3)->bool:
	var camera:Camera3D=cam.ed.rig.camera
	var to:=(at-camera.global_position).normalized()
	return to.dot(-camera.global_basis.z)>.55

## Mr. Jolly: at night he comes for you, but only while your back is turned.
func stalk(visitor:Vector3,dt:float,inside:bool)->void:
	var home:=v3(layout().jolly.home)
	var flat:=Vector3(visitor.x,jolly_at.y,visitor.z)
	if night and inside and cam.activity==null:
		var d:=jolly_at.distance_to(flat)
		if not watched(jolly.global_position+Vector3.UP*1.6) and d>1.:
			jolly_at=jolly_at.move_toward(flat,dt*(2.4 if d>30. else 1.7))
		if d<1.4:caught()
	else:
		jolly_at=jolly_at.move_toward(home,dt*3.)
	jolly.position=jolly_at
	var to:=flat-jolly_at
	if to.length()>.5:jolly.rotation.y=atan2(-to.x,-to.z)
	jolly_head.rotation.z=sin(clock*.9)*.08 if night else 0.
	jolly_head.rotation.y=sin(clock*.5)*.3 if not night else 0.

func caught()->void:
	var b:=book()
	b.caught=int(b.caught)+1
	var dropped:int=b.carried.size()
	b.carried.clear()
	scare=2.2
	jolly_at=v3(layout().jolly.home)
	var gate:Array=layout().gate
	cam.current=to_global(Vector3(float(gate[0]),.12,float(gate[1])))
	cam.velocity=Vector3.ZERO
	cam.parkour.reset()
	say("Mr. Jolly   •   \"Leaving so soon? The show's about to start!\"   •   you ran all the way to the gate"+("   •   dropped %d reel%s"%[dropped,"" if dropped==1 else "s"] if dropped>0 else ""),6.)

## What E would do here, and the EMF meter.
func sense(visitor:Vector3,data:Dictionary)->void:
	var b:=book()
	focus=""
	var here:=Vector2(visitor.x,visitor.z)
	var line:=""
	var places:Dictionary=data.places
	var near=func(key:String,reach:float)->bool:return here.distance_to(Vector2(places[key][0],places[key][2]))<reach
	if near.call("trailer",4.5):
		focus="trailer"
		line="Avalon Psychical Society   /   "+("Case notes" if b.kit else "Borrow a ghost-hunting kit")
	elif near.call("verity",2.6):
		focus="verity"
		line="Madame Verity   /   Your fortune  •  $1"
	elif near.call("ghost_train",4.):
		focus="train"
		line="Grimsby's Ghost Train   /   Ride  •  $3"
	elif here.distance_to(Vector2(data.projector[0],data.projector[2]))<3.5 and b.kit:
		focus="projector"
		line="Projection booth   /   "+("Run the reels" if b.carried.size()>0 else "%d / 3 reels run"%b.delivered.size())
	if focus=="" and b.kit:
		for i in reels.size():
			if reels[i].visible and here.distance_to(Vector2(reels[i].position.x,reels[i].position.z))<2.5:
				focus="reel:%d"%i
				line="A film reel   /   Pick it up"
		if focus=="":
			for a in data.anomalies:
				if a.id in b.evidence:continue
				if here.distance_to(Vector2(a.at[0],a.at[2]))<3.:
					focus="evidence:"+String(a.id)
					line="Record the "+String(a.kind)
					break
		if focus=="" and night:
			var key:=photo_target()
			if key!="":
				focus="photo:"+key
				line="Photograph "+String(GHOST_NAMES[key])
	var meter:=""
	if b.kit and visitor.length()<190.:
		var best:=999.
		for a in data.anomalies:
			if not a.id in b.evidence:best=minf(best,here.distance_to(Vector2(a.at[0],a.at[2])))
		if night:
			for key in ghosts:
				if ghosts[key].visible and not key in b.photos:best=minf(best,here.distance_to(Vector2(ghosts[key].global_position.x-global_position.x,ghosts[key].global_position.z-global_position.z)))
		var bars:=clampi(5-int(best/8.),0,5)
		if bars>3 and fposmod(clock*6.,1.)<.5:bars-=1
		meter="EMF ["+"|".repeat(bars)+".".repeat(5-bars)+"]"
	if cam.activity!=null:hint=""
	elif remaining>0.:hint=shown
	elif line!="":hint=line+("   •   "+meter if meter!="" else "")
	elif meter!="":hint=meter+"   •   "+cases_open()
	elif visitor.length()<190.:hint="Happy Returns Amusement Park   •   "+("the Psychical Society's caravan is by the gate" if not b.kit else cases_open())
	else:hint=""

## The ghost in the middle of the view, if one is close enough to photograph.
func photo_target()->String:
	var camera:Camera3D=cam.ed.rig.camera
	var best:=""
	var score:=.9
	for key in ghosts:
		var g:Node3D=ghosts[key]
		if not g.visible or key in book().photos:continue
		var at:=g.global_position+Vector3.UP*1.1
		var d:=camera.global_position.distance_to(at)
		if d>(45. if key=="GhostLady" else 26.):continue
		var dot:=(at-camera.global_position).normalized().dot(-camera.global_basis.z)
		if dot>score:
			score=dot
			best=key
	return best

func use()->bool:
	var b:=book()
	if remaining>0. and focus=="":return false
	match focus:
		"trailer":
			if not b.kit:
				b.kit=true
				say("Avalon Psychical Society   •   \"Take the kit: EMF meter, thermometer, recorder, camera. Bring us evidence. We pay by the case.\"",7.)
			else:
				var lines:=[]
				for row in CASES:
					if row[0] in b.done:continue
					lines.append(String(row[1])+": "+", ".join(needs(row[0])))
				say("Case notes   •   "+("   •   ".join(lines.slice(0,2)) if lines.size()>0 else "Every case closed. The Society is speechless, which is a first."),7.)
			return true
		"verity":
			if not pay(-1,"Madame Verity"):return true
			var n:=int(b.fortunes)
			b.fortunes=n+1
			say("Madame Verity   •   "+String(FORTUNES[n%FORTUNES.size()]),6.)
			return true
		"train":
			if cam.activity:return false
			if not pay(-3,"Ghost train"):return true
			Train.new().open(cam,self)
			return true
		"projector":
			if b.carried.is_empty():
				say("The projector is threaded and waiting   •   %d / 3 reels run   •   they turn up around the park after dark"%b.delivered.size())
				return true
			b.delivered.append_array(b.carried)
			b.carried.clear()
			if b.delivered.size()>=3:
				sing=12.
				say("The last Jubilee show flickers across the bandshell. The Tin Quartet sing along. Someone is standing by the booth.",7.)
			else:say("Reel run   •   %d / 3"%b.delivered.size())
			return true
	if focus.begins_with("reel:"):
		var i:=int(focus.substr(5))
		b.carried.append(i)
		say("Film reel   •   JUBILEE REVUE, PART %d   •   take it to the projection booth"%(i+1))
		return true
	if focus.begins_with("evidence:"):
		var id:=focus.substr(9)
		for a in layout().anomalies:
			if a.id==id:
				b.evidence.append(id)
				say({"cold spot":"Cold spot   •   the thermometer drops to 4 °C","voice":"Voice recorded   •   on playback, someone asks for one more ride","EMF spike":"EMF spike   •   the needle hits the stop"}.get(String(a.kind),"Recorded")+"   •   "+String(case_row(a.case)[1]),5.)
				check_case(String(a.case))
		return true
	if focus.begins_with("photo:"):
		var key:=focus.substr(6)
		b.photos.append(key)
		scare=.25
		gone[key]=clock+20.
		say("Photograph   •   "+String(GHOST_NAMES[key]).capitalize()+"   •   when the flash clears, there's no one there",5.)
		check_case(String(layout().ghosts[key].case))
		return true
	return false
