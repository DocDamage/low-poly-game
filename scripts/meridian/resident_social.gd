extends RefCounted
## The existing physical resident profile is authoritative. Social actions share
## the original daily conversation limit and never spawn duplicate characters.
const APPROACHES=["Say hello","Help out","Argue","Apologize","Ask on a date","End relationship"]

static func standing(p: Dictionary) -> String:
	var trust:int=p.get("trust",0)
	if p.get("dating",false):return "Partner" if trust>=3 else "Relationship strained"
	if trust>=5:return "Close friend"
	if trust>=2:return "Friend"
	if trust<=-3:return "Rival"
	if trust<0:return "Tense"
	return "Neighbor"

static func options(p: Dictionary) -> Array:
	var out:Array=["Say hello","Help out","Argue"]
	if int(p.get("trust",0))<0:out.append("Apologize")
	if p.get("dating",false):out.append("End relationship")
	elif int(p.get("age",0))>=18 and int(p.get("trust",0))>=4 and int(p.get("spouse",-1))<0:
		out.append("Ask on a date")
	return out

static func talk(p: Dictionary, topic: String, day: int) -> Dictionary:
	if topic not in options(p) or int(p.get("last_chat",-1))>=day:return {}
	var trust:int=p.get("trust",0)
	var temperament:String=p.get("trait","")
	var delta:=1
	var reply: String
	match topic:
		"Say hello":
			delta=1 if trust>=0 else 0
			reply="Good seeing you." if trust>=0 else "Let's keep it civil."
		"Help out":
			delta=2 if temperament in ["Thrifty","Ambitious"] or float(p.get("energy",100))<30 else 1
			reply="I needed that. Thanks."
		"Argue":
			delta=-2 if temperament in ["Outgoing","Ambitious"] else -1
			reply="That's not how I see it. Give me some space."
		"Apologize":
			delta=2
			reply="I appreciate you saying that."
		"Ask on a date":
			p.dating=true
			reply="I'd like that. Let's take it one day at a time."
		"End relationship":
			p.dating=false
			delta=-1
			reply="I understand. Let's give each other some time."
	p.last_chat=day
	p.trust=clampi(trust+delta,-10,10)
	p.social=clampf(float(p.get("social",0))+(10 if delta>=0 else -8),0,100)
	p.last_conversation={"topic":topic,"reply":reply,"day":day}
	return {"delta":int(p.trust)-trust,"reply":reply,"topic":topic}

## Each physical encounter may change both residents' continuing relationship.
## Bound the per-person list; the native census index identifies actual profiles.
static func neighbor(p: Dictionary, other: int, friendly: bool, day: int) -> int:
	var links: Dictionary=p.get_or_add("neighbor_bonds",{})
	var key:=str(other)
	var row: Dictionary=links.get(key,{"score":0,"day":-1})
	if int(row.day)>=day:return int(row.score)
	if links.size()>=12 and not links.has(key):
		var oldest: String=str(links.keys()[0])
		for candidate in links:
			if int(links[candidate].day)<int(links[oldest].day):oldest=str(candidate)
		links.erase(oldest)
	row.score=clampi(int(row.score)+(1 if friendly else -1),-5,5)
	row.day=day
	links[key]=row
	return int(row.score)
