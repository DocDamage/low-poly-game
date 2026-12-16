extends RefCounted
const Book=preload("res://scripts/story/avalon_book.gd")
var s
var phone
var p
var d
var cam
var b
func setup(owner):
	s=owner
	phone=s.phone
	cam=s.cam
func note(words,accent=false):phone.note(words,accent)
func button(words,action):return phone.action(words,action)
func app(tab):button(tab,phone.open.bind(tab))
func show(tab):
	p=s.player()
	d=s.state()
	b=s.beat()
	match tab:
		"Story":objectives()
		"Journal":
			note("FIELD NOTES   /   "+Book.TITLES[d.chapter],true)
			app("Casebook")
			var text=TextEdit.new()
			text.custom_minimum_size.y=96
			text.wrap_mode=TextEdit.LINE_WRAPPING_BOUNDARY
			text.placeholder_text="Write a personal note…"
			text.text=d.notes
			phone.rows.add_child(text)
			text.text_changed.connect(func():d.notes=text.text;s.dirty())
			for caption in d.photos:
				s.ui.plate_card(phone.rows)
				note(caption,true)
			for mystery in d.mysteries:note(Book.SECRETS[mystery],true)
			for clue in d.evidence:note(clue)
		"Casebook":
			note("CASEBOOK   /   %d of %d closed"%[d.get("reports",[]).size(),Book.Cases.FILES.size()],true)
			note("At the end of each three-part investigation, choose a volunteer endorsement or a paid commission.")
			if b.has("title"):note("OPEN   /   "+b.title+"   •   "+b.task,true)
			for report in d.get("reports",[]):
				note(report.title+"   /   "+report.who,true)
				note(report.choice+"\n"+report.line)
		"Cast":
			if d.get("visit","")!="":note(d.visit+" is waiting at your apartment.",true)
			for who in Book.PEOPLE:
				var at=Book.address(who,cam.hour)
				button("%s   •   %+d   /   %s"%[who,s.bond(who),at],person.bind(who))
		"Mysteries":
			note("FOUR THINGS THAT SHOULD NOT EXIST",true)
			for location in Book.SECRETS:
				if location in d.mysteries:note(Book.SECRETS[location])
				elif s.near(location):button("Investigate "+location,discover.bind(location))
				else:button("Search   /   "+location,track.bind(location))
			if d.mysteries.size()==4:note("Two sisters must trust you to join the years. Help June and Ruth before the last train.",true)
		"Archive":
			note("CIVIC LIBRARY    /    1928 INDEX",true)
			note("Search the morning edition for your profile name, "+p.get("name","Alex")+".")
			var field=LineEdit.new()
			phone.rows.add_child(field)
			field.placeholder_text=cam.pad.words("X use profile name") if cam.pad.active and cam.pad.modern else "Name in print"
			button("Search microfilm",func():
				if not s.near("Stacks") or s.beat().id!="verify":return phone.change("Visit the library.")
				if field.text.strip_edges().to_lower()!=p.get("name","Alex").strip_edges().to_lower():return phone.change("No match in this edition.")
				d.searched=true
				s.interact())
		"Build":
			var civic=b.id=="future"
			var bays=d.buildings if civic else d.bays
			var plans=["Housing","Workshop","Clinic","Library","Night market"] if civic else ["Marigold Café","Clock repair","Print seller","Bookbindery","Grocer"]
			note("Bay %d / 3   •   %s"%[bays.size()+1,b.place],true)
			note("Fit a frontage to the marked block. The third choice completes the street.")
			for plan in plans:
				if plan not in bays:button("Build   /   "+plan,place.bind(plan,civic))
			if bays.size():button("Undo last bay",func():s.undo_lot(civic);phone.open("Build"))
		"Election":
			if b.id=="poll":
				note("THE GREEN    /    %d endorsements"%d.votes,true)
				note("Four endorsements let you stand for mayor. Persuade a friend to campaign if you need one more.")
				for key in ["green","vale","mayor"]:
					var choice=button({"green":"Back the public trust","vale":"Support Vale Homes","mayor":"Run for mayor"}[key],ballot.bind(key))
					choice.disabled=key=="mayor" and d.votes<4
				if d.votes<4:
					for who in Book.PEOPLE:
						if s.bond(who)>=2 and who not in d.get("campaigners",[]):
							button("Ask "+who+" to campaign",endorse.bind(who))
			elif not d.end:note("The ballot opens at Council during The Last Train.",true)
		"Messages":
			if d.has("ring"):button("Answer   /   "+d.ring,answer_call)
			for msg in d.messages:note(msg)
		"Newspaper":
			for row in d.get("press",[]):
				if row.day==phone.edition:note(row.line,true)

func endorse(who):
	if s.beat().id!="poll" or who in d.get("campaigners",[]):return
	d.get_or_add("campaigners",[]).append(who)
	d.votes+=1
	s.dirty()
	phone.open("Election")

func objectives():
	if phone.expeditions.enabled():app("Expeditions")
	note("%02d    /    "%[d.chapter+1]+Book.TITLES[d.chapter],true)
	var minutes=int(d.get("play_seconds",0.)/60.)
	note("Story time   %dh %02dm   •   %d cases closed"%[minutes/60,minutes%60,d.get("reports",[]).size()])
	if s.side!="" or s.activities.target_place()!="":
		button("Track main story",func():s.side="";s.contact="";s.activities.cancel();phone.clear_navigation();phone.close())
	if b.has("title"):
		note("%s  /  %s   •   %d of %d"%[b.lead,b.title,b.step,b.steps],true)
		if b.options.size() and b.title==Book.Cases.last_title(b.lead):note("First option earns an endorsement. Second pays $150.")
	if d.end:
		note(p.ending)
		note("Free play   •   "+d.future.capitalize()+"   /   "+d.belong.capitalize(),true)
	else:
		note(b.task+"   •   "+b.place if b.place!="*" else b.task,true)
		note("Lead %d of %d    /    %s"%[d.index+1,s.chapter.size(),b.who])
		if s.zone!="":button("Return to the street",s.exit_zone)
		if s.wrong_era():note("Go to Union and press Q to return to the year of this lead.",true)
		if cam.mode=="":button("Return to street",walk)
		button("Investigate here   [Q]",s.interact)
		var dest=s.destination()
		if cam.mode!="" and dest.is_finite() and s.zone=="" and not s.near(b.place):
			button("Follow GPS on foot",walk)
		match b.id:
			"job":app("Jobs")
			"service":
				note("Orders %d / 3   •   Fresh fish %d / 2"%[d.orders,d.fish])
				note("Accept Restaurant in Jobs, visit Eddie’s and start work inside. Or cast with R and sell fresh catches via Jobs.")
				app("Jobs")
				if s.near("Eddie’s") and not cam.room:button("Enter Eddie’s",func():phone.close();cam.interior(s.hud.ed.world.get_object("pier_sushi")))
				if cam.room_uid=="pier_sushi" and p.get("on_duty",false):button("Serve table seven",serve)
			"case":
				note("Face the harbor at the wharf and cast with R. Or complete a seafood Delivery from the wharf to Eddie’s.")
				app("Jobs")
			"radio","bells","missing","ledger":
				note("The city overlaps from 07:00 to 07:45. Wait here to catch the next one.")
				button("Wait here until 07:00",s.wait_dawn)
			"taxi":note("Press Q at Cab rank to pick up Mrs Bell. Drive north to Bell Street, then brake.")
			"lease":
				if d.chapter==4:
					note("Buy Fern for $500 here or collect signatures at Record shop, Grocer and Exchange.")
					if s.near("Fern") and s.trade().book(Book.SHOP).get("owner","")!="player":button("Buy Fern   /   $500",buy)
					if not d.get("petition",false):button("Start tenants’ petition",func():d.petition=true;d.signed=[];s.dirty();phone.open("Story"))
					else:note("Signed   /   "+", ".join(d.signed))
			"poll":app("Election")
	if s.zone!="" and d.end:button("Return to street",s.exit_zone)
	if s.near("Union") and d.get("unlocked",false) and (not d.end or d.belong=="bridge"):
		button("Travel to "+("1928" if d.era==0 else "the present"),s.travel)
	if s.near("Bell Street") and s.past():button("Enter Bell Hotel",s.enter_zone.bind("hotel"))
	if d.get("rail",false) and s.near("Union"):button("Explore the tunnel",s.enter_zone.bind("tube"))
	if d.end and d.belong!="bridge" and d.era==1928:note("Your home is now in 1928.")
	for tab in ["Activities","Casebook","Journal","Cast","Mysteries"]:app(tab)
	button("Save Story",func():phone.change("Story saved." if s.save_slot() else s.last_error))
	if FileAccess.file_exists(s.CHECK):button("Restart chapter…",func():
		note("Replace current progress with this chapter’s checkpoint?",true)
		button("Confirm restart",s.reload_slot.bind(s.CHECK)))
	button("Replay opening",s.ui.opening.bind(true))
	if ResourceLoader.exists("res://data/story/opening/start_over.ogg"):
		button("Replay short cut   /   52 sec",s.ui.opening.bind(true,true))

func walk():
	var home=s.hud.ed.world.get_object(cam.room_uid)
	if cam.mode=="" or cam.room:
		if home:s.outside(Book.MAP.get(Book.ROOMS.find_key(home.uid),home.position+Vector3(0,0,10)))
		else:cam.enter("Walk")
	phone.clear_navigation()
	phone.close()

func track(location,person_name=""):
	s.activities.cancel()
	s.contact=person_name
	s.side=location
	walk()

func serve():
	if not p.get("on_duty",false) or cam.room_uid!="pier_sushi":return
	if s.trade().sale("pier_sushi","Ruth",false,0,{"cash":100}):phone.change("Order delivered.")
	else:phone.change("No stock. Sell Eddie a catch through Jobs.")

func buy():
	if not s.near("Fern") or p.cash<500:return phone.change("You need $500 at Fern.")
	var book=s.trade().book(Book.SHOP)
	if book.get("owner","")=="player":return
	s.Life.post(s.city(),p,-500,"Fern • purchase")
	book.owner="player"
	book.closed=false
	book.reserve=500+maxi(0,book.reserve)
	s.main.life.invalidate()
	s.dirty()
	s.interact()

func ballot(key):
	if b.id!="poll" or not s.near("Council"):return phone.change("Go to Council to file.")
	if key=="mayor" and d.votes<4:return
	d.ballot=key
	s.interact()

func place(plan,civic):
	if not s.near(b.place) or b.id not in ["build","future"]:return
	var list=d.buildings if civic else d.bays
	if list.size()>=3 or plan in list:return
	if not s.build_lot(plan,civic,list.size()):return phone.change("This lot is occupied.")
	list.append(plan)
	s.dirty()
	if list.size()==3:s.interact()
	else:phone.open("Build")

func discover(location):
	if not s.near(location) or location in d.mysteries:return
	d.mysteries.append(location)
	s.dirty()
	s.side=""
	s.contact=""
	phone.change(Book.SECRETS[location])

func person(who):
	phone.open("Person")
	button("‹ Cast",phone.open.bind("Cast"))
	var info=Book.PEOPLE[who]
	var place_now=Book.address(who,cam.hour)
	var home_visit=d.get("visit","")==who and cam.room_uid==p.Homes
	var here=s.near(place_now) or home_visit
	var stage=int(d.favor.get(who,0))
	var hour=7+Book.PEOPLE.keys().find(who)%4
	note(who+"   /   "+info[3],true)
	note("Home   "+info[0]+"\n%02d:00  "%hour+info[1]+"\n%02d:00  "%[hour+9]+info[2]+"   •   22:00 home")
	note("Trust %+d   /   "%s.bond(who)+("Partner" if d.get("romance","")==who else ("Friend" if s.bond(who)>=2 else "Neighbor")),true)
	note(info[7] if stage==2 else info[4])
	if here:button("Talk with "+who,speak.bind(who))
	else:button("GPS   /   "+place_now,track.bind(place_now,who))
	if stage==1:
		note(info[6],true)
		if s.near(info[5]):button("Complete favor",favor.bind(who))
		else:button("GPS   /   "+info[5],track.bind(info[5]))
	if d.get("romance","")==who:
		if s.near("Bandstand"):button("Meet for a date",date.bind(who))
		else:button("Meet at the bandstand",track.bind("Bandstand"))
	if s.bond(who)>=2:
		button("Invite over",func():d.visit=who;s.send(who,"I’ll meet you at your apartment.");s.dirty();phone.open("Apartment"))
		if here:
			button("Share dinner   /   2 hours",func():
				s.Life.advance(s.main,2.)
				p.needs.Hunger=100
				p.needs.Social=100
				d.erase("visit")
				s.dirty()
				phone.change("Dinner with "+who+"."))
			if s.bond(who)>=4 and who in Book.ROMANCE and not d.has("romance"):
				button("Ask out on a date",func():d.romance=who;s.send(who,"Yes. Tomorrow at the bandstand, just us.");s.dirty();person(who))

func speak(who):
	var stage=int(d.favor.get(who,0))
	var line=Book.PEOPLE[who][7 if stage==2 else 4]
	s.ui.dialogue(who,line,["I’ll help." if stage==0 else "Stay and listen","I have to go."],func(choice):
		if choice!=0:return
		if stage==0:
			d.favor[who]=1
			s.send(who,Book.PEOPLE[who][6]+"  /  "+Book.PEOPLE[who][5])
		var last=d.get_or_add("talked",{})
		if last.get(who,-1)!=s.city().day:
			last[who]=s.city().day
			s.adjust(who,1)
		s.dirty())

func favor(who):
	if not s.near(Book.PEOPLE[who][5]) or d.favor.get(who)!=1:return
	d.favor[who]=2
	s.side=""
	s.contact=""
	s.adjust(who,2)
	d.calls.append(who)
	s.send(who,Book.PEOPLE[who][7]+" Come to dinner?")
	s.dirty()
	person(who)

func answer_call():
	if not d.has("ring"):return
	var who=d.ring
	d.erase("ring")
	s.ready_for_calls=30.
	var message=Book.PEOPLE[who][7 if d.favor.get(who)==2 else 4]
	s.ui.dialogue(who,message,["Come over","Talk later"],func(choice):
		if choice==0:
			d.visit=who
			s.send(who,"See you at your apartment.")
		s.dirty())


func date(who):
	if d.get("romance","")!=who or not s.near("Bandstand"):return
	s.ui.dialogue(who,"We could watch the sunrise together. If we get two, all the better.",["Save me a dance","Walk by the river"],func(choice):
		s.Life.advance(s.main,1.5)
		s.adjust(who,1)
		p.needs.Mood=100
		p.needs.Social=100
		d.evidence.push_front(("A slow dance" if choice==0 else "A riverside walk")+" with "+who+" • Day "+str(int(s.city().day)+1))
		s.dirty())
