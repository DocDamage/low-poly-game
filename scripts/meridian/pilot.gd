extends RefCounted
const Campaign = preload("res://scripts/meridian/campaign.gd")
const Chapter = preload("res://scripts/meridian/chapter_one.gd")
const Book = preload("res://scripts/story/avalon_book.gd")
const Sites = preload("res://scripts/quad/sites.gd")
var story

func setup(owner) -> void:
	story = owner

func data() -> Dictionary:
	return Campaign.state(story.state())

func available() -> bool:
	return story.active() and story.state().get("intro", false) and story.state().get("era", 0) == 0 and not story.state().get("end", false) and int(story.state().get("chapter", 0)) == 0

func foreground() -> bool:
	return available() and story.state().get("meridian", {}).get("enabled", false)

func current() -> Dictionary:
	return Campaign.current(data())

func row() -> Array:
	return Chapter.row(current().get("id", ""))

func subject() -> String:
	var scene := row()
	return scene[1] if not scene.is_empty() else ""

func place() -> String:
	var scene := row()
	return scene[0] if not scene.is_empty() else ""

func target() -> Vector3:
	var loc := place()
	if loc == "Harbor Park":
		var gate: Vector2 = Sites.gate("hoops")
		return Vector3(gate.x, story.hud.ed.world.ground_y(gate), gate.y)
	if loc == "Regent Grand Hotel":
		var regent = story.hud.ed.world.get_object("avalon_Regent")
		if regent:
			# Exterior survey meeting at the verified landmark; use facade approach.
			var front: Vector3 = regent.position + regent.basis.z * (regent.size.z * regent.scale.z * .5 + 4.)
			front.y = story.hud.ed.world.ground_y(Vector2(front.x, front.z))
			return front
		return Book.MAP["Neon Mile"]
	return Book.MAP.get(loc, Vector3.INF)

func near() -> bool:
	var loc := place()
	if story.cam.room:
		return story.cam.room_uid == Book.ROOMS.get(loc, "#")
	var at := target()
	var pos: Vector3 = story.cam.current
	return story.cam.mode in ["Walk", "Drive"] and at.is_finite() and Vector2(pos.x-at.x,pos.z-at.z).length() < 12. and absf(pos.y-at.y)<15. and (story.cam.mode!="Drive" or absf(story.cam.speed)<1.5)

func work_goal() -> String:
	match current().get("id", ""):
		"M02_O01":
			if data().work.has("job"):return "Accept the "+str(data().work.job)+" offer in Jobs."
		"M02_O02":
			return "Complete a paid "+str(data().work.get("job","shift"))+" shift using Jobs."
		"M05_O01":
			return "Serve 3 orders at Eddie's or sell 2 catches • %d orders / %d fish" % [data().work.get("orders",0),data().work.get("fish",0)]
	return ""

func show() -> void:
	var phone = story.phone
	if not available():
		phone.note("The Meridian chapter-one pilot is available after the opening, in present-day Chapter 1. The original campaign is unchanged.")
		return
	var d := data()
	phone.note("THE MERIDIAN CONSPIRACY   /   CHAPTER ONE",true)
	if not d.enabled:
		phone.note("Opt in to the new 7-mission chapter. The original story remains paused; your city, jobs, money and character are shared. Resume the original story at any time.")
		phone.action("Resume Meridian" if int(d.cursor)>0 else "Start Meridian", toggle.bind(true))
		return
	var objective := current()
	phone.note("%d / %d objectives completed" % [d.completed.size(),Campaign.objectives().size()])
	if objective.is_empty():
		phone.note("Chapter one complete. Investigation background and affiliation preserved. Chapter two is not implemented in this pilot.",true)
	else:
		phone.note(objective.title,true)
		phone.note(objective.task)
		phone.note("Meet "+subject()+" • "+place())
		if not work_goal().is_empty():
			phone.note(work_goal())
			phone.action("Open real Jobs",phone.open.bind("Jobs"))
			if objective.id in ["M02_O01","M02_O02"] and story.cam.shift.is_empty() and not story.player().get("on_duty",false) and not story.player().has("order"):
				phone.note("If a route or business is unavailable, rebook a different paid shift.")
				for job in ["Taxi","Delivery","Retail","Restaurant"]:
					if job!=data().work.get("job",""):phone.action("Rebook • "+job,rebook.bind(job))
			if objective.id == "M05_O01":
				phone.action("Visit Eddie's",visit_eddie)
		phone.note(objective.recovery)
		phone.action("Follow marked objective",phone.close)
		if near():phone.action("Investigate / speak",interact)
	phone.note("Affiliation: "+str(d.affiliation if d.affiliation!="" else "Undecided"))
	for proof in d.evidence:
		phone.note("Evidence • "+str(proof))
	phone.action("Pause Meridian / return to original story",toggle.bind(false))

func rebook(job: String) -> void:
	if not foreground() or current().get("id","") not in ["M02_O01","M02_O02"] or not story.cam.shift.is_empty() or story.player().get("on_duty",false) or story.player().has("order"):return
	if Campaign.paid(data(),story.player()):
		tick()
		story.phone.open("Meridian")
		return
	Campaign.start_work(data(),story.player(),job)
	story.player().offer=job
	story.dirty()
	story.phone.open("Jobs")

func visit_eddie() -> void:
	story.phone.close()
	story.hud.neighborhood.visit("pier_sushi")

func toggle(on: bool) -> void:
	if not available() or story.phone.movie or story.phone.trip or story.zone!="" or story.cam.activity or not story.cam.shift.is_empty():
		story.phone.change("Finish your active activity or shift first.")
		return
	data().enabled=on
	# Clear only transient competing markers. Existing legacy case state is untouched.
	story.side=""
	story.contact=""
	story.dirty()
	story.phone.open("Meridian" if on else "Story")

func minute() -> int:
	return int(story.city().get("day",0))*1440+int(story.cam.hour*60)

func tick() -> void:
	if not foreground() or story.phone.movie: return
	var d := data()
	var id: String = current().get("id","")
	if id=="M02_O01" and d.work.has("job") and story.player().get("career","")==d.work.job and not story.player().has("offer"):
		finish(id,"Accepted "+str(d.work.job)+" employment",0)
	elif id=="M02_O02" and Campaign.paid(d,story.player()):
		finish(id,"paid shift • "+str(d.work.job),0)
	elif id=="M05_O01" and Campaign.served(d,story.player()):
		finish(id,"verified restaurant work",0)

func event(id: String) -> void:
	if not foreground():return
	if Campaign.record_activity(data(),id):story.dirty()

func interact() -> void:
	if not foreground() or story.phone.movie or story.phone.trip or story.cam.activity:return
	var objective := current()
	if objective.is_empty() or not near():
		story.phone.open("Meridian")
		return
	var scene := row()
	if scene.is_empty():return
	if objective.id in ["M02_O02","M05_O01"]:
		story.phone.open("Meridian")
		return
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
	story.ui.dialogue(scene[1],words,options,answer.bind(objective.id))

func inspect(index: int, expected: int) -> void:
	if not foreground() or current().get("id","")!="M01_O01" or int(data().inspection)!=expected or index!=0:return
	data().inspection=expected+1
	story.dirty()
	story.notify("Clue examined • %d / 3"%(expected+1))

func answer(index: int, expected: String) -> void:
	if not foreground() or current().get("id","")!=expected:return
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
	if expected=="M05_O03":
		d.affiliation=["law","street","independent"][index]
		story.city().get_or_add("meridian_city",{}).affiliation=d.affiliation
	finish(expected,str(scene[3][index]),index)

func finish(expected: String, choice: String, index: int) -> void:
	var scene := Chapter.row(expected)
	if scene.is_empty():return
	var delta := 1
	if expected=="M01_O03" and index==1:delta=0
	if not Campaign.complete(data(),expected,choice,scene[5],scene[1],delta,minute()):return
	if current().get("id","")=="M05_O01":
		Campaign.start_work(data(),story.player(),"Restaurant")
	story.notify("Meridian • "+expected+" complete")
	story.dirty(true)
	if current().is_empty():
		story.ui.title("MERIDIAN   /   CHAPTER ONE COMPLETE")
	elif current().id.ends_with("_O01"):
		story.ui.title(current().title.split(" (")[0])
