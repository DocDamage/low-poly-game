extends SceneTree
## Exercise actual pilot callbacks using test doubles for existing game services.
## These are test-only; no scene/assets are substituted in production.
const Pilot=preload("res://scripts/meridian/pilot.gd")
const Book=preload("res://scripts/story/avalon_book.gd")

class World:
	func ground_y(_p):return 0.
	func get_object(_id):return null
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
	func dialogue(who,_words,options,callback,_show_plate=false):
		speaker=who
		choices=options
		cb=callback
	func title(_words):pass
	func photograph():photos+=1
class Story:
	var d={"chapter":0,"index":0,"era":0,"intro":true,"end":false}
	var c={"day":1}
	var p={"rank_by_job":{"Taxi":0,"Restaurant":0},"cash":100}
	var phone=Phone.new()
	var cam=Camera.new()
	var hud=Hud.new()
	var ui=View.new()
	var zone=""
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
	check(not pilot.foreground(),"opt-in disabled")
	pilot.toggle(true)
	check(pilot.foreground(),"pilot activated")
	story.cam.current=Vector3(9999,0,9999)
	pilot.interact()
	check(story.phone.page=="Meridian" and int(pilot.data().cursor)==0,"remote investigation refused")
	for index in 21:
		var objective=pilot.current()
		check(not objective.is_empty(),"current objective exists")
		var scene=pilot.row()
		check(Book.PEOPLE.has(scene[1]),"existing cast member "+str(scene[1]))
		story.cam.current=pilot.target()
		check(story.cam.current.is_finite(),"finite target "+objective.id)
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
			if int(scene[4])>=0:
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
	check(pilot.current().is_empty() and pilot.data().affiliation=="independent","pilot completed with selected path")
	check(story.c.meridian_city.affiliation=="independent","city affiliation persisted")
	check(story.p.cash==100 and story.d.chapter==0 and story.d.index==0,"adapter does not fabricate money or move legacy story")
	pilot.toggle(false)
	check(not pilot.foreground(),"pause returns to legacy")
	print("Meridian adapter: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
