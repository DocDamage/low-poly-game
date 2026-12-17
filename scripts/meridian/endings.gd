extends RefCounted
## Explicit, reviewable eligibility and atomic narrative commit. No player cash,
## world lot, or legacy ballot side effects are performed by the planner.
const CIVIC=["green","vale","mayor","shadow","trustee"]
const PERSONAL=["home","present","past","bridge"]
const LABELS={"green":"Public Trust","vale":"Accountable Development","mayor":"Citizen Mayor","shadow":"Shadow Ledger","trustee":"Emergency Trusteeship","home":"Return home","present":"Stay in New Avalon","past":"Live in 1928","bridge":"Reconnect both years"}
const CATEGORIES={
	"historical":["PHOTO_AUTH","TRUST_CLAUSE","PROOF_ARCHIVE","ORIGINAL_TRUST_SIGNED"],
	"physical_signal":["PROOF_PHYSICAL_1","PROOF_WRECK","PROOF_CONTINUITY_1","PROOF_SIGNAL_1","PROOF_SIGNAL_2"],
	"procurement":["PROCUREMENT","BOND_LEDGER","CONSPIRACY_REVEALED"],
	"human_impact":["HOUSING_1","HOUSING_DELIVERED","PASSENGER_ROSTER","PASSENGERS_SAFE"]
}
const ROUTES=["R2","R3","R4","R5","R7","R8"]
const ANCHORS=["Lake","Print works","Depot","Beach"]
const EPILOGUES={
	"home":"Frankie waits at Union with a return ticket. You make one last trip home and come back to a city that finally has tomorrow.",
	"present":"June gives you the other key. Your name belongs on the mailbox, and your future belongs to you.",
	"past":"Ruth sets the plate on the counter. The year is 1928. The historical corridor is your epilogue; the modern city remains saved in memory.",
	"bridge":"Two platforms, one dawn. June and Ruth share a cup of tea. The verified passage can open again under your supervision."
}

static func state(d: Dictionary) -> Dictionary:
	var e: Dictionary=d.get_or_add("finale",{})
	e.get_or_add("selected",CATEGORIES.keys())
	e.get_or_add("rating",0)
	e.get_or_add("civic_intent","")
	e.get_or_add("personal_intent","")
	e.get_or_add("commit",{})
	e.get_or_add("anchors",[])
	e.get_or_add("passengers_safe",0)
	e.get_or_add("meridian_off",false)
	e.get_or_add("stable",false)
	e.get_or_add("mercer_active",false)
	e.get_or_add("handoff","")
	e.get_or_add("safeguards",false)
	e.get_or_add("public_budget",false)
	e.get_or_add("ward_disposition","")
	return e

static func reviewable(d: Dictionary, category: String) -> bool:
	var count=0
	var objectives: Array=[]
	for proof in CATEGORIES.get(category,[]):
		var record: Dictionary=d.get("evidence",{}).get(proof,{})
		var id: String=record.get("objective","")
		if id!="" and id not in objectives and id in d.get("completed",[]):
			# Separate reviewed provenance from evidence that was never completed.
			objectives.append(id)
			count+=1
	return count>=2

static func rating(d: Dictionary) -> int:
	var e:=state(d)
	var total=0
	for category in CATEGORIES:
		if category in e.selected and reviewable(d,category):total+=1
	e.rating=total
	return total

static func endorsements(d: Dictionary) -> int:
	# Explicit completed civic contacts + continuing trust; not arbitrary vote grants.
	var count=0
	for person in ["Nia","Kit","Eddie","Lena","Ada","Wren","Bea","Vale"]:
		if int(d.get("bonds",{}).get(person,0))>=2:count+=1
	return count

static func street_count(d: Dictionary) -> int:
	var total=0
	for key in ROUTES:
		if d.get("routes",{}).get(key,"")=="street":total+=1
	return total

static func proof(d: Dictionary, id: String) -> bool:
	return d.get("evidence",{}).has(id)

static func civic_lock(d: Dictionary, id: String) -> String:
	var e:=state(d)
	var score:=rating(d)
	var housing:=proof(d,"SAFE_HOUSING_PLAN") and proof(d,"HOUSING_DELIVERED")
	match id:
		"trustee":return ""
		"green":
			if score<2:return "Requires two reviewable categories."
			if endorsements(d)<2:return "Requires two civic contacts with trust 2."
			if not housing or not proof(d,"MARKET_PLAN") or not proof(d,"TENANT_PLAN"):return "Requires safe housing and market plans."
		"vale":
			if score<2:return "Requires two reviewable categories."
			if not housing or not e.safeguards:return "Requires signed safeguards and safe housing."
		"mayor":
			if score<3:return "Requires three reviewable categories."
			if endorsements(d)<4:return "Requires four civic contacts with trust 2."
			if not e.public_budget:return "Requires the accountable public budget."
		"shadow":
			if street_count(d)<3:return "Requires three street route choices."
			if not e.mercer_active or e.handoff=="legal" or e.handoff=="independent":return "Requires an active Mercer agreement without a severing handoff."
			if not proof(d,"PROCUREMENT") or not proof(d,"BOND_LEDGER"):return "Requires duplicate procurement corroboration."
			if int(e.passengers_safe)!=60:return "Requires all sixty confirmations."
		_:return "Unknown civic plan."
	return ""

static func personal_lock(d: Dictionary, id: String) -> String:
	var e:=state(d)
	if int(e.passengers_safe)!=60 or not e.meridian_off or not e.stable:return "Requires sixty confirmed safe, private relay disabled, stable corridor."
	match id:
		"home","present":return ""
		"past":
			if not proof(d,"HISTORY_VISITED"):return "Requires verified historical crossing."
		"bridge":
			for anchor in ANCHORS:
				if anchor not in e.anchors:return "Requires all four original mystery anchors."
			if int(d.bonds.get("June",0))<2 or int(d.bonds.get("Ruth",0))<2:return "Requires June and Ruth trust of at least 2."
			if not proof(d,"STABILITY_KNOWLEDGE") or not proof(d,"EARTH_GRAPH"):return "Requires independently reviewed stability."
		_:return "Unknown residence."
	return ""

static func select_civic(d: Dictionary,id: String) -> bool:
	var e:=state(d)
	if not e.commit.is_empty() or civic_lock(d,id)!="":return false
	e.civic_intent=id
	return true

static func select_personal(d: Dictionary,id: String) -> bool:
	var e:=state(d)
	if not e.commit.is_empty() or personal_lock(d,id)!="":return false
	e.personal_intent=id
	return true

static func commit(d: Dictionary,day: int) -> bool:
	var e:=state(d)
	if not e.commit.is_empty():return false
	if civic_lock(d,str(e.civic_intent))!="" or personal_lock(d,str(e.personal_intent))!="":return false
	# One immutable initial decision snapshot; subsequent reform is separate.
	e.commit={"civic":e.civic_intent,"personal":e.personal_intent,"day":day,"rating":rating(d),"ward":e.ward_disposition,"routes":d.routes.duplicate(true),"privacy":d.privacy.duplicate(true)}
	return true
