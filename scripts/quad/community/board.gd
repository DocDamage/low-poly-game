extends RefCounted
# Fictional correspondence. Photo atlas order follows the supplied reference grid.
# Executive / department / boast / discovery / question
const CAST=[
["Peak Headset","Broadcast Security","Our morning brief is forty minutes of me pointing at a map. Roll the opening titles.","The evacuation film loops the same empty pier six times.","Count the boats"],
["Lorry Chisel","Workforce","I know a night shift when I see one. Why is the CEO listed as all twelve welders?","Every overtime check went to an embossed cardboard cutout.","Read the time cards"],
["Dug Callins","Retired Staff","Pull up a folding chair. This benefits waiting room has been waiting for benefits since Tuesday.","The pension hotline is a voicemail inside a second voicemail.","Call the number"],
["Dune Borough","Land Holdings","I ran the numbers on the prairie. Terrific growth potential if we charge the grass rent.","The survey puts the town square inside the chairman’s coat closet.","Overlay the deed"],
["Pearl Bondissue","Corporate Counsel","I have fourteen binders proving that there is absolutely nothing in these binders.","The missing appendix is printed on the backs of the tabs.","Turn the tabs over"],
["Ledger Bestcent","Treasury","Technically we are not broke. We are experiencing a magnificent shortage of decimals.","A nine-cent permit became nine million with one sticky key.","Audit the keypad"],
["Marcos Rubric","Foreign Franchises","I am also interim receptionist, ambassador to the vending machine and acting head of Wednesdays.","The same signature approved both sides of a deal with the next block.","Compare signatures"],
["Crystal Gnome","Gatekeeping","One more photo by the velvet rope. Make sure my badge is in focus this time.","The staff entrance leads straight into a souvenir shop.","Trace the exit"],
["J.D. Advance","Deputy Chairman","Nobody understands working families like a man who once wrote a whole book about a street he moved away from.","His hometown scholarship pays tuition at the company gift shop.","Follow the voucher"],
["Scotty Turnkey","Housing","Team, huddle up. A family in every luxury suite by halftime! One at a time, for six minutes.","The model apartment has wheels. They roll it between inspection sites.","Check the floor"],
["Kilowatt Right","Power","A blackout? I prefer an unexpected demonstration of the value of electricity.","The solar meter is wired to a desk lamp.","Check the meter"],
["Howdy Lucknick","Commerce","Put a toll on imports. Then invoice the ocean for bringing them here. That is two revenue streams.","The dock tariff applies every time the tide comes back in.","Read the tide table"],
["Brook Rolling","Agriculture","Back home we grew our own breakfasts. Here we are growing the price of eggs.","The organic seal is a potato stamp.","Inspect the carton"],
["Rob Fairway Junior","Wellness","Read the label. There are nineteen ingredients in this water, and one of them is a loyalty program.","The wellness subscription renews whenever somebody sneezes.","Read the fine print"],
["Lindy Main Event","Training","Tonight in the steel classroom, one textbook enters. No textbook leaves!","They sold the school desks as ringside seats.","Find the seat numbers"],
["Shawn Detour","Transport","Welcome back to Real Commutes. Nine strangers, one roundabout, zero exits. Stay tuned.","The bridge budget paid for a camera crew and a fog machine.","Check the credits"],
["Tully Gabardine","Intelligence","I have assessed the minutes. The meeting was classified before it happened. Even the clock signed an NDA.","The unredacted memo is still in the copier tray.","Retrieve the original"],
["Donny Gilt","Chairman","Nobody builds a better public square. People come up to me, tears in their eyes, asking why it costs twelve dollars to cross it. I say, that’s a very popular square.","The whole city is collateral for a gold-plated parking validation machine.","Read the guarantee"]]
const ACTS=[
 ["The price of admission","42",[8,12],"A receipt for a nine-cent public access fee falls out of your lunch bag."],
 ["A very private public park","31",[3,9],"A tenant remembers the day the town square got its own landlord."],
 ["Weather or not","10",[0,15],"The station aired a perfect rush hour during a bridge closure."],
 ["The ghost shift","28",[1,2],"A retired fitter has been clocking in for three years after his retirement."],
 ["The tariff tide","24",[5,11,10],"The bank charges a handling fee for handling its handling fee."],
 ["The Department of Yesterday","0",[13,14],"A school yearbook lists an entire graduating class of vending machines."],
 ["All the acting presidents","26",[6,7,16],"A discarded rehearsal tape shows who really runs the board."],
 ["The art of the receipt","29",[4,17],"A hotel ballroom, a midnight vote and eighteen signatures. Make them count."]]
const LOOKS=[
 [3,"473029","edb894",1,3,0,0],[20,"2b1717","d2977d",4,2,2,0],[7,"57453e","d58b69",1,0,0,0],
 [9,"332522","cf886f",2,0,0,0],[19,"eac395","f5b993",4,1,0,0],[22,"b3a398","dda68a",2,2,3,0],
 [0,"241b21","d59277",1,1,0,0],[19,"331c17","d99172",4,0,0,0],[7,"553d34","edb291",1,2,0,1],
 [17,"291c15","80452e",0,1,2,0],[16,"ddcdb7","cd866e",2,1,0,0],[16,"48362b","bc7858",0,1,0,1],
 [19,"3c211d","f5b99b",3,0,0,0],[3,"a6917c","ad664b",1,1,0,0],[1,"e5c591","dfa07e",4,2,0,0],
 [7,"38271f","de9274",1,0,0,0],[24,"2b2023","b16b50",2,0,0,0],[0,"efc279","e49458",3,3,0,0]]
const CROPS=[[0,0,45,81],[46,0,67,81],[114,0,46,81],[161,0,91,81],[253,0,67,81],[321,0,49,81],[8,83,68,79],[77,83,69,79],[147,83,65,79],[213,83,68,79],[282,83,65,79],[0,164,48,81],[49,164,66,81],[116,164,66,81],[183,164,68,81],[252,164,67,81],[320,164,50,81],[31,0,180,198]]

static func state(p):
	return p.tale.state().get_or_add("gold_receipt",{"act":0,"file":0,"leads":[],"choices":[],"started":false,"ending":""})

static func look(i):
	var a=LOOKS[i]
	return {"style":a[0],"Hair":a[1],"Skin":a[2],"Jaw":a[3],"Mouth":a[4],"Specs":a[5],"beard":a[6]>0,"Whiskers":a[1],"Shirt":7,"Outer":2,"OuterColor":"203657" if i!=4 else "cf5262","Trim":"e14741" if i%3==0 else "5684b7","Coat":"f4e7d2","Brow":5 if i in [0,8,17] else 2,"Gaze":3 if i in [0,6,17] else 1,"face_width":1.11 if i in [8,17] else .95,"head_scale":1.21,"nose_size":1.16 if i in [3,17] else 1.}

static func host(cam):
	if not cam.main.hud.phone.tale.active():return
	var p=cam.main.hud.phone
	var d=state(p)
	if not d.started or d.act>=8 or d.act>p.tale.state().chapter:return
	var stage=ACTS[int(d.act)]
	if cam.room_uid!="high_"+stage[1]:return
	var group=Node3D.new()
	group.name="GiltBoard"
	cam.room.add_child(group)
	for j in stage[2].size():
		var i=stage[2][j]
		var actor=cam.main.life._person(980+i,false,look(i))
		group.add_child(actor)
		actor.position=Vector3((j-1)*1.45,0,2.72)
		actor.rotation.y=PI
		actor.set_meta("exec",i)
		actor.pose(.2,0.)

static func dossier(p,i):
	var file="res://data/locations/Parody"+("Chair" if i==17 else "Board")+".png"
	if ResourceLoader.exists(file):
		var portrait=TextureRect.new()
		var atlas=AtlasTexture.new()
		atlas.atlas=load(file)
		var c=CROPS[i]
		atlas.region=Rect2(c[0],c[1],c[2],c[3])
		portrait.texture=atlas
		portrait.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		portrait.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		portrait.custom_minimum_size=Vector2(0,98)
		p.rows.add_child(portrait)
	var a=CAST[i]
	p.note(a[0]+"   /   "+a[1],true)
	p.note("“"+a[2]+"”")

static func page(p):
	if not p.tale.active():return
	var d=state(p)
	p.note("GILT INTERNATIONAL   /   The Golden Receipt",true)
	p.note("Optional corporate satire • Fictional names, quotations and events.")
	if not d.started:
		dossier(p,17)
		p.action("Investigate the access fee",begin.bind(p))
		return
	if d.act>=8:
		p.note(d.ending,true)
	elif d.act>p.tale.state().chapter:
		p.note("Next lead in chapter "+str(int(d.act)+1))
	else:
		var a=ACTS[int(d.act)]
		var uid="high_"+a[1]
		var o=p.hud.ed.world.get_object(uid)
		p.note("%d / 8   %s"%[d.act+1,a[0]],true)
		p.note(a[3])
		if not o or not o.visible:p.note("Site temporarily unavailable.")
		elif p.cam.room_uid!=uid or not p.cam.room or (p.cam.wings and p.cam.wings.wing!=""):
			p.action("Investigate • "+p.main.life.title(o),p.navigate.bind(uid))
		elif d.file<a[2].size():
			var i=a[2][int(d.file)]
			dossier(p,i)
			p.action(CAST[i][4],collect.bind(p,i))
		elif d.act<7:
			p.action("Send evidence to the paper",decide.bind(p,0))
			p.action("Protect the source • seal the file",decide.bind(p,1))
		else:
			p.action("Broadcast the hearing",decide.bind(p,0))
			p.action("Transfer the square to the residents",decide.bind(p,1))
	p.note("Evidence    /    %d of 18"%d.leads.size(),true)
	for i in d.leads:
		p.note(CAST[int(i)][0]+" • "+CAST[int(i)][3])

static func begin(p):
	state(p).started=true
	save(p)
static func collect(p,i):
	var d=state(p)
	if d.act>=8 or d.act>p.tale.state().chapter:return
	var a=ACTS[int(d.act)]
	if p.cam.room_uid!="high_"+a[1] or d.file>=a[2].size() or a[2][int(d.file)]!=i:return
	d.leads.append(i)
	d.file+=1
	save(p)
static func decide(p,index):
	var d=state(p)
	if d.act>=8 or d.act>p.tale.state().chapter or d.file<ACTS[int(d.act)][2].size():return
	d.choices.append(index)
	d.act+=1
	d.file=0
	if d.act==8:
		var public_files=d.choices.count(0)
		d.ending=("The hearing airs. Donny tries to charge the jury admission." if index==0 else "The town buys back its square for nine cents. Donny keeps the receipt.")+(" The presses run a special edition." if public_files>=4 else "Every whistleblower keeps their anonymity.")
		p.main.life.trade.log_event(d.ending)
	else:p.main.life.trade.log_event("Gilt inquiry • "+("A new leak hits the front page" if index==0 else "Source protected"))
	save(p)
static func save(p):
	p.tale.dirty()
	p.hud.ed.history.mark_dirty()
	p.open("Golden Receipt")
