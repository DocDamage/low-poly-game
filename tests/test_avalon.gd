extends SceneTree
const Life=preload("res://scripts/world/citizen_life.gd")
var failures=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func verify(ok,label):
	print("PASS " if ok else "FAIL ",label)
	if not ok:failures+=1
func run():
	for i in 12:await process_frame
	var m=current_scene
	var h=m.hud
	h.set_simple(true)
	await h.start_role("Citizen")
	for i in 25:await process_frame
	var city=m.editor.world.city
	var t=m.life.trade
	var p=t.player()
	print("Map ",m.editor.world.objects.size()," graph ",m.life.graph.get_point_count()," residents ",m.life.residents.size()," coast ",t.coast," sources ",t.sources)
	verify(city.get("avalon",false) and m.cinema.room!=null,"Apartment start")
	verify(not h.controls.visible and not "$100000" in h.summary.text,"Personal HUD")
	var age=m.life.residents[0].profile.age
	p.job="pier_sushi"
	Life.advance(m,24)
	verify(p.cash==1800 and m.life.residents[0].profile.age==age,"No wages or year overnight")
	var neighbor=m.life.residents[0].profile
	neighbor.birthday=2
	neighbor.trust=2
	Life.advance(m,24.)
	for i in 20:t.log_event("Local delivery "+str(i))
	verify(not p.get("mail",[]).is_empty() and neighbor.age==age+1,"Birthday mail survives freight news")
	h.phone.celebrate(neighbor)
	h.phone.celebrate(neighbor)
	verify(neighbor.trust==3,"Birthday celebration once")
	for tab in ["Home","Jobs","Banking","Newspaper","Messages","Story","Election","Inventory","Garage","Decorate","Apartment","Pets","GPS"]:
		h.phone.open(tab)
		await process_frame
	verify(h.atlas.visible,"GPS opens map")
	h.atlas.close()
	h.phone.close()
	var b=t.book("pier_sushi")
	b.fish=0
	b.produce=3
	verify(not t.sale("pier_sushi","",false,0),"Sushi needs fish")
	p.fresh_catch=["Cod"]
	p.inventory.Cod=1
	h.phone.sell()
	h.phone.sell()
	verify(p.cash==1812 and b.fish==1 and p.inventory.Cod==0,"One catch sold once")
	verify(t.sale("pier_sushi","",false,0) and b.fish==0,"Sushi consumed stock")
	Life.advance(m,120.)
	verify(city.day==7 and city.economy.month==1 and p.rent_due==14,"Weekly rent and month")
	m.cinema.hour=9
	p.career="Taxi"
	h.phone.work("Taxi")
	verify(not m.cinema.shift.is_empty(),"Taxi available without car")
	if not m.cinema.shift.is_empty():
		var cash=p.cash
		for i in 2:
			m.cinema.current=m.editor.world.get_object(m.cinema.shift.stops[i]).position
			m.cinema.speed=0
			m.cinema.drive_shift()
		verify(p.cash==cash+55 and m.cinema.shift.is_empty(),"Taxi paid once")
	await process_frame
	m.cinema.leave()
	p.career="Delivery"
	t.book("pier_fishing").fish=12
	h.phone.work("Delivery")
	verify(m.cinema.shift.get("cargo","")=="fish","Seafood contract")
	if not m.cinema.shift.is_empty():
		m.cinema.current=m.life.graph.get_point_position(m.life.locations.pier_fishing)
		m.cinema.speed=0
		m.cinema.drive_shift()
		verify(t.book("pier_fishing").fish==0,"Cargo collected")
		m.cinema.leave()
		verify(t.book("pier_fishing").fish==12,"Cancelled cargo returned")
	h.phone.work("Delivery")
	var before=p.cash
	var fish=b.fish
	if not m.cinema.shift.is_empty():
		for id in ["pier_fishing","pier_sushi"]:
			m.cinema.current=m.life.graph.get_point_position(m.life.locations[id])
			m.cinema.speed=0
			m.cinema.drive_shift()
		verify(b.fish==fish+12 and p.cash==before+65 and t.book("pier_fishing").fish==0,"Roadside pickup and delivery")
		m.cinema.leave()
	p.career="Restaurant"
	m.cinema.interior(m.editor.world.get_object("pier_sushi"))
	h.phone.work("Restaurant")
	before=p.cash
	for i in 4:t.sale("pier_sushi","Customer",false,0,{"cash":100})
	verify(p.cash==before+75 and not p.on_duty,"Three orders earn a single wage")
	h.phone.close()
	m.cinema.leave()
	for i in 3:Life.pay(m,"Taxi",55)
	verify(p.transactions[0].amount==70,"Fourth shift pays promoted rate")
	var graph=m.life.graph
	for name in city.district_centers:
		var xy=city.district_centers[name]
		var node=graph.get_closest_point(Vector3(xy[0],0,xy[1]))
		verify(graph.get_point_position(node).distance_to(Vector3(xy[0],0,xy[1]))<50 and graph.get_id_path(graph.get_closest_point(Vector3.ZERO),node).size()>0,name)
	p.pet={"name":"Moss","species":"Cat","hunger":60,"follow":true,"bond":3}
	p.properties=[p.Homes]
	var cash=p.cash
	var save="user://avalon-test.world.json"
	verify(m.editor.save_world(save),"Save")
	m.editor.open_world(save)
	for i in 10:await process_frame
	var saved=m.editor.world.city.player
	verify(saved.pet.bond==3 and saved.cash==cash and saved.properties.size()==1 and saved.rank_by_job.Taxi==4,"Reload life, pay, property and pet")
	print("Failures ",failures)
	quit(failures)

