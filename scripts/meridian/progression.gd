extends RefCounted
## Bridge real activity/shift/expedition state to chapters 2–3; no payouts here.
const Nightlife=preload("res://scripts/meridian/nightlife.gd")
const Later=preload("res://scripts/meridian/later_progression.gd")
const Endings=preload("res://scripts/meridian/endings.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const Campaign=preload("res://scripts/meridian/campaign.gd")
const ROUTES=["law","street","independent"]
const ROUTE_OBJECTIVES={"M07_O01":"R2","M12_O01":"R3","M18_O01":"R4","M22_O01":"R5","M32_O01":"R7","M38_O01":"R8"}
const PRIVACY={"M07_O02":"worker","M09_O03":"source","M10_O03":"deed","M12_O03":"technical_log","M14_O02":"resident","M21_O02":"room_zero","M22_O03":"bond","M26_O03":"manifest","M34_O03":"memory","M36_O02":"hearing"}
var pilot
var later=Later.new()

func setup(owner) -> void:
	pilot=owner
	later.setup(owner)

func route(id: String) -> String:
	var d: Dictionary=pilot.data()
	return str(d.routes.get(ROUTE_OBJECTIVES.get(id,""),d.affiliation if d.affiliation in ROUTES else "independent"))

func select_route(value: String) -> void:
	var id: String=pilot.current().get("id","")
	if not pilot.foreground() or not ROUTE_OBJECTIVES.has(id) or value not in ROUTES or not idle():return
	var d: Dictionary=pilot.data()
	if route(id)!=value:
		d.work={}
	d.routes[ROUTE_OBJECTIVES[id]]=value
	prepare()
	pilot.story.dirty()
	pilot.story.phone.open("Story")

func idle() -> bool:
	var s=pilot.story
	return not s.phone.movie and not s.phone.trip and not s.cam.activity and s.cam.shift.is_empty() and not s.player().get("on_duty",false) and not s.player().has("order") and s.activities.target_place()==""

func job(id: String) -> String:
	if id in ["M06_O01","X04_O01"]:return "Delivery"
	if id in ["M07_O01","M12_O01"] and route(id)=="street":return "Delivery"
	if id=="M13_O01":return "Taxi"
	return later.job(id)

func prepare() -> void:
	var d: Dictionary=pilot.data()
	var id: String=pilot.current().get("id","")
	Nightlife.prepare(d,pilot.story.player(),id,pilot.story.hud.ed.world)
	var duty:=job(id)
	if duty!="" and d.work.get("objective","")!=id:
		Campaign.start_work(d,pilot.story.player(),duty)
		d.work.objective=id

func letters() -> Dictionary:
	return pilot.story.city().get("expeditions",{}).get("letters",{})

func has_expeditions() -> bool:
	return pilot.story.city().get("expedition_sites",{}).has("New Haven Green")

func recovered() -> bool:
	return int(letters().get("dives",{}).get("Lake Wintergreen Deep",0))>=1

func goal() -> String:
	var id: String=pilot.current().get("id","")
	var stop:=Nightlife.stop(id)
	if not stop.is_empty():
		var site=Nightlife.venue(pilot.story.hud.ed.world,id)
		if not site:return "Venue unavailable • review the authorized archive in Neon Mile."
		if not Nightlife.ready(pilot.data(),pilot.story.player(),id,site.uid):
			return "Enter "+stop[1]+" and finish "+stop[2]+" using its native attraction controls."
		return "Activity verified • investigate inside "+stop[1]+"."
	match id:
		"M06_O01":return "Land four loads in the real crane OR finish a paid fisheries delivery."
		"M07_O01":
			if route(id)=="street":return "Complete a new paid Delivery shift with a fish delivery."
		"X04_O01":return "Complete a new paid Delivery shift through Jobs."
		"M08_O01":return "Open the Dead Letters postbag in Expeditions." if has_expeditions() else "Review the archived postbag record at the Green."
		"M12_O01":
			if route(id)=="street":return "Complete a new paid Delivery shift through Jobs."
		"M13_O01":return "Meet Frankie at the cab rank, book Mrs Bell, and finish her real fare."
		"M15_O02":return "Solve the existing switchboard in Activities."
	return ""

func show() -> void:
	var id: String=pilot.current().get("id","")
	var s=pilot.story
	var phone=s.phone
	if ROUTE_OBJECTIVES.has(id):
		phone.note("Current route: "+route(id)+" • choose freely before filing the record.")
		for choice in ROUTES:
			if route(id)!=choice:phone.action("Choose "+choice,select_route.bind(choice))
	if job(id)=="Delivery":phone.action("Open real Jobs",phone.open.bind("Jobs"))
	match id:
		"M06_O01":phone.action("Start existing crane",start_activity.bind("crane"))
		"M08_O01","M08_O02":
			if has_expeditions():phone.action("Open Dead Letters / Expeditions",phone.open.bind("Expeditions"))
		"X03_O01","X03_O02":phone.action("Field trips / existing nature activities",phone.open.bind("Field trips"))
		"M13_O01":
			if pilot.near():phone.action("Book Mrs Bell's fare",book_fare)
		"M15_O02":phone.action("Start existing switchboard",start_activity.bind("switch"))
	if id=="M11_O02" and pilot.near() and not s.overlapping():phone.action("Wait for next overlap day (advances city time and needs)",wait_overlap)
	if s.zone=="tube" and not s.driving:phone.action("Return to Union street entrance",exit_concourse)
	later.show(id)

func start_activity(id: String) -> void:
	if not pilot.foreground() or not idle():return
	var expected: String=pilot.current().get("id","")
	if (expected=="M06_O01" and id=="crane") or (expected=="M15_O02" and id=="switch"):
		pilot.story.activities.start(id)

func activity_result(id: String, score: float, prize: int) -> void:
	if not pilot.foreground() or prize<=0:return
	var expected: String=pilot.current().get("id","")
	if expected=="M06_O01" and id=="crane":
		pilot.finish(expected,"Verified crane load • %d points"%score,0,"native_crane")
	elif expected=="M15_O02" and id=="switch":
		pilot.finish(expected,"Verified switchboard • %d over par"%score,0,"native_switchboard")

func wait_overlap() -> void:
	var s=pilot.story
	if not pilot.foreground() or pilot.current().get("id","")!="M11_O02" or not pilot.near() or not idle():return
	var day: int=int(s.city().get("day",0))
	# Legacy crossing broadcasts occur every third day unless a legacy plot beat overrides them.
	var days:=posmod(1-day,3)
	if days==0 and s.cam.hour>=7.:days=3
	var wait: float=days*24.+7.-s.cam.hour
	if wait<=0.:return
	s.Life.advance(s.main,wait)
	s.cam.lighting()
	s.phone.close()

func book_fare() -> void:
	if not pilot.foreground() or pilot.current().get("id","")!="M13_O01" or not pilot.near() or not idle():return
	prepare()
	Campaign.start_work(pilot.data(),pilot.story.player(),"Taxi")
	pilot.data().work.objective="M13_O01"
	pilot.story.start_trip()
	if not pilot.story.cam.shift.is_empty():
		pilot.data().work.ride=false
		pilot.story.dirty()

func tick() -> void:
	prepare()
	var s=pilot.story
	var d: Dictionary=pilot.data()
	var id: String=pilot.current().get("id","")
	if s.cam.shift.is_empty() and Campaign.paid(d,s.player()):
		if id in ["M06_O01","M07_O01"] and d.work.get("freight",false) and job(id)=="Delivery":
			pilot.finish(id,"Verified paid fish delivery",0,"native_freight")
		elif id=="X04_O01" or (id=="M12_O01" and route(id)=="street"):
			pilot.finish(id,"Verified paid Delivery shift",0,"native_delivery")
		elif id=="M13_O01" and d.work.get("ride",false):
			pilot.finish(id,"Verified Mrs Bell fare",0,"native_taxi")
	if id=="M08_O01" and letters().get("opened",false):
		pilot.finish(id,"Dead Letters postbag record verified",0,"native_postbag")

func intercept() -> bool:
	var id: String=pilot.current().get("id","")
	if id=="M08_O01" and not has_expeditions():return false
	if not Nightlife.stop(id).is_empty():return false
	if goal()!="" and id not in ["M08_O01","M13_O01"] and (id not in ROUTE_OBJECTIVES or route(id)=="street"):
		pilot.story.phone.open("Story")
		return true
	if id=="M08_O01" and has_expeditions():
		pilot.story.phone.open("Expeditions")
		return true
	return false

func answer(id: String, index: int, choice: String) -> bool:
	var s=pilot.story
	var d: Dictionary=pilot.data()
	if not Nightlife.stop(id).is_empty():
		if not pilot.near():return true
		var site=Nightlife.venue(s.hud.ed.world,id)
		if site and not Nightlife.ready(d,s.player(),id,site.uid):
			s.notify("Complete the actual attraction first.")
			return true
		pilot.finish(id,choice,index,"native_venue:"+site.uid if site else "archived_venue_review")
		return true
	if id=="M13_O01":
		book_fare()
		return true
	if id=="M08_O01":
		if not has_expeditions():pilot.finish(id,choice,index,"archived_postbag_review")
		return true
	if id in ["M06_O01","X04_O01","M15_O02"] or (id in ["M07_O01","M12_O01"] and route(id)=="street"):
		s.phone.open("Story")
		return true
	if id=="M08_O02":
		if index==1 and not recovered():
			s.notify("Recover the actual postmark first, or choose the certified shore review.")
			return true
		pilot.finish(id,choice,index,"native_dive" if index==1 else "certified_shore_review")
		return true
	if id=="M11_O02":
		if index==1 and not s.overlapping():
			s.notify("Return between 07:00 and 07:45, or review the archived recording.")
			return true
		pilot.finish(id,choice,index,"native_overlap" if index==1 else "archived_recording")
		return true
	if id=="M15_O03":
		if s.zone!="":
			s.notify("Approach Union from the street.")
			return true
		s.enter_zone("tube")
		pilot.finish(id,choice,index,"native_concourse")
		return true
	return later.answer(id,index,choice)

func record(id: String,index: int,source: String) -> void:
	var d: Dictionary=pilot.data()
	if ROUTE_OBJECTIVES.has(id):
		d.routes[ROUTE_OBJECTIVES[id]]=route(id)
		d.affiliation=route(id)
		pilot.story.city().get_or_add("meridian_city",{}).affiliation=d.affiliation
		if d.affiliation=="street" and id not in ["M32_O01","M38_O01"]:Endings.state(d).mercer_active=true
	if PRIVACY.has(id):d.privacy[PRIVACY[id]]="sealed" if index==0 else "approved_disclosure"
	d.provenance[id]=source
	later.record(id,index)
	if id in ["M07_O03","X04_O02","M10_O03","M14_O03"]:
		City.file_review(City.state(pilot.story.city()),id,d.privacy,int(pilot.story.city().get("day",0)),index)

func exit_concourse() -> void:
	if pilot.story.zone=="tube" and not pilot.story.driving:
		pilot.story.exit_zone()
		pilot.story.dirty(true)
		pilot.story.phone.open("Story")
