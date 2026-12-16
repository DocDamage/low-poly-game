extends Node3D
const Life=preload("res://scripts/world/citizen_life.gd")
const ZONES=["MINT STREET","ROYAL REVENUE","WILD WEST WALLET","TOMORROW'S BILL","NORTH MIDWAY"]
var tour
var plan
var parts={}
var player
var passport
var at=Vector2(0,-121)
var yaw=0.
var pitch=0.
var park_time=0.
var riding=""
var ride_time=0.
var chase=false
var stations=[]
var closest=[]
var guide=false
var choice=0
var label
var note=""
var remaining=0.
var crew=[]
var queue=[]
var cast={}
var crowd=[]
var path=[]
var lengths=PackedFloat64Array()
var distance=0.
var velocity=0.
var laps=0
var flips=0
var inverted=false
var camera_seat=Transform3D.IDENTITY
var music

func location(row):return Vector2(row[2],row[3])
func world(p,h=0.):return Vector3(p.x,h,-p.y)
func unpack(r,i):return Vector3(r[i],r[i+2],-r[i+1])

func person(id,pos,uniform=false):
	var a=tour.person(id,{"outfit":1,"Coat":"b12e53","Shirt":"fff4d3"} if uniform else {})
	a.position=world(pos,.1)
	a.rotation.y=PI
	a.set_process(false)
	return a

func sign_at(title,pos,size=.007):
	var board=Label3D.new()
	add_child(board)
	board.text=title
	board.position=pos
	board.pixel_size=size
	board.font_size=52
	board.outline_size=6
	board.modulate=Color("ffefc9")
	board.double_sided=true
	board.visibility_range_end=97.
	return board

func setup(host,_n,_goal,ambient=false):
	tour=host
	var scene=load("res://data/locations/Dizzy.glb").instantiate()
	add_child(scene)
	scene.find_child("Backdrop",true,false).hide()
	for obj in scene.find_children("*","MeshInstance3D",true,false):parts[str(obj.name)]=obj
	plan=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Dizzy.json"))
	for row in plan.rail:
		var right=unpack(row,3)
		var front=unpack(row,6)
		var p=world(Vector2(row[0],row[1]),row[2])
		var frame=Basis(right,right.cross(front),-front).orthonormalized()
		lengths.append(0. if path.is_empty() else lengths[-1]+p.distance_to(path[-1].origin))
		path.append(Transform3D(frame,p))
	lengths.append(lengths[-1]+path[-1].origin.distance_to(path[0].origin))
	path.append(path[0])
	for row in plan.stops:
		if row[4]=="ride":stations.append(row)
	for row in plan.stops:
		if row[4]!="ride":stations.append(row)
	for i in stations.size():
		var row=stations[i]
		var p=location(row)
		var job=row[4]
		if job=="ride":
			sign_at(row[1],world(p,4.18)+Vector3.BACK*.22)
			crew.append(person(201+i,p+Vector2(1.6,.4),true))
			for j in 3:
				var guest=person(621+i*3+j,p+Vector2(-1.36,-j*1.14-.48))
				guest.rotation.y=0.
				queue.append([guest,p,j,i])
		elif job in ["snack","meal","drink","wc"]:
			sign_at(row[1],world(p,5.1)+Vector3.BACK*3.97,.008)
			if job!="wc":crew.append(person(350+i,p+Vector2(0,2.79),true))
		elif job in ["mascot","show"]:
			var actor=person(386+i,p, true)
			cast[row[0]]=actor
			if job=="mascot":
				actor.head.hide()
				actor.scale=Vector3.ONE*1.12
				parts[row[0]].reparent(actor,false)
				parts[row[0]].position=Vector3(0,1.77,0)
				parts[row[0]].rotation.y=PI
	for row in [[0,-112,"D I Z Z Y   W O R L D"],[-66,-80,ZONES[1]],[66,-80,ZONES[2]],[-66,49,ZONES[3]],[66,49,ZONES[4]]]:
		sign_at(row[2],Vector3(row[0],6.27,.67-row[1]),.012)
	for i in 105:
		var a=person(800+i,Vector2.ZERO)
		crowd.append(a)
	if not ambient:attach(host)
	animate_rides(0.)
	# Empty front seat is always available to the player.
	for key in ["Round","Tea","Flight","Orbit","Float","Crash","Disco","Wheel","Train","Sprint"]:
		for j in [1,3]:
			var seat=parts["Cab"+str(j) if key=="Wheel" else key+("Car" if key in ["Train","Sprint"] else "Seat")+str(j)]
			var guest=person(910+crew.size(),Vector2.ZERO)
			guest.reparent(seat,false)
			guest.position.y=-1.32 if key=="Wheel" else .32 if key in ["Train","Sprint"] else .18
			guest.sit()
			crew.append(guest)
	update_near()

func attach(host):
	tour=host
	at=Vector2(0,-121)
	yaw=0.
	pitch=0.
	remaining=0.
	guide=false
	choice=0
	riding=""
	player=tour.phone.main.life.trade.player()
	passport=player.get_or_add("dizzy",{"rides":[],"met":[],"shows":[]})
	label=Label.new()
	tour.add_child(label)
	label.position=Vector2(24,96)
	label.add_theme_font_size_override("font_size",18)
	label.add_theme_stylebox_override("normal",UITheme.box(Color("18233bf5"),Color("f1b654"),10,16))
	label.hide()
	music=AudioStreamPlayer.new()
	tour.add_child(music)
	music.stream=load("res://data/locations/Brass.ogg")
	music.volume_db=-13
	tour.camera.environment=tour.phone.main.editor.env.environment
	tour.camera.far=1500
	update_near()

func detach(host):
	tour=host
	riding=""
	music.stop()
	music=null
	label=null

func update_near():
	closest=[]
	var best=4.28
	for row in stations:
		var d=at.distance_to(location(row))
		if d<best:
			closest=row
			best=d

func can_walk(p):
	if absf(p.x)>136 or p.y< -126 or p.y>244:return false
	for r in plan.walls:
		if absf(p.x-r[0])<r[2]+.21 and absf(p.y-r[1])<r[3]+.21:return false
	return true

func save():
	tour.record("dizzy",passport)
func tell(text):
	note=text
	remaining=4.2

func use():
	if not closest:return
	var id=closest[0]
	var job=closest[4]
	match job:
		"ride":
			riding=id
			yaw=0.
			pitch=0.
			chase=false
			ride_time=0.
			remaining=0.
			if id=="Bolt":
				distance=0.
				velocity=0.
				flips=0
				inverted=false
		"meal","snack","drink":
			var price={"meal":11,"snack":6,"drink":4}[job]
			if player.cash<price:
				tell("You need $%d"%price)
				return
			Life.post(tour.phone.main.editor.world.city,player,-price,closest[1])
			player.needs.Hunger=minf(100,player.needs.Hunger+(42 if job=="meal" else 19))
			tell(closest[1]+"   •   Served for $%d"%price)
		"wc":
			player.needs.Hygiene=100.
			tell("Washed up   •   Hygiene restored")
		"mascot":
			if id not in passport.met:passport.met.append(id)
			cast[id].set_meta("greet",park_time+3.)
			tell("Autograph collected   •   "+closest[1])
		"show":
			if id not in passport.shows:passport.shows.append(id)
			player.needs.Social=minf(100,player.needs.Social+12)
			if not music.playing:music.play()
			tell("Front row at "+closest[1])
		"palace":
			tell("Passport   •   %d / 16 rides    %d / 2 autographs    %d / 2 shows"%[passport.rides.size(),passport.met.size(),passport.shows.size()])
	save()

func exit_ride(done):
	if done:
		if riding not in passport.rides:passport.rides.append(riding)
		player.needs.Mood=minf(100.,player.needs.Mood+13.)
		tell("Passport stamped   •   %d / 16 rides"%passport.rides.size())
		save()
	riding=""
	yaw=PI
	pitch=0.

func button(k,pressed):
	if not pressed:return
	if riding:
		if k==KEY_F:exit_ride(false)
		elif k in [KEY_Q,KEY_SPACE]:chase=not chase
		return
	if k==KEY_R or (guide and k==KEY_F):
		guide=not guide
		label.visible=guide
		return
	if guide:
		choice=posmod(choice+{KEY_DOWN:1,KEY_UP:-1,KEY_RIGHT:8,KEY_LEFT:-8}.get(k,0),stations.size())
		if k in [KEY_E,KEY_SPACE]:
			var row=stations[choice]
			at=location(row)
			if row[4] in ["show","mascot"]:at.y-=2.4
			if row[4]=="ride":at.y-=2.
			update_near()
			guide=false
			label.hide()
			yaw=0.
			pitch=.03
			remaining=0.
		return
	if k in [KEY_E,KEY_SPACE]:use()

func look(d):
	if guide:return
	yaw-=d.x
	pitch=clampf(pitch-d.y,-1.43,1.43)

func ride_view(key,obj,offset,angle=0.):
	if riding==key:camera_seat=obj.transform*Transform3D(Basis(Vector3.UP,angle),offset)

func coaster(dt):
	var end=lengths[-1]
	var lift=distance<190.
	var speed=13. if lift else sqrt(maxf(81.,180.+19.62*(92.-parts.Bolt.position.y)))
	if distance>end-97:speed=clampf((end-distance)*.65,6.,speed)
	velocity=move_toward(velocity,speed,dt*(12. if lift else 27.))
	distance+=velocity*dt
	if distance>=end:
		distance=0.
		velocity=0.
		laps+=1
		if riding=="Bolt":exit_ride(true)
	var i=clampi(lengths.bsearch(distance)-1,0,lengths.size()-2)
	var f=inverse_lerp(lengths[i],lengths[i+1],distance)
	parts.Bolt.transform=path[i].interpolate_with(path[i+1],f)
	var down=parts.Bolt.basis.y.y<0
	if down and not inverted:flips+=1
	inverted=down
	ride_view("Bolt",parts.Bolt,Vector3(0,1.82,-.72))

func animate_rides(dt):
	var t=park_time
	coaster(dt)
	for key in ["Tea","Round","Flight","Orbit","Float","Crash","Disco"]:
		var center=parts[key].position if key in ["Tea","Round","Flight","Orbit","Disco"] else Vector3(-99 if key=="Float" else 33,0,-215)
		var rate={"Round":.48,"Tea":.8,"Flight":.67,"Orbit":.91,"Disco":1.2,"Float":.35,"Crash":.56}[key]
		var spin=t*rate
		if parts.has(key):parts[key].rotation.y=spin
		if key=="Disco":
			parts.Disco.basis=Basis(Vector3.RIGHT,.48*sin(t))*Basis(Vector3.UP,spin)
			parts.Disco.position.y=6.+.6*sin(t)
		for j in 8:
			var n=parts[key+"Seat"+str(j)]
			var a=j*PI/4+spin
			var height=1.22
			if key=="Float":height=2.+(1.+sin(t*.49+j))*6.2
			if key=="Round":height+=.26*sin(2.14*t+j)
			if key=="Orbit":height+=.77+.82*sin(2.4*t+j)
			if key=="Flight":height+=1.4+1.34*sin(t+j)
			var radius=8. if key!="Crash" else 9.+3.8*sin(t*1.45+j)
			n.position=center+Vector3(cos(a)*radius,height,-sin(a)*radius)
			n.rotation.y=a+(t*1.24 if key=="Tea" else sin(j+t*1.45) if key=="Crash" else 0.)
			if key=="Float":
				var link=parts["BalloonArm"+str(j)]
				var diff=n.position-Vector3(-99,10,-215)
				link.transform=Transform3D(Basis(Quaternion(Vector3.DOWN,diff.normalized())).scaled_local(Vector3(1,diff.length(),1)),Vector3(-99,10,-215))
			if key=="Disco":
				var ang=j*PI/4
				n.transform=parts.Disco.transform*Transform3D(Basis(Vector3.UP,ang),Vector3(8*cos(ang),.4,-8*sin(ang)))
			if j==0:ride_view(key,n,Vector3(0,1.78,-.46 if key=="Round" else -.15))
	parts.Wheel.rotation.z=t*.24
	for j in 8:
		var angle=t*.24+j*PI/4
		var cab=parts["Cab"+str(j)]
		cab.position=parts.Wheel.position+Vector3(14*cos(angle),14*sin(angle),0)
		if j==0:ride_view("Wheel",cab,Vector3(0,.24,0),PI)
	parts.Galleon.rotation.z=1.16*sin(t*.94)
	ride_view("Galleon",parts.Galleon,Vector3(0,-11.13,0),PI*.5)
	var phase=fmod(t,12.)
	parts.Plunge.position.y=1.+28.*(smoothstep(0,7,phase)-smoothstep(8.5,10.25,phase))
	ride_view("Plunge",parts.Plunge,Vector3(0,2.01,3),PI)
	for j in 3:parts["Frog"+str(j)].position.y=1.+absf(sin(t*1.24+j*.71))*9.
	ride_view("Frog",parts.Frog1,Vector3(0,1.77,0),PI)
	for key in ["Sprint","Train"]:
		for j in 5:
			var angle=t*(.49 if key=="Train" else 1.15)-j*(.32 if key=="Train" else 1.2566)
			var car=parts[key+"Car"+str(j)]
			car.position=Vector3(99 if key=="Train" else -99,.26,-215)+Vector3(13*cos(angle),0,-13*sin(angle))
			car.rotation.y=angle
			if j==0:ride_view(key,car,Vector3(0,1.99,-.09))
	for j in 2:parts["Lever"+str(j)].rotation.x=-t
	parts.Carpet.position=Vector3(99,7.5+6*sin(t),-155+6*cos(t))
	parts.Tug.position=Vector3(-33+7*sin(t),2.72+1.55*sin(t)**2,-215)
	parts.Tug.rotation.z=.32*sin(t)
	parts.Tug.rotation.y=.53*cos(t)
	for key in ["Tug","Carpet"]:ride_view(key,parts[key],Vector3(0,1.8,0))


func people():
	var t=park_time
	for entry in queue:
		var a=entry[0]
		var lap=fposmod(t+entry[3]*3.4+entry[2]*8.,24.)
		var distance=1.13*(floor(lap/8.)+smoothstep(6.4,8.,fmod(lap,8.)))
		a.position=world(entry[1]+Vector2(-1.36,distance-3.76),.11)
		a.pose(t*7.,.78 if fmod(lap,8.)>6.4 else 0.)
	for j in crew.size():
		var a=crew[j]
		if a.position.distance_to(world(at))>66:continue
		a.pose(t+j,0.)
		if not a.seated and j%4==0:a.perform("wave",fmod(t*.41+j*.13,1.),0.)
	for j in crowd.size():
		var a=crowd[j]
		var leg=t*(1.4+.18*(j%4))+j*31.2
		var lane=(j%5-2)*.88
		if j%3==0:
			var line=[-66,0,66][int(j/3)%3]
			a.position=world(Vector2(line+lane,pingpong(leg,352.)-115),.083)
			a.rotation.y=PI if fmod(leg,704.)>352 else 0.
		else:
			var y=[-66,0,66,121,188,239][int(j/3)%6]
			a.position=world(Vector2(pingpong(leg,252.)-126,y+lane),.083)
			a.rotation.y=PI*.5 if fmod(leg,504.)>252 else -PI*.5
		if a.position.distance_to(world(at))<75:a.pose(leg*5,.87)
	for id in ["Pip","Moxie"]:
		var a=cast[id]
		var beat=t+(2. if id=="Pip" else 0.)
		a.pose(beat,0.)
		a.rotation.y=PI+.49*sin(beat)
		a.position.y=.1+.085*absf(sin(beat*2))
		a.perform("wave",fmod(beat*.67,1.),0.)
		if a.get_meta("greet",0.)>t:a.rotation.y=PI+sin(beat*4)*.22
	var juggler=cast.Juggle
	juggler.pose(t,0.)
	for j in 3:
		var u=fposmod(t*.87+j/3.,1.)
		var v=fmod(2*u,1.)
		parts["Ball"+str(j)].position=juggler.position+Vector3(lerpf(-.39,.39,v)*(1 if u<.5 else -1),1.15+5.1*v*(1.-v),.48)
	var drummer=cast.Drums
	drummer.pose(t,0.)
	parts.Drum.position=drummer.position+Vector3(0,.74,.51)
	for i in 2:
		juggler.arms[i].rotation.x=.41+.35*sin(t*16.4+i*PI)
		juggler.elbows[i].rotation.x=1.06
		var swing=.5+.5*sin(14*t+i*PI)
		drummer.arms[i].rotation.x=.53+.44*swing
		drummer.elbows[i].rotation.x=.5
		var stick=parts["Stick"+str(i)]
		stick.position=drummer.position+Vector3(.28*(1 if i else -1),1.3+swing*.14,.29)
		stick.rotation=Vector3(.65*swing,PI,0.)
	if music and music.playing and at.distance_to(Vector2(3,-13))>24:music.stop()

func guide_view():
	var row=stations[choice]
	var lines=["DIZZY WORLD     /     PARK GUIDE","%d rides stamped    •    %d autographs"%[passport.rides.size(),passport.met.size()],""]
	for j in range(-4,5):
		var item=stations[posmod(choice+j,stations.size())]
		lines.append(("▶  " if j==0 else "    ")+item[1]+"    %d m"%at.distance_to(location(item)))
	lines.append("\n↑ ↓ browse    •    ← → jump 8\nE / X travel    •    F / B back")
	label.text="\n".join(lines)
	var focus=world(location(row))
	tour.view(focus+Vector3(26,77,48),focus+Vector3(-13,0,-14))
	tour.hud("DIZZY WORLD     /     "+row[1],"Walk up to the attendant to ride. All rides are included.")

func step(dt,move):
	park_time+=dt
	remaining-=dt
	var city=tour.phone.main.editor
	tour.sun.rotation=city.sun.rotation
	tour.sun.light_energy=city.sun.light_energy
	tour.sun.light_color=city.sun.light_color
	animate_rides(dt)
	people()
	if guide:
		guide_view()
		return
	if riding:
		ride_time+=dt
		if riding!="Bolt" and ride_time>=({"Wheel":TAU/.24,"Plunge":12.,"Float":18.,"Train":TAU/.49}.get(riding,15.)):
			exit_ride(true)
	if riding:
		if chase:
			var eye=camera_seat*Vector3(0,2.3,5.1)
			tour.view(eye,camera_seat.origin+Vector3.UP*.21)
		else:
			tour.camera.transform=camera_seat*Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,pitch),Vector3.ZERO)
		var details="   •   %d km/h     %d m     %d inversions"%[roundi(velocity*3.6),roundi(camera_seat.origin.y),flips] if riding=="Bolt" else ""
		tour.hud(closest[1]+details,"LB / Q   Change view    •    F / B   Exit ride")
		return
	var delta=Vector2(move.x,-move.y).rotated(yaw)*dt*(9. if tour.down(KEY_SHIFT) else 4.1)
	for axis in 2:
		var next=at
		next[axis]+=delta[axis]
		if can_walk(next):at=next
	update_near()
	tour.camera.transform=Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,pitch),world(at,1.73))
	var zone=ZONES[4 if at.y>117 else 0 if absf(at.x)<12 else 1 if at.x<0 and at.y<0 else 2 if at.y<0 else 3]
	var prompt=zone+"    /    %d of 16 rides"%passport.rides.size()
	if closest:
		var verb={"wc":"Wash up","show":"Watch","snack":"Buy $6","meal":"Order $11","drink":"Buy $4","mascot":"Meet","ride":"Board","palace":"Passport"}
		prompt="E / X   "+verb[closest[4]]+"   •   "+closest[1]
	tour.hud("DIZZY WORLD    /    $%d    •    "%player.cash+(note if remaining>0 else prompt),"R / Y   Park guide    •    Shift / RB   Run")
