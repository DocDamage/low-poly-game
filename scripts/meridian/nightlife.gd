extends RefCounted
## Chapter Three uses the five original entertainment landmark interiors.
## The receipt is created only by the native attraction's completion callback.
const STOPS={
	"X05_O01":["Pearl","The Neon Pearl","Conduct the light show","Dex","See the venue's projection controls. Remy's technician kept the permission-cleared cue sheet: the signal jumped backwards, though the instruments kept playing."],
	"X05_O02":["Mile","Mirage Mile","Join the street performers","Mira","The street musicians confirmed the independent timing. Frame seven repeats on the held pulse. Which reference agrees?"],
	"X05_O03":["Flush","Royal Flush Club","Pair the suits","Dex","The club's shift roster uses suits as private staff identifiers. The crew confirms a normal exit; retain Remy's timestamp, not the guest or staff names."],
	"M12_O02":["Cactus","Lucky Succulent","Plan the desert revue","Sol","The revue's budget ledgers list the same lighting equipment on two shows. Sol's tape confirms two short calls and one held. Which phrase matches?"],
	"M12_O03":["Dice","Paradice Palace","Paradice • Stop the reels","Bea","The timing test is free and takes no stake. The technician permits either a redacted equipment timing log or an approved signed statement. No audience names."]
}
static func uid(key:String)->String:return "avalon_"+key
static func stop(id:String)->Array:return STOPS.get(id,[])
static func venue(world,id:String):
	var s:=stop(id)
	if s.is_empty():return null
	var o=world.get_object(uid(s[0]))
	if valid(o,s[0]):return o
	# Respect a manually placed copy instead of duplicating the venue.
	var ids:Array=world.objects.keys()
	ids.sort()
	for id_key in ids:
		o=world.get_object(id_key)
		if valid(o,s[0]):return o
	return null

static func valid(o,key:String)->bool:
	return o!=null and o.visible and not o.missing and o.asset_id=="@site/Landmark/"+key

static func scene(world,id:String,base:Array)->Array:
	var s:=stop(id)
	if s.is_empty() or base.is_empty():return base
	var result:=base.duplicate(true)
	result[1]=s[3]
	if venue(world,id):
		result[0]=s[1]
		result[2]=s[4]+" First complete the native "+s[2]+" activity here; then file the comparison."
	else:
		result[0]="Neon Mile"
		result[2]="Venue unavailable in this world. Review the authorized archived "+s[1]+" record here instead. This is not a completed attraction. "+s[4]
	return result

static func count(player:Dictionary,site_uid:String,key:String)->int:
	return int(player.get("venue_activities",{}).get(site_uid,{}).get(key,0))

static func credit(player:Dictionary,site_uid:String,key:String,asset_id:String)->bool:
	if key not in ["Pearl","Mile","Flush","Cactus","Dice"] or site_uid.is_empty() or asset_id!="@site/Landmark/"+key:return false
	var receipts:Dictionary=player.get_or_add("venue_activities",{}).get_or_add(site_uid,{})
	receipts[key]=int(receipts.get(key,0))+1
	return true

static func prepare(data:Dictionary,player:Dictionary,id:String,world)->void:
	var site=venue(world,id)
	if not site:return
	var key:String=stop(id)[0]
	var saved:Dictionary=data.get("nightlife_work",{})
	if saved.get("objective","")==id and saved.get("uid","")==site.uid:return
	data.nightlife_work={"objective":id,"uid":site.uid,"baseline":count(player,site.uid,key)}

static func ready(data:Dictionary,player:Dictionary,id:String,site_uid:String)->bool:
	var s:=stop(id)
	if s.is_empty():return false
	var saved:Dictionary=data.get("nightlife_work",{})
	return saved.get("objective","")==id and saved.get("uid","")==site_uid and count(player,site_uid,s[0])>int(saved.get("baseline",0))

static func front(site,world)->Vector3:
	var at:Vector3=site.position+site.basis.orthonormalized().z*(site.size.z*absf(site.scale.z)*.5+3.0)
	at.y=world.ground_y(Vector2(at.x,at.z))
	return at
