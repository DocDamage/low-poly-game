extends RefCounted
## Optional investigation. No insertion into the original lead or chapter arrays.
## Only 'data' is serialized. World positions are resolved against the loaded mask.
const GATES := ["West Rock", "East Rock", "Old Quarry"]
const DIVES := ["Lake Wintergreen Deep", "West River Deep", "East Shore Deep", "Lake Sterling Deep"]
const SHORE := ["Lake Wintergreen Shore", "West River Shore", "East Shore", "Lake Sterling Shore"]
const TITLES := ["The Brass Postmark", "Three Red Floats", "The Torn Coupling", "A Negative in Silver"]
const DEPTHS := [[.88], [.24, .52, .84], [.82, .84], [.91]]
const ACTIONS := [
	["Recover Ruth’s brass postmark"],
	["Start the flow meter", "Set the second float", "Record the current at the bottom"],
	["Read the left coupling", "Read the right coupling"],
	["Slide the plate out of its silver case"]
]
const CLUES := [
	"Nell  /  The postmark has no date. Just two drops of water and a bell. That’s the survey mark for Bell Pit.",
	"Anwar  /  The current reverses at the third float. Water was being pumped inland. Set the pump to INTAKE, then open the relief line.",
	"Bo  /  Those hooks fit. One car broke off in the Sound. The rest rolled downhill to a platform under the quarry.",
	"Ruth  /  Warm the plate in your palm. See the writing? Every line ends in a different front door. Someone was delivering the future."
]
const CAVES := ["bell_pit", "pump_room", "deep_station", "echo_vault"]
const GATE_FOR := [0, 2, 2, 1]
const ROOM_NAMES := ["Bell Pit", "Pump Room", "Deep Station", "Echo Vault"]
const CAVE_TASKS := ["Read the bell’s waterline", "Restore the relief line", "Match the mail car numbers", "Unlock the silent archive"]
const CAVE_TEXT := [
	"Otis  /  They rang the bell from below the tracks. The bell rope was dry. Someone had already diverted the flood.",
	"Anwar  /  That did it. There’s a paper tube in the relief pipe. Number 07 was hauling mail the night the water rose.",
	"Bo  /  Car 07 carried sixty letters. They’re all addressed to homes that hadn’t been built in 1928.",
	"Lena  /  The families at Westbrook inherited a promise of shelter. The letters prove it. Read the names on air or give each family their own sealed copy."
]
const INTRO := "Lena  /  A postbag arrived at the Green, still dripping. It came from a train that never reached the station. Meet Nell at the Wintergreen buoy."
const ENDINGS := [
	"Bea reads the housing promise over the air. The council recognizes the missing claims. Nia gets a seat at the hearing.",
	"June and Kit deliver the letters by hand. Each household can claim a room in private. The tenants’ kitchen reopens at the pier."
]
var data: Dictionary
var sites: Dictionary
var points: Array = []
var beds: Array = []
var stations: Array = []

func setup(record: Dictionary, locations: Dictionary, water):
	data = record
	sites = locations
	data.get_or_add("dives", {})
	data.get_or_add("rooms", {})
	data.get_or_add("log", [])
	beds.clear()
	points.clear()
	stations.clear()
	for i in DIVES.size():
		var center := place(DIVES[i])
		var xz := Vector2(center.x, center.z)
		center.y = water.bed_y(xz)
		beds.append(center)
		stations.append(Vector3(center.x, water.level_at(xz), center.z))
		var route := []
		for j in DEPTHS[i].size():
			var p := center + Vector3((-5. if j==0 else 5.) if i==2 else 0., 0., 2.7)
			xz = Vector2(p.x,p.z)
			var depth: float = water.water_depth(xz)
			p.y = water.level_at(xz) - maxf(0., minf(depth - 1.7, depth * DEPTHS[i][j]))
			route.append(p)
		points.append(route)

func place(key: String, forward := 0.) -> Vector3:
	var xy: Array = sites[key]
	return Vector3(xy[0], 0., xy[1] + forward)

func gate(i: int) -> Vector3:
	return place(GATES[i], 4.5)

func phase(i: int) -> int:
	return int(data.dives.get(DIVES[i], 0))

func done(i: int) -> bool:
	return phase(i) >= points[i].size()

func dive(i: int) -> Dictionary:
	if done(i):return {}
	var step := phase(i)
	return {"site":SHORE[i], "pos":points[i][step], "title":TITLES[i], "hint":ACTIONS[i][step],
		"kind":"dive", "index":i, "cave":"", "depth":stations[i].y - points[i][step].y}

func objective() -> Dictionary:
	if data.has("ending"):return {}
	if not data.get("opened",false):
		return {"site":"New Haven Green","pos":place("New Haven Green",7.),"title":"Dead Letters",
			"hint":"Open the wet postbag by the bandstand","kind":"start","cave":""}
	for i in DIVES.size():
		if not done(i):return dive(i)
		if not data.rooms.has(CAVES[i]):
			return {"site":GATES[GATE_FOR[i]],"pos":gate(GATE_FOR[i]),"title":ROOM_NAMES[i],
				"hint":CAVE_TASKS[i],"kind":"room","cave":CAVES[i],"index":i}
	return {"site":"Wooster Square","pos":place("Wooster Square",7.),"title":"The last delivery",
		"hint":"Meet the families by the apizza stand","kind":"choice","cave":""}

func nearby(pos: Vector3, room: String, swimming: bool, depth: float) -> Dictionary:
	# The four salvage jobs can also be done before starting the investigation.
	if swimming:
		for i in DIVES.size():
			if done(i):continue
			var target := dive(i)
			if depth > 1. and pos.distance_to(target.pos) <= 3.6:return target
		return {}
	var target := objective()
	if target.is_empty():return {}
	if room!="":
		if target.cave==room:return target
	elif target.kind in ["start","choice"] and pos.distance_to(target.pos)<5.8:
		return target
	return {}

func resolve(target: Dictionary, answer := -1) -> Dictionary:
	if target.is_empty():return {}
	# Recheck IDs even if a phone callback arrived twice or after a reload.
	var i := int(target.get("index",0))
	if target.kind=="dive":
		if done(i) or target.pos!=dive(i).pos:return {}
	elif target != objective():return {}
	var line := ""
	var cash := 0
	var news := ""
	match target.kind:
		"start":
			data.opened = true
			line = INTRO
		"dive":
			data.dives[DIVES[i]] = phase(i)+1
			if done(i):
				cash = [95,130,145,175][i]
				line = CLUES[i]
			else:
				line = "Nell  /  "+str(ACTIONS[i][phase(i)])+". Follow the amber survey light."
		"room":
			if i==1 and answer!=1:return {"retry":"The pipe is filling. Check Anwar’s notes about the direction of flow."}
			if i==2 and answer!=0:return {"retry":"The couplings tell you which car was carrying the post."}
			data.rooms[target.cave] = true
			line = CAVE_TEXT[i]
			cash = 90
		"choice":
			if answer not in [0,1]:return {}
			data.ending = "public" if answer==0 else "private"
			line = ENDINGS[answer]
			news = ["The Record prints the railway housing agreement", "Sixty sealed letters arrive at Westbrook"][answer]
			cash = 300
	data.log.push_front(line)
	return {"message":line,"cash":cash,"news":news}

func options(target: Dictionary) -> Array:
	if target.kind=="choice":return ["Read the letters on air", "Deliver them in private"]
	if target.kind=="room":
		if target.index==1:return ["Discharge to the river", "Intake, then relief", "Close the inlet"]
		if target.index==2:return ["Car 07", "Car 60", "Car 19"]
	return []

func apply_story(story):
	# Supports solving the mystery in Citizen first and entering Story later.
	if not data.has("ending") or not story.active():return
	var d = story.state()
	if d.has("letters_outcome"):return
	var public_record: bool = data.ending=="public"
	d.letters_outcome = data.ending
	d.evidence.push_front("Dead Letters  /  "+ENDINGS[0 if public_record else 1])
	var who := "Nia" if public_record else "Kit"
	story.adjust(who, 2)
	if public_record:
		var names: Array = d.get_or_add("campaigners",[])
		if who not in names:
			names.append(who)
			d.votes+=1
		story.send(who,"I have the signatures. I’ll stand with you at the Green.")
	else:
		var book = story.trade().book("pier_sushi")
		book.reserve+=350
		book.closed=false
		story.send(who,"The families put $350 into Eddie’s kitchen. He’s feeding us all tonight.")
	story.dirty()

static func changed_line(id: String, result: String) -> String:
	if result=="":return ""
	match id:
		"motel":
			return " You put those letters on air. Now I have to answer for every door." if result=="public" else " I watched you delivering those letters. You knocked on every door."
		"rescue":
			return " The names on Bea’s broadcast tell us which families to look for." if result=="public" else " The passengers recognize the wax seals. They follow you out in pairs."
		"lastmeal":
			return " Nia brought the newspaper. Sixty names, one table." if result=="public" else " The families kept this place open. Tonight, they eat for free."
	return ""
