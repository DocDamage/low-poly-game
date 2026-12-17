extends RefCounted
## New additive world records. Existing neighborhood, municipal budget, jobs,
## calendar, emergency operation and news systems remain authoritative.
const Paths=preload("res://scripts/meridian/career_paths.gd")
const Programs=preload("res://scripts/meridian/city_programs.gd")
const Football=preload("res://scripts/meridian/football.gd")
const RESIDENTS="res://data/meridian/residents.json"
static var directory: Array=[]
const ROUTES={"law":["Government","Delivery"],"street":["Delivery","Mechanic"],"independent":["Retail","Construction","Restaurant","Fishing","Taxi"]}
const FESTIVALS={0:"Winter lights",21:"Spring waterfront cleanup",42:"Summer waterfront fair",63:"Autumn harvest market"}

static func state(city: Dictionary) -> Dictionary:
	var sim: Dictionary=city.get_or_add("meridian_city",{})
	sim.get_or_add("version",1)
	sim.get_or_add("affiliation","")
	sim.get_or_add("last_minute",-1)
	sim.get_or_add("events",[])
	sim.get_or_add("event_ids",{})
	sim.get_or_add("repairs",{})
	sim.get_or_add("career",{})
	sim.get_or_add("route_progress",{})
	sim.get_or_add("contract",{})
	sim.get_or_add("contract_serial",0)
	sim.get_or_add("weather_status","")
	sim.get_or_add("festival","")
	sim.get_or_add("district_consequences",{})
	sim.get_or_add("case_reviews",{})
	sim.get_or_add("governance",{})
	return sim

static func add_event(sim: Dictionary, key: String, day: int, msg: String) -> bool:
	if sim.event_ids.has(key):return false
	sim.event_ids[key]=day
	sim.events.push_front({"id":key,"day":day,"text":msg})
	while sim.events.size()>128:
		var old=sim.events.pop_back()
		sim.event_ids.erase(old.id)
	return true

static func residents() -> Array:
	if directory.is_empty():
		var parsed=JSON.parse_string(FileAccess.get_file_as_string(RESIDENTS))
		if parsed is Array:directory=parsed
	return directory

static func schedule(person: Dictionary, hour: float, storm: bool) -> String:
	if storm:return "Shelter / remote contact"
	var start: int=person.start
	var end: int=person.end
	var active: bool=hour>=start and hour<end if start<=end else hour>=start or hour<end
	if active:return person.job
	if hour>=20 or hour<6:return "Home district"
	return "Local public space / errands"

static func job(sim: Dictionary, job_name: String, rank: int, wage: int, day: int) -> void:
	var row: Dictionary=sim.career.get_or_add(job_name,{"shifts":0,"earnings":0})
	if rank<=int(row.shifts):return
	row.shifts=rank
	row.earnings=int(row.earnings)+wage
	row.grade=1+mini(5,int(row.shifts)/3)
	Programs.credit(sim,"job:"+job_name,job_name,day)
	add_event(sim,"shift:%s:%d"%[job_name,rank],day,"%s completed • grade %d"%[job_name,row.grade])
	var contract: Dictionary=sim.contract
	if contract.get("job","")==job_name and rank>int(contract.get("baseline",rank)):
		var route: String=contract.route
		var progress: Dictionary=sim.route_progress.get_or_add(route,{"completed":0,"reputation":0,"cancelled":0})
		progress.completed+=1
		progress.reputation+=1
		Programs.credit(sim,"contract",str(contract.id),day)
		add_event(sim,"contract:"+str(contract.id),day,"%s contact contract complete • reputation %d"%[route,progress.reputation])
		preload("res://scripts/meridian/factions.gd").complete(sim,contract,day)
		var case_id:=Paths.complete(sim,contract,day)
		if case_id!="":add_event(sim,"conduct:"+case_id,day,"Disputed contract referred for review")
		sim.contract={}

static func start_contract(sim: Dictionary, route: String, job_name: String, rank: int, day: int, conduct: String="ordinary") -> bool:
	if not sim.contract.is_empty() or job_name not in ROUTES.get(route,[]):return false
	# Affiliation is an earned narrative contact, not an inferred morality rating.
	if route not in [sim.affiliation,"independent"] or not Paths.available(sim,route,conduct):return false
	sim.contract_serial=int(sim.contract_serial)+1
	sim.contract={"id":sim.contract_serial,"route":route,"job":job_name,"baseline":rank,"day":day,"conduct":conduct}
	return true

static func cancel_contract(sim: Dictionary, day: int) -> bool:
	if sim.contract.is_empty():return false
	var contract: Dictionary=sim.contract
	var progress: Dictionary=sim.route_progress.get_or_add(contract.route,{"completed":0,"reputation":0,"cancelled":0})
	progress.cancelled+=1
	add_event(sim,"cancel:"+str(contract.id),day,"Contact contract declined • "+str(contract.route))
	sim.contract={}
	return true

static func observe_weather(sim: Dictionary, day: int, rain: float, storm: bool) -> String:
	var observed: String="Storm restrictions" if storm else ("Heavy rain" if rain>=.65 else ("Rain" if rain>=.12 else "Normal conditions"))
	if observed==sim.weather_status:return ""
	sim.weather_status=observed
	# Only the existing storm restriction transitions produce official notices.
	if observed=="Storm restrictions" and add_event(sim,"storm:%d"%day,day,"Storm restrictions • harbor freight and travel may be affected"):
		return "Storm restrictions • harbor freight and travel may be affected"
	return ""


static func incident_open(sim: Dictionary, case_number: int, kind: String, at: Array, day: int, district: String = "Citywide") -> void:
	var key: String=str(case_number)
	if sim.repairs.has(key):return
	sim.repairs[key]={"type":kind,"at":at.duplicate(),"opened":day,"phase":"responding","cost":0,"district":district}
	sim.district_consequences.get_or_add(district,{})[key]="responding"
	add_event(sim,"incident:"+key,day,"Emergency response opened • "+kind)

static func incident_cleared(sim: Dictionary, case_number: int, loss: int, day: int) -> bool:
	var key: String=str(case_number)
	if not sim.repairs.has(key):return false
	var row: Dictionary=sim.repairs[key]
	if row.phase!="responding":return false
	row.phase="assessment"
	sim.district_consequences.get_or_add(row.get("district","Citywide"),{})[key]="assessment"
	row.loss=loss
	row.cost=clampi(int(loss*.35),50,650)
	row.ready_day=day+1
	return add_event(sim,"assessment:"+key,day,"Recovery assessment queued • "+str(row.type))

static func fund(sim: Dictionary, key: String, available: int, day: int) -> int:
	if not sim.repairs.has(key):return 0
	var row: Dictionary=sim.repairs[key]
	if row.phase!="assessment" or int(row.ready_day)>day:return 0
	var cost: int=row.cost
	if cost<=0 or available<cost:return 0
	row.phase="work_scheduled"
	sim.district_consequences.get_or_add(row.get("district","Citywide"),{})[key]="work_scheduled"
	row.ready_day=day+1
	add_event(sim,"fund:"+key,day,"Recovery works scheduled • "+str(row.type))
	return cost

## A submitted review creates a saved municipal docket, never an automatic
## conviction, payout, demolition or release of a protected identity.
static func file_review(sim: Dictionary, id: String, privacy: Dictionary, day: int, choice: int) -> bool:
	if sim.case_reviews.has(id):return false
	var record: Array={
		"M07_O03":["Waterfront","Duplicate repair invoice","worker"],
		"X04_O02":["Waterfront","Crew aid recommendation" if choice==1 else "Reimbursement recommendation","worker"],
		"M10_O03":["Waterfront","Deed review","deed"],
		"M14_O03":["Westbrook","Occupied housing review","resident"]
	}.get(id,[])
	if record.is_empty():return false
	var public: bool=privacy.get(record[2],"sealed")=="approved_disclosure"
	sim.case_reviews[id]={"district":record[0],"title":record[1],"public":public,"phase":"filed","ready_day":day+1}
	sim.district_consequences.get_or_add(record[0],{})["review:"+id]="filed"
	return true

static func tick(city: Dictionary, day: int, hour: float) -> Array:
	var sim:=state(city)
	var minute:=day*1440+int(hour*60)
	if minute==int(sim.last_minute):return []
	sim.last_minute=minute
	var notices:=Football.advance(sim,day,hour)
	Paths.advance(sim,day)
	var music:=preload("res://scripts/meridian/music_career.gd").tick(sim,day)
	if music!="":notices.append(music)
	for key in sim.repairs:
		var row: Dictionary=sim.repairs[key]
		if row.phase=="work_scheduled" and day>=int(row.ready_day) and not row.has("physical_uid"):
			row.phase="closed"
			sim.district_consequences.get_or_add(row.get("district","Citywide"),{})[key]="closed"
			row.closed_day=day
			if add_event(sim,"repair:"+key,day,"Recovery works complete • "+str(row.type)):
				notices.append("Recovery works complete • "+str(row.type))
	for key in sim.case_reviews:
		var review: Dictionary=sim.case_reviews[key]
		if review.phase=="filed" and day>=int(review.ready_day):
			review.phase="acknowledged"
			sim.district_consequences.get_or_add(review.district,{})["review:"+key]="acknowledged"
			if review.public and add_event(sim,"review:"+key,day,"Municipal review acknowledged • "+review.title):
				notices.append("Municipal review acknowledged • "+review.title)
	var today:=day%84
	# Planning calendar only: existing site event/venue interactions still own actual events.
	var fest: String=FESTIVALS.get(today,"")
	if fest!=sim.festival:
		sim.festival=fest
		if fest!="" and add_event(sim,"calendar:%d"%day,day,"Seasonal calendar • "+fest):
			notices.append("Seasonal calendar • "+fest)
	return notices

static func commit_governance(sim: Dictionary,result: Dictionary) -> bool:
	if not sim.governance.is_empty() or result.get("civic","") not in ["green","vale","mayor","shadow","trustee"]:return false
	sim.governance=result.duplicate(true)
	sim.district_consequences.get_or_add("Citywide",{})["governance"]=result.civic
	add_event(sim,"governance:initial",int(result.day),"Council ratifies "+result.civic+" • follow-up work remains open")
	return true

static func storm_response(sim: Dictionary, day: int, storm: bool, eligible: bool) -> String:
	if not storm or not eligible:return ""
	var month:=int(day/28)
	if int(sim.get("storm_response_month",-1))>=month:return ""
	sim.storm_response_month=month
	return "Flash flood" if month%2 else "Burst main"

static func physical_damage(sim: Dictionary,key: String,uid: String) -> bool:
	var row: Dictionary=sim.repairs.get(key,{})
	if uid=="" or row.get("phase","")!="assessment" or row.has("physical_uid"):return false
	row.physical_uid=uid
	return true

static func physical_closed(sim: Dictionary,key: String,uid: String,day: int) -> bool:
	var row: Dictionary=sim.repairs.get(key,{})
	if row.get("phase","")!="work_scheduled" or row.get("physical_uid","")!=uid or day<int(row.ready_day):return false
	row.phase="closed"
	row.closed_day=day
	sim.district_consequences.get_or_add(row.get("district","Citywide"),{})[key]="closed"
	return add_event(sim,"repair:"+key,day,"Physical reconstruction completed • "+str(row.type))
