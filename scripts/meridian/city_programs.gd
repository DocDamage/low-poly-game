extends RefCounted
## Native city event counters and repeatable afterword assignments.
## No separate save, cash award, location or activity simulation.
const PROGRAMS={
	"Public Ledger":{"description":"Build a credible public-service record with two paid Government shifts.","event":"job:Government","target":2,"app":"Jobs"},
	"Neighborhood Keeper":{"description":"Help three neighbors through real social interactions.","event":"social:help","target":3,"app":"Resident directory"},
	"Freight Reckoning":{"description":"Complete three new paid Delivery shifts.","event":"job:Delivery","target":3,"app":"Jobs"},
	"Harbor Renewal":{"description":"Complete three reef exhibits or successful water activities.","event":"marine","target":3,"app":"Destination calendar"},
	"Found Voices":{"description":"Complete two recitals or verified club dance-floor visits.","event":"music","target":2,"app":"Destination calendar"},
	"Sunday City":{"description":"Submit game plans for two different Harbor Kings fixtures that finish.","event":"football:managed","target":2,"app":"Football"},
	"Sound of Avalon":{"description":"Complete three music activities in the existing venues.","event":"music","target":3,"app":"Destination calendar"},
	"Unfinished Cases":{"description":"Close two new contact contracts by doing actual paid work.","event":"contract","target":2,"app":"Career contacts"}
}

static func data(sim: Dictionary) -> Dictionary:
	var p: Dictionary=sim.get_or_add("programs",{})
	p.get_or_add("counts",{})
	p.get_or_add("assignments",{})
	p.get_or_add("last_seen",{})
	p.get_or_add("credits",{})
	return p

static func credit(sim: Dictionary, kind: String, source: String, day: int, daily := false) -> bool:
	var p:=data(sim)
	if daily:
		var id:=kind+":"+source
		if int(p.last_seen.get(id,-1))>=day:return false
		p.last_seen[id]=day
	p.counts[kind]=int(p.counts.get(kind,0))+1
	# Keep a bounded recent log for the player, not a second journal.
	var log: Array=p.get_or_add("recent",[])
	log.push_front({"kind":kind,"source":source,"day":day})
	if log.size()>32:log.resize(32)
	return true

static func progress(sim: Dictionary, name: String) -> int:
	var p:=data(sim)
	var task: Dictionary=p.assignments.get(name,{})
	if task.is_empty():return 0
	var spec: Dictionary=PROGRAMS[name]
	return maxi(0,int(p.counts.get(spec.event,0))-int(task.baseline))

static func accept(sim: Dictionary, name: String, day: int) -> bool:
	if sim.get("governance",{}).is_empty() or not PROGRAMS.has(name):return false
	var p:=data(sim)
	if p.assignments.get(name,{}).get("status","")=="active":return false
	var spec: Dictionary=PROGRAMS[name]
	p.assignments[name]={"status":"active","day":day,"baseline":int(p.counts.get(spec.event,0))}
	return true

static func acknowledge(sim: Dictionary, name: String, day: int) -> bool:
	if not PROGRAMS.has(name):return false
	var p:=data(sim)
	var task: Dictionary=p.assignments.get(name,{})
	if task.get("status","")!="active" or progress(sim,name)<int(PROGRAMS[name].target):return false
	task.status="complete"
	task.closed_day=day
	p.credits[name]=int(p.credits.get(name,0))+1
	return true

static func activity(sim: Dictionary, key: String, day: int) -> void:
	match key:
		"Lagoon":credit(sim,"marine",key,day);credit(sim,"aquarium",key,day)
		"Lyric","Sydney","Mile":credit(sim,"music",key,day)
		"Bowl":credit(sim,"stadium",key,day)
		_:pass
