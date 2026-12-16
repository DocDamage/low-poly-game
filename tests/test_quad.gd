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
	phone.open("Field trips")
	Outing.start(phone,"campus",0,0)
	var trip=phone.trip
	var g=trip.game
	await shot("gate")
	var ev=InputEventKey.new()
	ev.keycode=KEY_R
	ev.pressed=true
	Input.parse_input_event(ev)
	await process_frame
	check(g.map_open,"shuttle keyboard")
	ev.pressed=false
	Input.parse_input_event(ev)
	g.map_open=false
	check(g.MAP.size()>=24,"campus")
	var rooms=0
	for i in g.MAP.size():
		g.pos=g.door(i)
		check(g.clear(g.pos) and g.nearest()==i,"door "+str(i))
		for j in g.MAP[i].size()-4:
			g.enter(i,j)
			rooms+=1
			if g.room_kind=="Laboratory" and j==1:await shot("lab")
			g.leave()
		await process_frame
	print("Rooms ",rooms)
	g.enter(0,0)
	check(g.books.size()==76,"library")
	g.pos=Vector3(-4.5,0,6.44)
	g.step(.016,Vector2.ZERO)
	check(g.nearby_book()>=0,"reach shelf")
	await shot("shelf")
	var pad=InputEventJoypadButton.new()
	pad.button_index=JOY_BUTTON_LEFT_SHOULDER
	pad.pressed=true
	Input.parse_input_event(pad)
	await process_frame
	check(g.catalog,"controller catalog")
	pad.pressed=false
	Input.parse_input_event(pad)
	await shot("catalog")
	for index in 76:
		g.catalog=true
		g.catalog_index=index
		g.button(KEY_E,true)
		g.step(.016,Vector2.ZERO)
		check(g.clear(g.pos) and g.nearby_book()==index,"catalog destination "+str(index))
	g.button(KEY_Q,true)
	g.button(KEY_DOWN,true)
	g.button(KEY_E,true)
	g.step(.016,Vector2.ZERO)
	g.button(KEY_E,true)
	check(g.chosen==0,"pull selected volume")
	g.age=.92
	await shot("cover")
	g.age=1.5
	await shot("open")
	g.button(KEY_RIGHT,true)
	check(g.reader.page>0,"read book")
	check(g.turn.leaf!=null,"page turn texture")
	g.turn.started=Time.get_ticks_msec()-129
	g.paper.queue_redraw()
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-page-turn.png")
	var mark=g.reader.page
	g.close_book()
	g.pull(0)
	check(g.reader.page==mark,"resume bookmark")
	g.close_book()
	trip.finish()
	await process_frame
	Outing.start(phone,"golf",18,0)
	trip=phone.trip
	g=trip.game
	await shot("tee")
	g.power=.95
	g.hit()
	for j in 600:
		if not g.flying:break
		g.step(.033,Vector2.ZERO)
	check(g.ball.position!=Vector3(0,.143,0) and not g.flying,"drive rolls to rest")
	for i in 18:
		if i==6:
			g.overview=true
			await shot("cliff")
		g.ball.position=g.pin+Vector3(0,.003,1.5)
		g.ready_ball()
		g.power=.346
		g.hit()
		for j in 120:
			if not g.flying:break
			g.step(.016,Vector2.ZERO)
		if not g.done:print(g.ball.position,g.velocity,g.outcome)
		check(g.done,"putt "+str(i))
		if not g.done:g.cup()
		g.button(KEY_SPACE,true)
		await process_frame
	check(g.final,"18 holes")
	trip.finish()
	await process_frame
	for size in [1,2,3]:
		Outing.start(phone,"hoops",size,11)
		trip=phone.trip
		g=trip.game
		g.players[0].p=Vector3(4,0,1)
		g.lock=0
		g.shoot(0,.74,false)
		for j in 120:
			if g.score[0]:break
			g.step(.016,Vector2.ZERO)
		check(g.score[0]==3,"three "+str(size))
		if size==3:await shot("court")
		g.inbound(0)
		g.lock=0.
		g.players[0].p=Vector3(11.6,0,0)
		g.shoot(0,.7,true)
		for j in 36:g.step(.016,Vector2.ZERO)
		check(g.score[0]==5,"dunk")
		g.inbound(0)
		g.lock=0.
		g.players[0].p=Vector3(10,0,0)
		g.shoot(0,.74,false)
		for j in 66:g.step(.016,Vector2.ZERO)
		check(g.score[0]==7,"layup")
		g.inbound(1)
		g.lock=0.
		g.players[0].p=g.players[size].p+Vector3(.44,0,0)
		g.steal(0)
		check(g.handler==0,"steal")
		g.players[0].p=Vector3(0,0,0)
		g.players[size].p=Vector3(0,0,0)
		g.possess(size)
		g.shoot(size,.74,false)
		g.players[0].action="Block"
		g.players[0].jump=.61
		g.flight(.002)
		check(g.event=="Blocked","block")
		if size>1:
			g.inbound(0)
			g.pass_to(1)
			for j in 140:
				if g.handler>=0:break
				g.flight(.008)
			check(g.handler==1,"pass")
		g.inbound(0)
		g.lock=0.
		if size==3:
			g.players[0].p=Vector3(5.,0,0)
			var axis=InputEventJoypadMotion.new()
			axis.axis=JOY_AXIS_RIGHT_X
			axis.axis_value=-1.
			trip.event(axis)
			axis.axis_value=0.
			trip.event(axis)
			check(g.event=="Crossover","RS crossover")
			for j in 10:g.step(.016,Vector2.ZERO)
			await shot("crossover")
			for i in range(3,6):g.players[i].p=Vector3(-11,0,i)
			g.players[1].p=Vector3(8,0,-3)
			g.players[2].p=Vector3(4,0,5)
			g.aim_pass=Vector3(1,0,-1).normalized()
			var face=InputEventJoypadButton.new()
			face.button_index=JOY_BUTTON_B
			face.pressed=true
			trip.event(face)
			check(g.pass_kind=="Bounce","bounce input")
			for j in 160:
				if g.handler>=0:break
				g.flight(.008)
			print("Bounce result ",g.handler," ",g.event," ",g.ball.position)
			check(g.handler==1,"bounce caught")
			g.possess(0)
			g.players[3].p=g.players[0].p.lerp(g.players[1].p,.7)
			g.pass_to(1,"Bounce")
			for j in 160:
				if g.handler>=0:break
				g.flight(.008)
			check(g.handler==3,"bounce intercepted")
			g.inbound(0)
			g.lock=0.
			g.players[0].p=Vector3(11.55,0,0)
			axis.axis=JOY_AXIS_TRIGGER_RIGHT
			axis.axis_value=1.
			trip.event(axis)
			axis.axis=JOY_AXIS_RIGHT_Y
			axis.axis_value=-1.
			trip.event(axis)
			for j in 28:g.step(.016,Vector2.ZERO)
			axis.axis_value=0.
			trip.event(axis)
			check(g.style=="Two-hand dunk","turbo stick dunk")
			for j in 15:g.step(.016,Vector2.ZERO)
			await shot("finish")
			for motion in ["Crossover","Hesitation","Stepback","Spin","In and out","Between legs","Behind the back"]:
				g.inbound(0)
				g.lock=0.
				g.pad.dribble(motion,1)
				g.step(.05,Vector2.ZERO)
				check(g.players[0].motion>0 and g.event==motion and g.ball.position.is_finite(),motion)
			g.goal=99
			for shot_type in ["One-hand dunk","Power dunk","Hook","Floater","Reverse","Spin layup","Euro step","Fadeaway","Hop step"]:
				g.inbound(0)
				g.lock=0.
				g.players[0].p=Vector3(11.2,0,0)
				g.shoot(0,.74,false,shot_type)
				for j in 55:g.step(.016,Vector2.ZERO)
				check(g.style==shot_type and g.ball.position.is_finite(),shot_type)
			g.inbound(1)
			g.lock=0.
			face.button_index=JOY_BUTTON_A
			trip.event(face)
			check(g.user!=0,"defensive swap")
			face.button_index=JOY_BUTTON_Y
			trip.event(face)
			check(g.players[g.user].action=="Block","controller block")
		g.goal=21
		g.score=[19,0]
		g.last=0
		g.worth=2
		g.resolve(true)
		check(g.winner==0,"21 finish")
		trip.finish()
		await process_frame
	Outing.start(phone,"hoops",1,0)
	g=phone.trip.game
	g.shot_at=g.players[0].p
	g.resolve(true)
	check(g.copy and g.handler==1,"horse copy")
	g.resolve(false)
	check(g.score[1]==1,"horse letters")
	phone.trip.finish()
	print("Quad failures ",errors)
	quit(errors)

func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
