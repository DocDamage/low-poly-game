extends SceneTree
var m
var ed
var out:String
var fails:=0

func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(200).timeout.connect(func():quit(2))

func check(ok:bool,msg:String):
	print("PASS " if ok else "FAIL ",msg)
	if not ok:
		fails+=1

func frames(n):
	for i in n:
		await process_frame

func snap(title):
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/"+title+".png")

func run():
	await frames(10)
	m=current_scene
	ed=m.editor
	var w=ed.world
	var city=m.management
	var life=m.life
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/UltimaCity.world.json"))
	m.hud.set_simple(true)
	await frames(85)
	check(w.objects.size()==30 and w.objects.values().all(func(o):return o.loaded and not o.missing),"All pack models instantiated")
	await snap("gallery")
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/MarketSquare.world.json"))
	m.hud.set_simple(true)
	await frames(40)
	m.hud.show_menu(true)
	await frames(20)
	m.hud.update_info()
	check(m.hud.thumbs.size()==30,"All Ultima models available")
	check(m.hud.thumbs.values().all(func(b):return b.icon!=null),"All thumbnails loaded")
	await snap("pack")
	m.hud.show_menu(false)
	await frames(18)
	await snap("build")
	m.hud.build.hide()
	city.set_enabled(true)
	check(city.state().built.size()==city.inventory().size(),"Initial roads included in baseline")
	check(w.objects.values().all(func(o): return city.role(o) not in ["Power","Hospital","Water","Waste","School","Transit"] or o.asset_id==city.Civic.MODELS[city.role(o)]),"Dedicated civic assets")
	m.toggle_play()
	check(life.agents.is_empty(),"No trips with zero residents")
	var prev=0
	for i in 45:
		city.month()
		if i%5==0:print("Month ",i," residents ",city.state().people," change ",city.state().people-prev)
		prev=city.state().people
	check(city.state().construction==0 and city.state().people==480 and "105%" in city.advice.text,"Waste cap and exact budget advice")
	await frames(20)
	print("population ",life.population," jobs ",city.stats.workers," dining ",life.dining.size()," agents ",life.agents.size())
	check(city.state().people>0 and life.agents.size()>0,"Active town")
	check(life.agents.any(func(a):return a.get("child",false)),"Schoolchildren")
	check(life.cars.any(func(a):return a.vehicle=="garbage"),"Sanitation")
	check(life.cars.any(func(a):return a.vehicle=="van"),"Freight")
	check(life.cars.any(func(a):return a.vehicle=="bus"),"Transit")
	await snap("city")
	check(m.soundscape.beds.district.event!="" and m.soundscape.music.playing and m.soundscape.library.events["Footsteps_Concrete"].size()==9,"Environment and footstep streams")
	m.hud.celebrate(0)
	check(m.hud.season_event=="Holiday lights","Winter decorations")
	check(m.hud.season_event!="" and m.hud.festival.get_child_count()>0,"Seasonal market")
	check(life.residents.size()==city.state().people and life.residents.all(func(r):return w.get_object(r.home)!=null and r.title!=""),"Named roster with addresses")
	for a in [life.cars.filter(func(a):return a.vehicle=="bus").front(),life.agents.filter(func(a):return a.ped and a.node.visible).front()]:
		ed.rig.target=a.node.position
		ed.rig.distance=24
		ed.rig.snap_to_target()
		check(m.cinema.interact(ed.rig.camera.unproject_position(a.node.position+Vector3.UP*0.85)) and m.cinema.following==a,"Select "+a.title)
		m.cinema.track(0.1)
		check(m.cinema.onboard==(a.vehicle=="bus"),"Ride or follow")
		m.cinema.leave()
	var parked=w.objects.values().filter(func(o):return o.layer=="vehicle").front()
	ed.rig.target=parked.position
	ed.rig.pitch=-80
	ed.rig.distance=13
	ed.rig.snap_to_target()
	await frames(5)
	check(m.cinema.interact(ed.rig.camera.unproject_position(parked.position+Vector3.UP*0.5)) and m.cinema.parked==parked,"Drive selected parked car")
	m.cinema.leave()
	check(parked.visible,"Return parked car")
	ed.rig.from_dict(w.city.views[0])
	m.hud.traffic=true
	await frames(12)
	await snap("traffic")
	var diner=life.agents.filter(func(a):return a.ped and a.destination in life.dining)
	check(not diner.is_empty(),"Lunch trips")
	if not diner.is_empty():
		var a=diner.filter(func(p):return p.has("seat")).front() if diner.any(func(p):return p.has("seat")) else diner[0]
		for i in 11000:
			life._advance(a,0.05)
			if a.dwell>0:break
		check(a.has("seat") and a.node.visible,"Visible seated lunch")
		m.cinema.interior(w.get_object(a.destination))
		await frames(3)
		await snap("inside")
		m.cinema.leave()
	# Walk a full schedule on the same resident objects. Use deterministic elapsed time.
	life.day_hour=17.5
	var seated:=false
	var shopping:=false
	for a in life.agents:
		if not a.ped:
			continue
		for i in 7000:
			life._advance(a,0.06)
			if a.dwell>0 and a.destination==life._destination(a,17.5):break
		seated=seated or (a.has("seat") and a.destination in life.parks)
		shopping=shopping or a.has("bag")
	check(seated and shopping,"Evening park seating and shopping")
	life.day_hour=8.0
	var student=life.agents.filter(func(a):return a.get("child",false) and a.work!="").front()
	for i in 8000:
		life._advance(student,0.06)
		if student.dwell>0 and student.destination==student.work:break
	check(student.activity=="At school","Morning school arrival")
	for kind in ["van","garbage"]:
		var a=life.cars.filter(func(c):return c.vehicle==kind).front()
		for i in 3000:
			life.phase=fmod(life.phase+0.06,16)
			for driver in life.cars:
				life._advance(driver,0.06)
			if a.has("cargo"):break
		check(a.has("cargo"),kind+" loading animation")
	m.toggle_play()
	city.policy("budget_Power",50)
	check(city.stats.limits.Power==320,"Independent utility budget")
	var home=w.objects.values().filter(func(o):return city.role(o)=="Homes")[0]
	ed.selection.set_selection([home.uid])
	var cash=city.state().cash
	city.upgrade_selected()
	check(home.extra.get("level")==2 and city.state().cash==cash-4000,"Upgrade and bill")
	ed.undo()
	check(city.state().cash==cash,"Refund on undo")
	city.state().scenario="Market Square"
	city.policy("budget_Power",100)
	city.policy("budget_Waste",105)
	for i in 30:
		city.month()
	check(city.state().get("won",false),"Market Square prosperity reward")
	print("Market Square ",city.state().people," happy ",city.stats.happy," income ",city.state().income-city.state().expenses)
	var reward=cash
	if city.state().get("won",false):
		reward=city.state().cash
		city.month()
		check(city.state().cash==reward+city.state().income-city.state().expenses,"No repeated reward")
	ed.open_world(ProjectSettings.globalize_path("res://build/Examples/Harbor.world.json"))
	await frames(15)
	m.hud.change_mode(2)
	await frames(10)
	check(city.state().get("scenario")=="Harbor","Harbor scenario")
	m.toggle_play()
	city.month()
	await frames(5)
	check(life.agents.is_empty() and city.state().people==0,"Harbor requires utilities")
	await snap("harbor")
	var shops=w.objects.values().filter(func(o):return city.role(o)=="Business")
	for i in 3:
		ed.selection.set_selection([shops[i].uid])
		city.designation.select(city.ROLES.find(["Power","Water","Waste"][i]))
		city.assign()
	m.hud.show_menu(false)
	if not m.hud.build.visible:
		m.hud.show_menu(false)
	for key in ["Fishing","Restaurant"]:
		m.hud.thumbs[city.Civic.MODELS[key]].pressed.emit()
		var found=""
		for z in ([119,120,125,130] if key=="Fishing" else [100,98,102]):
			for x in range(-135,135,5):
				var v=Vector3(x,0,z)
				if w.water.is_water(Vector2(x,z),0.2)!=(key=="Fishing"):
					continue
				var result=ed.placement.update_at(ed.rig.camera.unproject_position(v))
				if result.get("ok",false):
					found=ed.place_from_preview()
					if found!="":break
			if found!="":break
		check(found!="","Placed "+key+" from HUD")
		if found!="":
			print("New ",key," at ",w.objects[found].position)
			await frames(8)
			var obj=w.get_object(found)
			for tick in 60:
				if obj.loaded: break
				await process_frame
			check(obj.loaded and obj._model.scale.y<1,"Construction starts "+key)
		ed.set_tool("select")
	m.cinema.hour=12
	life.day_hour=12
	for i in 16:
		city.month()
	await frames(5)
	print("Harbor residents ",city.state().people," fish ",city.stats.catch_total," diners ",life.dining.size())
	check(city.state().people>=100 and city.stats.catch_total>0,"Harbor attracts residents and produces fish")
	var coast=life.dining.filter(func(uid):return life.waterfront(w.get_object(uid)))
	check(not coast.is_empty(),"Waterfront dining")
	var freight=life.cars.filter(func(a):return a.vehicle=="van" and a.depot in life.trade.sources)
	check(not freight.is_empty(),"Fish van dispatched")
	if not freight.is_empty():
		var van=freight.front()
		for i in 4500:
			life.phase=fmod(life.phase+0.06,16)
			for driver in life.cars:
				life._advance(driver,0.06)
			if life.trade.book(coast.front()).fish>0:break
		check(life.trade.book(coast.front()).fish>0,"Van delivered real stock to waterfront")
	var shoppers:=false
	for hour in [12,18,8,12,18,8,12]:
		life.day_hour=hour
		for a in life.agents:
			if not a.ped:continue
			for i in 6500:
				life._advance(a,0.06)
				if a.dwell>0 and a.destination==life._destination(a,hour):break
		shoppers=shoppers or life.agents.any(func(a):return a.has("bag"))
		print("Schedule ",hour," meals ",city.state().get("meals",0))
		if city.state().get("meals",0)>=5:break
	city.month()
	check(shoppers,"Shoppers visit stores")
	check(life.service_rounds.collected>=0 and life.average_queue>=0 and life.average_queue<=1,"Queue proportion in range")
	check(city.state().get("won",false),"Win Harbor with real waterfront meals")
	var vessel=life.vessels.front()
	ed.rig.target=vessel.node.position
	ed.rig.distance=30
	ed.rig.snap_to_target()
	check(m.cinema.interact(ed.rig.camera.unproject_position(vessel.node.position+Vector3.UP*0.85)) and m.cinema.onboard,"Board boat")
	m.cinema.track(0.1)
	m.cinema.leave()
	ed.save_world(out+"/challenge.world.json")
	ed.open_world(out+"/challenge.world.json")
	await frames(3)
	check(city.state().get("won",false),"Reward saved")

	print("FAILURES ",fails)
	quit(int(fails>0))
