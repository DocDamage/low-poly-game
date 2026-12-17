extends RefCounted
## Each civic resolution has a different authored continuation. Only actual
## new native activities satisfy the middle act; dialogue alone cannot.
const EPISODES={
	"green":{"title":"The Open Register","who":"Nia","place":"Council","event":"job:Government","target":2,"app":"Jobs","district":"Civic district","brief":"The first public trust hearing is full. People are afraid the city will publish their names along with the figures. Help the clerks finish two real public-service shifts; then we'll decide how to release the findings.","final":"The register is ready. The totals can be checked without exposing a single tenant. How do you want to present it?"},
	"vale":{"title":"A Building With Its Lights On","who":"Vale","place":"Green","event":"job:Construction","target":2,"app":"Jobs","district":"Westbrook","brief":"The new development charter is worth nothing if people can't find someone to repair a door. Complete two legitimate construction shifts. We'll bring the workforce record back to the neighborhood.","final":"The work was real. We have a record, not a rendering. Do we release the progress summary publicly or let the residents review it first?"},
	"mayor":{"title":"The Mayor's Other Phone","who":"Bea","place":"Lyric","event":"social:help","target":3,"app":"Resident directory","district":"Civic district","brief":"The press office has five phones and none of them rings when ordinary people need help. Meet three neighbors and actually help. We'll turn their concerns into an accountable civic report.","final":"A mayor can't fix a city with a photo opportunity. We can hold an open listening session or protect the residents' privacy. Which first?"},
	"shadow":{"title":"No More Favors","who":"Sal","place":"Wharf","event":"contract","target":2,"app":"Career contacts","district":"Waterfront","brief":"Mercer's people want the old favors back. The crew wants to be paid. Finish two contact contracts through genuine work; nobody gets to call an unsigned promise a receipt.","final":"We have completed work and witnesses. Do we publish the clean account or keep the workers' identifying records sealed?"},
	"trustee":{"title":"The City That Stayed","who":"Cal","place":"Lake","event":"marine","target":2,"app":"Destination calendar","district":"Waterfront","brief":"The trustees promised stability, not a permanent emergency. Complete two real waterfront or aquarium activities. Find out whether the city can use its shoreline again.","final":"The shoreline is alive again, but that's not a clean bill of health. Do we publish the activity record or ask local residents to review it first?"}
}
static func spec(sim:Dictionary)->Dictionary:
	var gov:Dictionary=sim.get("governance",{})
	if gov.get("personal","")=="past":return {}
	return EPISODES.get(gov.get("civic",""),{})

static func data(sim:Dictionary)->Dictionary:return sim.get_or_add("ending_episode",{})

static func begin(sim:Dictionary,day:int,choice:int)->bool:
	var s:=spec(sim)
	var d:=data(sim)
	if s.is_empty() or not d.is_empty() or choice not in [0,1]:return false
	var p:Dictionary=sim.get_or_add("programs",{}).get_or_add("counts",{})
	d.merge({"status":"active","baseline":int(p.get(s.event,0)),"day":day,"approach":"public briefing" if choice==0 else "private briefing"})
	return true

static func progress(sim:Dictionary)->int:
	var s:=spec(sim)
	var d:=data(sim)
	if s.is_empty() or d.is_empty():return 0
	var count:int=sim.get("programs",{}).get("counts",{}).get(s.event,0)
	return maxi(0,count-int(d.baseline))

static func close(sim:Dictionary,day:int,choice:int)->bool:
	var s:=spec(sim)
	var d:=data(sim)
	if s.is_empty() or d.get("status","")!="active" or progress(sim)<int(s.target) or choice not in [0,1]:return false
	d.status="complete"
	d.disposition="Public summary" if choice==0 else "Resident-first private review"
	d.closed_day=day
	sim.get_or_add("district_consequences",{}).get_or_add(s.district,{})["ending_episode"]=d.disposition
	return true
