extends RefCounted
## Fictional conduct decisions on top of native paid shifts. Affiliation is
## unchanged; accepting a questionable contract is not a real-world instruction.
static func data(sim: Dictionary) -> Dictionary:
	var paths: Dictionary=sim.get_or_add("career_paths",{})
	paths.get_or_add("lawful",0)
	paths.get_or_add("street",0)
	paths.get_or_add("scrutiny",0)
	paths.get_or_add("cases",{})
	return paths

static func available(sim: Dictionary, route: String, conduct: String) -> bool:
	if conduct=="ordinary":return true
	if conduct!="questionable" or route!="street" or sim.get("affiliation","")!="street":return false
	var d:=data(sim)
	for record in d.cases.values():
		if record.status in ["pending","review"]:return false
	return true

static func complete(sim: Dictionary, contract: Dictionary, day: int) -> String:
	var d:=data(sim)
	if contract.get("conduct","ordinary")!="questionable":
		d.lawful+=1
		return ""
	d.street+=1
	d.scrutiny=mini(10,int(d.scrutiny)+2)
	var key:=str(contract.id)
	d.cases[key]={"status":"pending","opened":day,"ready_day":day+1,"subject":"Disputed fictional contract authorization"}
	return key

static func advance(sim: Dictionary, day: int) -> void:
	for record in data(sim).cases.values():
		if record.status=="pending" and day>=int(record.ready_day):record.status="review"

static func respond(sim: Dictionary, id: String, action: String, day: int) -> bool:
	var d:=data(sim)
	var row: Dictionary=d.cases.get(id,{})
	if row.get("status","")!="review":return false
	if action=="cooperate":
		row.status="referred"
		d.scrutiny=maxi(0,int(d.scrutiny)-1)
	elif action=="withdraw":
		row.status="withdrawn"
		d.scrutiny=maxi(0,int(d.scrutiny)-1)
	else:return false
	row.closed_day=day
	preload("res://scripts/meridian/factions.gd").resolve(sim,id,action)
	return true

static func tier(count: int) -> String:
	return "Senior" if count>=6 else ("Established" if count>=3 else ("Initiate" if count>0 else "New contact"))
