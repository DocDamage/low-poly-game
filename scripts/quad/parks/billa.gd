extends Node3D
## Blender coordinates in the plan are east/north. Godot's north is -Z.
const Life=preload("res://scripts/world/citizen_life.gd")
var tour
var plan
var player
var book
var at=Vector2(0,-20)
var yaw=0.
var pitch=-.09
var eye=2.92
var kayak
var afloat=false
var directory=false
var selection=0
var stops=[]
var label
var nearby=[]
var message=""
var remaining=0.
var staff=[]
var guests=[]
var grid={}
var overview=0.
var swimming=false
var depth
var session=""
var clock=0.
var attendant
var client
var rhythm=0
var next_beat=0.
var race=-1
var race_time=0.
const SERVICES={
	"sauna":["Cedar sauna",14,"Hygiene",.33],
	"massage":["Hot oil massage",32,"Energy",.75],
	"plunge":["Cold plunge",8,"Energy",.16],
	"yoga":["Guided breathing",12,"Mood",.5]
}

func setup(host,_n,_goal):
	tour=host
	var island=load("res://data/locations/Billa.glb").instantiate()
	add_child(island)
	if tour.shared:
		for key in ["Pacific","LagoonShelf","MountOverdraft"]:island.find_child(key,true,false).hide()
	var shelf=island.find_child("LagoonShelf",true,false)
	depth=shelf.mesh.surface_get_material(0).duplicate()
	depth.vertex_color_use_as_albedo=true
	depth.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	shelf.material_override=depth
	kayak=island.find_child("Canoe",true,false)
	plan=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Billa.json"))
	player=tour.phone.main.life.trade.player()
	attendant=tour.person(401,{"outfit":1,"Coat":"eee4cb"})
	attendant.position=Vector3(-108.,1.3,32.)
	attendant.rotation.y=PI/2
	client=tour.person(37,player)
	client.set_process(false)
	client.hide()
	book=player.get_or_add("billa",{"reefs":[],"stay":-1,"suite":-1})
	for group in ["floor","solid"]:
		for rect in plan[group]:
			var center=Vector2(rect[0],rect[1])
			var radius=Vector2(rect[2],rect[3]).length()+.25
			var lo=cell(center-Vector2.ONE*radius)
			var hi=cell(center+Vector2.ONE*radius)
			for x in range(lo.x,hi.x+1):
				for y in range(lo.y,hi.y+1):
					grid.get_or_add(Vector2i(x,y),{"floor":[],"solid":[]})[group].append(rect)
	for item in plan.poi:
		stops.append(item)
	for i in plan.suites.size():
		var suite=plan.suites[i]
		stops.append([("Beach house " if i<10 else "Overwater suite ")+str(i+1),suite[0],suite[1],"suite",i])
	for i in plan.crew.size():
		var xy=plan.crew[i]
		var actor=tour.person(450+i,{"outfit":1,"Coat":"18878b"})
		actor.position=Vector3(xy[0],1.3,-xy[1])
		actor.rotation.y=PI
		staff.append(actor)
	for i in 28:
		var actor=tour.person(511+i)
		guests.append(actor)
	for row in plan.poi:
		if row[3] in ["launch","buoy","pool"]:continue
		var sign=Label3D.new()
		add_child(sign)
		sign.position=Vector3(row[1],4.92,-row[2]+2.98)
		sign.text=row[0].to_upper()
		sign.font_size=58
		sign.pixel_size=.006
		sign.outline_size=12
		sign.modulate=Color("fff4cb")
		sign.visibility_range_end=47
		sign.double_sided=true
	label=Label.new()
	tour.add_child(label)
	label.position=Vector2(25,90)
	label.add_theme_font_size_override("font_size",18)
	label.add_theme_stylebox_override("normal",UITheme.box(Color("092630ed"),Color("dfbc7d"),10,17))
	label.hide()
	tour.camera.far=1800.
	overview=4.
	update_nearby()

func cell(p):return Vector2i((p/12.).floor())
func hit(p,kind):
	for r in grid.get(cell(p),{}).get(kind,[]):
		var d=(p-Vector2(r[0],r[1])).rotated(-r[4]).abs()
		var margin=.18 if kind=="solid" else .04
		if d.x<=r[2]+margin and d.y<=r[3]+margin:return true
	return false

func level(p):
	if hit(p,"floor"):return 1.3
	if absf(p.x)<11.8 and absf(p.y+32)<10.3:return .14
	if absf(p.x)<183 and p.y>=-80 and p.y<=2:return .94
	return 0.

func position_of(row):return Vector2(row[1],row[2])
func update_nearby():
	nearby=[]
	var best=4.4
	for row in stops:
		var d=at.distance_to(position_of(row))
		if row[3]=="pool" and absf(at.x)<11.8 and absf(at.y+32)<10.3:d=0.
		if d<best:
			nearby=row
			best=d

func notify(s):
	message=s
	remaining=4.
	tour.record("billa",book)

func day():return int(tour.phone.main.editor.world.city.day)
func charge(amount,title):
	if player.cash<amount:
		notify("You need $%d for %s."%[amount,title])
		return false
	Life.post(tour.phone.main.editor.world.city,player,-amount,title)
	return true

func use():
	if afloat and (not nearby or nearby[3]!="buoy"):
		race=-1
		afloat=false
		at+=Vector2(0,-1.6).rotated(yaw)
		kayak.position=Vector3(146,.08,-7)
		kayak.rotation.y=0.
		notify("Kayak returned to the beach.")
		return
	if not nearby:return
	var job=nearby[3]
	match job:
		"sauna","massage","plunge","yoga":
			var service=SERVICES[job]
			if player.cash<service[1]:
				notify("You need $%d for this service"%service[1])
				return
			session=job
			clock=0.
			rhythm=0
			next_beat=1.5
			client.show()
			client.seated=false
			client.rotation=Vector3.ZERO
			client.pose(0,0)
			if job=="sauna":
				client.position=Vector3(-128.9,1.37,32)
				client.rotation.y=PI/2
				client.sit()
			elif job=="massage":
				client.position=Vector3(-109,2.48,32.89)
				client.rotation.x=-PI/2
			elif job=="plunge":
				client.position=Vector3(-86,1.02,31)
				client.rotation.y=PI
			else:client.position=Vector3(-63,1.36,32)
		"race":
			at=Vector2(146,7)
			yaw=0.
			afloat=true
			race=0
			race_time=0.
			remaining=0.
		"desk":
			if book.stay==day():notify("Your key opens "+stops[plan.poi.size()+int(book.suite)][0])
			else:notify("Pick any suite and check in inside. $45 includes the complimentary fee.")
		"suite":
			if book.stay!=day() or book.suite!=nearby[4]:
				if not charge(45,nearby[0]):return
				book.stay=day()
				book.suite=nearby[4]
				notify("Checked in • Use again to rest for two hours.")
			else:
				Life.advance(tour.phone.main,2.)
				tour.phone.cam.lighting()
				player.needs.Energy=minf(100.,player.needs.Energy+40.)
				notify("Rested two hours • Energy restored")
		"dinner","juice","spa":
			var price={"dinner":12,"juice":5,"spa":18}[job]
			if not charge(price,nearby[0]):return
			var key={"dinner":"Hunger","juice":"Mood","spa":"Hygiene"}[job]
			player.needs[key]=minf(100.,player.needs[key]+45.)
			notify(nearby[0]+" • $%d • %s restored"%[price,key])
		"reef":
			if book.reefs.size()<3:notify("Visit all three orange reef buoys by kayak or swim. %d / 3 surveyed."%book.reefs.size())
			elif not book.get("reward",false):
				book.reward=true
				Life.post(tour.phone.main.editor.world.city,player,65,"Billa Billa reef survey")
				notify("Reef survey accepted • $65 received")
			else:notify("Field survey complete • All three reefs logged")
		"buoy":
			if nearby[0] not in book.reefs:book.reefs.append(nearby[0])
			notify("Surveyed "+nearby[0]+" • %d / 3 • Report to Pearl Lab"%book.reefs.size())
		"launch","kayak":
			at=Vector2(146,7)
			afloat=true
			yaw=0.
			notify("Find three orange flags and survey each with E / X.")
		"chapel":
			tour.phone.main.editor.history.mark_dirty()
			var hour=tour.phone.cam.hour
			Life.advance(tour.phone.main,fposmod(18.-hour,24.))
			tour.phone.cam.lighting()
			notify("Sunset ceremony • 18:00")
		"dance":
			player.needs.Social=minf(100.,player.needs.Social+18.)
			notify("Met fellow guests • Social restored")
		"pool":
			player.needs.Mood=minf(100.,player.needs.Mood+12.)
			notify("Infinity pool • Mood restored")

func finish_service(completed):
	var s=SERVICES[session]
	if completed and charge(s[1],s[0]):
		player.needs[s[2]]=minf(100.,player.needs[s[2]]+28+rhythm*4)
		Life.advance(tour.phone.main,s[3])
		tour.phone.cam.lighting()
		book[session]=int(book.get(session,0))+1
		notify("%s   •   %d / 4 beats   •   %s restored"%[s[0],rhythm,s[2]])
	client.hide()
	attendant.position=Vector3(-108,1.3,32)
	attendant.rotation.y=PI/2
	attendant.pose(0,0)
	session=""

func wellness(dt):
	clock+=dt
	var phase=fmod(clock,3.)/3.
	var breath=.5-.5*cos(phase*TAU)
	client.pose(0,0)
	client.chest.rotation.x+=.045*breath
	var action=""
	match session:
		"sauna":
			tour.view(Vector3(-132.8,3.09,34.9),Vector3(-129.8,2.3,31.7))
			client.head.rotation.x=-.09-.12*breath
			action="Exhale"
		"massage":
			attendant.position.z=31.74+.36*sin(clock*1.64)
			attendant.chest.rotation.x=-.46-.17*breath
			for i in 2:
				attendant.arms[i].rotation.x=1.16+.16*sin(clock*4+i*PI)
				attendant.elbows[i].rotation.x=.41
			tour.view(Vector3(-111.46,3.86,34.4),Vector3(-108.75,2.58,32.1))
			action="Relax shoulders"
		"plunge":
			client.position.y=1.21-.18*breath
			tour.view(Vector3(-86,3.04,35.2),Vector3(-86,2.32,31.))
			action="Steady breathing"
		"yoga":
			for i in 2:
				client.arms[i].rotation.z=(-1 if i==0 else 1)*(.32+breath*2.44)
				client.elbows[i].rotation.x=.2
			client.chest.rotation.x=-.29*(1.-breath)
			tour.view(Vector3(-65.17,3.1,29.3),Vector3(-63,2.23,32.))
			action="Hold stretch"
	var prompt=action+"  •  X / E now" if absf(clock-next_beat)<.45 else "Breathe in" if phase<.5 else "Breathe out"
	if clock>next_beat+.45:next_beat+=3.
	tour.hud("%s    /    %s    •    %d / 4"%[SERVICES[session][0],prompt,rhythm],"%.1f s remaining   •   F / B cancel free of charge"%(12.-clock))
	if clock>=12.:finish_service(true)

func button(k,pressed):
	if not pressed:return
	overview=0.
	if session:
		if k==KEY_F:finish_service(false)
		elif k in [KEY_E,KEY_SPACE] and absf(clock-next_beat)<.45:
			rhythm+=1
			next_beat+=3.
		return
	if k==KEY_R or (directory and k==KEY_F):
		directory=not directory
		label.visible=directory
		return
	if directory:
		selection=posmod(selection+{KEY_UP:-1,KEY_DOWN:1,KEY_RIGHT:10,KEY_LEFT:-10}.get(k,0),stops.size())
		if k in [KEY_SPACE,KEY_E]:
			var row=stops[selection]
			if row[3]=="buoy":
				notify("Reach the flag by water • use Paddle & Pay for a kayak")
				directory=false
				label.hide()
				return
			if afloat:use_exit()
			at=position_of(row)
			yaw=plan.suites[row[4]][2] if row[3]=="suite" else 0.
			pitch=-.09
			eye=level(at)+1.62
			directory=false
			label.hide()
			update_nearby()
		return
	if k in [KEY_E,KEY_SPACE]:use()
	if k==KEY_F and afloat:use_exit()
	if k==KEY_Q:overview=6.

func use_exit():
	nearby=[]
	use()

func look(delta):
	if directory or session:return
	yaw-=delta.x
	pitch=clampf(pitch-delta.y,-1.44,1.39)

func show_map():
	var lines=["BILLA BILLA   /   ISLAND LAUNCH",""]
	for i in range(-3,5):
		var idx=posmod(selection+i,stops.size())
		var row=stops[idx]
		lines.append(("▶ " if i==0 else "    ")+row[0]+"    %d m"%at.distance_to(position_of(row)))
	lines.append("\n↑ ↓ choose   •   ← → skip 10\nE / X travel   •   F / B back")
	label.text="\n".join(lines)
	var point=position_of(stops[selection])
	tour.view(Vector3(point.x,87,41-point.y),Vector3(point.x,0,-point.y))
	tour.hud("FOUR SURCHARGES    /    "+stops[selection][0],"Reef flags require a kayak or a swim.")

func step(dt,move):
	var time=tour.elapsed
	var city=tour.phone.main.editor
	tour.camera.environment=city.env.environment
	tour.sun.rotation=city.sun.rotation
	tour.sun.light_color=city.sun.light_color
	tour.sun.light_energy=city.sun.light_energy*.81
	depth.albedo_color=Color("224466").lerp(Color.WHITE,clampf(city.sun.light_energy,0.,1.))
	for i in staff.size():
		staff[i].pose(time,0.)
		if fmod(time+i*2,7.)<1.:staff[i].perform("wave",fmod(time,1.),0.)
	for i in guests.size():
		var actor=guests[i]
		var t=time*(1.1+.13*(i%4))+i*34.
		var x=pingpong(t,328.)-164.
		actor.position=Vector3(x,.94,8.6+(i%3)*.83)
		actor.position.y=level(Vector2(x,-actor.position.z))
		actor.rotation.y=-PI/2 if fmod(t,656.)<328. else PI/2
		actor.pose(t*5,.85)
	if session:
		wellness(dt)
		return
	if directory:
		show_map()
		return
	if move.length()>.1:overview=0.
	if overview>0:
		overview-=dt
		tour.view(Vector3(109,191,163),Vector3(0,0,-53))
		tour.hud("FOUR SURCHARGES     /     BILLA BILLA","Move to land    •    Y / R island guide")
		return
	var delta=Vector2(move.x,-move.y).rotated(yaw)*dt*(10. if afloat else 3. if swimming else 8. if tour.down(KEY_SHIFT) else 3.8)
	for axis in 2:
		var next=at
		next[axis]+=delta[axis]
		if absf(next.x)>192 or next.y< -68 or next.y>238:continue
		if hit(next,"solid") or afloat and level(next)>0:continue
		at=next
	var ground=level(at)
	swimming=ground<.5 and not afloat
	var target=(1.06 if ground==.14 else ground)+(.42 if swimming else .91 if afloat else 1.62)
	eye=lerpf(eye,target,1-exp(-dt*11.))
	if afloat:
		kayak.position=Vector3(at.x,.08+.03*sin(time*3),-at.y)
		kayak.rotation.y=yaw+PI*.5
	tour.camera.transform=Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,pitch),Vector3(at.x,eye,-at.y))
	update_nearby()
	remaining-=dt
	var prompt="Swim" if swimming else "Explore the island"
	if afloat:prompt="F / B   Return kayak"
	if nearby:
		var price={"spa":"$18","juice":"$5","dinner":"$12","chapel":"Wait for sunset","suite":"Rest 2h" if nearby[3]=="suite" and book.stay==day() and book.suite==nearby[4] else "$45","buoy":"Survey"}.get(nearby[3],"")
		prompt="E / X   "+nearby[0]+"   "+price
	elif afloat:
		for row in plan.poi:
			if row[3]=="buoy" and row[0] not in book.reefs:
				var diff=position_of(row)-at
				var heading=diff.rotated(-yaw).angle()-PI/2
				prompt+="    •    "+row[0]+"   %d m   "%diff.length()+("Ahead" if absf(wrapf(heading,-PI,PI))<.2 else "Left" if wrapf(heading,-PI,PI)>0 else "Right")
				break
	if nearby and nearby[3] in SERVICES and not afloat:
		var treatment=SERVICES[nearby[3]]
		prompt="E / X   %s   •   $%d"%[treatment[0],treatment[1]]
	if race>=0:
		race_time+=dt
		var gate=plan.race[race]
		var vector=Vector2(gate[0],gate[1])-at
		var angle=wrapf(vector.rotated(-yaw).angle()-PI/2,-PI,PI)
		var direction="Ahead" if absf(angle)<.28 else "Left" if angle>0 else "Right"
		prompt="Sprint   •   Gate %d / 7   •   %s %d m   •   %.1f s   •   B / F quit"%[race+1,direction,vector.length(),race_time]
		if vector.length()<3.:
			race+=1
			if race==plan.race.size():
				race=-1
				book.best=minf(book.get("best",INF),race_time)
				notify("Sprint %.1f s   •   Best %.1f s"%[race_time,book.best])
	var minute=int(tour.phone.cam.hour*60.)
	tour.hud("FOUR SURCHARGES     /     %02d:%02d     •     $%d     /     "%[minute/60,minute%60,player.cash]+(message if remaining>0 else prompt),"Y / R   Island guide    •    LB / Q   Aerial view    •    RB / Shift   Run")
