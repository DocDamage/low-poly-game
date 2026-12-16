extends PanelContainer

const Life=preload("res://scripts/world/citizen_life.gd")
var hud
var main
var cam
var rows=VBoxContainer.new()
var scroll=ScrollContainer.new()
var page="Home"
var target=""
var pet
var active_city={}
var movie
var tale=preload("res://scripts/story/avalon_story.gd").new()
var expeditions=preload("res://scripts/expedition/expedition.gd").new()
var apps=preload("res://scripts/story/story_apps.gd").new()
var mirror
var rear
var mirror_screen
var last_status=""
var edition=-1

func setup(parent):
	hud=parent
	main=hud.m
	cam=main.cinema
	hide()
	hud.add_child(self)
	set_anchors_preset(PRESET_CENTER_RIGHT)
	offset_left=-390
	offset_right=-24
	offset_top=-248
	offset_bottom=248
	add_theme_stylebox_override("panel",UITheme.box(Color("102532"),Color("63daba"),22,15))
	add_child(scroll)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.add_child(rows)
	rows.size_flags_horizontal=SIZE_EXPAND_FILL
	rows.add_theme_constant_override("separation",8)
	tale.setup(self)
	apps.setup(tale)
	expeditions.setup(self)

func note(s,accent=false):
	var l=Label.new()
	l.text=s
	l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_color_override("font_color",Color("85f1ce") if accent else Color("e0edf0"))
	rows.add_child(l)

func action(s,fn,parent=rows):
	var b=hud.button(parent,s,fn)
	b.focus_mode=FOCUS_ALL
	b.size_flags_horizontal=SIZE_EXPAND_FILL
	b.clip_text=true
	b.tooltip_text=s
	return b

func close():
	expeditions.field_choice={}
	hide()
	if cam.mode!="":Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func toggle():
	if visible:close()
	else:open()

func panel(index):
	close()
	cam.leave()
	hud.neighborhood.show_page(index)

func change(s):
	last_status=s
	hud.ed.history.mark_dirty()
	open(page)

func open(tab="Home"):
	var city=hud.ed.world.city
	if not city.get("citizen",false) or movie:return
	expeditions.sync()
	if expeditions.cave and tab not in ["Expeditions","Cave survey","Dive log","B-Sides"]:tab="Expeditions"
	if tab!="Expeditions":expeditions.field_choice={}
	var t=main.life.trade
	var p=t.player()
	Life.begin(city,p)
	Life.record(city,p,"Local purchase or earnings")
	if tab!="Newspaper":edition=-1
	page=tab
	hud.neighborhood.hide()
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	show()
	for child in rows.get_children():
		rows.remove_child(child)
		child.queue_free()
	scroll.scroll_vertical=0
	var head=HBoxContainer.new()
	rows.add_child(head)
	var back:="Expeditions" if tab in ["Cave survey","Dive log","B-Sides","Neighborhoods"] else "Home"
	action("‹ Trips" if back=="Expeditions" else ("‹ Apps" if tab!="Home" else "Avalon"),open.bind(back),head).grab_focus()
	action("Close  [P]",close,head)
	note("%s   /   Day %d    %02d:%02d    $%d"%[tab,city.day+1,cam.hour,fmod(cam.hour,1.)*60,p.cash],true)
	if last_status!="":
		note(last_status)
		last_status=""
	if expeditions.enabled() and tab in ["Expeditions","Cave survey","Dive log","B-Sides","Neighborhoods"]:
		expeditions.app.show(tab)
		return
	if tale.active():
		if tab=="Activities":
			tale.activities.show_page()
			return
		if tab in ["Story","Journal","Cast","Mysteries","Archive","Build","Person","Casebook"]:
			apps.show(tab)
			return
		if tab in ["Messages","Newspaper","Election"]:
			if tab=="Newspaper" and edition<0:edition=int(city.day)
			apps.show(tab)
			if tab=="Election" and not tale.state().end:return
	match tab:
		"Home":
			var grid=GridContainer.new()
			grid.columns=2
			if expeditions.enabled():action("Expeditions    /    Caves, dives & secrets",open.bind("Expeditions"))
			rows.add_child(grid)
			for name in ["Messages","Banking","GPS","Jobs","Inventory","Apartment","Pets","Newspaper","Story","Election","Garage","Decorate"]:
				action(name,open.bind(name),grid)
			for pair in [["Neighbors",0],["Businesses",1],["Profile & cars",2],["Places",4]]:
				action(pair[0],panel.bind(pair[1]),grid)
			if tale.active():
				for name in ["Journal","Cast","Mysteries","Activities"]:action(name,open.bind(name),grid)
			note("Energy %d   •   Fullness %d   •   Social %d"%[p.needs.Energy,p.needs.Hunger,p.needs.Social])
			if p.has("lease"):note("Rent $175 due on day %d"%[p.rent_due+1],true)
		"Messages","Newspaper":
			if tab=="Newspaper":
				if edition<0:edition=int(city.day)
				note("THE AVALON RECORD   /   DAY %d"%(edition+1),true)
				var dates=HBoxContainer.new()
				rows.add_child(dates)
				if edition>maxi(0,int(city.day)-83):action("Earlier",func():edition-=1;open(page),dates)
				if edition<city.day:action("Later",func():edition+=1;open(page),dates)
				var news=t.ledger.get("editions",{}).get(str(edition),[])
				if news.is_empty():note("No reports yet.")
				for headline in news:note(headline)
			else:
				if p.has("lease"):note("June  /  Your keys are on the counter. Rent is due on day %d."%[p.rent_due+1])
				if p.has("offer"):note("Job offer • "+p.offer+" — open Jobs to accept.")
				for e in p.get("mail",[]):note("Day %d    %s"%[e.get("day",0)+1,e.message])
				for clue in p.get("clues",[]):note(clue,true)
				for person in main.life.residents:
					var profile=person.profile
					if profile.get("trust",0)>=2 and profile.get("birthday",-1)==int(city.day)%84 and profile.get("celebrated",-1)!=city.day:
						action("Celebrate with "+person.title,celebrate.bind(profile))
		"Banking":
			if p.transactions.is_empty():note("Opening balance   $%d"%p.cash)
			for e in p.transactions:note("Day %d   %s\n%+d     Balance $%d"%[e.day+1,e.source,e.amount,e.balance])
		"Inventory":
			note("Groceries × %d"%p.groceries)
			for item in p.inventory:note("%s × %d"%[item,p.inventory[item]])
		"Apartment":
			var home=hud.ed.world.get_object(p.get("Homes",""))
			if home:
				action("Go home",func():close();cam.interior(home))
				action("Step outside",func():
					close()
					cam.leave()
					hud.ed.rig.target=home.position
					cam.enter("Walk"))
				if cam.room and cam.room_uid==home.uid:
					action("Sleep until 07:00",func():
						var elapsed=fposmod(7.-cam.hour,24.)
						Life.advance(main,elapsed if elapsed>.01 else 24.)
						p.needs.Energy=100
						cam.lighting()
						change("Good morning."))
					action("Cook a meal",func():
						if p.groceries<=0:return change("Buy groceries first.")
						p.groceries-=1
						p.needs.Hunger=100
						change("Meal ready."))
					action("Shower",func():p.needs.Hygiene=100;change("Refreshed."))
					action("Watch TV",func():p.needs.Mood=100;change("Mood restored."))
				action("Groceries • $20",func():
					if p.cash<20:return
					Life.post(city,p,-20,"Groceries")
					p.groceries+=4
					change("Four meals added."))
			for id in p.properties:
				var o=hud.ed.world.get_object(id)
				if o:action("Move to "+o.display_name,func():p.Homes=id;change("Residence updated."))
			if p.properties.size()>1:
				for id in p.properties:
					if id!=p.Homes:
						action("Sell "+str(id)+" • $765",func():
							if id not in p.properties:return
							p.properties.erase(id)
							Life.post(city,p,765,"Sale of home")
							change("Sold."))
			action("Buy & furnish",panel.bind(2))
		"Decorate":
			if not cam.room or cam.room_uid!=p.get("Homes",""):
				note("Go home first, then face the spot to furnish.")
				return
			var layout=p.get_or_add("layouts",{}).get_or_add(p.Homes,[])
			note("Furniture is placed one metre ahead, facing you. Turn to adjust its rotation.")
			for model in ["Chair","CafeTable","Planter","FernPlanter"]:
				action("Place "+model+" • $40",func():
					var at=cam.current-cam.room.position-Basis(Vector3.UP,cam.heading).z*1.2
					if p.cash<40:return change("Insufficient funds.")
					if not cam.fitout.clear(at) or at.distance_to(Vector3(0,0,4))<1.:return change("Leave the entrance and furniture clear.")
					layout.append({"x":at.x,"z":at.z,"yaw":cam.heading,"model":model})
					Life.post(city,p,-40,model)
					close()
					var old=cam.current
					var yaw=cam.heading
					cam.interior(hud.ed.world.get_object(p.Homes))
					cam.current=old
					cam.heading=yaw)
			if layout.size():
				action("Return last piece • +$40",func():
					layout.pop_back()
					Life.post(city,p,40,"Furniture return")
					close()
					cam.interior(hud.ed.world.get_object(p.Homes)))
		"Garage":
			note("Fuel %d%%"%p.get("fuel",100.))
			action("Paint or buy car",panel.bind(2))
			action("Rear mirror • "+("On" if p.get("mirror",true) else "Off"),func():p.mirror=not p.get("mirror",true);open(page))
			for o in hud.ed.world.objects.values():
				if "Gas Station" in o.display_name:
					if cam.mode=="Drive" and o.position.distance_to(cam.current)<25:
						action("Fill tank • $25",refuel.bind(25))
					else:action("Route to pump • "+t.district(o.uid),navigate.bind(o.uid))
			if p.get("fuel",100.)<=0:action("Roadside assistance • $45",refuel.bind(45))
		"Jobs":
			note("Work 07:00–21:00 • Promotion every 3 shifts up to grade 6.")
			if p.has("offer"):
				action("Accept • "+p.offer,func():p.career=p.offer;p.erase("offer");change("Hired • "+p.career))
			if p.has("order"):
				action("Continue "+p.order.job,contract.bind(p.order.job))
				action("Cancel order",cancel_order)
			for job in ["Delivery","Taxi","City bus","Restaurant","Fishing","Retail","Construction","Mechanic","Farming","Government"]:
				if p.get("career","")==job:
					action("Start "+job+" • grade %d"%(1+mini(5,int(p.rank_by_job.get(job,0))/3)),work.bind(job))
				else:action("Apply • "+job,func():p.offer=job;change("Offer received from "+job))
			if hud.ed.world.get_object("pier_sushi"):
				action("Sell catch to Eddie • $12 each",sell)
				action("Visit sushi restaurant",func():close();hud.neighborhood.visit("pier_sushi"))
		"Pets":
			if not p.has("pet"):
				for species in ["Labrador","Cat"]:
					action("Adopt "+species,func():
						p.pet={"species":species,"name":"Pepper" if species=="Cat" else "Maple","bond":1,"hunger":100,"follow":true}
						t.log_event("Welcome home, "+p.pet.name)
						change("Adopted "+p.pet.name))
			else:
				note("%s • %s • Bond %d • Fullness %d"%[p.pet.name,p.pet.species,p.pet.bond,p.pet.hunger])
				action("Stay home" if p.pet.follow else "Follow me",func():p.pet.follow=not p.pet.follow;change("Updated."))
				action("Feed and play",func():
					if p.groceries<1:return change("Buy groceries first.")
					p.groceries-=1
					p.pet.hunger=100
					p.pet.bond+=1
					p.needs.Social=100
					change(p.pet.name+" trusts you."))
		"GPS":
			action("Clear route",func():target="";close())
			for id in [p.get("Homes",""),"pier_sushi","pier_fishing"]+main.life.locations.keys():
				var o=hud.ed.world.get_object(id)
				if o:action(main.management.title(o)+" • "+t.district(id),navigate.bind(id))
		"Story":
			if city.get("avalon",false):action("Begin Story",hud.choose_story)
			else:note("Choose Story from Modes to start in New Avalon.")
		"Election":
			var voters=0
			for person in main.life.residents:
				if person.profile.get("trust",0)>1:voters+=1
			note("Friends %d / 3    •    Shifts %d / 6"%[voters,p.rank_by_job.values().reduce(func(a,b):return a+b,0)])
			if voters>=3 and p.rank_by_job.values().reduce(func(a,b):return a+b,0)>=6:
				action("Run for mayor",func():
					if main.management.stats.get("happy",0)+voters<51:return change("Support below 51%. Improve local happiness.")
					p.mayor=true
					t.log_event("Avalon elects "+p.get("name","Alex"))
					close()
					cam.leave()
					hud.start_role("Mayor"))

func celebrate(profile):
	var city=hud.ed.world.city
	if profile.get("celebrated",-1)==city.day or profile.get("birthday",-1)!=int(city.day)%84:return
	profile.celebrated=city.day
	profile.trust+=1
	main.life.trade.remember(profile,"You came to my birthday")
	Life.advance(main,2.)
	main.life.trade.player().needs.Social=100
	change("Spent two hours celebrating with "+profile.title+".")

func navigate(id):
	target=id
	close()
	if cam.mode!="Walk" and cam.mode!="Drive" or cam.room:
		var o=hud.ed.world.get_object(cam.room_uid)
		cam.leave()
		if o:hud.ed.rig.target=o.position
		cam.enter("Walk")

func sell():
	var t=main.life.trade
	var p=t.player()
	if p.get("fresh_catch",[]).is_empty():return change("Cast with R at the waterfront first.")
	var b=t.book("pier_sushi")
	if b.get("closed",false) or b.reserve<12:return change("Restaurant cannot buy today.")
	var label=p.fresh_catch.back()
	if p.inventory.get(label,0)<1:return change("Fish missing from inventory.")
	p.fresh_catch.pop_back()
	p.inventory[label]-=1
	b.reserve-=12
	b.fish+=1
	b.received+=1
	t.refresh("pier_sushi")
	Life.post(hud.ed.world.city,p,12,"Fresh fish")
	t.log_event("Eddie received fresh "+label,"pier_sushi")
	p.supplied=true
	tale.event("fish")
	if p.get("career","")=="Fishing":
		p.rank_by_job.Fishing=int(p.rank_by_job.get("Fishing",0))+1
	change("Sold for $12.")

func work(job):
	var t=main.life.trade
	var p=t.player()
	if cam.hour<7 or cam.hour>=21:return change("Next shift opens at 07:00.")
	if not cam.shift.is_empty():return change("Finish the current shift first.")
	if p.has("order") and p.order.job!=job:return change("Finish or cancel the active order first.")
	if p.get("career","")!=job:return change("Accept the offer first.")
	if job in ["Retail","Construction","Mechanic","Government"]:
		contract(job)
		return
	if job=="Farming":
		for id in t.sources:
			if not hud.ed.world.get_object(id).extra.get("fishery",false):
				close()
				hud.neighborhood.visit(id)
				return
		return change("No farms in this world.")
	if job=="Fishing":
		navigate("pier_fishing")
		return
	if job=="Restaurant":
		if not cam.room or cam.room_uid!="pier_sushi":return change("Visit the restaurant and reopen Jobs.")
		p.on_duty=true
		return change("Serve three real orders here. Open Jobs to check progress. %d/3"%p.get("served",0))
	close()
	hud.neighborhood.start_shift(job)
	if cam.shift.is_empty():open("Jobs")

func route():
	if expeditions.cave:return
	if cam.room or cam.mode not in ["Walk","Drive"] or movie or tale.zone!="":return
	var graph=main.life.graph
	if graph.get_point_count()==0:return
	var here=graph.get_closest_point(cam.current)
	var id=target if cam.shift.is_empty() else cam.shift.stops[cam.shift.index]
	var o=hud.ed.world.get_object(id)
	var lead=tale.destination() if tale.active() and (id=="" or cam.shift.get("story",false)) else Vector3.INF
	if expeditions.enabled() and id=="" and cam.shift.is_empty():
		var trip=expeditions.lead()
		if not trip.is_empty():lead=trip.pos
	var bounds=Rect2(22,hud.size.y-211,222,184)
	var center=bounds.get_center()
	hud.draw_rect(bounds,Color("0f2536ed"))
	var line=PackedVector3Array()
	var zoom=.9
	if lead.is_finite():
		line=graph.get_point_path(here,graph.get_closest_point(lead))
		line.append(lead)
		for point in line:zoom=minf(zoom,76./maxf(1,point.distance_to(cam.current)))
	elif o:
		line=graph.get_point_path(here,main.life.locations.get(id,graph.get_closest_point(o.position)))
		for point in line:zoom=minf(zoom,76./maxf(1,point.distance_to(cam.current)))
	var turn=""
	var points=PackedVector2Array()
	var length=0.
	for i in line.size():
		var v=line[i]-cam.current
		points.append(center+Vector2(v.x,v.z)*zoom)
		if i>0:length+=line[i].distance_to(line[i-1])
		if i>0 and i+1<line.size() and turn=="":
			var before=line[i]-line[i-1]
			var after=line[i+1]-line[i]
			var angle=Vector2(before.x,before.z).angle_to(Vector2(after.x,after.z))
			if absf(angle)>.55:
				turn=("Right" if angle>0 else "Left")+" in %dm"%length
	var visited={}
	visited[here]=true
	var queue=[here]
	while not queue.is_empty() and visited.size()<400:
		var a=queue.pop_back()
		var va=graph.get_point_position(a)-cam.current
		for b in graph.get_point_connections(a):
			var vb=graph.get_point_position(b)-cam.current
			if vb.length()*zoom>84:continue
			hud.draw_line(center+Vector2(va.x,va.z)*zoom,center+Vector2(vb.x,vb.z)*zoom,Color("476371"),2.)
			if not visited.has(b):
				visited[b]=true
				queue.append(b)
	if turn!="":hud.draw_string(hud.get_theme_default_font(),bounds.position+Vector2(8,174),turn,HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color("ffc067"))
	if points.size()>1:hud.draw_polyline(points,Color("65e6ca"),4.,true)
	if points.size()>0:hud.draw_circle(points[-1],5,Color("ffc067"))
	hud.draw_circle(center,5,Color.WHITE)
	hud.draw_line(center,center+Vector2.UP.rotated(-cam.heading)*13,Color.WHITE,3.)
	hud.draw_string(hud.get_theme_default_font(),bounds.position+Vector2(8,18),"N   •   "+(("%dm"%length if points.size() else "No route") if o or lead.is_finite() else "Avalon"),HORIZONTAL_ALIGNMENT_LEFT,-1,14)

func _process(dt):
	if not hud:return
	var city=hud.ed.world.city
	if not is_same(city,active_city):
		active_city=city
		target=""
		hide()
		if is_instance_valid(pet):pet.queue_free()
		pet=null
	var p=city.get("player",{})
	update_mirror(city,p)
	if is_instance_valid(pet):pet.hide()
	if not city.get("citizen",false) or not p.has("pet") or cam.mode!="Walk":return
	if not p.pet.follow and cam.room_uid!=p.get("Homes",""):return
	if not is_instance_valid(pet):
		pet=load("res://scenes/fauna/"+p.pet.species+".scn").instantiate()
		cam.add_child(pet)
		if p.pet.species=="Labrador":pet.scale*=.62
	pet.show()
	var spot=cam.current+Basis(Vector3.UP,cam.heading)*Vector3(.9,0,1.4)
	if pet.position.distance_to(spot)>12:pet.position=spot
	var anim=pet.find_child("AnimationPlayer",true,false)
	if anim:
		var clip="Walk" if pet.position.distance_to(spot)>.1 and anim.has_animation("Walk") else "Idle"
		if anim.current_animation!=clip:anim.play(clip)
	pet.position=pet.position.move_toward(spot,dt*5.)
	pet.rotation.y=cam.heading

func refuel(cost):
	var p=main.life.trade.player()
	if p.cash<cost:return change("Insufficient funds.")
	Life.post(hud.ed.world.city,p,-cost,"Fuel")
	p.fuel=100.
	change("Tank full.")

func update_mirror(city,p):
	if cam.mode!="Drive" or not city.get("citizen",false) or not p.get("mirror",true):
		if mirror:
			mirror_screen.hide()
			mirror.render_target_update_mode=SubViewport.UPDATE_DISABLED
		return
	if not mirror:
		mirror=SubViewport.new()
		mirror.size=Vector2i(384,112)
		mirror.world_3d=cam.get_world_3d()
		add_child(mirror)
		rear=Camera3D.new()
		mirror.add_child(rear)
		rear.fov=38
		rear.far=160
		mirror_screen=TextureRect.new()
		hud.add_child(mirror_screen)
		mirror_screen.texture=mirror.get_texture()
		mirror_screen.flip_h=true
		mirror_screen.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		mirror_screen.size=Vector2(288,84)
		mirror_screen.mouse_filter=MOUSE_FILTER_IGNORE
	mirror_screen.visible=not visible
	mirror_screen.position=Vector2(hud.size.x-310,14)
	mirror.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	rear.global_position=cam.current+Vector3.UP*1.6+Basis(Vector3.UP,cam.heading).z*3.
	rear.rotation.y=cam.heading+PI


# Work orders stay tied to a particular site and a particular stock book.
func contract(job):
	var city=hud.ed.world.city
	var t=main.life.trade
	var p=t.player()
	var order=p.get("order",{})
	if order.is_empty():
		var sites=[]
		match job:
			"Retail":sites=t.dry_goods.duplicate()
			"Construction":sites=main.life.business.duplicate()
			"Mechanic":
				for obj in hud.ed.world.objects.values():
					if obj.layer=="vehicle":sites.append(obj.uid)
			"Government":sites=main.life.parks+main.life.schools
		for id in sites:
			var obj=hud.ed.world.get_object(id)
			if not obj or t.book(id).get("closed",false):continue
			if job=="Construction" and obj.extra.get("level",1)>=3:continue
			if job=="Retail" and t.book(id).goods>=24:continue
			if p.get("completed_sites",{}).get(id,-1)==city.day:continue
			order={"job":job,"id":id,"stage":0}
			break
		if order.is_empty():return change("No open requests today.")
		if job!="Government":
			for id in t.depots:
				if t.book(id).goods>=1:
					order.source=id
					break
			if not order.has("source"):return change("Waiting for warehouse stock.")
		else:order.stage=1
		p.order=order
		hud.ed.history.mark_dirty()
	if order.job!=job:return change("Finish your "+order.job+" order first.")
	var id=order.get("source","") if order.stage==0 else order.id
	var obj=hud.ed.world.get_object(id)
	if not obj:
		cancel_order()
		return
	if cam.room_uid!=id and (cam.mode not in ["Walk","Drive"] or cam.current.distance_to(obj.position)>19):
		hud.messages=["Go to "+obj.display_name+" and reopen Jobs to "+("collect supplies." if order.stage==0 else "finish work."),6]
		navigate(id)
		return
	if order.stage==0:
		if t.book(id).goods<1:return change("Warehouse empty. Cancel and try another order.")
		t.book(id).goods-=1
		order.stage=1
		navigate(order.id)
		return
	var b=t.book(id)
	if b.get("closed",false):return change("Site closed. Cancel the order.")
	var municipal=main.management.state()
	var base={"Government":60,"Construction":115,"Mechanic":90,"Retail":50}[job]
	match job:
		"Retail":
			b.goods+=1
			b.received+=1
			t.refresh(id)
		"Construction":
			if obj.extra.get("level",1)>=3:return change("Already upgraded. Cancel this order.")
			obj.extra.level=int(obj.extra.get("level",1))+1
			main.life.invalidate()
		"Mechanic":
			obj.extra.serviced_day=city.day
			if p.get("vehicle","")==id:p.fuel=100.
		"Government":
			var area=t.ledger.get_or_add("streets",{}).get_or_add(t.district(id),{"value":50})
			area.value=mini(100,area.value+2)
	p.erase("order")
	p.get_or_add("completed_sites",{})[id]=city.day
	var wage=Life.pay(main,job,base)
	if job in ["Government","Construction"]:municipal.cash-=wage
	elif job=="Retail":b.cost+=wage
	if order.has("source"):
		var depot=t.book(order.source)
		depot.gross+=2
		depot.revenue+=2
		b.cost+=2
	target=""
	t.log_event(job+" completed at "+obj.display_name,id)
	change("Order complete • +$%d"%wage)

func cancel_order():
	var p=main.life.trade.player()
	var order=p.get("order",{})
	if order.get("stage",0)==1 and order.has("source"):main.life.trade.book(order.source).goods+=1
	p.erase("order")
	target=""
	change("Order closed.")

