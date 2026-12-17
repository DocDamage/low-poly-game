extends RefCounted
## Original-fiction organizations, districts and consequences. Affiliation
## never determines guilt. Influence derives from actual completed contracts.
const GROUPS={
	"mercer":{"name":"Mercer Freight Circle","district":"Waterfront","route":"street","job":"Delivery"},
	"foundry":{"name":"Foundry Brokers","district":"Ironworks","route":"street","job":"Mechanic"},
	"holt":{"name":"Holt Civic Investigations","district":"Civic district","route":"law","job":"Government"},
	"cooperative":{"name":"Avalon Neighborhood Cooperative","district":"Fairhaven","route":"independent","job":"Retail"}
}
static func data(sim:Dictionary)->Dictionary:
	var d:Dictionary=sim.get_or_add("organizations",{})
	d.get_or_add("standing",{})
	d.get_or_add("districts",{})
	d.get_or_add("hearings",{})
	return d

static func group(contract:Dictionary)->String:
	if contract.get("route","")=="street":
		return "foundry" if contract.get("job","")=="Mechanic" else "mercer"
	if contract.get("route","")=="law":return "holt"
	return "cooperative"

static func complete(sim:Dictionary,contract:Dictionary,day:int)->void:
	var d:=data(sim)
	var id:=group(contract)
	var g:Dictionary=GROUPS[id]
	var row:Dictionary=d.standing.get_or_add(id,{"contracts":0,"trust":0})
	row.contracts+=1
	row.trust=clampi(int(row.trust)+1,-10,20)
	var district:Dictionary=d.districts.get_or_add(g.district,{"influence":{},"scrutiny":0})
	district.influence[id]=mini(20,int(district.influence.get(id,0))+1)
	if contract.get("conduct","ordinary")=="questionable":
		district.scrutiny=mini(10,int(district.scrutiny)+2)
		d.hearings[str(contract.id)]={"group":id,"district":g.district,"day":day,"status":"pending"}

static func resolve(sim:Dictionary,id:String,action:String)->bool:
	var d:=data(sim)
	var hearing:Dictionary=d.hearings.get(id,{})
	if hearing.is_empty() or hearing.status!="pending":return false
	var territory:Dictionary=d.districts[hearing.district]
	var standing:Dictionary=d.standing[hearing.group]
	hearing.status="referred" if action=="cooperate" else "withdrawn"
	territory.scrutiny=maxi(0,int(territory.scrutiny)-1)
	standing.trust=maxi(-10,int(standing.trust)-1)
	return true
