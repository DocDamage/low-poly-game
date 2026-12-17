extends SceneTree
## Exercise actual pilot callbacks using test doubles for existing game services.
## These are test-only; no scene/assets are substituted in production.
const Pilot=preload("res://scripts/meridian/pilot.gd")
const Nightlife=preload("res://scripts/meridian/nightlife.gd")
const Book=preload("res://scripts/story/avalon_book.gd")

class World:
	var objects={}
	func ground_y(_p):return 0.
	func get_object(id):return objects.get(id)
class Venue:
	var uid=""
	var asset_id=""
	var visible=true
	var missing=false
	var position=Vector3(1374,0,-343)
	var basis=Basis.IDENTITY
	var size=Vector3(52,20,134)
	var scale=Vector3.ONE
class Editor:
	var world=World.new()
class Hud:
	var ed=Editor.new()
class Camera:
	var mode="Walk"
	var current=Vector3.ZERO
	var room=null
	var room_uid=""
	var hour=7.
	var speed=0.
	var activity=null
	var shift={}
class Phone:
	var trip=null
	var movie=null
	var page=""
	func open(tab):page=tab
	func close():page=""
	func change(text):page=text
class View:
	var cb: Callable
	var speaker=""
	var choices=[]
	var photos=0
	func dialogue(who,_words,options,callback,_show_plate=false,_framing="conversation"):
		speaker=who
		choices=options
		cb=callback
	func title(_words):pass
	func photograph():photos+=1
class Activities:
	var active_id=""
	func target_place():return active_id
	func start(id):active_id=id
class Story:
	var d={"chapter":0,"index":0,"era":0,"intro":true,"end":false}
	var c={"day":1,"expedition_sites":{"New Haven Green":[-16,-548],"Lake Wintergreen Shore":[0,-1504]},"expeditions":{"letters":{"opened":false,"dives":{}}}}
	var p={"rank_by_job":{"Taxi":0,"Restaurant":0},"cash":100}
	var phone=Phone.new()
	var cam=Camera.new()
	var hud=Hud.new()
	var ui=View.new()
	var activities=Activities.new()
	var zone=""
	var driving=false
	var side=""
	var contact=""
	var last=""
	var saves=0
	func state():return d
	func city():return c
	func player():return p
	func active():return true
	func dirty(_checkpoint=false):saves+=1
	func notify(msg):last=msg
	func overlapping():return cam.hour>=7. and cam.hour<7.75 and c.day==1
	func start_trip():cam.shift={"duty":"Taxi","story":true}
	func enter_zone(which):zone=which;cam.current=Book.MAP.Concourse
	func outside(pos):zone="";cam.current=pos;cam.mode="Walk"
	func sync_meridian_chapter():
		var objective=preload("res://scripts/meridian/campaign.gd").current(d.meridian)
		d.chapter=int(objective.get("chapter",8))-1
		d.index=0
	func begin_train():driving=true;enter_zone("tube")
	func complete_meridian(result,_line):d.end=true;d.future=result.civic;d.belong=result.personal
	func exit_zone():zone="";cam.current=Book.MAP.Union

var failures=0
var checks=0
func check(ok,what):
	checks+=1
	if not ok:
		failures+=1
		push_error(what)

func _initialize():
	var story=Story.new()
	var pilot=Pilot.new()
	pilot.setup(story)
	for spec in Nightlife.STOPS.values():
		var venue=Venue.new()
		venue.uid=Nightlife.uid(spec[0])
		venue.asset_id="@site/Landmark/"+spec[0]
		story.hud.ed.world.objects[venue.uid]=venue
		Nightlife.credit(story.p,venue.uid,spec[0],venue.asset_id)
	check(not pilot.foreground(),"before Story initialization")
	check(pilot.adopt() and pilot.foreground(),"default main Story adopted automatically")
	story.cam.current=Vector3(9999,0,9999)
	pilot.interact()
	check(story.phone.page=="Story" and int(pilot.data().cursor)==0,"remote investigation refused")
	for index in 168:
		var objective=pilot.current()
		check(not objective.is_empty(),"current objective exists")
		if objective.id=="M07_O01":
			pilot.progression.select_route("street")
			check(pilot.row()[0]=="Wharf","street branch physically selects wharf")
		if objective.id=="M12_O01":
			pilot.progression.select_route("law")
			check(pilot.row()[0]=="Lyric","legitimate branch selects Lyric")
		if objective.id=="M18_O01":pilot.progression.select_route("street")
		if objective.id=="M22_O01":pilot.progression.select_route("law")
		if objective.id=="M32_O01":pilot.progression.select_route("independent")
		if objective.id=="M38_O01":pilot.progression.select_route("independent")
		var scene=pilot.row()
		check(Book.PEOPLE.has(scene[1]),"existing cast member "+str(scene[1]))
		story.cam.current=pilot.target()
		check(story.cam.current.is_finite(),"finite target "+objective.id)
		if pilot.raw_place()!=pilot.place():
			pilot.interact()
			story.cam.current=pilot.target()
			check(pilot.raw_place()==pilot.place(),"actual zone transition "+objective.id)
		if objective.id=="M02_O02":
			pilot.tick()
			check(pilot.current().id=="M02_O02","paid shift gate")
			story.p.rank_by_job.Taxi=1
			pilot.tick()
		elif objective.id=="M05_O01":
			pilot.event("fish")
			pilot.tick()
			check(pilot.current().id=="M05_O01","one catch doesn't pass")
			pilot.event("fish")
			pilot.tick()
		elif objective.id=="M06_O01":
			pilot.tick()
			pilot.activity_result("crane",5,0)
			check(pilot.current().id==objective.id,"failed crane not accepted")
			pilot.activity_result("crane",400,20)
			check(pilot.data().provenance.M06_O01=="native_crane","actual crane provenance")
		elif objective.id=="M07_O01":
			pilot.tick()
			story.p.rank_by_job.Delivery=1
			pilot.tick()
			check(pilot.current().id==objective.id,"non-fish delivery does not meet street requirement")
			pilot.event("freight")
			pilot.tick()
			check(pilot.data().routes.R2=="street","street route persisted")
		elif objective.id=="X04_O01":
			pilot.tick()
			check(pilot.current().id==objective.id,"old paid Delivery cannot satisfy fresh shift")
			story.p.rank_by_job.Delivery=2
			pilot.tick()
		elif objective.id=="M08_O01":
			pilot.tick()
			check(pilot.current().id==objective.id,"postbag not granted")
			story.c.expeditions.letters.opened=true
			pilot.tick()
		elif objective.id=="M08_O02":
			pilot.interact()
			story.ui.cb.call(1)
			check(pilot.current().id==objective.id,"no unearned postmark")
			pilot.interact()
			story.ui.cb.call(0)
			check(pilot.data().provenance.M08_O02=="certified_shore_review","source explicitly recorded")
		elif objective.id=="M11_O02":
			story.cam.hour=8.
			pilot.interact()
			story.ui.cb.call(1)
			check(pilot.current().id==objective.id,"not a real overlap")
			story.cam.hour=7.
			pilot.interact()
			story.ui.cb.call(1)
			check(pilot.data().provenance.M11_O02=="native_overlap","real overlap verified")
		elif Nightlife.STOPS.has(objective.id):
			var venue=Nightlife.venue(story.hud.ed.world,objective.id)
			check(pilot.place()==Nightlife.STOPS[objective.id][1] and not pilot.near(),"real venue entry required")
			story.cam.room=RefCounted.new()
			story.cam.room_uid="some_other_venue"
			check(not pilot.near(),"wrong room disallowed")
			story.cam.room_uid=venue.uid
			check(pilot.near(),"correct room recognized")
			pilot.tick()
			pilot.interact()
			story.ui.cb.call(maxi(0,int(scene[4])))
			check(pilot.current().id==objective.id,"old native completion cannot advance")
			Nightlife.credit(story.p,venue.uid,Nightlife.STOPS[objective.id][0],venue.asset_id)
			pilot.interact()
			story.ui.cb.call(maxi(0,int(scene[4])))
			check(pilot.data().provenance[objective.id]=="native_venue:"+venue.uid,"fresh actual venue receipt accepted")
			story.cam.room=null
			story.cam.room_uid=""
		elif objective.id=="M13_O01":
			pilot.progression.book_fare()
			check(story.cam.shift.get("story",false),"native taxi requested")
			pilot.tick()
			check(pilot.current().id==objective.id,"booking alone insufficient")
			pilot.event("ride")
			story.cam.shift={}
			story.p.rank_by_job.Taxi=2
			pilot.tick()
		elif objective.id=="M15_O02":
			pilot.activity_result("switch",0,0)
			check(pilot.current().id==objective.id,"failed switchboard blocked")
			pilot.activity_result("switch",0,35)
		elif objective.id=="M19_O02":
			pilot.interact()
			story.ui.cb.call(0)
			check(story.driving and pilot.current().id==objective.id,"real train booking doesn't complete")
			story.driving=false
			story.exit_zone()
			pilot.event("train")
			check(pilot.data().provenance.M19_O02=="native_train","train event verified")
		elif objective.id in ["M17_O01","M17_O02","M31_O02","X07_O01","M18_O02"]:
			pilot.interact()
			story.ui.cb.call(1)
			check(pilot.current().id==objective.id,"no fake field record "+objective.id)
			pilot.interact()
			story.ui.cb.call(0)
		elif objective.id in ["X08_O02","X10_O01","M32_O02","X14_O02"]:
			pilot.tick()
			pilot.interact()
			story.ui.cb.call(0)
			check(pilot.current().id==objective.id,"no stale delivery "+objective.id)
			story.p.rank_by_job.Delivery=int(story.p.rank_by_job.Delivery)+1
			pilot.interact()
			story.ui.cb.call(0)
		elif objective.id=="M35_O02":
			for group in 3:
				story.cam.current=pilot.target()
				pilot.interact()
				story.ui.cb.call(0)
				check(pilot.data().finale.passengers_safe==(group+1)*20,"verified manifest group "+str(group))
		elif objective.id=="M37_O02":
			pilot.interact()
			story.ui.cb.call(0)
			check(pilot.data().finale.civic_intent=="green" and pilot.data().finale.commit.is_empty(),"provisional civic selection")
		elif objective.id=="M40_O02":
			pilot.interact()
			story.ui.cb.call(3)
			check(pilot.current().id==objective.id,"bridge gated by original anchors")
			pilot.interact()
			story.ui.cb.call(1)
			check(pilot.data().finale.commit.personal=="present","final decision committed")
		else:
			if objective.id=="M01_O01":
				pilot.interact()
				story.ui.cb.call(0)
				check(int(pilot.data().inspection)==1,"key inspected")
				pilot.interact()
				story.ui.cb.call(0)
				check(int(pilot.data().inspection)==2,"receipt inspected")
			pilot.interact()
			check(story.ui.cb.is_valid(),"real callback registered")
			if int(scene[4])>=0 and scene[3].size()>1:
				story.ui.cb.call((int(scene[4])+1)%scene[3].size())
				check(pilot.current().id==objective.id,"wrong clue answer rejected")
				pilot.interact()
			story.ui.cb.call(2 if objective.id=="M05_O03" else maxi(0,int(scene[4])))
			if objective.id=="M02_O01":
				pilot.tick()
				check(pilot.current().id=="M02_O01","offer alone does not complete job acceptance")
				story.p.career=story.p.offer
				story.p.erase("offer")
				pilot.tick()
		check(int(pilot.data().cursor)==index+1,"objective advances once: "+objective.id)
	check(pilot.current().is_empty() and story.d.end,"integrated campaign and ending completed")
	check(pilot.data().routes=={"R1":"independent","R2":"street","R3":"law","R4":"street","R5":"law","R6":"warning","R7":"independent","R8":"independent"},"all eight branches persisted")
	check(pilot.data().privacy.worker=="sealed" and pilot.data().privacy.resident=="sealed","consent choices saved")
	check(story.zone=="" and story.cam.current==Book.MAP.Union,"ending returns to original station")
	check(story.c.meridian_city.governance.civic=="green","city governance applied exactly once")
	check(story.p.cash==100 and story.d.chapter==7 and story.d.index==0,"main chapter advances without fabricated money")
	check(pilot.foreground(),"afterword is same Story mode")
	var cursor_before=int(pilot.data().cursor)
	for anchor in ["Lake","Print works","Depot","Beach"]:
		pilot.contacts.track("anchor",anchor)
		story.cam.current=pilot.target()
		pilot.interact()
	check(pilot.data().finale.anchors.size()==4 and int(pilot.data().cursor)==cursor_before,"all four actual anchor visits do not replay campaign")
	pilot.data().bonds.Mira=4
	pilot.contacts.track("person","Mira")
	check(pilot.contacts.place()==Book.address("Mira",story.cam.hour),"physical schedule contact uses original location")
	story.cam.current=pilot.target()
	pilot.interact()
	story.ui.cb.call(2)
	check(pilot.data().romance=="Mira","scripted consensual relationship")
	pilot.contacts.track("person","Mira")
	story.cam.current=pilot.target()
	pilot.interact()
	story.ui.cb.call(0)
	check(pilot.data().bonds.Mira==4,"repeat same day doesn't farm trust")
	story.c.day+=1
	pilot.contacts.track("person","Mira")
	story.cam.current=pilot.target()
	pilot.interact()
	story.ui.cb.call(2)
	check(not pilot.data().has("romance"),"relationship can end without changing story")
	var second=Story.new()
	var branch=Pilot.new()
	branch.setup(second)
	branch.adopt()
	# locate by stable ID, not implicit index
	var objectives=preload("res://scripts/meridian/campaign.gd").objectives()
	for i in objectives.size():
		if objectives[i].id=="M08_O02":branch.data().cursor=i
	second.c.expeditions.letters.dives["Lake Wintergreen Deep"]=1
	second.cam.current=branch.target()
	branch.interact()
	second.ui.cb.call(1)
	check(branch.data().provenance.M08_O02=="native_dive","native postmark imported")
	for i in objectives.size():
		if objectives[i].id=="M08_O01":branch.data().cursor=i
	second.c.erase("expedition_sites")
	second.c.erase("expeditions")
	second.cam.current=branch.target()
	branch.interact()
	second.ui.cb.call(0)
	check(branch.current().id=="M08_O02" and not second.c.has("expeditions"),"archived fallback does not fake expedition state")
	print("Meridian adapter: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
