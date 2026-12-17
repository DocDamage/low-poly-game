extends PanelContainer
var hud
var life
var city
var rows:=VBoxContainer.new()
var page:=0
var elapsed:=0.0
const Landmarks=preload("res://scripts/world/landmarks.gd")
const Venues=preload("res://scripts/world/venues.gd")
const Social=preload("res://scripts/meridian/resident_social.gd")
const Programs=preload("res://scripts/meridian/city_programs.gd")
const MeridianCity=preload("res://scripts/meridian/city_state.gd")
const Resident=preload("res://scripts/world/resident.gd")
var portrait:Node3D
var scroll:=ScrollContainer.new()

func setup(owner_hud) -> void:
	hud=owner_hud
	life=hud.m.life
	city=hud.city
	hud.add_child(self)
	set_anchors_preset(PRESET_LEFT_WIDE)
	offset_left=14
	offset_top=125
	offset_bottom=-84
	offset_right=456
	add_theme_stylebox_override("panel",UITheme.box(Color("112832fa"),Color("477485"),14,12))
	var box:=VBoxContainer.new()
	add_child(box)
	var tabs:=HBoxContainer.new()
	box.add_child(tabs)
	for title in ["People","Trade","Life","News","Places"]:
		hud.button(tabs,title,show_page.bind(tabs.get_child_count()))
	hud.button(tabs,"×",hide)
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical=SIZE_EXPAND_FILL
	box.add_child(scroll)
	scroll.add_child(rows)
	rows.size_flags_horizontal=SIZE_EXPAND_FILL
	hide()

func note(value:String,accent:=false) -> Label:
	var label:=Label.new()
	label.text=value
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_color_override("font_color",Color("8df2ce") if accent else Color("e5edf0"))
	rows.add_child(label)
	return label

func focus_site(uid:String) -> void:
	var o:=life.w.get_object(uid) as PlacedObject
	if o:
		hud.ed.rig.target=o.position
		hud.ed.rig.distance=maxf(42,o.size.length()*1.18) if o.asset_id.begins_with(Landmarks.PREFIX) else 42
		hud.ed.rig.snap_to_target()
		hud.ed.selection.set_selection([uid])
		hide()

func follow(a:Dictionary) -> void:
	if not is_instance_valid(a.get("node")):
		show_page(page)
		return
	var cam=hud.m.cinema
	cam.enter("Follow")
	cam.following=a
	cam.chase=Vector3.ZERO
	hide()

func visit(uid:String) -> void:
	var o:=life.w.get_object(uid) as PlacedObject
	if o:
		hide()
		hud.m.cinema.interior(o)

func show_page(index:int) -> void:
	hud.build.hide()
	page=index
	scroll.scroll_vertical=0
	for row in rows.get_children():
		rows.remove_child(row)
		row.queue_free()
	show()
	var ledger:Dictionary=life.trade.ledger
	match page:
		0:
			note("Neighbors   /   Select a name to follow",true)
			if life.routing.is_empty():
				note("Press Play and grow the population to meet residents.")
			for person in life.residents:
				if not life.routing.has(person.index):
					hud.button(rows,person.title+" • History",conversation.bind(person.index))
					continue
				var a:Dictionary=life.routing[person.index]
				var b:Button=hud.button(rows,a.title,follow.bind(a))
				b.set_meta("person",a.index)
				b.clip_text=true
				b.tooltip_text=a.job
				hud.button(rows,"Talk  /  History",conversation.bind(a.index))
		1:
			note("Parking • %d workplaces • %d drivers switched to walking"%[life.commute.parking.size(),life.commute.rejected],true)
			note("Local trade   /   Follow a van or visit a supplier",true)
			for a in life.cars:
				if a.vehicle in ["van","bus"]:
					var b:Button=hud.button(rows,a.title+" • "+a.activity,follow.bind(a))
					b.set_meta("driver",a)
					b.clip_text=true
			for uid in life.trade.coast+life.trade.sources+life.trade.processors+life.trade.depots+life.dining.filter(func(id):return id not in life.trade.coast)+life.trade.shops:
				var o:=life.w.get_object(uid) as PlacedObject
				if not o: continue
				var label:String=city.title(o)
				if uid in life.trade.coast:
					label="Waterfront • "+label
				hud.button(rows,label,focus_site.bind(uid))
				note(life.trade.describe(uid)).set_meta("site",uid)
				business_actions(uid)
				if city.venue(o)!="":
					hud.button(rows,"Enter "+city.venue(o).to_lower(),visit.bind(uid))
		2:
			var player:Dictionary=life.trade.player()
			wallet(player)
			note("Your character   /   V switches walking view",true)
			avatar_editor(player)
			hud.button(rows,"Character Creator",hud.creator.open,true)
			var field:=LineEdit.new()
			field.text=player.get("name","Alex")
			field.max_length=20
			field.text_changed.connect(func(v):player.name=v; hud.ed.history.mark_dirty())
			rows.add_child(field)
			var line:=HBoxContainer.new()
			rows.add_child(line)
			for key in ["Coat","Hair","Skin"]:
				var color:=ColorPickerButton.new()
				color.text=key
				color.color=portrait.get_child(0).get(key.to_lower())
				color.color_changed.connect(func(c):player[key]=c.to_html(); redraw_avatar(player); hud.ed.history.mark_dirty())
				line.add_child(color)
				color.tooltip_text=key
				color.custom_minimum_size.x=100
				color.custom_minimum_size.y=34
			hud.button(rows,"Take a walk",func():hide(); hud.m.cinema.enter("Walk"))
			for kind in ["Homes","vehicle"]:
				var car:bool=kind=="vehicle"
				var options:=OptionButton.new()
				options.fit_to_longest_item=false
				rows.add_child(options)
				var ids:=[]
				for o in life.w.objects.values():
					if (o.layer=="vehicle" if car else city.role(o)=="Homes"):
						options.add_item("%s  •  %d, %d" % [o.display_name,o.position.x,o.position.z])
						ids.append(o.uid)
				if ids.is_empty():
					note("Place a parked car." if car else "Build a home.")
					continue
				options.select(maxi(0,ids.find(player.get(kind,""))))
				var price:=450 if car else 850
				hud.button(rows,"Buy car • $450" if car else "Buy home • $850",func():
					if player.get(kind)==ids[options.selected] or player.cash<price or ids[options.selected] in player.get("properties",[]):return
					if life.w.city.has("life_version"):hud.phone.Life.post(life.w.city,player,-price,"Car" if car else "Property")
					else:player.cash-=price
					player[kind]=ids[options.selected]
					if not car:
						player.erase("lease")
						player.get_or_add("properties",[]).append(player[kind])
					hud.ed.history.mark_dirty()
					show_page(2))
				var owned:=life.w.get_object(player.get(kind,"")) as PlacedObject
				if owned:
					hud.button(rows,("Drive • " if car else "Go home • ")+owned.display_name,func():
						hide()
						if car: hud.m.cinema.drive_car(owned)
						else: hud.m.cinema.interior(owned))
		4:
			store_builder()
			var search:=LineEdit.new()
			search.placeholder_text="Search names, categories or districts"
			search.clear_button_enabled=true
			rows.add_child(search)
			var matches:=[]
			search.text_changed.connect(func(query):
				scroll.scroll_vertical=0
				for pair in matches:
					pair[0].visible=query.strip_edges().to_lower() in pair[1])
			var groups:={}
			for o in life.w.objects.values():
				if not o.visible or o.layer!="structure": continue
				var kind:String=city.venue(o)
				if kind!="":groups.get_or_add(kind,[]).append(o)
			var kinds:=groups.keys()
			kinds.sort()
			if kinds.has("Homes"):
				kinds.erase("Homes")
				kinds.append("Homes")
			for kind in kinds:
				var head:=note("%s   ·   %d"%[kind,groups[kind].size()],true)
				var tokens:=""
				for o in groups[kind]:
					var line:=HBoxContainer.new()
					rows.add_child(line)
					var nameplate:String=city.title(o)
					if kind=="Homes":nameplate+="  (%d, %d)" % [o.position.x,o.position.z]
					var b:Button=hud.button(line,nameplate,visit.bind(o.uid))
					b.size_flags_horizontal=SIZE_EXPAND_FILL
					b.clip_text=true
					b.tooltip_text=nameplate
					hud.button(line,"Map",focus_site.bind(o.uid))
					var terms:String=(kind+" "+nameplate+" "+o.extra.get("district","")).to_lower()
					if kind=="Landmark":
						terms+=" "+String(Landmarks.spec(o.asset_id).event).to_lower()
						var start:=rows.get_child_count()
						landmark_row(o)
						for j in range(start,rows.get_child_count()):matches.append([rows.get_child(j),terms])
					matches.append([line,terms])
					tokens+=terms+"\n"
				matches.append([head,tokens])
		3:
			note("Milestones   /   $1,000 each",true)
			note("50 residents unlock the warehouse. Reach 100 with school coverage to unlock the greenhouse. Mix 20 beds, 5 jobs and a service in one district to earn village status.")
			note("Serve 5 local fish meals, then 20 with 80% happiness and bus coverage.")
			note("Earned • "+", ".join(ledger.get("awards",[])),true)
			note("Around town",true)
			for event in ledger.get("journal",[]):
				if life.w.get_object(event.uid):
					var b:Button=hud.button(rows,event.message,focus_site.bind(event.uid))
					b.clip_text=true
					b.tooltip_text=event.message
				else:
					note(event.message)
	refresh()

func refresh() -> void:
	for row in rows.get_children():
		if row.has_meta("balance"):row.text="Wallet  •  $%d"%life.trade.player().cash
		if row.has_meta("driver"):
			var a:Dictionary=row.get_meta("driver")
			row.text=a.title+" • "+a.activity
		if row.has_meta("person"):
			var a:Dictionary=life.routing.get(row.get_meta("person"),{})
			if not a.is_empty():
				row.text=a.title+"  •  "+a.activity
		if row.has_meta("site"):
			row.text=life.trade.describe(row.get_meta("site"))

func _process(dt:float) -> void:
	if visible:
		elapsed+=dt
		if elapsed>1:
			elapsed=0
			refresh()

func store_builder() -> void:
	var line:=HBoxContainer.new()
	rows.add_child(line)
	var type:=OptionButton.new()
	var brand:=OptionButton.new()
	for field in [type,brand]:
		field.fit_to_longest_item=false
		field.size_flags_horizontal=SIZE_EXPAND_FILL
		line.add_child(field)
	var options:=Venues.BRANDS.keys()
	options.sort()
	for k in options:
		if k not in ["Farm","Fishery","Warehouse","Power","Water","Waste"]:type.add_item(k)
	var update:=func(i):
		brand.clear()
		brand.add_item("Auto name")
		for title in Venues.BRANDS[type.get_item_text(i)]:brand.add_item(title)
	type.item_selected.connect(update)
	update.call(0)
	brand.tooltip_text="If taken, the next available name will be used."
	hud.button(line,"Build",func():
		var k:=type.get_item_text(type.selected)
		var id:=Venues.facade(k)
		var entry:=Catalog.get_asset(id)
		if entry.is_empty():
			note("Missing local building asset • "+id)
			return
		hud.chosen_brand=brand.get_item_text(brand.selected)
		hud.stamp="Venue/"+k
		hud.ed.arm_stamp(id)
		var size3:=WBUtil.arr_to_vec3(entry.size)
		hud.ed.placement.user_scale=minf(1.35,14.5/maxf(size3.x,size3.z))
		hide(),true)

func redraw_avatar(player:Dictionary) -> void:
	for old in portrait.get_children():
		portrait.remove_child(old)
		old.queue_free()
	portrait.add_child(life._person(37,false,player))

func avatar_editor(player:Dictionary) -> void:
	var line:=HBoxContainer.new()
	rows.add_child(line)
	var display:=SubViewportContainer.new()
	display.custom_minimum_size=Vector2(160,182)
	display.stretch=true
	line.add_child(display)
	var viewport:=SubViewport.new()
	viewport.own_world_3d=true
	viewport.transparent_bg=true
	display.add_child(viewport)
	var camera:=Camera3D.new()
	viewport.add_child(camera)
	camera.position=Vector3(0,1.13,2.52)
	camera.rotation.x=-0.09
	camera.fov=45
	camera.current=true
	for side in [-1,1]:
		var light:=DirectionalLight3D.new()
		light.rotation=Vector3(-0.51,side*0.81,0)
		light.light_energy=1.5 if side<0 else 0.6
		viewport.add_child(light)
	portrait=Node3D.new()
	portrait.rotation.y=PI-0.26
	viewport.add_child(portrait)
	redraw_avatar(player)
	var picks:=VBoxContainer.new()
	line.add_child(picks)
	picks.size_flags_horizontal=SIZE_EXPAND_FILL
	for key in ["style","outfit"]:
		var pick:=OptionButton.new()
		picks.add_child(pick)
		for value in (Resident.STYLES if key=="style" else Resident.OUTFITS):pick.add_item(value)
		pick.select(portrait.get_child(0).get(key))
		pick.item_selected.connect(func(i):
			player[key]=i
			hud.ed.history.mark_dirty()
			redraw_avatar(player))
	for key in ["glasses","beard"]:
		var toggle:=CheckBox.new()
		toggle.text=key.capitalize()
		toggle.button_pressed=portrait.get_child(0).get(key)
		picks.add_child(toggle)
		toggle.toggled.connect(func(on):
			player[key]=on
			hud.ed.history.mark_dirty()
			redraw_avatar(player))
	hud.button(picks,"Turn",func():portrait.rotation.y+=PI/2)


func changed(index:int) -> void:
	hud.ed.history.mark_dirty()
	show_page(index)

func conversation(index:int) -> void:
	if index>=life.residents.size():return
	for row in rows.get_children():
		rows.remove_child(row)
		row.queue_free()
	var p:Dictionary=life.residents[index].profile
	scroll.scroll_vertical=0
	hud.button(rows,"Back to People",show_page.bind(0))
	note("%s  •  %d years  •  %s"%[p.title,p.age,p.trait],true)
	note("%s  •  Grade %d  •  $%d"%[life.residents[index].job,p.rank,p.cash])
	note("“I like %s. My goal is to %s.”"%[p.favorite.to_lower(),p.goal.to_lower()])
	for group in ["parents","children","spouse"]:
		for id in ([p.spouse] if group=="spouse" else p.get(group,[])):
			if id>=0 and id<life.residents.size():
				hud.button(rows,group.capitalize()+"  •  "+life.residents[id].title,conversation.bind(id))
	if life.w.city.get("citizen",false):
		note(Social.standing(p)+" • Trust "+str(p.get("trust",0)))
		var last: Dictionary=p.get("last_conversation",{})
		if not last.is_empty():note("“"+last.reply+"”")
		if int(p.get("last_chat",-1))>=int(life.w.city.day):
			note("You've spoken today. Try again tomorrow.")
		else:
			for topic in Social.options(p):
				hud.button(rows,topic,func():
					var result:=Social.talk(p,topic,int(life.w.city.day))
					if result.is_empty():return
					life.trade.player().needs.Social=100
					life.trade.remember(p,topic+" • "+result.reply+" • Day "+str(int(life.w.city.day)+1))
					if topic=="Help out" and life.w.city.get("avalon",false):
						Programs.credit(MeridianCity.state(life.w.city),"social:help",p.title,int(life.w.city.day))
					hud.ed.history.mark_dirty()
					conversation(index))
	for subject in ["Ask about work","Invite to the festival"]:
		hud.button(rows,subject,func():
			var reply:String="I'm looking for work." if p.work=="" else "I go to "+city.title(life.w.get_object(p.work))+"."
			if subject=="Invite to the festival":
				reply="Let’s meet at "+hud.season_event+"!" if hud.season_event!="" else "Let’s wait for the next fair."
				if hud.season_event!="":p.invited=hud.season_event
			p.social=100
			life.trade.remember(p,"You spoke • "+reply)
			hud.ed.history.mark_dirty()
			conversation(index))
	for id in p.get("neighbor_bonds",{}):
		var other:=int(id)
		if other<0 or other>=life.residents.size():continue
		var score:int=p.neighbor_bonds[id].score
		note("%s • %s"%[life.residents[other].title,"Friend" if score>=2 else ("Rival" if score<=-2 else "Acquaintance")])
	for category in p.get("purchases",{}):note("%s • %d visits"%[category,p.purchases[category]])
	for memory in p.history:note(memory)

func business_actions(uid:String) -> void:
	var t=life.trade
	var b:Dictionary=t.book(uid)
	var p:Dictionary=t.player()
	if uid in t.depots:
		hud.button(rows,"Stop regional exports" if b.get("exports",false) else "Export surplus via port",func():
			b.exports=not b.get("exports",false)
			changed(1))
	if uid in t.depots or uid in t.processors:
		hud.button(rows,"Restore warehouse" if uid in t.processors else "Convert to food processor",func():
			var site:PlacedObject=life.w.get_object(uid)
			if not site:return
			if uid in t.depots and t.depots.size()<2:
				hud.messages=["Keep one warehouse for distribution",4]
				return
			site.extra.processor=uid not in t.processors
			life.rebuild()
			changed(1))
		return
	if uid not in t.shops and uid not in life.dining:return
	if b.get("closed",false) or not b.has("owner"):
		hud.button(rows,"Reopen • $500" if b.get("closed",false) else "Buy business • $500",func():
			if p.cash<500:
				hud.messages=["You need $500",3]
				return
			if life.w.city.has("life_version"):hud.phone.Life.post(life.w.city,p,-500,"Business • "+city.title(life.w.get_object(uid)))
			else:p.cash-=500
			b.reserve=500+maxi(0,b.reserve)
			b.closed=false
			b.owner="player"
			life.rebuild()
			changed(1))
	elif b.owner=="player":
		note("Your business  •  Half of positive profit goes to you")
		if life.w.city.has("life_version"):
			if t.hires(uid)<6:
				hud.button(rows,"Hire employee • $60",func():
					if p.cash<60:return
					hud.phone.Life.post(life.w.city,p,-60,"Hiring")
					b.staff=int(b.get("staff",0))+1
					life.population_changed=true
					changed(1))
			if b.has("franchise"):note("Branch of "+b.franchise,true)
			elif uid in life.dining:
				for id in life.dining:
					if id==uid or t.book(id).get("owner","")!="player":continue
					hud.button(rows,"Join restaurant franchise • $125",func():
						if p.cash<125:return
						hud.phone.Life.post(life.w.city,p,-125,"Franchise")
						var chain=t.book(id).get("franchise",city.title(life.w.get_object(id)))
						t.book(id).franchise=chain
						b.franchise=chain
						t.log_event(chain+" expands into "+t.district(uid),uid)
						changed(1))
					break
			for supplier in t.sources:
				if t.book(supplier).fish<1 or uid not in life.dining:continue
				hud.button(rows,"Order local fish • $3 each",func():
					var source=t.book(supplier)
					var amount=mini(12,mini(int(source.fish),floori(b.reserve/3.)))
					if amount<=0:return
					source.fish-=amount
					source.gross+=amount*3
					source.revenue+=amount*3
					b.reserve-=amount*3
					b.received+=amount
					b.fish+=amount
					t.refresh(uid)
					t.log_event("Local order • %d fish to "%amount+city.title(life.w.get_object(uid)),uid)
					changed(1))
				break
		var prices:=HBoxContainer.new()
		rows.add_child(prices)
		for amount in [-2,0,3]:
			hud.button(prices,["Discount","Regular","Premium"][[-2,0,3].find(amount)],func():
				b.markup=amount
				t.refresh(uid)
				changed(1)).disabled=b.get("markup",0)==amount

func wallet(p:Dictionary) -> void:
	note("Wallet  •  $%d"%p.cash,true).set_meta("balance",true)
	if p.has("activities"):note("Activities completed  •  %d / 78 sites"%p.activities.size())
	if p.has("passport"):note("Passport  •  "+", ".join(p.passport.keys()))
	for item in p.get("inventory",{}):
		note("%s × %d"%[item,p.inventory[item]])
	var jobs:=OptionButton.new()
	jobs.fit_to_longest_item=false
	var ids:=[]
	for uid in life.business+life.trade.sources+life.trade.processors+life.trade.depots+life.attractions:
		var obj:PlacedObject=life.w.get_object(uid)
		if obj and not life.trade.book(uid).get("closed",false):
			jobs.add_item(city.title(obj))
			ids.append(uid)
	if not ids.is_empty() and not life.w.city.has("life_version"):
		rows.add_child(jobs)
		jobs.select(maxi(0,ids.find(p.get("job",""))))
		hud.button(rows,"Select employer",func():
			p.job=ids[jobs.selected]
			changed(2))
		if p.has("job") and life.w.get_object(p.job):note("Employer • "+city.title(life.w.get_object(p.job)))
	else:jobs.free()
	if p.has("Homes"):
		for item in ["Chair","Side table","Planter"]:
			if p.get("furniture",{}).has(item):continue
			var owned:bool=p.get("inventory",{}).get(item,0)>0
			hud.button(rows,"Furnish • "+item+("" if owned else "  $40"),func():
				if owned:p.inventory[item]-=1
				elif p.cash>=40:p.cash-=40
				else:return
				p.get_or_add("furniture",{})[item]={"Chair":"Chair","Side table":"CafeTable","Planter":"Planter"}[item]
				changed(2))
	if hud.season_event!="":
		hud.button(rows,"Attend "+hud.season_event,func():
			hide()
			hud.m.cinema.enter("Walk")
			hud.m.cinema.current=hud.festival.to_global(Vector3(0,0,5))
			life.trade.log_event(p.get("name","Alex")+" joined "+hud.season_event)
			hud.ed.history.mark_dirty())
	if life.w.get_object(p.get("vehicle","")):
		var color:=ColorPickerButton.new()
		color.text="Vehicle paint"
		color.color=Color(p.get("paint","ea975e"))
		color.color_changed.connect(func(c):
			p.paint=c.to_html()
			var lot=life.w.get_object(p.get("vehicle",""))
			if lot and lot._model:
				var shell=lot._model.get_node_or_null("AvalonMotor")
				if shell:shell.enamel.albedo_color=c
			hud.ed.history.mark_dirty())
		rows.add_child(color)
		if life.w.city.has("life_version"):return
		for duty in ["Delivery","Taxi","City bus"]:
			hud.button(rows,duty+" shift",start_shift.bind(duty))

func start_shift(duty:String) -> void:
	var p:Dictionary=life.trade.player()
	var stops:Array=[]
	var cargo:=""
	var origins:Array=life.trade.depots if duty=="Delivery" else life.locations.keys()
	if duty=="Delivery" and life.w.city.get("avalon",false) and life.w.get_object("pier_fishing") and life.w.get_object("pier_sushi") and life.trade.book("pier_fishing").fish>0:
		origins=["pier_fishing"]
	for uid in origins:
		if duty=="Delivery":
			var b:Dictionary=life.trade.book(uid)
			cargo="fish" if uid=="pier_fishing" else ("goods" if b.goods>0 else "produce")
			if b[cargo]<=0:continue
		elif duty=="City bus" and city.role(life.w.get_object(uid))!="Transit":continue
		elif duty=="Taxi" and city.role(life.w.get_object(uid))!="Homes":continue
		stops.append(uid)
		break
	if not stops.is_empty():
		var destinations:Array=life.trade.dry_goods if cargo=="goods" else (life.dining if duty=="Delivery" else life.business)
		if cargo=="fish":destinations=["pier_sushi"]
		for uid in destinations:
			if life.w.get_object(uid).position.distance_to(life.w.get_object(stops[-1]).position)>32:
				stops.append(uid)
				if stops.size()==(3 if duty=="City bus" else 2):break
	if stops.size()<2:
		hud.messages=["No available route. Check stock, transit and businesses.",4]
		return
	hide()
	var cam=hud.m.cinema
	var car=life.w.get_object(p.get("vehicle",""))
	if not car:
		for obj in life.w.objects.values():
			if obj.layer=="vehicle" and obj.visible:
				car=obj
				break
	if car and cam.drive_car(car,duty):
		hud.atlas.gps.clear()
		cam.shift={"duty":duty,"stops":stops,"cargo":cargo,"index":0}
		if duty=="Taxi":
			for resident in life.residents:
				if resident.home==stops[0] and resident.work!="" and resident.work!=stops[0]:
					stops[1]=resident.work
					cam.shift.rider=" • "+resident.title
					break


func landmark_row(o:PlacedObject) -> void:
	var d:=Landmarks.spec(o.asset_id)
	var data:=Landmarks.record(life.w.city,o.uid)
	var key:=o.asset_id.get_file()
	var count:int=life.trade.player().get("activities",{}).get(key,0)
	note("X  •  "+preload("res://scripts/world/attraction_list.gd").LIST[key][1]+("   ✓ ×%d"%count if count else ""))
	if Landmarks.rating(o.asset_id)!="":note(Landmarks.rating(o.asset_id))
	note("%d visits  •  %d tours  •  $%d admissions"%[data.visits,data.tours,data.receipts])
	var event:bool=Landmarks.active(life.w.city,o.uid)
	hud.button(rows,("Now on • " if event else "Host • ")+d.event,func():
		if not is_instance_valid(o):return
		data.event_month=Landmarks.month(life.w.city)
		life.trade.log_event(d.title+" • "+d.event,o.uid)
		life.invalidate()
		changed(4)).disabled=event

