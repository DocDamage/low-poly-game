extends RefCounted
const Episode=preload("res://scripts/meridian/ending_episode.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const Book=preload("res://scripts/story/avalon_book.gd")
var owner
var phone
func setup(page)->void:
	owner=page
	phone=page.phone
func state()->Dictionary:return City.state(phone.hud.ed.world.city)
func near(spec:Dictionary)->bool:
	if phone.cam.room:return Book.ROOMS.get(spec.place,"#")==phone.cam.room_uid
	return phone.cam.mode=="Walk" and phone.cam.current.distance_to(Book.MAP[spec.place])<15.

func show_episode()->void:
	var sim:=state()
	var s:=Episode.spec(sim)
	if s.is_empty():
		phone.note("The continuing story opens after your present-day ending.")
		return
	var d:=Episode.data(sim)
	phone.note(s.title,true)
	phone.note("Meet "+s.who+" • "+s.place)
	if d.get("status","")=="complete":
		phone.note("Completed • "+d.disposition)
		phone.note("The disposition stays in the city's district record.")
		return
	if d.is_empty():
		phone.note("Return to "+s.place+" for the first scene.")
		if near(s):phone.action("Meet "+s.who,scene.bind(false))
	else:
		var done:=Episode.progress(sim)
		phone.note("%s • %d / %d new activities"%( [s.event,mini(done,int(s.target)),s.target] ))
		if done>=int(s.target):
			if near(s):phone.action("Attend the closing scene",scene.bind(true))
			else:phone.note("Return to "+s.place+" to conclude the episode.")
		else:phone.action("Continue real city activity",phone.open.bind(s.app))
	var uid:String=Book.ROOMS.get(s.place,"")
	if uid!="" and phone.hud.ed.world.get_object(uid):phone.action("Route to "+s.place,phone.navigate.bind(uid))

func scene(ending:bool)->void:
	var sim:=state()
	var s:=Episode.spec(sim)
	if s.is_empty() or not near(s) or not phone.tale.active():return
	var d:=Episode.data(sim)
	if ending and (d.get("status","")!="active" or Episode.progress(sim)<int(s.target)):return
	if not ending and not d.is_empty():return
	phone.tale.ui.dialogue(s.who,s.final if ending else s.brief,["Publish the summary","Protect resident identities first"] if ending else ["Arrange a public briefing","Meet privately first"],answer.bind(ending),false,"decision")

func answer(index:int,ending:bool)->void:
	var sim:=state()
	var day:int=phone.hud.ed.world.city.get("day",0)
	var success:=Episode.close(sim,day,index) if ending else Episode.begin(sim,day,index)
	if not success:return
	if ending:
		var s:=Episode.spec(sim)
		City.add_event(sim,"ending_episode:"+s.title,day,s.title+" • "+Episode.data(sim).disposition)
		phone.main.life.trade.log_event(s.title+" • "+Episode.data(sim).disposition)
	owner.changed("Continuing story")
