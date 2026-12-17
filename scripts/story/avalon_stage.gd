extends Node3D
## Story scenery sits outside BuilderWorld. Rebuild it from the saved decisions.
const Book = preload("res://scripts/story/avalon_book.gd")
var story
var life
var cast={}
var period
var works
var railway
var gate
var arm
var train
var bell
var crossing_light
var lamps=[]
var swapped={}
var walkers=[]
var period_locals=[]
var clock=0.
var stamp=""
var occupied=[]
const ROOF_HEIGHT = 7.98
var historic_sites={}
var scan=0.
var vintage=false
var partner
var tram
var mark
var token
var visitor
var goat
var county=preload("res://scripts/story/north_county.gd").new()
var parked=[]
var wardrobe=[]

func group(parent,at=Vector3.ZERO):
	var n=Node3D.new()
	parent.add_child(n)
	n.position=at
	return n

func block(parent,size,at,tint,light=false):
	return life._box(parent,size,at,Color(tint),light)

func signpost(parent,words,at,scale_factor=.015):
	var l=Label3D.new()
	l.text=words
	l.font_size=42
	l.outline_size=9
	l.modulate=Color("ffedbd")
	l.outline_modulate=Color("1c2933")
	l.pixel_size=scale_factor
	l.position=at
	l.double_sided=true
	parent.add_child(l)
	return l

func actor(who,parent,at=Vector3.ZERO):
	var index=Book.PEOPLE.keys().find(who)
	var looks={
		"June":{"style":2,"Hair":"c5b59c","Coat":"7c4363","glasses":true,"outfit":2},
		"Frankie":{"style":5,"Coat":"c57627","Hair":"342735","Skin":"ad6849","glasses":false,"beard":true,"outfit":4},
		"Lena":{"style":6,"Coat":"38636f","glasses":true,"outfit":2},
		"Vale":{"style":7,"Coat":"324363","Hair":"9c9b95","outfit":1},
		"Ruth":{"style":6,"Coat":"b44736","Hair":"422938","outfit":2},
		"Tess":{"style":2,"Coat":"47417b","glasses":true,"outfit":3},
		"Sal":{"style":5,"Hair":"9c9b95","Coat":"d4742b","beard":true,"outfit":4},
		"Dex":{"style":1,"Coat":"1c7eae","glasses":true,"outfit":5},
		"Anwar":{"style":3,"Skin":"ad6849","Coat":"dbad33","beard":true,"outfit":0},
		"Nia":{"style":1,"Skin":"935940","Coat":"468362","outfit":1},
		"Pearl":{"style":6,"Hair":"232135","Coat":"9b4266","outfit":2},
		"Cal":{"style":0,"Coat":"478a9e","Hair":"d6cab0","beard":true,"outfit":3},
		"Bea":{"style":4,"glasses":true,"Hair":"912c23","Coat":"ad3e29","outfit":4}}
	var n=life._person(37 if index<0 else 204+index,false,story.player() if index<0 else looks.get(who,{}), "chef" if who=="Eddie" else "")
	parent.add_child(n)
	n.position=at
	return n

const Art=preload("res://scripts/story/location_art.gd")

func motor(parent,taxi=false):
	var n=group(parent)
	Art.place(n,"Hack" if taxi else "Vintage")
	for side in [-1,1]:
		for z in [-1.32,1.35]:
			Art.place(n,"Wirewheel").position=Vector3(side*.887,.48,z)
	if taxi:
		var l=signpost(n,"TAXI",Vector3(0,2.14,.088),.005)
		l.rotation.y=PI
		l.modulate=Color("2b2324")
		l.outline_size=0
	return n

func clothe(n):
	var hat=group(n.head,Vector3(0,.284,0))
	Art.place(hat,"Fedora")
	return hat

func setup(owner_story):
	story=owner_story
	life=story.main.life
	county.setup(self)
	period=group(self)
	period.hide()
	for o in story.hud.ed.world.objects.values():
		if o.layer=="vehicle" and o.position.y>-.1 and o.asset_id.to_lower().find("boat")==-1 and o.size.y*o.scale.y<3 and o.size.y*o.scale.y>.8 and maxf(o.size.x*o.scale.x,o.size.z*o.scale.z)<6.:
			parked.append(o)
	goat=load("res://scenes/fauna/Goat.scn").instantiate()
	add_child(goat)
	goat.scale*=.67
	var anim=goat.find_child("AnimationPlayer",true,false)
	if anim and anim.has_animation("Walk"):anim.play("Walk")
	mark=signpost(self,"◆",Vector3.ZERO,.027)
	mark.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	mark.no_depth_test=true
	mark.fixed_size=true
	mark.pixel_size=.0015
	mark.modulate=Color("ffd077")
	for who in Book.PEOPLE:
		var n=actor(who,self)
		cast[who]=n
		var outfit=clothe(n)
		outfit.hide()
		wardrobe.append(outfit)
	# The hotel stands in a vacant block. Its front door faces the meeting point.
	for row in [["Bell Street","B E L L   •   ROOMS", "935348"],["Old Town","THE PENNY POST","447873"],["Pier","CUSTOMS  •  1928","955841"],["Union","UNION  •  BAGGAGE","536663"],["Print works","AVALON RECORD","664633"],["Depot","EXPRESS MAIL","825c49"]]:
		var site={"Bell Street":Vector3(-1410,0,-471),"Old Town":Vector3(-1535,0,-493),"Pier":Vector3(-23,0,106),"Union":Vector3(-786,0,-271),"Print works":Vector3(-1532,0,-476),"Depot":Vector3(-814,0,-235)}[row[0]]
		var front=facade(period,site,row[1],row[2])
		if row[0] in ["Depot","Union"]:front.rotation.y=PI
		occupied.append(Rect2(site.x-4,site.z-2.5,8,5))
		historic_sites["Bell Hotel" if row[0]=="Bell Street" else row[1].capitalize()]=occupied.back()
		for i in 2:
			var walker=actor("Ruth" if i else "Otis",period)
			clothe(walker)
			walkers.append([walker,Book.MAP[row[0]]+Vector3(0,0,2*i),i*3.])
	# Additional local pedestrians use existing resident rigs and period hats.
	# They never replace story cast or modern census identities.
	for i in 6:
		var site:Vector3=Book.MAP[["Old Town","Print works","Pier","Depot","Bell Street","Union"][i]]
		var worker=life._person(510+i,false,{"outfit":i%3,"Coat":["68534b","766b4e","43564c"][i%3]})
		period.add_child(worker)
		worker.set_process(false)
		clothe(worker)
		period_locals.append([worker,site+Vector3(2.8,0,-1.8),i*2.7])
	bell=group(period,Vector3(0,720,0))
	Art.place(bell,"Lobby")
	signpost(bell,"BELL   •   7",Vector3(0,2.8,-4.88),.024)
	glow(bell,Vector3(0,3,0),8)
	railway=group(self,Book.MAP.Concourse)
	build_tube()
	arm=group(self,Book.MAP.Crossing+Vector3(2.5,.95,0))
	Art.place(arm,"Post")
	crossing_light=Art.place(arm,"Beacon")
	gate=group(arm)
	Art.place(gate,"Barrier")
	Art.place(self,"Rails").position=Book.MAP.Crossing+Vector3(4,0,0)
	tram=group(self,Book.MAP.Crossing)
	build_carriage(tram)
	partner=actor("Lena",railway)
	visitor=actor("Ruth",self)
	visitor.hide()
	update_works()

func glow(parent,at,radius):
	var lamp=OmniLight3D.new()
	parent.add_child(lamp)
	lamp.position=at
	lamp.omni_range=radius
	lamp.light_color=Color("ffdb9d")
	lamp.light_energy=2.1
	return lamp

func facade(parent,at,label,tint):
	var n=group(parent,at)
	Art.place(n,"Front"+tint)
	signpost(n,label,Vector3(0,3.93,2.73),.013)
	return n

func build_carriage(n):
	Art.place(n,"Carriage")

func build_tube():
	Art.place(railway,"Tunnel")
	for i in range(0,224,8):
		lamps.append(glow(railway,Vector3(0,3.67,-i),7))
	for stop in ["Relay","Sump","Platform 7"]:
		var at=Book.MAP[stop]-railway.position
		Art.place(railway,"Relay").position.z=at.z
		signpost(railway,stop.to_upper(),Vector3(0,3.8,at.z),.018)
	token=group(railway,Vector3(0,0,-180))
	Art.place(token,"Grate")
	train=group(railway)
	build_carriage(train)
	train.hide()

func update_works():
	var d=story.state()
	var key=str(d.bays)+d.future+str(d.get("saved_shop",false))+str(d.get("rail",false))+str(d.get("buildings",[]))
	if key==stamp:return
	stamp=key
	if works:works.queue_free()
	works=group(self)
	if d.get("saved_shop",false):signpost(works,"FERN   /   TENANT TRUST",Book.MAP.Fern+Vector3(0,3,-2),.012)
	if d.get("rail",false):
		Art.place(works,"Spur").position=Book.MAP.Depot
		signpost(works,"07   •   OPEN",Book.MAP.Union+Vector3(0,3,-2))
	if d.future=="":return
	var label={"green":"THE COMMON   •   EST. 1928","vale":"ACCOUNTABLE DEVELOPMENT","mayor":"CIVIC QUARTER","shadow":"FREIGHT OVERSIGHT","trustee":"EMERGENCY TRUSTEESHIP"}.get(d.future,"COUNCIL NOTICE")
	var board=signpost(works,label,Book.MAP.Green+Vector3(-1,3,-5),.012)
	board.rotation.y=PI*.5

func street_clear(point):
	for group_solids in county.solids.values():
		for item in group_solids:
			if item.size()>2 and not item[2].visible:continue
			if item[0].grow(.45).has_point(point):return false
	if vintage:
		for rect in occupied:
			if rect.grow(.25).has_point(point):return false
	return true

func restore_traffic():
	for model in swapped:
		if not is_instance_valid(model):continue
		var info=swapped[model]
		for piece in info[1]:
			if is_instance_valid(piece):piece.show()
		if is_instance_valid(info[0]):info[0].queue_free()
		if model.has_meta("period_car"):
			model.remove_meta("period_car")
			story.main.batching.invalidate()
	swapped.clear()

func cars():
	for o in parked:
		if not is_instance_valid(o) or not o.visible or not o._model or swapped.has(o):continue
		o.set_meta("period_car",true)
		story.main.batching.invalidate()
		o._model.hide()
		var shell=motor(o)
		shell.basis=o.basis.inverse()*o.basis.orthonormalized()*Basis(Vector3.UP,PI*.5 if o.size.x>o.size.z else PI)
		swapped[o]=[shell,[o._model]]
	var pool=life.cars.map(func(a):return a.node)
	if story.cam.vehicle:pool.append(story.cam.vehicle)
	for car in pool:
		if not is_instance_valid(car) or swapped.has(car):continue
		var parts=car.get_children().filter(func(node):return node is Node3D and node.visible)
		for part in parts:part.hide()
		swapped[car]=[motor(car),parts]
	for car in swapped.keys():
		if not is_instance_valid(car):swapped.erase(car)

func tick(dt):
	county.tick(dt)
	var d=story.state()
	var cam=story.cam
	clock+=dt
	var old=story.past()
	if old!=vintage:
		vintage=old
		for outfit in wardrobe:outfit.visible=old
		period.visible=old
		if not old:restore_traffic()
		scan=0.
	if old:
		scan-=dt
		if scan<=0:
			cars()
			scan=.65
		for row in walkers:
			var t=clock*.26+row[2]
			row[0].position=row[1]+Vector3(sin(t)*5,0,0)
			row[0].rotation.y=PI*.5 if cos(t)<0 else -PI*.5
			row[0].pose(clock*6,absf(cos(t)))
		for row in period_locals:
			var t=clock*.17+row[2]
			row[0].position=row[1]+Vector3(sin(t)*3.0,0,cos(t)*.7)
			row[0].rotation.y=PI*.5 if cos(t)<0 else -PI*.5
			row[0].pose(clock*5,absf(cos(t))*.8)
	gate.rotation.z=move_toward(gate.rotation.z,0. if old else -PI*.48,dt*1.35)
	crossing_light.visible=old and fmod(clock,.78)<.42
	tram.visible=old or d.get("rail",false)
	tram.position=Book.MAP.Crossing+Vector3(4,0,24.-fmod(clock*4,48.))
	railway.visible=story.zone=="tube"
	train.visible=story.driving
	token.visible=not d.get("unsealed",false)
	partner.visible=not story.driving
	if railway.visible:
		var dest=cam.current-railway.position+Vector3(1.65,0,1.68)
		dest.x=clampf(dest.x,-3,3)
		var walking=partner.position.distance_to(dest)>.1
		partner.position=partner.position.move_toward(dest,dt*6.)
		partner.pose(clock*7,1. if walking else 0.)
		for light in lamps:light.visible=absf(light.global_position.z-cam.current.z)<22
		bell.hide()
	else:bell.visible=story.zone=="hotel"
	var active=story.destination()
	mark.visible=active.is_finite() and not story.phone.movie and not cam.room and cam.mode!=""
	if mark.visible:
		mark.position=active+Vector3.UP*(2.96+.18*sin(clock*2.))
		mark.visible=not story.main.editor.rig.camera.is_position_behind(mark.position)
	var hour=int(cam.hour)
	var visit=d.get("visit","")
	var lead=story.beat()
	var on_case=story.side=="" and story.activities.target_place()=="" and not story.wrong_era()
	goat.position=Book.MAP.Grocer+Vector3(6.*sin(clock*.35),.12,-.6)
	goat.rotation.y=-PI*.5 if cos(clock*.35)>0 else PI*.5
	goat.visible=not cam.room and cam.current.distance_to(goat.position)<90.
	var pilot=story.meridian.foreground()
	var pilot_active=pilot and story.activities.target_place()==""
	var pilot_subject=story.meridian.subject() if pilot_active else ""
	var pilot_target=story.meridian.target() if pilot_active else Vector3.INF
	for who in cast:
		var n=cast[who]
		var spot=Book.address(who,hour)
		var meeting=on_case and lead.who==who and lead.place in Book.MAP and not pilot
		var pilot_meeting=pilot_active and pilot_subject==who and pilot_target.is_finite()
		if meeting:spot=lead.place
		var i=Book.PEOPLE.keys().find(who)
		var hosting=visit==who and cam.room and cam.room_uid==story.player().Homes
		var pos=cam.room.position+Vector3(-1,0,2.7) if hosting else Book.MAP[spot]+Vector3((i%3-1)*1.7,0,1.4+(i%2)*.8)
		if pilot_meeting and not hosting:pos=pilot_target+Vector3(0,0,1.2)
		elif meeting and not hosting:pos=Book.MAP[spot]+Vector3(0,0,1.2)
		elif spot=="Fairhaven" and not hosting:pos.x+=4.
		n.visible=hosting or (story.ui.mode!="intro" and not cam.room and story.zone=="" and cam.current.distance_to(pos)<110)
		if not n.visible:continue
		var phase=clock*.49+i
		n.position=pos+Vector3(.62*sin(phase) if not hosting else 0.,0,0)
		n.rotation.y=atan2(n.position.x-cam.current.x,n.position.z-cam.current.z)
		n.pose(clock*4,.22*absf(cos(phase)) if not hosting else 0.)
		var action={"June":"wave","Ruth":"photo","Wren":"water","Nell":"fish","Ivo":"fish","Lena":"photo","Otis":"wave","Sal":"wave","Cal":"photo","Bea":"wave","Dex":"photo"}.get(who,"reach")
		if meeting or pilot_meeting or fmod(clock*.26+i*.15,4.)<1.:n.perform(action,fmod(clock*.26+i*.15,1.),.2)
	visitor.visible=cam.room_uid=="pier_sushi" and (story.beat().id=="service" or (story.meridian.foreground() and story.meridian.current().get("id","")=="M05_O01"))
	if visitor.visible:visitor.position=cam.room.position+Vector3(1.2,0,2.6)
	update_works()

func _exit_tree():
	restore_traffic()

