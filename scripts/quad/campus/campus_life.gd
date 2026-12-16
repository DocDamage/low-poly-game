extends RefCounted
const STANDS=[[ -4,197,"CLUB FAIR",0],[4,197,"RELAY",1],[-5,155,"DEBATE",2],[5,84,"ART CLUB",1],[-6,2,"GAMES",0],[5,-42,"SCIENCE",2]]
const SEATS=[[-6,189],[6,189],[-6,143],[6,143],[-6,77],[6,77],[-6,-9],[6,-9],[7,-112],[-7,-112]]
const NAMES=["Sam","Nell","Rafi","Kai","Dani","June","Bea","Tariq","Milo","Jules","Liv","Ada"]
const HINTS=["I owe the bell choir a rehearsal. Can you play their echo game?","I've got a lab practical today. Try balancing the sample.","The studio needs a colorist. I keep mixing up the inks.","Our dorm captain is looking for a challenger.","Lunch rush starts soon. Want to try the counter?","There's a debate on the Green. See if you can beat my score."]
var g
var visitors={}
var nearby=-1
var contact=""
var contact_id=-1
var booth=-1
var friend=-1
var day=0.
var relay=-1
var timer=0.
var record={}
var menu=""
var cursor=0
var points=0
var target=0
var value=0
var result=""
var sequence=[]
var clock=0.
var step_id=0
var queue=[]
var puzzle=""
var demo=-1
var relay_notice=""
var notice_time=0.
const TASKS=["Chapel","Laboratory","Studio","Dorm","Commons","Seminar"]
const WHERE=[5,15,18,3,10,8]
const EVENTS={"Chapel":"Bell choir","Laboratory":"Sample bench","Studio":"Print studio","Dorm":"Last match","Commons":"Lunch rush","Seminar":"College bowl","Library":"Archive desk"}
const QUIZ=[
	["How many bells are in Barkness Tower?",["42","54","72"],1],
	["Which building dates to 1750–52?",["Connect Four","The Whale","Barkness"],0],
	["When did Sterling Silver open?",["1901","1963","1930"],2],
	["Which building has marble panels?",["Blank Check","Phelps","The Whale"],0],
	["Which landmark is an ice rink?",["The tower","The Whale","Connect Four"],1],
	["Which discipline uses a spectroscope?",["Astronomy","Law","Poetry"],0]]
const MIDTERM=[
	["What does the prism separate light by?",["Temperature","Wavelength","Volume"],1],
	["What does a fossil reveal?",["Ancient environment","Wind tomorrow","Future sea level"],0],
	["What can a stellar spectrum identify?",["Travel time","Planet names","Chemical elements"],2],
	["What can affect which aquatic species thrive?",["Salinity","Compass north","Cloud names"],0],
	["What happens to steady flow through a narrower pipe?",["Stops","Speeds up","Slows down"],1],
	["What changes when you shorten a vibrating string?",["Pitch rises","Pitch falls","It turns silent"],0]]
var teacher=-1
const INKS=["Gold","Cyan","Red"]
const MIX=["Green","Orange","Violet"]
const FOOD=["Soup","Sandwich","Tea","Fruit"]

func setup(game):
	g=game
	record=g.tour.phone.main.life.trade.player().get("campus_passport",{}).duplicate(true)
	for i in STANDS.size():
		var row=STANDS[i]
		var stand=g.tour.part("Fair"+str(row[3]),Vector3(row[0],0,row[1]),g.campus)
		g.plaque(stand,row[2],Vector3(0,.55,.9),.0058)
	for seat in SEATS:g.tour.part("QuadBench",Vector3(seat[0],0,seat[1]),g.campus)
	for i in 142:
		var surname=["Cole","Gray","Hart","Jones","Kim","Liu","Patel","Stone","Vega","West","Yu","Zane"][i/12]
		add_visitor(i,NAMES[i%12]+" "+surname,730+i)

func add_visitor(id,title,model):
	var body=g.tour.person(model)
	body.hide()
	visitors[id]={"body":body,"title":title,"period":-1,"path":PackedVector2Array(),"step":0,"place":-1,"task":"","at":Vector3(0,0,214)}

func sync_residents():
	var city=g.tour.phone.main.life
	var present={}
	for a in city.routing.values():
		if a.activity!="Visiting Fail University" or a.destination!="avalon_Quad" or a.node.visible:continue
		var id=1000+a.index
		present[id]=true
		if not visitors.has(id):add_visitor(id,a.title,a.index)
	for id in visitors.keys():
		if id>=1000 and not present.has(id):
			visitors[id].body.queue_free()
			visitors.erase(id)

# Each club member rotates between the fair, a reading break, a public
# program and meals. The same actor crosses the threshold into the room.
func destination(id,period):
	var i=id%1000
	var minute=period*60%1440
	var home=[3,6,7,8,10,11,12,13][i%8]
	if id<1000 and (minute<390 or minute>=1320):return [home,"Sleep"]
	if (minute<480 or minute in [720,1080]) and i%3==0 and i>=6:
		return [[2,10,11,14][i%4],"Meal"]
	if i<6 and id<1000 and minute>=420 and minute<1080:return [-1,"host",i,0]
	var n=(i+period*17)%142
	if n<20 and id<1000:return [-1,"read",n/2,n%2]
	if n<44 and id<1000:return [-1,"chat",n%6,(n/6)%4]
	if id>=1000 and period%2==0:return [-1,"visit",[1,4,9,16,18,23][i%6],i%4]
	var site=[0,1,2,4,5,9,10,11,12,14,16,17,18,19,20,23][n%16]
	if n<82:return [-1,"visit",site,n/16]
	return [site,"Study" if site in [0,1,19] else "Workshop"]

func assign(v,id,period):
	var d=destination(id,period)
	var target=Vector3.ZERO
	if d[0]>=0:target=g.door(d[0])
	elif d[1]=="visit":target=g.door(d[2])+Vector3(2.2+d[3]*1.04,0,1.4)
	elif d[1]=="read":target=Vector3(SEATS[d[2]][0]+d[3]*1.38-.69,0,SEATS[d[2]][1])
	else:
		var stand=STANDS[d[2]]
		target=Vector3(stand[0],0,stand[1])
		if d[1]=="chat":target+=Vector3((d[3]-1.5)*1.1,0,1.65+.4*(d[3]%2))
	var a=v.body
	a.seated=false
	a.eating=false
	if v.step>=v.path.size():a.position=v.at
	v.path=PackedVector2Array()
	if (v.period>=0 and abs(period-v.period)==1 or id>=1000 and v.period<0) and target.distance_to(a.position)>1.:
		v.path=g.chart.route(g.chart.flat(a.position),g.chart.flat(target))
	v.at=target
	v.step=0
	v.period=period
	v.place=d[0]
	v.task=d[1]

func visit(v,id,dt,best):
	var period=floori(maxf(0.,g.school.total-(id%6)*2.)/60.)
	if v.period!=period:assign(v,id,period)
	var a=v.body
	var t=day+id*1.9
	var walking=v.step<v.path.size()
	if walking:
		var budget=dt*(1.55+id%5*.18)*g.tour.phone.main.management.speed
		while budget>0 and v.step<v.path.size():
			var point=v.path[v.step]
			var target=Vector3(point.x,0,point.y)
			var delta=target-a.position
			if delta.length()>.01:a.rotation.y=atan2(-delta.x,-delta.z)
			a.position=a.position.move_toward(target,budget)
			budget-=delta.length()
			if a.position.distance_to(target)<.01:v.step+=1
		a.visible=g.here<0
	elif v.place>=0:
		a.visible=g.here==v.place and g.floor_id==0 and v.task!="Sleep"
		if a.visible:
			a.position=Vector3((id%7-3)*1.75,0,5.4+float(id%2)*.82)
			a.rotation.y=0.
	else:
		a.visible=g.here<0
		a.position=v.at
		a.rotation.y=PI if v.task in ["host","read"] else 0.
		if v.task=="read" and not a.seated:a.sit(false)
	if not a.visible:return best
	var distance=a.position.distance_to(g.pos)
	if distance<.76:a.hide()
	if not a.visible or distance>58:return best
	if walking:
		a.pose(t*5.2,.83)
		return best
	if distance<best:
		best=distance
		nearby=id
	a.pose(0,0)
	if v.task=="read":
		a.chest.rotation.x=-.19+.04*sin(t)
		a.head.rotation.x=-.27
		for k in 2:
			a.arms[k].rotation.x=.72+sin(t*3+k)*.08
			a.elbows[k].rotation.x=.74+cos(t*4+k)*.21
	else:
		a.chest.rotation.y=.16*sin(t*1.4)
		a.arms[1].rotation.x=.3+.47*sin(t*2.)
		a.elbows[1].rotation.x=.84+.34*cos(t*2.)
		if v.task=="host" and fmod(t,7.)<2.:a.perform("wave",fmod(t,1.),0.)
	return best

func tick(dt):
	day+=dt
	notice_time=maxf(0.,notice_time-dt)
	if relay>=0:
		timer+=dt
		if timer>90:
			relay=-1
			notify("Time's up. Try again at the relay tent.")
	nearby=-1
	booth=-1
	var best=2.6
	if g.here<0:
		for i in STANDS.size():
			var r=STANDS[i]
			if g.pos.distance_to(Vector3(r[0],0,r[1]+1.42))<2.74:booth=i
	sync_residents()
	for id in visitors:best=visit(visitors[id],id,dt,best)

func notify(text):
	relay_notice=text
	notice_time=4.

func save():
	g.tour.record("campus_passport",record.duplicate(true))

func blocked(p):
	for r in STANDS:
		if absf(p.x-r[0])<2.1 and absf(p.z-r[1])<1.07:return true
	for r in SEATS:
		if absf(p.x-r[0])<1.68 and absf(p.z-r[1])<.57:return true
	return false

func status():
	if notice_time>0:return relay_notice
	if relay>=0:
		var r=STANDS[relay]
		var dest=Vector3(r[0],0,r[1]+1.4)
		return "Relay   •   "+r[2]+"   •   %d m   •   %.1f s remaining"%[g.pos.distance_to(dest),90.-timer]
	if booth>=0:return "E / X   "+STANDS[booth][2]
	if nearby>=0:return "E / X   Talk"
	return "Q / LB   Club guide    •    Y / R   Shuttle    •    RB / Shift   Run"

func booth_use():
	if relay>=0:
		if booth!=relay:
			notify("Next checkpoint   •   "+STANDS[relay][2])
			return
		relay+=1
		if relay==STANDS.size():
			relay=-1
			record.best=minf(timer,record.get("best",91.))
			save()
			notify("Relay complete   •   %.1f seconds"%timer)
		return
	match booth:
		0:menu="guide"
		1:
			relay=2
			timer=0.
			notify("Run north and check in at Debate, Art, Games and Science!")
		_:start(["Seminar","Studio","Dorm","Laboratory"][booth-2])

func talk():
	if not visitors.has(nearby):return
	contact=visitors[nearby].title
	contact_id=nearby
	friend=nearby%NAMES.size()
	menu="talk"

func start(kind):
	menu="play"
	puzzle=kind
	teacher=g.school.teaching() if kind in ["Laboratory","Seminar"] else -1
	cursor=0
	points=0
	step_id=0
	clock=0.
	result=""
	value=0
	target=8+(maxi(0,g.here)+g.floor_id)%9
	queue.clear()
	sequence.clear()
	for i in 5:sequence.append(randi_range(0,3))
	if kind=="Dorm":value=13
	if kind=="Commons":queue=sequence.duplicate()
	if kind=="Chapel":demo=0

func finish(won,detail):
	menu="result"
	result=detail
	if won:
		var stamps=record.get_or_add("clubs",[])
		if puzzle not in stamps:stamps.append(puzzle)
		record.sessions=int(record.get("sessions",0))+1
		if record.get("favor","")==puzzle:
			record.friends=int(record.get("friends",0))+1
			record.favor=""
			var who=int(record.get("requester",-1))
			var trade=g.tour.phone.main.life.trade
			var profile=trade.ledger.get("profiles",{}).get(str(who-1000),{})
			if who>=1000 and profile:
				profile.trust=int(profile.get("trust",0))+1
				trade.remember(profile,"Helped at Fail University")
			record.erase("requester")
			result+="    •    Favor completed"
		if teacher>=0 and g.school.teaching()==teacher:
			var file=record.get("application",{})
			if file.has("Adviser") and file.course==g.school.COURSES[teacher]:
				var credits=record.get_or_add("credits",[])
				var stamp="%s / %s / day %d"%[file.course,puzzle,g.school.day+1]
				if stamp not in credits:
					credits.append(stamp)
					result+="   •   Course credit earned"
		save()

func note(i):
	var sound=AudioStreamPlayer.new()
	g.add_child(sound)
	sound.bus="World effects"
	sound.stream=load("res://data/locations/QuadChime.ogg")
	sound.pitch_scale=[1.,1.25,1.5,2.][i]
	sound.finished.connect(sound.queue_free)
	sound.play()

func update_game(dt):
	clock+=dt
	if puzzle=="Commons" and clock>16:finish(false,"Lunch rush ended with %d orders left"%queue.size())
	if puzzle=="Chapel" and demo>=0 and clock>=.65:
		clock=0.
		if demo<sequence.size():note(sequence[demo])
		demo+=1
		if demo>sequence.size():demo=-1


func question():
	if step_id==0 and teacher>=0:return MIDTERM[teacher]
	return QUIZ[(maxi(0,g.here)+g.floor_id+step_id)%QUIZ.size()]

func options():
	match puzzle:
		"Laboratory":return ["+2 ml","+3 ml","−1 ml","Test"]
		"Studio":return INKS
		"Dorm":return ["Take 1","Take 2","Take 3"]
		"Commons":return FOOD
		"Seminar":return question()[1]
		"Chapel":return ["Do","Mi","Sol","High Do"]
	return []

func use(k):
	if k==KEY_F:
		menu=""
		return
	var dir={KEY_LEFT:-1,KEY_RIGHT:1,KEY_DOWN:1,KEY_UP:-1}.get(k,0)
	var ok=k in [KEY_SPACE,KEY_E]
	if menu=="guide":
		cursor=posmod(cursor+dir,7)
		if ok and relay<0:
			g.pos=g.door(WHERE[cursor]) if cursor<6 else Vector3(0,0,200)
			g.pitch=-.07
			g.yaw=0.
			menu=""
		return
	if not ok and menu!="play":return
	if menu=="talk":
		var job=TASKS[friend%6]
		if record.get("favor","") in ["",job]:
			record.favor=job
			record.requester=contact_id
			save()
			notify("Favor accepted   •   "+EVENTS[job]+"   •   Q / LB outside for directions")
		else:notify("Finish "+EVENTS[record.favor]+" first")
		menu=""
		return
	if menu=="result":
		menu=""
		return
	var choices=options()
	cursor=posmod(cursor+dir,choices.size())
	if not ok:return
	match puzzle:
		"Seminar":
			if cursor==question()[2]:points+=1
			step_id+=1
			cursor=0
			if step_id==3:finish(points>=2,"%d correct out of 3"%points)
		"Laboratory":
			if cursor==3:finish(value==target,"Sample measured %d ml   /   %d ml requested"%[value,target])
			else:value=clampi(value+[2,3,-1][cursor],0,25)
		"Studio":
			if cursor==target%3:finish(false,"That pigment changes the hue. Try again.")
			elif cursor not in queue:queue.append(cursor)
			if queue.size()==2:finish(true,"Print accepted for the student show")
		"Dorm":
			var count=mini(value,cursor+1)
			value-=count
			if value==0:finish(true,"You took the last match!");return
			var rival=mini(value,randi_range(1,3))
			value-=rival
			result="Opponent took "+str(rival)
			if value==0:finish(false,"Your roommate wins this round")
		"Commons":
			if cursor==queue[0]:queue.pop_front()
			else:clock+=2.
			if queue.is_empty():finish(clock<=16,"Five orders served in %.1f seconds"%clock)
		"Chapel":
			if demo>=0:return
			note(cursor)
			if cursor!=sequence[step_id]:finish(false,"Missed note "+str(step_id+1));return
			step_id+=1
			if step_id==sequence.size():finish(true,"All five bells in sequence!")

func display():
	var lines=[]
	if menu=="guide":
		lines=["CLUB FAIR    /    Campus passport    •    %d of 6 stamps"%record.get("clubs",[]).size(),""]
		for i in 6:
			var task=TASKS[i]
			lines.append((" ▶   " if cursor==i else "       ")+EVENTS[task]+"     /     "+g.MAP[WHERE[i]][0]+("    ★" if task in record.get("clubs",[]) else "")+("    • Favor" if record.get("favor","")==task else ""))
		lines.append((" ▶   " if cursor==6 else "       ")+"South Gate    /    Club fair and 90-second relay")
		lines.append("Best relay   %s     •     Favors completed   %d"%["%.1f s"%record.best if record.has("best") else "—",record.get("friends",0)])
	elif menu=="talk":
		lines=[contact+"    /    Student union","",HINTS[friend%6],"","Help out at "+EVENTS[TASKS[friend%6]]+"?"]
	elif menu=="result":
		lines=[EVENTS[puzzle],"",result,"","Club stamps    %d / 6"%record.get("clubs",[]).size()]
	else:
		var choices=options()
		lines=[EVENTS[puzzle].to_upper(),g.school.COURSES[teacher] if teacher>=0 else ""]
		match puzzle:
			"Seminar":lines.append("%d / 3     "%(step_id+1)+question()[0])
			"Laboratory":lines.append("Measure exactly %d ml, then test.     Current   %d ml"%[target,value])
			"Studio":
				lines.append("Choose two pigments to print "+["Violet","Orange","Green"][target%3]+".")
				if queue:lines.append("First ink    "+INKS[queue[0]])
			"Dorm":lines.append("Take the last match to win.   %d left   •   "%value+result)
			"Commons":
				lines.append("Serve in order     •     %.1f s remaining"%maxf(0,16.-clock))
				lines.append("   ›   ".join(queue.map(func(i):return FOOD[i])))
			"Chapel":
				lines.append("Listen, then repeat the five notes" if demo>=0 else "Your turn     •    "+str(step_id)+" / 5")
		lines.append("")
		for i in choices.size():
			lines.append(("  ♪   " if demo>0 and puzzle=="Chapel" and sequence[demo-1]==i else "  ▶   " if i==cursor else "       ")+choices[i])
	g.board.text="\n".join(lines)
	g.board.show()
	g.tour.hud("FAIL UNIVERSITY    /    Student union","D-pad / arrows select    •    A / E confirm    •    B / F close")
