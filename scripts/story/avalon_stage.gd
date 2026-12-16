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
var clock=0.
var stamp=""
var occupied=[]
const ROOF_HEIGHT = 7.98
var scan=0.
var vintage=false
var partner
var tram
var mark
var token
var visitor
var goat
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

func cylinder(parent,r,h,at,tint,side=false):
	var m=MeshInstance3D.new()
	var shape=CylinderMesh.new()
	shape.radial_segments=12
	shape.top_radius=r
	shape.bottom_radius=r
	shape.height=h
	m.mesh=shape
	var paint=StandardMaterial3D.new()
	paint.albedo_color=Color(tint)
	m.material_override=paint
	parent.add_child(m)
	m.position=at
	if side:m.rotation.z=PI/2.
	return m

func motor(parent,taxi=false):
	var n=group(parent)
	var paint="f4b536" if taxi else "345459"
	block(n,Vector3(1.76,.45,4.1),Vector3(0,.63,0),paint)
	block(n,Vector3(1.34,.44,3.91),Vector3(0,.94,0),paint)
	block(n,Vector3(1.47,.82,2.44),Vector3(0,1.44,.43),"20313c")
	block(n,Vector3(1.65,.14,2.59),Vector3(0,1.9,.43),"19242a")
	for side in [-1,1]:
		for z in [-1.32,1.35]:
			cylinder(n,.46,.26,Vector3(side*.87,.48,z),"1d222b",true)
			cylinder(n,.27,.27,Vector3(side*.88,.48,z),"dbc18c",true)
		for z in [-.69,.4,1.59]:block(n,Vector3(.065,.81,.08),Vector3(.75*side,1.44,z),paint)
		block(n,Vector3(.29,.3,.14),Vector3(side*.61,.94,-2.02),"ffedaf",true)
		block(n,Vector3(.22,.12,3.69),Vector3(.92*side,.42,0),"222429")
	for x in range(-3,4):block(n,Vector3(.059,.58,.06),Vector3(.102*x,.83,-2.06),"c4baa7")
	if taxi:
		block(n,Vector3(.78,.27,.25),Vector3(0,2.1,.2),"ffdf79",true)
		var l=signpost(n,"TAXI",Vector3(0,2.11,.06),.005)
		l.rotation.y=PI
		l.modulate=Color("2b2324")
		l.outline_size=0
	return n

func clothe(n):
	var hat=group(n.head,Vector3(0,.284,0))
	cylinder(hat,.253,.034,Vector3.ZERO,"583c33")
	cylinder(hat,.181,.147,Vector3.UP*.071,"88654e")
	cylinder(hat,.186,.035,Vector3.UP*.038,"351f22")
	block(hat,Vector3(.48,.48,.299),Vector3(0,-.83,0),"574537")
	return hat

func setup(owner_story):
	story=owner_story
	life=story.main.life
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
		var title=signpost(n,who,Vector3.UP*2.23,.0065)
		title.billboard=BaseMaterial3D.BILLBOARD_ENABLED
		title.visibility_range_end=20.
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
		for i in 2:
			var walker=actor("Ruth" if i else "Otis",period)
			clothe(walker)
			walkers.append([walker,Book.MAP[row[0]]+Vector3(0,0,2*i),i*3.])
	bell=group(period,Vector3(0,720,0))
	block(bell,Vector3(11,.2,12),Vector3(0,-.1,0),"7a4732")
	for s in [-1,1]:
		block(bell,Vector3(.2,5,12),Vector3(5*s,2.4,0),"693832")
		block(bell,Vector3(10,5,.2),Vector3(0,2.4,5*s),"864932")
		for z in range(-4,5,2):block(bell,Vector3(.12,4,.14),Vector3(4.88*s,2,z),"d5a353")
	block(bell,Vector3(6,1.1,1.25),Vector3(0,.55,-2.85),"4f302b")
	signpost(bell,"BELL   •   7",Vector3(0,2.8,-4.88),.024)
	for x in 7:
		for y in 3:block(bell,Vector3(.51,.34,.25),Vector3(-1.9+x*.64,1.25+y*.45,-4.79),"d6a664" if x==6 else "422622")
	glow(bell,Vector3(0,3,0),8)
	railway=group(self,Book.MAP.Concourse)
	build_tube()
	arm=group(self,Book.MAP.Crossing+Vector3(2.5,.95,0))
	block(arm,Vector3(.26,2,.26),Vector3.ZERO,"303637")
	crossing_light=block(arm,Vector3(.44,.44,.44),Vector3.UP,"fc533e",true)
	gate=group(arm)
	for i in 10:block(gate,Vector3(.67,.19,.16),Vector3(-i*.67,0,0),"f4ecd3" if i%2 else "b13430")
	for x in [-.85,.85]:block(self,Vector3(.13,.19,66),Book.MAP.Crossing+Vector3(x+4,.085,0),"514946")
	for i in 25:block(self,Vector3(2.8,.15,.3),Book.MAP.Crossing+Vector3(4,.065,i*2.65-33),"5a4333")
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
	block(n,Vector3(8,7.75,5),Vector3.UP*3.87,tint)
	for x in [-2.8,0,2.8]:
		for y in [1.52,5.75]:
			block(n,Vector3(1.99,2.47,.22),Vector3(x,y,2.57),"e3c184")
			block(n,Vector3(1.75,2.24,.23),Vector3(x,y,2.61),"38545c")
			block(n,Vector3(.09,2.23,.07),Vector3(x,y,2.74),"d1b981")
			block(n,Vector3(1.77,.09,.07),Vector3(x,y,2.74),"d1b981")
	block(n,Vector3(8.25,.36,5.38),Vector3.UP*(ROOF_HEIGHT-.18),"372e32")
	block(n,Vector3(8.1,.96,.33),Vector3(0,3.95,2.54),"1a3d3f")
	signpost(n,label,Vector3(0,3.93,2.73),.013)
	for i in 16:
		block(n,Vector3(.5,.12,1.23),Vector3(i*.5-3.75,3.16,3.02),"b3573e" if i%2 else "efcc95").rotation.x=.27
	return n

func build_carriage(n):
	block(n,Vector3(2.65,.84,8.75),Vector3.UP*.76,"944334")
	block(n,Vector3(2.4,1.65,8.5),Vector3.UP*1.92,"233c42")
	block(n,Vector3(2.78,.34,9.),Vector3.UP*2.9,"43373a")
	for side in [-1,1]:
		for i in 7:block(n,Vector3(.13,1.35,.105),Vector3(side*1.22,1.93,-3.9+i*1.3),"d8ad62")
		block(n,Vector3(.55,.3,.12),Vector3(side*.83,1.,-4.41),"fff2ae",true)
	signpost(n,"07",Vector3(0,2.37,4.27))

func build_tube():
	block(railway,Vector3(9,.3,245),Vector3(0,-.15,-110),"3c4244")
	block(railway,Vector3(9,.45,245),Vector3(0,5.4,-110),"272d34")
	for s in [-1,1]:
		block(railway,Vector3(.38,6,245),Vector3(4.45*s,2.5,-110),"494345")
		block(railway,Vector3(.13,.13,245),Vector3(s*.85,.11,-110),"929593")
		block(railway,Vector3(.2,.2,245),Vector3(4.19*s,1.27,-110),"b18355")
	for i in range(0,224,2):
		block(railway,Vector3(2.53,.08,.24),Vector3(0,.05,-i),"976645")
		if i%8:continue
		for s in [-1,1]:
			block(railway,Vector3(.32,5.3,.42),Vector3(s*4,2.58,-i),"252e38")
			block(railway,Vector3(3,.4,.44),Vector3(s*3,4.46,-i),"252e38").rotation.z=-s*.6
		block(railway,Vector3(1.3,.14,.28),Vector3(0,5,-i),"ffce8d",true)
		lamps.append(glow(railway,Vector3(0,3.67,-i),7))
	for stop in ["Relay","Sump","Platform 7"]:
		var at=Book.MAP[stop]-railway.position
		block(railway,Vector3(8,.04,.52),Vector3(0,.2,at.z),"f5cf7a")
		signpost(railway,stop.to_upper(),Vector3(0,3.8,at.z),.018)
		block(railway,Vector3(.8,1.4,.68),Vector3(-3,1,at.z),"95714c")
		for i in 3:block(railway,Vector3(.13,.16,.15),Vector3(-3.2+.2*i,1.28,at.z+.36),"ffb553",true)
	token=group(railway,Vector3(0,0,-180))
	for i in range(-8,9):block(token,Vector3(.13,5,.13),Vector3(i*.5,2.5,0),"5f5551")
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
		for x in [-1.,1.]:block(works,Vector3(.12,.16,32),Book.MAP.Depot+Vector3(x,.08,0),"797778")
		signpost(works,"07   •   OPEN",Book.MAP.Union+Vector3(0,3,-2))
	if d.future=="":return
	var label={"green":"THE COMMON   •   EST. 1928","vale":"VALE HOMES","mayor":"CIVIC QUARTER"}[d.future]
	var board=signpost(works,label,Book.MAP.Green+Vector3(-1,3,-5),.012)
	board.rotation.y=PI*.5

func street_clear(point):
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
	for who in cast:
		var n=cast[who]
		var spot=Book.address(who,hour)
		var meeting=on_case and lead.who==who and lead.place in Book.MAP
		if meeting:spot=lead.place
		var i=Book.PEOPLE.keys().find(who)
		var hosting=visit==who and cam.room and cam.room_uid==story.player().Homes
		var pos=cam.room.position+Vector3(-1,0,2.7) if hosting else Book.MAP[spot]+Vector3((i%3-1)*1.7,0,1.4+(i%2)*.8)
		if meeting and not hosting:pos=Book.MAP[spot]+Vector3(0,0,1.2)
		elif spot=="Fairhaven" and not hosting:pos.x+=4.
		n.visible=hosting or (story.ui.mode!="intro" and not cam.room and story.zone=="" and cam.current.distance_to(pos)<110)
		if not n.visible:continue
		var phase=clock*.49+i
		n.position=pos+Vector3(.62*sin(phase) if not hosting else 0.,0,0)
		n.rotation.y=atan2(n.position.x-cam.current.x,n.position.z-cam.current.z)
		n.pose(clock*4,.22*absf(cos(phase)) if not hosting else 0.)
		var action={"June":"wave","Ruth":"photo","Wren":"water","Nell":"fish","Ivo":"fish","Lena":"photo","Otis":"wave","Sal":"wave","Cal":"photo","Bea":"wave","Dex":"photo"}.get(who,"reach")
		if meeting or fmod(clock*.26+i*.15,4.)<1.:n.perform(action,fmod(clock*.26+i*.15,1.),.2)
	visitor.visible=cam.room_uid=="pier_sushi" and story.beat().id=="service"
	if visitor.visible:visitor.position=cam.room.position+Vector3(1.2,0,2.6)
	update_works()

func _exit_tree():
	restore_traffic()

