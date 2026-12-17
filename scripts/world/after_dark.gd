extends Node3D
const Kit=preload("res://scripts/world/night_kit.gd")
const Trade=preload("res://scripts/world/trades.gd")
const Fit=preload("res://scripts/world/interiors.gd")
const CLUBS={"high_20":"The Undertow","high_10":"Frequency","high_1":"Side B"}
const BARS={"high_29":"The Brass Key","high_32":"Last Credit","high_44":"Slice of Night"}
const FLOORS={"Furniture":["Sleep shop","Lighting"],"Electronics":["Home cinema","Computer repair"],"Boutique":["Vintage","Sporting goods"],"Market":["Bakery","Kitchenware"],"Bookshop":["Record shop","Game store"]}
var cam
var entry
var level
var deck=0
var tenant=-1
var doors=[]
var wing=""
var annex
var title=""
var game
var music
var files=[]
var track=-1
var dancers=[]
var lights=[]
var dj
var beat=0.
var dancing=false
var active=false
var clerk
var beats=120
var storeys=1
var manager
var bar=false

static func open_now(hour):
	return hour>=19 or hour<4

static func directory(phone):
	phone.note("AFTER DARK    /    19:00 – 04:00",true)
	phone.note("Open now" if open_now(phone.cam.hour) else "Doors open at 19:00")
	for group in [CLUBS,BARS]:
		phone.note("DANCE CLUBS" if group==CLUBS else "POOL & DARTS",true)
		for uid in group:
			var o=phone.hud.ed.world.get_object(uid)
			if not o or not o.visible:continue
			phone.action(group[uid]+(" • 3 floors" if uid=="high_20" else ""),phone.navigate.bind(uid))
			phone.note("Inside "+phone.main.life.title(o)+" • left door by entrance")

func setup(camera):
	cam=camera
	entry=cam.fitout
	level=entry
	var uid=cam.room_uid
	title=CLUBS.get(uid,BARS.get(uid,""))
	bar=BARS.has(uid)
	tenant=Trade.tenant(uid)
	if title!="":door(-2.,"Night",title)
	elif FLOORS.has(cam.room_kind):door(-2.,"Store","Departments")
	if tenant>=0:door(2.,"Trade",Trade.LIST[tenant][1])
	if cam.room_kind in ["Homes","Office","Fuel","Hotel","Apartment","Apartments"] or cam.room_kind in cam.Venues.FOOD:
		door(2. if tenant<0 else -3.9,"WC","Restroom")

func door(x,id,label):
	doors.append([Vector3(x,0,5.25),id,label])
	Kit.put(self,"Lift",Vector3(x,0,5.54),PI).scale.x=.85
	entry.text(label,x,3.04,5.4,.159,Color("28203c"),180)
	entry.block(x,5.64,1.58,.35)

func goto_floor(i):
	deck=i
	level.floor_offset=32.+4.*i
	level.obstacles.clear()
	level.tops.clear()
	if wing=="Night":
		level.LIMIT=12.65
		if i>0:level.block(0,0,12.24,12.24)
		level.block(-7,-9,6.1,3.)
		level.block(9.5,-8,6.,.17)
		level.block(6.47,-11.65,.2,2.7)
		stalls(9.35,-12.25)
		level.block(11.98,-10.,.84,2.94)
		level.block(-9.,8.,4.18,1.04)
		level.block(9,11.65,2.,.27)
		if i==0:
			level.block(0,-5.65,5.9,1.26)
			if bar:level.block(-8,0,2.96,1.6)
		warp(Vector3(9,level.floor_offset,10.25))
	else:warp(Vector3(0,level.floor_offset,4.2))

func warp(p):
	cam.current=cam.room.position+p
	cam.parkour.reset(cam.current)
	cam.velocity=Vector3.ZERO
	cam.heading=0
	cam.pitch=-.12
	cam.room_action=""

func leave_wing():
	cam.tether.clear_room(cam)
	files.clear()
	track=-1
	wing=""
	cam.fitout=entry
	level=entry
	annex.queue_free()
	annex=null
	clerk=null
	dj=null
	dancers=[]
	lights=[]
	music=null
	active=false
	dancing=false
	manager=null
	warp(Vector3(0,0,4.16))

func enter(id,i=0):
	if id=="Night" and not open_now(cam.hour):
		cam.room_action="Doors open 19:00 – 04:00"
		return
	if annex:leave_wing()
	wing=id
	annex=Node3D.new()
	add_child(annex)
	annex.position.y=32.
	level=Fit.new()
	level.life=cam.main.life
	level.room=annex
	cam.fitout=level
	level.site_id=cam.room_uid
	goto_floor(i if id=="Night" else 0)
	if id=="Night":
		club()
		warp(Vector3(0,32,9.25))
		return
	if id=="Store":
		deck=i
		var kind=FLOORS[cam.room_kind][i]
		level.build(annex,level.life,kind,cam.room_name+" / "+kind,kind)
		Kit.put(annex,"Lift",Vector3(-2,0,5.54),PI)
		level.text("LIFT", -2,3.02,5.39,.2,Color("224455"),180)
		return
	shell(5.77,4.,"e0dbcb","465767")
	level.lamp(0,3.,0,Color("ffeacd"),2.,10.)
	Kit.put(annex,"Lift",Vector3(0,0,5.54),PI)
	level.text("RETURN",0,3.06,5.37,.21,Color("26384a"),180)
	if id=="WC":
		Kit.put(annex,"Stalls",Vector3(0,0,-5.16))
		Kit.put(annex,"Vanity",Vector3(5.3,0,0),-PI/2)
		stalls(0.,-5.16)
		level.block(5.36,0,.82,2.92)
		level.text("WASH",4.98,2.97,0,.23,Color("243841"),-90.)
		for j in [-4,-2,0,2,4]:
			Kit.panel(annex,Vector3(j,.006,0),Vector3(.024,.01,11.4),"839098")
	else:
		var firm=Trade.LIST[tenant]
		level.text(firm[1],0,3.02,-5.52,.44,Color("203343"))
		level.text(firm[2]+"    /    07–17",0,2.37,-5.5,.21,Color("356052"))
		Kit.put(annex,"Reception",Vector3(0,0,-2))
		Kit.put(annex,"Records",Vector3(-3.84,0,-5.2))
		Kit.put(annex,"Records",Vector3(3.84,0,-5.2))
		manager=level.life._person(640+tenant,false,{"Shirt":7,"style":14+tenant,"Coat":"275a76","Trim":"e5daca","Pants":"24364a"})
		annex.add_child(manager)
		manager.position=Vector3(-.62,0,-2.76)
		manager.rotation.y=PI
		level.block(0,-2.6,4.92,2.)
		level.block(-3.84,-5.2,3.,.6)
		level.block(3.84,-5.2,3.,.6)
		level.block(0,-1.58,6.,2.)
		Kit.put(annex,"Booth",Vector3(-5,0,1),PI/2)
		level.block(-5,1,1.24,4.)
		Kit.put(annex,"Pallet",Vector3(4.18,0,-2))
		Kit.put(annex,"Pack",Vector3(4.18,.31,-2))
		var demo=preload("res://scripts/world/trade_worker.gd").new()
		annex.add_child(demo)
		demo.position=Vector3(3.75,0,1)
		demo.rotation.y=-PI/2
		demo.setup(level.life,tenant)
		clerk=demo
		level.block(3.75,1,1.68,1.68)
		tick(0.)

func stalls(x,z):
	level.block(x,z-.14,4.,.79)
	for dx in [-2.,0.,2.]:level.block(x+dx,z+.3,.046,1.65)
	for dx in [-1.31,.69]:level.block(x+dx,z+1.12,1.18,.05)

func shell(r,h,w,f):
	Kit.panel(annex,Vector3(0,-.1,0),Vector3(r*2,.2,r*2),f)
	Kit.panel(annex,Vector3(0,h+.1,0),Vector3(r*2,.2,r*2),w)
	for s in [-1,1]:
		Kit.panel(annex,Vector3(s*r,h*.5,0),Vector3(.18,h,2*r),w)
		Kit.panel(annex,Vector3(0,h*.5,s*r),Vector3(2*r,h,.18),w)

func club():
	storeys=3 if cam.room_uid=="high_20" else 1
	shell(13.,4.*storeys,"40272c" if bar else "201831","603d2c" if bar else "272539")
	Kit.put(annex,"Decks",Vector3(0,0,-5.65))
	Kit.put(annex,"Disco")
	for k in 3:
		var rig=Node3D.new()
		annex.add_child(rig)
		rig.position.y=storeys*4.-.38-k*.25
		rig.rotation.y=PI/4.
		var size=5.-k*1.4
		for side in [-1,1]:
			Kit.put(rig,"Ice" if k%2 else "Blush",Vector3(side*size,0,0)).scale=Vector3(.066,.084,2.*size)
			Kit.put(rig,"Ice" if k%2 else "Blush",Vector3(0,0,side*size)).scale=Vector3(2.*size,.084,.066)
	for j in 17:
		var h=1.25+1.28*absf(sin(j*1.8))
		Kit.put(annex,"Blush" if j%3 else "Ice",Vector3((j-8)*.48,h*.5,-12.69)).scale=Vector3(.12,h,.04)
	for i in storeys:
		var h=i*4.
		if i>0:
			for s in [-1,1]:
				Kit.panel(annex,Vector3(9.5*s,h-.14,0),Vector3(7,.28,26),"312e49")
				Kit.panel(annex,Vector3(0,h-.14,9.5*s),Vector3(12,.28,7),"312e49")
				for axis in 2:
					var rail=Node3D.new()
					annex.add_child(rail)
					rail.position.y=h
					rail.rotation.y=(PI/2*axis)+(PI if s<0 else 0.)
					for j in range(-6,7):
						Kit.panel(rail,Vector3(j,.55,6),Vector3(.055,1.1,.055),"b39567")
					for y in [.18,.99]:
						Kit.put(rail,"Ice" if i==1 else "Blush",Vector3(0,y,6)).scale=Vector3(12,.029,.032)
		var floor_root=Node3D.new()
		annex.add_child(floor_root)
		floor_root.position.y=h
		Kit.put(floor_root,"Counter",Vector3(-7,0,-9.4))
		Kit.put(floor_root,"Backbar",Vector3(-7,0,-12.5))
		Kit.put(floor_root,"Booth",Vector3(-9,0,8),PI)
		Kit.put(floor_root,"Lift",Vector3(9,0,11.65),PI)
		Kit.put(floor_root,"Stalls",Vector3(9.35,0,-12.25))
		Kit.put(floor_root,"Vanity",Vector3(12.42,0,-10),-PI/2)
		Kit.panel(floor_root,Vector3(9.65,1.95,-8.),Vector3(6.39,3.9,.17),"34324a")
		Kit.panel(floor_root,Vector3(6.47,1.95,-11.65),Vector3(.2,3.9,2.7),"34324a")
		Kit.put(floor_root,"Ice",Vector3(9.59,2.13,-7.89)).scale=Vector3(6.16,.05,.03)
		level.text("‹   RESTROOMS",9.5,h+2.65,-7.8,.33,Color.WHITE)
		level.text("BAR   /   0"+str(i+1),-7,h+2.92,-12.29,.35,Color.WHITE)
		level.text("LIFT   /   0"+str(i+1),9,h+3.12,11.52,.29,Color.WHITE,180)
		level.lamp(-7,h+3.14,-10,Color("ffbf82"),2.,7.)
		level.lamp(10,h+3.24,-10,Color("fff6e8"),1.7,6.)
		level.lamp(8,h+3.,9,Color("5cddea"),1.6,8.)
		var staff=level.life._person(248+i)
		annex.add_child(staff)
		staff.position=Vector3(-7,h,-10.41)
		staff.rotation.y=PI
	if bar:
		Kit.put(annex,"Billiards",Vector3(-8,0,0))
		Kit.put(annex,"Board",Vector3(12.8,1.69,0),-PI/2)
		level.text("301   /   DARTS",12.75,2.64,0,.25,Color.WHITE,-90.)
		level.lamp(-8,3,0,Color("fff6bb"),2.,5.)
		level.lamp(11,3,0,Color("fff6bb"),2.,5.)
	level.text(title.to_upper(),0,2.88,-12.53,.79,Color.WHITE)
	level.text("RETURN",0,2.9,12.71,.37,Color.WHITE,180)
	Kit.put(annex,"Lift",Vector3(0,0,12.66),PI)
	dj=level.life._person(290)
	annex.add_child(dj)
	dj.position=Vector3(0,0,-6.36)
	dj.rotation.y=PI
	for j in (8 if bar else (33 if storeys>1 else 20)):
		var person=level.life._person(330+j)
		annex.add_child(person)
		if j<21:
			var spots=[[-3.4,-2.8],[-2.6,-2.1],[-.2,-2.6],[2.1,-3.3],[2.9,-2.7],[3.9,-1.4],[-3.7,.3],[-1.7,-.8],[.8,-.7],[1.75,-1.38],[-3.4,2.5],[-1.5,.8],[-.45,1.47],[2.6,.13],[3.62,.89],[4.2,3.21],[-2.38,3.54],[-.7,3.2],[1.38,2.1],[2.64,2.6],[1.11,3.94]]
			person.position=Vector3(spots[j][0],0,spots[j][1])
		else:person.position=Vector3((1 if j%2 else -1)*6.94,(1+int(j>=27))*4.,((j-21)%6-2.5)*1.8)
		person.rotation.y=sin(j*36.)*PI
		dancers.append(person)
	for s in [-1,1]:
		var light=OmniLight3D.new()
		light.position=Vector3(s*3,3.,0)
		light.light_color=Color("ffa84a" if bar else ("ff328a" if s<0 else "44ccff"))
		light.omni_range=13.
		annex.add_child(light)
		lights.append(light)
	music=AudioStreamPlayer.new()
	annex.add_child(music)
	music.volume_db=-8
	music.finished.connect(play_next)
	for path in ["user://Nightlife/","res://Nightlife/"]:
		var dir=path+("Bars" if bar else "Clubs")
		if path.begins_with("user:"):DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
		if not DirAccess.dir_exists_absolute(dir):continue
		for file in DirAccess.get_files_at(dir):
			if file.get_extension().to_lower() in ["wav","mp3","ogg"]:files.append(dir+"/"+file)
	files.sort()
	beats=94 if bar else (126 if storeys>1 else 118)
	active=true
	play_next()

func play_next():
	for attempt in files.size():
		track=(track+1)%files.size()
		var path=files[track]
		match path.get_extension().to_lower():
			"mp3":music.stream=AudioStreamMP3.load_from_file(path)
			"ogg":music.stream=AudioStreamOggVorbis.load_from_file(path)
			"wav":music.stream=AudioStreamWAV.load_from_file(path)
		if music.stream:
			music.play()
			return
	music.stream=load("res://data/locations/"+("Brass" if bar else "Tide")+".ogg")
	music.play()

func interact(use=false):
	var p=cam.room.to_local(cam.current)
	var response=""
	if wing=="":
		for d in doors:
			if Vector2(p.x-d[0].x,p.z-d[0].z).length()<1.46:
				if use:enter(d[1])
				return d[2]
		return ""
	if wing=="Night":
		if p.z>10 and absf(p.x)<2.1 and deck==0:
			response="Return to street entrance"
			if use:leave_wing()
		elif p.z>9.35 and absf(p.x-9)<2. and storeys>1:
			response="Lift to level "+str((deck+1)%3+1)
			if use:goto_floor((deck+1)%3)
		elif p.x>6.6 and p.z< -8.:
			response="Wash hands"
			if use:wash()
		elif absf(p.x+7)<3.55 and p.z< -6.2:
			response="Citrus cooler  $5"
			if use:
				var wallet=cam.main.life.trade.player()
				if wallet.cash>=5:
					preload("res://scripts/world/citizen_life.gd").post(cam.ed.world.city,wallet,-5,title)
					var book=cam.main.life.trade.book(cam.room_uid)
					book.sales+=1
					book.revenue+=5
					book.gross+=5
					cam.main.life.trade.receipt(cam.room_uid,"Citrus cooler",5)
					wallet.needs.Energy=minf(100,wallet.needs.Energy+12)
					cam.room_action="Cooler served"
				else:cam.room_action="Not enough cash"
		elif bar and ((absf(p.x+8)<2.86 and absf(p.z)<2.08) or (p.x>9 and absf(p.z)<2.)):
			response="Pool" if p.x<0 else "Darts"
			if use and not game:
				game=preload("res://scripts/world/bar_games.gd").new()
				game.start(cam,response)
		elif deck==0 and absf(p.x)<3 and p.z< -3.51:
			response="Request next track"
			if use:play_next()
		elif deck==0 and absf(p.x)<5.5 and absf(p.z)<5.5:
			response="Stop dancing" if dancing else "Dance"
			if use:
				dancing=not dancing
				if dancing and not bar and is_instance_valid(music) and music.playing:
					var city: Dictionary=cam.ed.world.city
					if city.get("avalon",false):
						if preload("res://scripts/meridian/city_programs.gd").credit(preload("res://scripts/meridian/city_state.gd").state(city),"music",cam.room_uid,int(city.get("day",0)),true):
							cam.main.life.trade.log_event("Joined the dance floor • "+title,cam.room_uid)
							cam.ed.history.mark_dirty()
		else:
			response="Bar NW • Restrooms NE • Lift SE" if storeys==3 else ("Pool west • Darts east" if bar else "Dance floor • DJ north")
		return title+"  /  L"+str(deck+1)+"  •  "+response
	if wing=="Store":
		if p.z>3.6 and p.x<-.8 and p.x> -3.56:
			response="Lift • "+(FLOORS[cam.room_kind][1] if deck==0 else "Ground floor")
			if use:
				if deck==0:enter("Store",1)
				else:leave_wing()
			return response
		if p.z<3.6:
			if use:cam.main.hud.phone.open("Stores")
			return "L"+str(deck+2)+" • "+FLOORS[cam.room_kind][deck]+" • Shop"
	if p.z>3.6:
		if use:leave_wing()
		return "Return to main room"
	if wing=="Trade":
		if use:cam.main.hud.phone.open("Contractors")
		return Trade.LIST[tenant][1]+" • "+Trade.ad(cam,tenant)
	if use:wash()
	return "Wash hands"

func wash():
	cam.gesture=1.
	cam.motion="water"
	cam.room_action="Washed up"

func dance(person,t):
	person.pose(t,.22)
	person.hips.position.y+=.048*sin(2*t)
	person.chest.rotation.y=.33*sin(t)
	person.chest.rotation.z=.12*cos(t)
	for j in 2:
		person.arms[j].rotation.x=.81+.67*sin(t+PI*j)
		person.arms[j].rotation.z=(j*2-1)*(.68+.36*cos(t))
		person.elbows[j].rotation.x=1.+.26*sin(2*t)

func tick(dt):
	if game or wing=="":return
	if wing=="Trade":
		var working=cam.hour>=7 and cam.hour<17
		manager.visible=working
		if working:
			manager.pose(beat,0.)
			manager.head.rotation.y=.29*sin(beat*.75)
			manager.chest.rotation.x=-.15
			for side in 2:
				manager.arms[side].rotation.x=.91+.09*sin(beat*9.+side*PI)
				manager.elbows[side].rotation.x=.58
		for job in Trade.jobs(cam):
			if tenant in job.crew or (job.transit and tenant==(job.index if job.get("called") else 0)):working=false
		clerk.body.visible=working
		if clerk.cargo and not working:clerk.cargo.hide()
		if clerk.tip and not working:clerk.tip.hide()
		if clerk.tip and working and clerk.role=="Driver":clerk.tip.show()
		if clerk.tool:clerk.tool.visible=working
		if clerk.sound and not working:clerk.sound.stop()
		if clerk.sparks and not working:
			clerk.sparks.emitting=false
			clerk.lamp.light_energy=0.
		beat+=dt
		if working:clerk.animate(beat)
	if wing!="Night":return
	if not open_now(cam.hour):
		leave_wing()
		cam.room_action="Last call • Reopens at 19:00"
		return
	beat+=dt*beats*PI/60.
	for i in dancers.size():dance(dancers[i],beat+i*1.69)
	for i in lights.size():lights[i].light_energy=1.94+.64*sin(beat*2+PI*i)
	dj.pose(beat,.18)
	dj.chest.rotation.x=-.24
	for j in 2:
		dj.arms[j].rotation.x=1.13+.22*sin(beat+PI*j)
		dj.elbows[j].rotation.x=.54
	if dancing:
		if cam.velocity.length()>.5:dancing=false
		else:dance(cam.avatar,beat)
