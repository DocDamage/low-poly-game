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
	var Board=preload("res://scripts/quad/community/board.gd")
	var world=m.editor.world
	var life=m.life
	var service=life.calls
	if not service:
		service=load("res://scripts/quad/community/house_calls.gd").new()
		life.calls=service
		service.start(life,cam)
	var adults=life.routing.values().filter(func(a):return a.has("profile") and a.has("home") and not a.child)
	check(not adults.is_empty(),"residents")
	var a=adults.front()
	a.profile.cash=1200
	cam.hour=10
	for i in 12:
		check(service.request(a,i),"request "+str(i))
		if not service.orders:continue
		var j=service.orders.back()
		var before=a.profile.cash
		j.advance(600)
		check(j.site and j.crew.has(i),"arrived")
		j.advance(8)
		if i==4:
			phone.open("Contractors")
			await shot("orders")
			phone.close()
		j.advance(9)
		check(j.paid and a.profile.cash==before-j.price and world.city.household_maintenance[a.home].condition==100,"repaired")
		check(j.advance(600),"van returns")
		j.cancel()
		service.orders.erase(j)
	phone.open("Tackle")
	phone.close()
	cam.update_fishing(.01)
	var f=cam.angling
	check(f.sport and f.school.size()==12,"12 fish")
	for mode in 3:
		f.target=Vector3(1400,0,950)
		f.departure=cam.current
		f.tackle.settings(life.trade.player()).release=mode==2
		f.use(cam)
		f.tackle.cast(f,cam)
		f.bite=.01
		f.advance_bite(cam,.02)
		var bag=life.trade.player().get("fresh_catch",[]).size()
		var amount=f.tackle.required
		for j in amount:
			if mode>0:
				for frame in 92:f.tick(cam,.016)
			f.interact(cam)
			if not f.active():break
		check(f.landing>0 if mode else not f.active(),"catch mode "+str(mode))
		check(life.trade.player().get("fresh_catch",[]).size()==bag+int(mode==1),"kept only retained fish")
		f.finish(cam)
	service.wait=100
	service.buildings=0
	var tested=0
	for uid in life.locations:
		var o=world.get_object(uid)
		if life.venue(o) not in service.Visits and life.venue(o) not in service.Venues.SERVICES:continue
		a.profile.appointment_day=-1
		a.destination=uid
		a.traveled=true
		a.profile.cash=300
		if service.visit(a,o):
			tested+=1
			check(a.profile.cash<300 and a.activity!="Shopping","paid visit "+life.venue(o))
	check(tested>=8,"service range")
	if story:
		phone.open("Golden Receipt")
		await shot("chair")
		Board.begin(phone)
		for i in 8:
			phone.tale.state().chapter=i
			var act=Board.ACTS[i]
			phone.close()
			cam.interior(world.get_object("high_"+act[1]))
			check(cam.room.has_node("GiltBoard"),"actors chapter "+str(i))
			phone.open("Golden Receipt")
			if i==0:await shot("case")
			for j in act[2]:Board.collect(phone,j)
			Board.decide(phone,i%2)
			check(Board.state(phone).act==i+1,"decision")
		check(Board.state(phone).leads.size()==18,"full case")
	print("Calls failures ",errors)
	quit(errors)
func shot(id):
	for q in 3:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
