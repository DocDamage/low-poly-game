extends SceneTree
var failures:=0
var out:String

func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(160).timeout.connect(func():quit(2))

func check(ok:bool,title:String):
	print("PASS " if ok else "FAIL ",title)
	if not ok: failures+=1

func snap(title):
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/"+title+".png")

func run():
	for i in 10: await process_frame
	var m=current_scene
	var ed=m.editor
	var city=m.management
	var life=m.life
	var cam=m.cinema
	m.hud.set_simple(true)
	m.hud.change_mode(3)
	city.month()
	print("First month costs ",city.state().expenses," construction ",city.state().construction," cash ",city.state().cash)
	check(city.state().construction==0 and city.state().cash>0,"Empty world to Market Square with no inherited road bill")
	var folder:=ProjectSettings.globalize_path("res://build") if OS.has_feature("editor") else OS.get_executable_path().get_base_dir()
	ed.open_world(folder.path_join("Examples/PierDistrict.world.json"))
	for i in 50: await process_frame
	m.toggle_play()
	for i in 5: await process_frame
	var trade=life.trade
	print("Population ",life.population," sources ",trade.sources," coast ",trade.coast," routes ",life.bus_routes," graph ",life.graph.get_point_count())
	check(trade.sources.size()>=2 and "pier_sushi" in trade.coast and life.bus_routes>0 and life.schools.size()>0,"Pier services and suppliers")
	await snap("pier")
	for i in 4:
		m.hud.neighborhood.show_page(i)
		await process_frame
		await snap("town"+str(i))
	m.hud.neighborhood.hide()
	var player:Dictionary=ed.world.city.get_or_add("player",{})
	player.name="Rae"
	player.Homes=life.residents[0].home
	cam.interior(ed.world.get_object(player.Homes))
	cam.use_room()
	check(player.decor==1 and cam.room_name=="Rae's home","Personal home interaction")
	cam.leave()
	var car=ed.world.objects.values().filter(func(o):return o.layer=="vehicle").front()
	player.vehicle=car.uid
	check(cam.drive_car(car),"Owned car")
	cam.leave()
	var boarded:=false
	var supper:=false
	var inside:=false
	var delivered:=false
	var visited:=false
	var sales=0
	for tick in 4000:
		cam.hour=fposmod(6.5+tick*0.012,24)
		life._process(0.1)
		if tick%150==0:
			city.month()
		if tick%10!=0:continue
		var b=trade.book("pier_sushi")
		delivered=delivered or b.received>0
		boarded=boarded or life.cars.any(func(a):return a.has("passenger"))
		visited=visited or trade.depots.any(func(uid):return trade.book(uid).received>0)
		if not inside and b.sales>0 and not life.occupancy.get("pier_sushi",{}).is_empty():
			cam.interior(ed.world.get_object("pier_sushi"))
			inside=cam.guests.size()>0
			cam._move(0.01)
			await snap("dining")
			cam.leave()
		sales=b.sales
		if not supper:
			for a in life.routing.values():
				if a.has("bus_trip") and a.activity=="Eating local food":
					cam.interior(ed.world.get_object(a.destination))
					supper=cam.guests.values().any(func(g):return g.index==a.index)
					cam.leave()
					break
		if sales>=5 and boarded and visited and inside and supper:break
	print("Pier sales ",sales," meals ",city.state().get("meals",0)," journal ",trade.ledger.journal)
	check(not life.tourists.is_empty(),"Seasonal visitors")
	check(delivered and sales>0,"Local freight converts to revenue")
	check(visited,"Warehouse delivery")
	check(boarded,"After-work bus passenger")
	check(inside,"Restaurant guests match residents")
	check(supper,"Named after-work rider seated with a purchased meal")
	check(trade.hires("pier_sushi")>0,"Popular restaurant creates jobs")
	check(city.state().construction==0,"No opening construction debt")
	var before=life.residents[0].title
	ed.save_world(out+"/pier.world.json")
	ed.open_world(out+"/pier.world.json")
	for i in 6: await process_frame
	check(ed.world.city.player.name=="Rae" and ed.world.city.player.decor==1 and ed.world.get_object(ed.world.city.player.vehicle)!=null,"Persistent home and vehicle")
	check(life.residents[0].title==before and trade.book("pier_sushi").sales==sales,"Save and reopen residents and sales")
	print("FAILURES ",failures)
	quit(int(failures>0))
