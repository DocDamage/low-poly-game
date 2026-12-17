extends RefCounted
const Practice=preload("res://scripts/meridian/football_practice.gd")
const Music=preload("res://scripts/meridian/music_career.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const Programs=preload("res://scripts/meridian/city_programs.gd")
var page
var phone
func setup(owner)->void:
	page=owner
	phone=owner.phone
func city()->Dictionary:return phone.hud.ed.world.city
func state()->Dictionary:return City.state(city())

func stadium_here()->String:
	if not phone.cam.room:return ""
	var o=phone.hud.ed.world.get_object(phone.cam.room_uid)
	return o.uid if o and o.visible and o.asset_id=="@site/Landmark/Bowl" else ""

func show_practice()->void:
	var d:=Practice.data(state())
	phone.note("HARBOR KINGS • Two-minute drill",true)
	phone.note("Play a football drive: four downs, first downs, field position, turnovers and clock. Practice does not change Sunday results.")
	var uid:=stadium_here()
	if uid=="":
		for o in page.placed_landmarks("Bowl"):phone.action("Route to "+o.display_name,phone.navigate.bind(o.uid))
		phone.note("Enter the existing Metropolitan Stadium to play.")
		if not d.drives.is_empty():phone.action("Abandon interrupted drill",abandon)
		return
	var a:Dictionary=d.drives
	if a.is_empty():
		phone.action("Start drive from own 20",start.bind(uid))
		return
	if a.venue!=uid:
		phone.action("Abandon previous drill",abandon)
		return
	phone.note("Ball: %s %d • Down %d • %d to go • %02d:%02d"%["OWN" if a.yard<=50 else "OPP",a.yard if a.yard<=50 else 100-a.yard,a.down,maxi(0,int(a.target-a.yard)),int(a.clock)/60,int(a.clock)%60],true)
	for item in a.log.slice(maxi(0,a.log.size()-5)):phone.note(item)
	if a.result!="":
		phone.note(a.result+" • "+str(a.points)+" points",true)
		phone.action("Return to practice",clear.bind(uid))
		return
	for action in Practice.PLAYS:
		if action=="Field goal" and int(a.yard)<54:continue
		phone.action(action,play.bind(uid,action))
	phone.action("End practice",abandon)

func start(uid:String)->void:
	if stadium_here()==uid and Practice.start(state(),uid,int(city().day)):page.changed("Football practice")
func play(uid:String,name:String)->void:
	if stadium_here()!=uid:return
	var sim:=state()
	if Practice.play(sim,uid,name):
		var drive:Dictionary=Practice.data(sim).drives
		if drive.result!="" and drive.points>0:Programs.credit(sim,"football:practice",uid,int(city().day))
		page.changed("Football practice")
func clear(uid:String)->void:
	if Practice.clear(state(),uid):page.changed("Football practice")
func abandon()->void:
	Practice.abandon(state())
	page.changed("Football practice")

func show_music()->void:
	var sim:=state()
	var d:=Music.data(sim)
	var headliner:=Music.act(int(city().day))
	phone.note("NEW AVALON MUSIC • Performer career",true)
	phone.note("Concert roster • "+headliner[0]+" / "+headliner[1],true)
	phone.note(headliner[2]+" • planned performer lineup, not a claim of a staged show")
	phone.note("%d rehearsals • %d completed bookings • reputation %d"%[d.rehearsals,d.shows.size(),d.reputation])
	for key in Music.SITES:
		for o in page.placed_landmarks(key):
			phone.action("Route to "+o.display_name,phone.navigate.bind(o.uid))
			if d.booking.is_empty() and d.rehearsals>=2:
				phone.action("Request a recital booking",book.bind(o.uid,key))
	if not d.booking.is_empty():
		phone.note("Booked • Day %d • 19:00–23:00 • %s"%[int(d.booking.day)+1,d.booking.venue])
		phone.note("Complete the native music challenge at your booked venue during the window.")
		phone.action("Cancel booking",cancel)
	phone.note("Three new rehearsals earn a session catalogue credit; no soundtrack file is generated.")
	if int(d.rehearsals)-int(d.release_baseline)>=3:phone.action("Register session catalogue credit",release)
	for row in d.releases.slice(0,5):phone.note(row.title)
	phone.note("Artist roster",true)
	for act in Music.ACTS:phone.note("%s • %s • %s"%act)

func book(uid:String,key:String)->void:
	var o=phone.hud.ed.world.get_object(uid)
	if o and o.visible and o.asset_id=="@site/Landmark/"+key and Music.book(state(),uid,key,int(city().day)):page.changed("Music career")
func cancel()->void:
	Music.cancel(state());page.changed("Music career")
func release()->void:
	if Music.release(state(),int(city().day)):page.changed("Music career")
