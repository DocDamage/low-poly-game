extends RefCounted
const Campaign = preload("res://scripts/meridian/campaign.gd")
const Contacts=preload("res://scripts/meridian/contacts.gd")
const Endings=preload("res://scripts/meridian/endings.gd")
const Scenes = preload("res://scripts/meridian/scenes.gd")
const Progression = preload("res://scripts/meridian/progression.gd")
const Nightlife=preload("res://scripts/meridian/nightlife.gd")
const Book = preload("res://scripts/story/avalon_book.gd")
const Sites = preload("res://scripts/quad/sites.gd")
var story
var progression=Progression.new()
var contacts=Contacts.new()
var ledger_open=false
# Fictional inscriptions at already-staged 1928 facades. These are optional
# field notes, not mission evidence or new buildings.
const PERIOD_EPISODE=[
	["Print works","Ruth","The evening paper can print a correction without printing your name. First, find Otis's dispatch record at the depot."],
	["Depot","Otis","The timetable says the bag reached the pier. The ledger never does. Take the note to Ruth at the waterfront."],
	["Pier","Ruth","Both records agree on the delivery, but the clock does not. We can print the discrepancy with my signature or keep the names out of it."]
]
const PERIOD_NOTES={
	"Bell Street":"Bell Rooms • Residents' names are recorded on brass keys. The night clerk keeps the register by the desk.",
	"Old Town":"The Penny Post • The counter publishes local notices and accepts letters for the next morning's dispatch.",
	"Pier":"Customs • The waterfront ledger records arrivals, crates and crew signatures before the bell.",
	"Union":"Union Baggage • Departure boards and luggage tags identify the station, rather than a modern phone map.",
	"Print works":"Avalon Record • Compositors prepare the evening news by hand; errors are corrected in the next issue.",
	"Depot":"Express Mail • Post sacks travel with a signed route ledger and the conductor's schedule."
}

func setup(owner) -> void:
	story = owner
	progression.setup(self)
	contacts.setup(self)

func data() -> Dictionary:
	return Campaign.state(story.state())

func adopt() -> bool:
	return Campaign.adopt(story.state())

func main_story() -> bool:
	return story.active() and story.state().get("story_revision","")=="meridian"

func available() -> bool:
	return main_story() and story.state().get("intro",false)

func foreground() -> bool:
	return available() and story.state().get("meridian", {}).get("enabled", false)

func current() -> Dictionary:
	return Campaign.current(data())

func row() -> Array:
	var id: String=current().get("id", "")
	if id=="M08_O01" and not progression.has_expeditions():return ["Green","Lena","The expedition sites are not available in this city build. Review the certified archive copy of the wet postbag instead; this does not mark Dead Letters opened.",["Review archived postbag copy"],0,["POSTBAG"]]
	return Nightlife.scene(story.hud.ed.world,id,progression.later.scene(id,Scenes.row(id,progression.route(id))))

func subject() -> String:
	if contacts.active():return contacts.subject()
	var scene := row()
	return scene[1] if not scene.is_empty() else ""

func raw_place() -> String:
	var scene := row()
	return scene[0] if not scene.is_empty() else ""

func place() -> String:
	if contacts.active():return contacts.place()
	return progression.later.navigation_place(raw_place())

func target() -> Vector3:
	var loc := place()
	var site=Nightlife.venue(story.hud.ed.world,current().get("id","")) if not contacts.active() else null
	if site and loc==raw_place():return Nightlife.front(site,story.hud.ed.world)
	if loc in ["Harbor Park","Billa Billa","Tern Point","Stillwater Sanctuary"]:
		var gate: Vector2 = Sites.gate({"Harbor Park":"hoops","Billa Billa":"billa","Tern Point":"coast","Stillwater Sanctuary":"reserve"}[loc])
		return Vector3(gate.x, story.hud.ed.world.ground_y(gate), gate.y)
	if loc == "Regent Grand Hotel":
		var regent = story.hud.ed.world.get_object("avalon_Regent")
		if regent:
			# Exterior survey meeting at the verified landmark; use facade approach.
			var front: Vector3 = regent.position + regent.basis.z * (regent.size.z * regent.scale.z * .5 + 4.)
			front.y = story.hud.ed.world.ground_y(Vector2(front.x, front.z))
			return front
		return Book.MAP["Neon Mile"]
	if loc in ["Wintergreen Shore","West River Shore","East Shore","Lake Sterling Shore","West Rock","East Rock","Old Quarry"]:
		var key: String="Lake Wintergreen Shore" if loc=="Wintergreen Shore" else loc
		var coords: Array=story.city().get("expedition_sites",{}).get(key,[])
		if coords.size()>=2:
			var point=Vector2(float(coords[0]),float(coords[1])+(4.5 if loc in ["West Rock","East Rock","Old Quarry"] else 0.))
			return Vector3(point.x,story.hud.ed.world.ground_y(point),point.y)
		return Book.MAP[{"West Rock":"Westbrook","East Rock":"East Ridge","Old Quarry":"Ironworks","East Shore":"Beach"}.get(loc,"Lake")]
	return Book.MAP.get(loc, Vector3.INF)

func near() -> bool:
	var loc := place()
	var site=Nightlife.venue(story.hud.ed.world,current().get("id","")) if not contacts.active() else null
	if site and loc==raw_place():return story.cam.room!=null and story.cam.room_uid==site.uid and int(data().era)==0
	if story.cam.room:
		return story.cam.room_uid == Book.ROOMS.get(loc, "#")
	var at := target()
	var pos: Vector3 = story.cam.current
	return story.cam.mode in ["Walk", "Drive"] and at.is_finite() and Vector2(pos.x-at.x,pos.z-at.z).length() < 12. and absf(pos.y-at.y)<15. and (story.cam.mode!="Drive" or absf(story.cam.speed)<1.5)

func work_goal() -> String:
	if contacts.active():return "Visit "+(contacts.subject() if contacts.subject()!="" else "historical anchor")+" at "+contacts.place()
	match current().get("id", ""):
		"M02_O01":
			if data().work.has("job"):return "Accept the "+str(data().work.job)+" offer in Jobs."
		"M02_O02":
			return "Complete a paid "+str(data().work.get("job","shift"))+" shift using Jobs."
		"M05_O01":
			return "Serve 3 orders at Eddie's or sell 2 catches • %d orders / %d fish" % [data().work.get("orders",0),data().work.get("fish",0)]
	return progression.goal()

func heading() -> String:
	if contacts.active():return "NEW AVALON  /  "+("MYSTERIES" if contacts.subject()=="" else "CONTACTS")
	if current().is_empty():return "NEW AVALON  /  AFTERWORD"
	var n:=int(current().get("chapter",1))
	return "%02d  /  %s%s"%[n,Book.TITLES[n-1],"   ·   1928" if int(data().era)==1928 else ""]

func show() -> void:
	var phone = story.phone
	if not available():
		phone.note("The updated main story begins automatically after the opening. Older, progressed legacy saves retain compatibility.")
		return
	var d := data()
	phone.note(heading(),true)
	if contacts.active():
		phone.note("Tracked optional visit • "+place())
		phone.action("Follow tracked visit",phone.close)
		if near():phone.action("Interact here",interact)
		phone.action("Return to main objective",contacts.clear)
		return
	if int(d.era)==0:
		phone.action("Cast • friendships and relationships",phone.open.bind("Cast"))
		phone.action("Historical anchors",phone.open.bind("Mysteries"))
	if int(d.era)==1928:show_period_notes()
	var objective := current()
	phone.note("%d / %d objectives completed" % [d.completed.size(),Campaign.objectives().size()])
	if objective.is_empty():
		phone.note("Main story complete. Your city, relationships and decisions continue into the afterword.",true)
		show_afterword()
	else:
		phone.note(objective.title,true)
		phone.note(objective.task)
		phone.note("Meet "+subject()+" • "+place() if raw_place()==place() else "Approach "+place()+" to reach "+raw_place())
		if not work_goal().is_empty():
			phone.note(work_goal())
			if int(objective.chapter)==1:phone.action("Open real Jobs",phone.open.bind("Jobs"))
			if objective.id in ["M02_O01","M02_O02"] and story.cam.shift.is_empty() and not story.player().get("on_duty",false) and not story.player().has("order"):
				phone.note("If a route or business is unavailable, rebook a different paid shift.")
				for job in ["Taxi","Delivery","Retail","Restaurant"]:
					if job!=data().work.get("job",""):phone.action("Rebook • "+job,rebook.bind(job))
			if objective.id == "M05_O01":
				phone.action("Visit Eddie's",visit_eddie)
		progression.show()
		phone.note(objective.recovery)
		phone.action("Follow marked objective",phone.close)
		if near():phone.action("Investigate / speak",interact)
	if objective.is_empty():progression.show()
	phone.note("Affiliation: "+str(d.affiliation if d.affiliation!="" else "Undecided"))
	for route in d.routes:phone.note(route+" • "+str(d.routes[route]))
	phone.action("Hide case records" if ledger_open else "Open case records (%d)"%d.evidence.size(),toggle_ledger)
	if ledger_open:
		for who in d.bonds:phone.note("Relationship • %s: %d"%[who,d.bonds[who]])
		for proof in d.evidence:
			var record: Dictionary=d.evidence[proof]
			phone.note("Evidence • "+str(proof)+" • "+str(d.provenance.get(record.objective,"chapter_one")))
	

func rebook(job: String) -> void:
	if not foreground() or current().get("id","") not in ["M02_O01","M02_O02"] or not story.cam.shift.is_empty() or story.player().get("on_duty",false) or story.player().has("order"):return
	if Campaign.paid(data(),story.player()):
		tick()
		story.phone.open("Story")
		return
	Campaign.start_work(data(),story.player(),job)
	story.player().offer=job
	story.dirty()
	story.phone.open("Jobs")

func visit_eddie() -> void:
	story.phone.close()
	story.hud.neighborhood.visit("pier_sushi")

func minute() -> int:
	return int(story.city().get("day",0))*1440+int(story.cam.hour*60)

func tick() -> void:
	if not foreground() or story.phone.movie or contacts.active(): return
	var d := data()
	var id: String = current().get("id","")
	if id=="M02_O01" and d.work.has("job") and story.player().get("career","")==d.work.job and not story.player().has("offer"):
		finish(id,"Accepted "+str(d.work.job)+" employment",0)
	elif id=="M02_O02" and Campaign.paid(d,story.player()):
		finish(id,"paid shift • "+str(d.work.job),0)
	elif id=="M05_O01" and Campaign.served(d,story.player()):
		finish(id,"verified restaurant work",0)
	elif int(current().get("chapter",0))>=2:progression.tick()

func event(id: String) -> void:
	if not foreground():return
	if progression.later.event(id):return
	if Campaign.record_activity(data(),id):story.dirty()

func activity_result(id: String, score: float, prize: int) -> void:
	progression.activity_result(id,score,prize)

func interact() -> void:
	if not foreground() or story.phone.movie or story.phone.trip or story.cam.activity:return
	if contacts.interact():return
	var objective := current()
	if objective.is_empty() and story.zone=="tube":
		progression.exit_concourse()
		return
	if objective.is_empty() or not near():
		story.phone.open("Story")
		return
	var scene := row()
	if scene.is_empty():return
	if objective.id in ["M02_O02","M05_O01"]:
		story.phone.open("Story")
		return
	if progression.later.approach():return
	if progression.intercept():return
	var words: String = scene[2]
	var options: Array = scene[3]
	if objective.id=="M01_O01":
		match int(data().inspection):
			0:
				story.ui.dialogue("June","The brass key fits the lock on your apartment. The number on the tag matches the door. Check the key before anything else.",["Inspect the brass key"],inspect.bind(0))
				return
			1:
				story.ui.dialogue("June","The rent receipt lists your chosen name and an ordinary present-day address. The signature is yours.",["Inspect the rental receipt"],inspect.bind(1))
				return
			_:
				story.ui.dialogue(scene[1],words,options,answer.bind(objective.id),true)
				return
	var framing="historical" if int(data().era)==1928 else ("decision" if options.size()>1 else "reveal")
	story.ui.dialogue(scene[1],words,options,answer.bind(objective.id),false,framing)

func inspect(index: int, expected: int) -> void:
	if not foreground() or current().get("id","")!="M01_O01" or int(data().inspection)!=expected or index!=0:return
	data().inspection=expected+1
	story.dirty()
	story.notify("Clue examined • %d / 3"%(expected+1))

func answer(index: int, expected: String) -> void:
	if not foreground() or contacts.active() or current().get("id","")!=expected:return
	var scene := row()
	if expected=="M01_O01" and int(data().inspection)<2:return
	if index<0 or index>=scene[3].size():return
	if int(scene[4])>=0 and index!=int(scene[4]):
		story.notify("Recheck the evidence. You can try again without losing progress.")
		return
	var d := data()
	if expected=="M02_O01":
		var job: String = scene[3][index]
		Campaign.start_work(d,story.player(),job)
		# Same career/offer state as the existing Jobs app, no cash or rank granted.
		story.player().offer=job
		story.dirty()
		story.phone.open("Jobs")
		return
	if progression.answer(expected,index,str(scene[3][index])):return
	if expected=="M05_O03":
		d.affiliation=["law","street","independent"][index]
		d.routes.R1=d.affiliation
		Endings.state(d).mercer_active=d.affiliation=="street"
		story.city().get_or_add("meridian_city",{}).affiliation=d.affiliation
	finish(expected,str(scene[3][index]),index)

func finish(expected: String, choice: String, index: int, source: String="authored_comparison") -> void:
	if current().get("id","")!=expected:return
	var old_chapter: int=int(current().get("chapter",1))
	var scene := row()
	if scene.is_empty():return
	var delta := 1
	if expected=="M01_O03" and index==1:delta=0
	if not Campaign.complete(data(),expected,choice,scene[5],scene[1],delta,minute()):return
	progression.record(expected,index,source)
	progression.prepare()
	if current().get("id","")=="M05_O01":
		Campaign.start_work(data(),story.player(),"Restaurant")
	story.sync_meridian_chapter()
	story.notify("Story • "+expected+" complete")
	story.dirty(true)
	if current().is_empty():
		story.ui.title("NEW AVALON   /   THE AFTERWORD")
	elif int(current().chapter)!=old_chapter:
		story.ui.title(heading())
	elif current().id.ends_with("_O01"):
		story.ui.title(current().title.split(" (")[0])

func show_afterword() -> void:
	var e:=Endings.state(data())
	if e.commit.is_empty():return
	var phone=story.phone
	phone.note(Endings.LABELS[e.commit.civic]+" • "+Endings.LABELS[e.commit.personal],true)
	phone.note(Endings.EPILOGUES[e.commit.personal])
	if e.commit.personal=="past":
		phone.note("1928 historical corridor • modern city occupations remain outside this period epilogue.")
		return
	if e.commit.personal=="bridge" and near_union():
		phone.action("Visit the supervised historical corridor" if int(data().era)==0 else "Return to present-day Union",bridge_trip)
	if int(data().era)==1928:return
	phone.action("Continuing story • ending-specific episode",phone.open.bind("Continuing story"))
	phone.action("Afterword • ongoing assignments",phone.open.bind("Afterword"))
	phone.action("Continue city occupations and contacts",phone.open.bind("Career contacts"))
	phone.action("Recovery and civic follow-up",phone.open.bind("Recovery"))
	phone.action("Destinations and recurring activities",phone.open.bind("Destination calendar"))
	phone.action("City Pulse",phone.open.bind("City pulse"))

func near_union() -> bool:
	return story.zone=="" and story.cam.mode=="Walk" and story.cam.current.distance_to(Book.MAP.Union)<12.

func bridge_trip() -> void:
	var e:=Endings.state(data())
	if not foreground() or e.commit.get("personal","")!="bridge" or not near_union() or not progression.idle():return
	data().era=0 if int(data().era)==1928 else 1928
	story.outside(Book.MAP.Union)
	story.dirty(true)

func toggle_ledger() -> void:
	ledger_open=not ledger_open
	story.phone.open("Story")

func show_period_notes() -> void:
	var phone=story.phone
	var visited: Dictionary=data().get_or_add("period_notes",{})
	phone.note("1928 • Historical fieldbook (%d / %d)"%[visited.size(),PERIOD_NOTES.size()],true)
	for site in PERIOD_NOTES:
		if visited.has(site):phone.note(PERIOD_NOTES[site])
		elif near_period_note(site):phone.action("Read period notice • "+site,read_period_note.bind(site))
		else:phone.note(site+" • Visit in person")
	show_period_episode()

func near_period_note(site: String) -> bool:
	if not foreground() or int(data().era)!=1928 or story.zone!="" or story.cam.mode!="Walk" or story.cam.room or not PERIOD_NOTES.has(site):return false
	var at: Vector3=Book.MAP[site]
	var pos: Vector3=story.cam.current
	return Vector2(at.x-pos.x,at.z-pos.z).length()<12. and absf(at.y-pos.y)<15.

func read_period_note(site: String) -> void:
	if not near_period_note(site):return
	var visited: Dictionary=data().get_or_add("period_notes",{})
	if visited.has(site):return
	visited[site]=PERIOD_NOTES[site]
	story.notify("Historical fieldbook • "+site)
	story.dirty()
	story.phone.open("Story")

func show_period_episode()->void:
	var d:Dictionary=data().get_or_add("evening_edition",{"step":0})
	story.phone.note("1928 side story • The Evening Edition",true)
	if int(d.step)>=PERIOD_EPISODE.size():
		story.phone.note("The evening paper • "+d.disposition)
		return
	var row:Array=PERIOD_EPISODE[int(d.step)]
	story.phone.note("Meet "+row[1]+" at "+row[0])
	if near_period_note(row[0]):story.phone.action("Speak to "+row[1],period_scene.bind(int(d.step)))

func period_scene(expected:int)->void:
	var d:Dictionary=data().get_or_add("evening_edition",{"step":0})
	if expected!=int(d.step) or expected>=PERIOD_EPISODE.size():return
	var row:Array=PERIOD_EPISODE[expected]
	if not near_period_note(row[0]):return
	story.ui.dialogue(row[1],row[2],["Print the signed correction","Print an anonymous correction"] if expected==2 else ["Continue"],period_answer.bind(expected),false,"historical")

func period_answer(index:int,expected:int)->void:
	var d:Dictionary=data().get_or_add("evening_edition",{"step":0})
	if int(d.step)!=expected or int(data().era)!=1928:return
	if index not in ([0,1] if expected==2 else [0]):return
	d.step=expected+1
	if expected==2:d.disposition="Signed correction" if index==0 else "Anonymous correction"
	story.dirty(true)
	story.phone.open("Story")
