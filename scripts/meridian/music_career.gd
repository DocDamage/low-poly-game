extends RefCounted
## A career around actual native music challenges. Acts are original fictional
## booking roster entries, not claims of recorded tracks or animated bands.
const ACTS=[
	["The Copper Lines","Rock","Guitar, bass, drums, vocals"],
	["Marina Static","Indie rock","Guitar, synth, drums, vocals"],
	["After Nine","R&B","Lead and harmony vocals, keys, bass"],
	["Velvet Junction","Soul / R&B","Vocals, keys, guitar, drums"],
	["Pier Pressure","Hip-hop","MC, DJ, sampler"],
	["Northbound Cipher","Hip-hop","Two MCs, DJ"],
	["Blue Hour Quartet","Jazz","Piano, bass, drums, saxophone"],
	["Tessellate","Synth-pop","Vocals, synths, drum pads"]
]
const SITES=["Lyric","Sydney","Mile"]
static func data(sim:Dictionary)->Dictionary:
	var d:Dictionary=sim.get_or_add("music_career",{})
	d.get_or_add("rehearsals",0)
	d.get_or_add("last_rehearsal",{})
	d.get_or_add("releases",[])
	d.get_or_add("booking",{})
	d.get_or_add("shows",[])
	d.get_or_add("reputation",0)
	d.get_or_add("release_baseline",0)
	return d

static func act(day:int)->Array:
	return ACTS[posmod(int(day/7),ACTS.size())]

static func next_friday(day:int)->int:
	return day+posmod(4-posmod(day,7),7)+ (7 if day%7==4 else 0)

static func book(sim:Dictionary,uid:String,key:String,day:int)->bool:
	var d:=data(sim)
	if uid=="" or key not in SITES or not d.booking.is_empty() or d.rehearsals<2:return false
	d.booking={"venue":uid,"key":key,"day":next_friday(day) if key=="Lyric" else day+1,"start":19,"end":23}
	return true

static func cancel(sim:Dictionary)->void:
	data(sim).booking={}

static func record(sim:Dictionary,uid:String,key:String,day:int,hour:float)->String:
	if uid=="" or key not in SITES:return ""
	var d:=data(sim)
	var booking:Dictionary=d.booking
	if booking.get("venue","")==uid and booking.get("key","")==key and int(booking.get("day",-1))==day and hour>=float(booking.start) and hour<float(booking.end):
		d.shows.push_front({"venue":uid,"day":day,"release":d.releases.size()})
		if d.shows.size()>24:d.shows.resize(24)
		d.reputation=int(d.reputation)+2
		d.booking={}
		return "show"
	if int(d.last_rehearsal.get(uid,-1))>=day:return ""
	d.last_rehearsal[uid]=day
	d.rehearsals=int(d.rehearsals)+1
	return "rehearsal"

static func release(sim:Dictionary,day:int)->bool:
	var d:=data(sim)
	if int(d.rehearsals)-int(d.release_baseline)<3:return false
	d.release_baseline=d.rehearsals
	d.releases.push_front({"title":"Avalon Sessions %02d"%(d.releases.size()+1),"day":day})
	d.reputation=int(d.reputation)+1
	return true

static func tick(sim:Dictionary,day:int)->String:
	var booking:Dictionary=data(sim).booking
	if booking.is_empty():return ""
	if day>int(booking.day):
		cancel(sim)
		return "Music booking expired • reschedule with the venue"
	if day==int(booking.day) and not booking.get("announced",false):
		booking.announced=true
		return "Your music booking is tonight • 19:00–23:00"
	return ""
