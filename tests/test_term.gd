extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	var story="--story-test" in OS.get_cmdline_user_args()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 8:await process_frame
	var cam=m.cinema
	cam.leave()
	cam.enter("Walk")
	var Outing=preload("res://scripts/quad/outing.gd")
	var atlas=phone.hud.atlas
	atlas.open()
	atlas.action("filter/Leisure")
	var travel=atlas.results.filter(func(r):return r.has("travel"))
	check(travel.size()==6,"city map trip links")
	if travel:
		await shot("destinations")
		atlas.select(travel[0],false)
	else:
		atlas.close()
		Outing.start(phone,"campus",0,0)
	var trip=phone.trip
	var g=trip.game
	if story:
		var seen=0
		for id in phone.tale.stage.cast:
			var actor=phone.tale.stage.cast[id]
			for tag in actor.find_children("*","Label3D",true,false):
				if tag.text==id:seen+=1
		check(seen==0 and phone.tale.stage.cast.size()>0,"no story nameplates")
	check(trip.camera.environment==m.editor.env.environment,"City sky and lighting")
	var term=g.school
	var c=g.life
	check(term.members.size()==45,"roster")
	term.files.clear()
	term.saved.erase("application")
	check(abs(term.total-cam.hour*60.-int(m.editor.world.city.day)*1440)<.1,"Uses city clock")
	check(c.visitors.size()>=142,"Scheduled campus visitors")
	check(atlas.results.any(func(row):return row.get("uid","")=="avalon_Quad"),"GPS campus entrance")
	var visiting=m.life.routing.values().filter(func(a):return a.ped and not a.child and m.life.campus_visit(a,7.) and not a.has("passenger"))
	check(not visiting.is_empty(),"Scheduled city visitors")
	if visiting:
		var a=visiting[0]
		var prior=a.duplicate()
		var was_visible=a.node.visible
		a.destination="avalon_Quad"
		m.life.day_hour=7.
		m.life._arrive(a)
		c.sync_residents()
		check(not a.node.visible and c.visitors[1000+a.index].title==a.title,"Visitor identity transferred from street")
		a.merge(prior,true)
		a.node.visible=was_visible
		c.sync_residents()
		check(not c.visitors.has(1000+a.index),"Visitor leaves campus")
	var previous=cam.hour
	term.button(KEY_R)
	check(cam.hour>previous and abs(cam.hour*60.-fmod(term.total,1440.))<.1,"Waiting advances city clock")
	cam.hour=13.
	term.total=780.
	term.schedule(true)
	await shot("fair")
	for i in g.MAP.size():
		var route=g.chart.route(Vector2(0,214),g.chart.flat(g.door(i)))
		check(route.size()>1,"route "+str(i))
	g.button(KEY_R,true)
	g.selected=15
	await shot("map")
	g.button(KEY_Q,true)
	check(g.chart.target==15,"GPS")
	g.button(KEY_TAB,true)
	await shot("directory")
	g.button(KEY_F,true)
	g.enter(15,1)
	check(g.interior.get_children().any(func(n):return n is MeshInstance3D and n.mesh==Outing.model("LectureSlate0")),"Optics board mesh")
	check(term.members[6].body.visible and term.members[1].body.visible,"lab attendance")
	await shot("practical")
	g.button(KEY_E,true)
	await shot("experiment")
	c.value=c.target
	c.cursor=3
	g.button(KEY_E,true)
	check("Laboratory" in c.record.clubs,"lab completion")
	g.button(KEY_F,true)
	g.leave()
	g.enter(3,1)
	await shot("lecture")
	g.leave()
	g.enter(22,0)
	term.tick(6.)
	term.tick(6.)
	term.tick(6.)
	check(term.work>=3,"administration")
	check(term.files.has("Alex Park") and term.files["Alex Park"].has("sample"),"sample recorded")
	check(term.files["Alex Park"].has("Adviser"),"registration workflow")
	await shot("office")
	g.button(KEY_E,true)
	g.button(KEY_E,true)
	for i in 9:term.tick(6.)
	check(term.saved.application.has("Adviser"),"player enrollment")
	await shot("student-services")
	g.button(KEY_F,true)
	g.leave()
	g.enter(15,1)
	g.button(KEY_E,true)
	c.value=c.target
	c.cursor=3
	g.button(KEY_E,true)
	check(not term.saved.get("credits",[]).is_empty(),"lab credit")
	g.button(KEY_F,true)
	g.leave()
	term.total=835
	term.schedule(false)
	check(not term.members[0].inside,"walk between classes")
	for j in 450:term.tick(.39)
	check(term.members[0].inside and term.members[0].at==8,"arrival in lecture")
	term.total=1400
	term.schedule(true)
	check(term.members[0].activity=="Sleep","night routine")
	cam.hour=13.
	term.total=780
	term.schedule(true)
	for kind in c.TASKS:
		c.start(kind)
		c.display()
		c.update_game(.66)
		c.use(KEY_E)
		c.use(KEY_F)
	trip.finish()
	await process_frame
	var record=m.life.trade.player().campus_passport
	record.application={"course":"Optics","at":"13:00"}
	var life=load("res://scripts/world/citizen_life.gd")
	life.advance(m,.55)
	check(record.application.has("Adviser"),"Off-campus application processed")
	var gate=m.editor.world.get_object("avalon_Quad")
	cam.current=load("res://scripts/world/landmarks.gd").entrance(gate)
	cam.doorway()
	check(cam.door_uid==gate.uid,"Walk to Quad entrance")
	var enter=InputEventKey.new()
	enter.keycode=KEY_E
	enter.pressed=true
	cam.play_input(enter)
	check(phone.trip!=null,"Enter university from city street")
	if not phone.trip:
		quit(1)
		return
	var back=phone.trip.game.school
	check(back.saved.application.has("Adviser") and abs(back.total-back.city_minutes())<.01,"Clock and records retained on return")
	phone.trip.finish()
	await process_frame
	Outing.start(phone,"golf",9,0)
	trip=phone.trip
	g=trip.game
	await shot("hole")
	g.button(KEY_H,true)
	await shot("reference")
	g.button(KEY_F,true)
	g.button(KEY_Y,true)
	await shot("scout")
	g.button(KEY_Y,false)
	g.button(KEY_Y,true)
	g.button(KEY_Y,false)
	g.button(KEY_T,true)
	var axis=InputEventJoypadMotion.new()
	axis.axis=JOY_AXIS_RIGHT_Y
	axis.axis_value=.88
	trip.event(axis)
	await shot("takeaway")
	axis.axis_value=-.9
	trip.event(axis)
	for j in 80:g.step(.02,Vector2.ZERO)
	check(g.strokes==0 and not g.ball.visible and not g.flying,"practice")
	g.button(KEY_T,true)
	g.button(KEY_R,true)
	g.button(KEY_SPACE,true)
	g.step(.85,Vector2.ZERO)
	g.button(KEY_SPACE,false)
	g.step(.323,Vector2.ZERO)
	g.button(KEY_SPACE,true)
	g.button(KEY_SPACE,false)
	g.step(.323,Vector2.ZERO)
	g.button(KEY_SPACE,true)
	g.step(.18,Vector2.ZERO)
	check(g.flying and g.strokes==1 and abs(g.error)<.01,"three click")
	for i in 600:
		if not g.flying:break
		g.step(.03,Vector2.ZERO)
	g.ball.position=g.pin+Vector3(0,.003,2)
	g.ready_ball()
	g.button(KEY_X,true)
	g.step(.4,Vector2.ZERO)
	await shot("preview")
	check(g.preview,"putt preview")
	g.button(KEY_X,false)
	g.button(KEY_X,true)
	g.button(KEY_X,false)
	check(not g.flag.visible,"flag")
	g.button(KEY_R,true)
	axis.axis_value=1.
	trip.event(axis)
	axis.axis_value=-1.
	trip.event(axis)
	for j in 200:
		g.step(.018,Vector2.ZERO)
		if g.done:break
	check(g.done,"right stick putt")
	trip.finish()
	print("Term failures ",errors)
	quit(errors)
func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
