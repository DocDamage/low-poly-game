extends RefCounted
## Native task bridges and final decisions for the main campaign's chapters 4–8.
const Book=preload("res://scripts/story/avalon_book.gd")
const Campaign=preload("res://scripts/meridian/campaign.gd")
const Endings=preload("res://scripts/meridian/endings.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const TUBE=["Concourse","Relay","Sump","Platform 7"]
const DIVES={"M17_O01":["West River Deep",3],"M17_O02":["East Shore Deep",2],"M31_O02":["Lake Sterling Deep",1]}
const REVIEW_DELIVERIES=["X08_O02","X10_O01","M32_O02","X14_O02"]
const CROSSINGS={"M25_O03":1928,"M30_O02":0,"M35_O01":1928,"M35_O03":0}
const RESCUE_POINTS=["Union","Depot","Crossing"]
const RESCUE_CONTACTS=["Otis","Lena","Otis"]
var pilot

func setup(owner) -> void:pilot=owner

func data() -> Dictionary:return pilot.data()
func finale() -> Dictionary:return Endings.state(data())

func scene(id: String, base: Array) -> Array:
	if base.is_empty():return base
	var result:=base.duplicate(true)
	if id=="M35_O02":
		var n:=clampi(int(finale().get("rescue_groups",0)),0,2)
		result[0]=RESCUE_POINTS[n]
		result[1]=RESCUE_CONTACTS[n]
		result[2]="Safety manifest, group %d of 3. Twenty signed arrivals. Check against the original roster; we count every passenger once, and only once."%(n+1)
		result[3]=["Verify group %d • 20 confirmations"%(n+1)]
	if id=="M37_O02":result[3]=Endings.CIVIC.map(func(x):return Endings.LABELS[x])
	if id=="M40_O02":result[3]=Endings.PERSONAL.map(func(x):return Endings.LABELS[x])
	if id in ["M37_O02","M40_O02"]:result[4]=-1
	return result

func needs_tube(id: String) -> bool:
	return id in ["M16_O01","M16_O02","M16_O03","M38_O02"]

func navigation_place(raw: String) -> String:
	var s=pilot.story
	if raw in TUBE and s.zone!="tube":return "Union"
	if raw not in TUBE and s.zone=="tube":return "Concourse"
	return raw

func approach() -> bool:
	var s=pilot.story
	var raw: String=pilot.raw_place()
	if raw in TUBE and s.zone!="tube":
		if pilot.near() and s.zone=="" and pilot.progression.idle():
			s.enter_zone("tube")
			s.dirty(true)
			s.notify("Follow the underground objective.")
		return true
	if raw not in TUBE and s.zone=="tube":
		if pilot.near():
			s.exit_zone()
			s.dirty(true)
		return true
	return false

func job(id: String) -> String:
	return "Delivery" if id in REVIEW_DELIVERIES else ""

func show(id: String) -> void:
	var s=pilot.story
	var phone=s.phone
	if id in DIVES or id in ["X07_O01","M18_O02"]:
		if pilot.progression.has_expeditions():phone.action("Open real cave/dive Expeditions",phone.open.bind("Expeditions"))
	if id in ["X13_O01","X13_O02","X13_O03"]:phone.action("Existing wildlife Field trips",phone.open.bind("Field trips"))
	if id in ["M31_O01","M33_O03","X14_O01"]:phone.action("City weather and actual recovery",phone.open.bind("City pulse"))
	if id=="M19_O02":
		if s.driving:phone.action("Cancel train test / return to Union",cancel_train)
		elif pilot.near():phone.action("Drive the original two-stop train test",start_train)
	if id=="M36_O01":
		phone.note("Select reviewable evidence categories",true)
		for category in Endings.CATEGORIES:
			var selected: bool=category in finale().selected
			phone.action(("Remove " if selected else "Include ")+category.replace("_"," ")+(" • corroborated" if Endings.reviewable(data(),category) else " • incomplete"),toggle_category.bind(category))
		phone.note("Current review rating: %d / 4"%Endings.rating(data()))
	if id in ["M37_O01","M37_O02","M37_O03","M40_O01","M40_O02"]:
		phone.note("Civic eligibility • rating %d / 4 • endorsements %d"%[Endings.rating(data()),Endings.endorsements(data())],true)
		for option in Endings.CIVIC:
			var lock:=Endings.civic_lock(data(),option)
			phone.note(Endings.LABELS[option]+" • "+("Eligible" if lock=="" else lock))
			if id in ["M40_O01","M40_O02"] and lock=="" and finale().commit.is_empty():
				phone.action("Reconfirm "+Endings.LABELS[option],change_civic.bind(option))
	if id in ["M40_O01","M40_O02"]:
		phone.note("Provisional decision: "+str(Endings.LABELS.get(finale().civic_intent,"Not chosen")))
		for option in Endings.PERSONAL:
			var lock:=Endings.personal_lock(data(),option)
			phone.note(Endings.LABELS[option]+" • "+("Available" if lock=="" else lock))
	if id=="M35_O02":
		phone.note("Verified manifest groups: %d / 3"%int(finale().get("rescue_groups",0)))

func toggle_category(category: String) -> void:
	if not pilot.foreground() or pilot.current().get("id","")!="M36_O01" or not Endings.CATEGORIES.has(category):return
	var e:=finale()
	if category in e.selected:e.selected.erase(category)
	else:e.selected.append(category)
	Endings.rating(data())
	pilot.story.dirty()
	pilot.story.phone.open("Story")

func change_civic(id: String) -> void:
	if not pilot.foreground() or pilot.current().get("id","") not in ["M40_O01","M40_O02"] or not pilot.near():return
	if Endings.select_civic(data(),id):pilot.story.dirty(true)
	pilot.story.phone.open("Story")

func start_train() -> void:
	if not pilot.foreground() or pilot.current().get("id","")!="M19_O02" or not pilot.near() or not pilot.progression.idle() or pilot.story.zone!="":return
	data().train_requested=true
	pilot.story.begin_train()
	pilot.story.dirty(true)

func cancel_train() -> void:
	if not pilot.foreground() or pilot.current().get("id","")!="M19_O02" or not pilot.story.driving:return
	data().train_requested=false
	pilot.story.exit_zone()
	pilot.story.dirty(true)

func event(id: String) -> bool:
	if id=="train" and pilot.current().get("id","")=="M19_O02" and data().get("train_requested",false):
		data().train_requested=false
		pilot.finish("M19_O02","Verified native Sump and Platform 7 stops",0,"native_train")
		return true
	return false

func verified_delivery(id: String) -> bool:
	var d:=data()
	return d.work.get("objective","")==id and pilot.story.cam.shift.is_empty() and Campaign.paid(d,pilot.story.player())

func answer(id: String,index: int,choice: String) -> bool:
	var s=pilot.story
	var d:=data()
	var e:=finale()
	if id in DIVES:
		var dive: Array=DIVES[id]
		var actual: int=int(pilot.progression.letters().get("dives",{}).get(dive[0],0))
		if index==1 and actual<int(dive[1]):
			s.notify("Complete the actual dive in Expeditions or choose certified review.")
			return true
		pilot.finish(id,choice,index,"native_dive" if index==1 else "certified_shore_review")
		return true
	if id in ["X07_O01","M18_O02"]:
		var rooms: Dictionary=pilot.progression.letters().get("rooms",{})
		var valid: bool=rooms.get("echo_vault",false) or rooms.get("deep_station",false) or (id=="X07_O01" and not rooms.is_empty())
		if index==1 and not valid:
			s.notify("Complete a native Dead Letters cave room, or use the certified field review.")
			return true
		pilot.finish(id,choice,index,"native_cave_record" if index==1 else "certified_survey_review")
		return true
	if id in REVIEW_DELIVERIES:
		if index==0 and not verified_delivery(id):
			s.notify("Finish a new paid Delivery shift first, or choose the approved handoff.")
			return true
		pilot.finish(id,choice,index,"native_delivery" if index==0 else "certified_handoff")
		return true
	if id=="M19_O02":
		if index==0:start_train()
		else:pilot.finish(id,choice,index,"certified_train_tutorial")
		return true
	if id in CROSSINGS:
		if not pilot.progression.idle() or s.zone!="":return true
		d.era=CROSSINGS[id]
		s.outside(Book.MAP.Union)
		pilot.finish(id,choice,index,"native_period_transition")
		return true
	if id=="M31_O01":
		var weather: String=City.state(s.city()).weather_status
		d.weather_observation={"day":int(s.city().get("day",0)),"conditions":weather if weather!="" else "No current recorded restriction"}
		pilot.finish(id,choice,index,"native_weather_ledger")
		return true
	if id=="M35_O02":
		if not Endings.proof(d,"PASSENGER_ROSTER") or not Endings.proof(d,"RESCUE_ROUTE"):return true
		var count:=int(e.get("rescue_groups",0))+1
		e.rescue_groups=mini(3,count)
		e.passengers_safe=e.rescue_groups*20
		if count<3:
			s.dirty(true)
			s.notify("Manifest: %d / 60 • proceed to next checkpoint"%e.passengers_safe)
		else:pilot.finish(id,choice,index,"authored_three_checkpoint_manifest")
		return true
	if id=="M37_O02":
		var civic: String=Endings.CIVIC[index]
		if not Endings.select_civic(d,civic):s.notify(Endings.civic_lock(d,civic));return true
		pilot.finish(id,choice,index,"provisional_civic_vote")
		return true
	if id=="M38_O02":
		if not Endings.proof(d,"CLOSURE_PERMISSION") or not Endings.proof(d,"PROOF_CONTINUITY_1"):return true
		e.meridian_off=true
		e.stable=true
		pilot.finish(id,choice,index,"authored_relay_isolation")
		return true
	if id=="M38_O03" and index==2 and (not e.mercer_active or Endings.street_count(d)<3):
		s.notify("Retaining duplicate leverage requires an active street agreement and three street routes.")
		return true
	if id=="M40_O01" and (Endings.civic_lock(d,e.civic_intent)!="" or int(e.passengers_safe)!=60 or not e.meridian_off):
		s.notify("Reconfirm an eligible civic plan in Story before continuing.")
		s.phone.open("Story")
		return true
	if id=="M40_O02":
		var personal: String=Endings.PERSONAL[index]
		var lock:=Endings.personal_lock(d,personal)
		if lock!="":s.notify(lock);return true
		if Endings.civic_lock(d,e.civic_intent)!="":s.notify("Reconfirm an eligible civic plan in Story.");return true
		if not Endings.select_personal(d,personal) or not Endings.commit(d,int(s.city().get("day",0))):return true
		City.commit_governance(City.state(s.city()),e.commit)
		pilot.finish(id,choice,index,"atomic_final_decision")
		return true
	if id=="M40_O03":
		if e.commit.is_empty():return true
		d.era=1928 if e.commit.personal=="past" else 0
		s.outside(Book.MAP.Union)
		pilot.finish(id,choice,index,"epilogue")
		s.complete_meridian(e.commit,Endings.EPILOGUES[e.commit.personal])
		return true
	return false

func record(id: String,index: int) -> void:
	var d:=data()
	var e:=finale()
	match id:
		"M23_O02":
			if index==2:e.mercer_active=true
		"M25_O02":
			e.safeguards=index==0
			e.public_budget=index==2
		"M27_O02":
			d.routes.R6="warning" if index==0 else "names"
		"M36_O01","M36_O03","X15_O03":Endings.rating(d)
		"X15_O02":
			if index!=0:
				e.mercer_active=false
				e.handoff="independent"
		"M38_O03":
			e.handoff=["legal","independent","street"][index]
			if index!=2:e.mercer_active=false
			e.ward_disposition=["referral_pending" if Endings.rating(d)>=2 else "oversight_pending","oversight_pending","duplicate_leverage"][index]
