extends Node
## Optional activities share Story's tracker and save slot, but never advance
## a lead, pay a job wage or consume a chapter checkpoint.
const List=preload("res://scripts/leisure/catalog.gd")
const Session=preload("res://scripts/leisure/session.gd")
const Circuit=preload("res://scripts/story/activities_circuit.gd")
const Finder=preload("res://scripts/story/activities_camera.gd")
const Switchboard=preload("res://scripts/story/activities_switchboard.gd")
const Crane=preload("res://scripts/story/activities_crane.gd")
const TITLES={
	"lap":"Fairhaven Circuit",
	"camera":"Ruth’s Postcards",
	"switch":"Switchboard",
	"crane":"Wharf Crane"
}
const BRIEFS={
	"lap":"Cab rank   •   Drive one lap for $70. Beat 85 seconds for $100.",
	"camera":"Frame three landmarks for $45. Score 270 / 300 for $70.",
	"switch":"Signal box   •   Light the grid for $25. Match par for $35.",
	"crane":"Wharf   •   Land four loads for $20. Land seven for $35."
}
var s
var phone
var circuit=Circuit.new()
var finder=Finder.new()

func setup(tale):
	s=tale
	phone=s.phone
	process_priority=s.process_priority+1
	finder.setup(s.hud)

func run() -> Dictionary:
	return s.state().get("activities",{}).get("run",{})

func record(id:String) -> Dictionary:
	return s.state().get("activities",{}).get("records",{}).get(id,{})

func target_place() -> String:
	var current=run()
	if List.SITES.has(current.get("id","")):return List.SITES[current.id][1]
	match current.get("id",""):
		"lap":return circuit.next_place() if circuit.running(current) else "Cab rank"
		"camera":return Finder.ROLLS[int(current.roll)][int(current.step)]
		"switch":return "Signal box"
		"crane":return "Wharf"
	return ""

func goal() -> String:
	var current=run()
	if List.SITES.has(current.get("id","")):
		return List.title(current.id)+"   •   Q to play   /   P → Activities to travel"
	match current.get("id",""):
		"lap":
			if circuit.running(current):
				return "Drive through %s   •   %.2f s"%[("gate %d / 4"%(circuit.splits.size()+1)) if circuit.splits.size()<4 else "the finish",circuit.elapsed]
			return "Fairhaven Circuit   •   Q at the rank to start. Come on foot for a loaner."
		"camera":
			var hint="Approach on foot and aim at the building"
			if finder.visible:hint=finder.hint()
			return "Postcard %d / 3   •   %s"%[current.step+1,hint]
		"switch":return "Switchboard   •   Q to connect the lamps"
		"crane":return "Wharf Crane   •   Q to load the barge"
	return ""

func cancel():
	circuit.clear()
	finder.reset()
	if run().is_empty():return
	s.state().activities.erase("run")
	s.dirty()

func start(id:String):
	if not s.cam.shift.is_empty() or s.player().get("on_duty",false):
		return phone.change("Finish or cancel your current shift first.")
	if s.driving:return phone.change("Finish the train run first.")
	s.side=""
	s.contact=""
	phone.clear_navigation()
	var data={"id":id}
	match id:
		"camera":data.merge({"roll":int(record(id).get("plays",0))%Finder.ROLLS.size(),"step":0,"points":0})
		"switch":data.merge(Switchboard.deal())
		"crane":data.merge({"stack":[],"tried":0,"points":0,"phase":-PI*.5})
	s.state().get_or_add("activities",{}).run=data
	s.dirty()
	if List.SITES.has(id):phone.open("Activities")
	elif here() and id in ["crane","switch"]:phone.open("Activities")
	else:
		resume()
		s.notify(BRIEFS[id])

func resume():
	if s.zone!="":s.exit_zone()
	phone.apps.walk()

func here() -> bool:
	var place=target_place()
	return place!="" and not s.cam.room and s.zone=="" and s.near(place,11.)

func interact():
	var current=run()
	if not s.cam.shift.is_empty():return s.notify("Finish or cancel your driving shift first.")
	if circuit.running(current):return phone.open("Activities")
	if current.get("id")=="arcade" and s.cam.room and s.cam.room_kind=="Arcade":return launch()
	if not here():return phone.open("Activities")
	if List.SITES.has(current.get("id","")):return launch()
	match current.id:
		"lap":circuit.start(s,current)
		"camera":take_photo(current)
		_:phone.open("Activities")

func take_photo(current:Dictionary):
	if s.cam.mode!="Walk":return s.notify("Stop and press F to get out. Aim on foot.")
	var place=target_place()
	finder.aim(s,place,0.)
	if not finder.visible:return s.notify("The building is missing from this map.")
	if finder.focus<Finder.FOCUS_TIME:return s.notify(finder.hint())
	var prints=s.state().activities.get_or_add("prints",{})
	var score=finder.score()
	if score>=prints.get(place,{}).get("score",-1):
		prints[place]={"score":score,"day":s.city().day+1,"era":"1928" if s.past() else "Today","jpg":finder.capture()}
	finder.reset()
	current.points+=score
	current.step+=1
	if current.step==3:
		finish(current,current.points,70 if current.points>=270 else 45)
		return
	s.notify("%s   /   %d pts   •   Next stop   %s"%[place,score,target_place()])
	s.dirty()

func _process(delta:float):
	var current=run() if s.active() else {}
	if not circuit.run.is_empty():
		if not circuit.running(current):circuit.clear()
		elif circuit.tick(s,delta,record("lap").get("splits",[])):
			finish(current,circuit.elapsed,100 if circuit.elapsed<Circuit.BONUS else 70)
			return
	if current.get("id")=="camera" and not phone.visible and not phone.movie and s.cam.mode=="Walk" and here():
		finder.aim(s,target_place(),delta)
		if s.stage:s.stage.mark.hide()
	elif finder.visible:finder.reset()

func format_result(id:String, score:float) -> String:
	match id:
		"lap":return "%.2f s"%score
		"camera":return "%d / 300"%score
		"switch":return "%d over par"%score if score>0 else "Par"
		_:return "%d / 800"%score

func finish(current:Dictionary, score:float, prize:int):
	if not is_same(current,run()):return
	var id=current.id
	var logbook=s.state().activities.get_or_add("records",{}).get_or_add(id,{})
	var improved=not logbook.has("best") or (score<logbook.best if id in ["lap","switch"] else score>logbook.best)
	if improved:
		logbook.best=score
		if id=="lap":logbook.splits=circuit.splits.duplicate()
	logbook.plays=int(logbook.get("plays",0))+1
	# Pay the difference on a better finish, up to one full purse per city day.
	var day=s.city().day
	if logbook.get("day",-1)!=day:
		logbook.day=day
		logbook.paid=0
	var amount=maxi(0,prize-int(logbook.paid))
	if amount>0:
		logbook.paid+=amount
		s.Life.post(s.city(),s.player(),amount,TITLES[id])
	var msg=TITLES[id]+"    /    "+format_result(id,score)
	if improved:msg+="    •    New best"
	if amount:msg+="    •    +$%d"%amount
	elif prize>0:msg+="    •    Paid today"
	else:msg+="    •    Land four to earn cash"
	cancel()
	s.meridian.activity_result(id,score,prize)
	s.notify(msg)
	if phone.visible:phone.change(msg)

func show_page():
	var data=run()
	if data.is_empty():
		phone.note("Daily prizes   •   Replay for a higher payout or a new personal best.",true)
		phone.note("AVALON   /   SPORTS & ARCADE",true)
		for id in List.SITES:
			var best=record(id)
			phone.action(List.title(id)+("   •   %d pts"%best.best if best.has("best") else ""),start.bind(id))
		phone.note("AROUND TOWN",true)
		for id in TITLES:
			var stats=record(id)
			var label=TITLES[id]
			if stats.has("best"):label+="   /   Best "+format_result(id,stats.best)
			phone.action(label,start.bind(id))
			phone.note(BRIEFS[id])
		var prints=s.state().get("activities",{}).get("prints",{})
		if not prints.is_empty():Finder.album(phone,prints)
		return
	if List.SITES.has(data.id):
		var site=List.SITES[data.id]
		phone.note(site[0]+"  /  "+site[1],true)
		phone.note(site[2])
		phone.note("$%d per win, once per city day%s."%[site[3]," per cabinet" if data.id=="arcade" else ""])
		phone.action("Play now" if here() else "Travel and play",launch.bind(true))
		phone.action("Follow GPS   /   "+site[1],resume)
		leave_button()
		if data.id=="arcade":
			for key in List.GAMES:
				phone.note(List.title(key)+"    •    "+("Best %d"%record(key).best if record(key).has("best") else List.GAMES[key].TAG))
		return
	match data.id:
		"switch":
			if here():
				switch_page(data)
				leave_button()
				return
		"crane":
			if here():
				crane_page(data)
				leave_button()
				return
	phone.note(TITLES[data.id],true)
	phone.note(goal())
	phone.note(BRIEFS[data.id])
	if data.id=="camera":phone.note("   →   ".join(Finder.ROLLS[int(data.roll)])+"\nHold the dot in the ring, then press Q.")
	if data.id=="lap":phone.note("The clock pauses with the phone open. Leaving the car or reloading resets the lap.")
	phone.action("Resume   /   "+target_place(),resume)
	leave_button()

func leave_button():
	phone.action("Quit activity",func():cancel();phone.open("Activities"))

func status_label() -> Label:
	var status=Label.new()
	status.add_theme_color_override("font_color",Color("85f1ce"))
	phone.rows.add_child(status)
	return status

func switch_page(data:Dictionary):
	phone.note("Rotate clockwise to connect every lamp to the gold source.")
	var status=status_label()
	var board=Switchboard.new()
	phone.rows.add_child(board)
	board.setup(data,status)
	board.changed.connect(s.dirty)
	board.solved.connect(func():
		var extra=maxi(0,int(data.turns)-int(data.par))
		finish(data,extra,35 if extra==0 else 25))

func crane_page(data:Dictionary):
	phone.note("Release over the stack. Allow for drift.")
	var status=status_label()
	var crane=Crane.new()
	phone.rows.add_child(crane)
	var trigger=phone.action("Drop load   [Space]",crane.release)
	crane.setup(data,status,trigger)
	trigger.grab_focus()
	crane.changed.connect(s.dirty)
	crane.finished.connect(func():
		var count=data.stack.size()
		finish(data,data.points,35 if count>=7 else (20 if count>=4 else 0)))

func enter_arcade(cabinet=""):
	if phone.movie or s.cam.room_kind!="Arcade":return
	if not run().is_empty() and run().id!="arcade":
		s.notify("Quit your current activity in P → Activities first.")
		return
	if not s.cam.shift.is_empty() or s.player().get("on_duty",false):return
	s.state().get_or_add("activities",{}).run={"id":"arcade"}
	launch()
	if s.ui.session and List.GAMES.has(cabinet):s.ui.session.play(cabinet)

func launch(travel=false):
	var id=run().get("id","")
	if phone.movie or not List.SITES.has(id) or s.driving:return
	if not s.cam.shift.is_empty() or s.player().get("on_duty",false):
		return phone.change("Finish your shift before playing.")
	var inside=id=="arcade" and s.cam.room and s.cam.room_kind=="Arcade"
	if not inside and not here():
		if not travel:return phone.open("Activities")
		s.outside(s.Book.MAP[target_place()])
	if id=="arcade" and not inside:
		var venue=s.hud.ed.world.get_object("high_32")
		if venue: s.cam.interior(venue)
	elif s.cam.mode!="Walk":s.outside(s.Book.MAP[target_place()])
	var round_host=Session.new()
	s.hud.ed.add_child(round_host)
	round_host.open(s,id)
	s.dirty()

func post_score(id:String,score:int,won:bool) -> int:
	var data=s.state().get_or_add("activities",{})
	var stats=data.get_or_add("records",{}).get_or_add(id,{})
	stats.best=maxi(score,int(stats.get("best",0)))
	stats.plays=int(stats.get("plays",0))+1
	var amount=0
	if won:
		stats.wins=int(stats.get("wins",0))+1
		if stats.get("day",-1)!=s.city().day:
			stats.day=s.city().day
			amount=List.SITES["arcade" if List.GAMES.has(id) else id][3]
			s.Life.post(s.city(),s.player(),amount,List.title(id))
	s.dirty()
	return amount
