extends SceneTree

var errors:=0
var out:String
func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(110).timeout.connect(func():quit(2))

func check(ok:bool,caption:String):
	print("PASS " if ok else "FAIL ",caption)
	if not ok:errors+=1

func snap(key:String):
	if DisplayServer.get_name()=="headless":return
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	var shot:=root.get_texture().get_image()
	shot.resize(960,504)
	shot.save_png(out+"/"+key+".png")

func run():
	for i in 10:await process_frame
	var Venues=load("res://scripts/world/venues.gd")
	var Street=load("res://scripts/world/high_street.gd")
	var game=current_scene
	var hud=game.hud
	var life=game.life
	var cam=game.cinema
	var trade=life.trade
	hud.set_simple(true)
	hud.welcome()
	await snap("Modes")
	hud.start_role("Citizen")
	for i in 30:await process_frame
	check(life.running and hud.neighborhood.visible and hud.neighborhood.page==2,"Citizen onboarding")
	if life.running:game.toggle_play()
	hud.neighborhood.hide()
	var mill=trade.depots.back()
	var depot=trade.depots.front()
	var farm=trade.sources.filter(func(id):return not life.w.get_object(id).extra.get("fishery",false)).front()
	life.w.get_object(mill).extra.processor=true
	life.rebuild()
	check(mill in trade.processors and trade.destinations(farm)==[mill] and trade.destinations(mill)==[depot],"Processor reroutes farm and warehouse vans")
	var buyer=life.residents[3]
	var vans=life.cars.filter(func(a):return a.vehicle=="van" and a.depot in [farm,mill,depot])
	check(vans.size()==3 and life.residents.any(func(a):return a.work==mill),"Staff and vans at all stages")
	for car in life.cars:
		if car not in vans:car.node.hide()
	var markets=trade.shops.filter(func(id):return id not in trade.dry_goods)
	var delivered:=""
	for step in 11000:
		life.phase=fmod(life.phase+.06,16.)
		if step%20==0:trade.produce(11)
		for van in vans:life._advance(van,.06)
		for id in markets:
			if trade.book(id).produce>0:delivered=id
		if delivered!="":break
	for van in vans:print(van.depot," → ",van.destination," ",van.activity," wait ",van.wait)
	print("Mill ",trade.describe(mill)," depot ",trade.describe(depot))
	check(delivered!="" and trade.book(mill).revenue>0 and trade.book(depot).revenue>0,"Crop processed, shipped and sold wholesale")
	if delivered!="":
		var stock=trade.book(delivered).produce
		var funds=buyer.profile.cash
		check(trade.sale(delivered,buyer.title,false,0,buyer.profile) and buyer.profile.cash<funds and trade.book(delivered).produce==stock-1,"Household pays and takes one portion")
	var player=trade.player()
	player.job=mill
	player.vehicle=life.w.objects.values().filter(func(o):return o.layer=="vehicle").front().uid
	var before=player.cash
	trade.settle(game.management.state(),game.management.analyze())
	check(player.cash>before,"Wages deposited")
	for duty in ["Taxi","Delivery","City bus"]:
		trade.book(depot).goods=2
		hud.neighborhood.start_shift(duty)
		var cash=player.cash
		for i in 3:
			if cam.shift.is_empty():break
			cam.current=life.w.get_object(cam.shift.stops[cam.shift.index]).position
			cam.drive_shift()
		check(cam.shift.is_empty() and player.cash>cash,duty+" pays on completion")
		cam.leave()
	print("FAILURES ",errors)
	quit(int(errors>0))