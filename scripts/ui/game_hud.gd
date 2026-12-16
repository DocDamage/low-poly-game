extends Control

const Landmarks=preload("res://scripts/world/landmarks.gd")
const Civic = preload("res://scripts/world/civic.gd")
const MONTHS := ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
var m
var ed: WorldEditor
var city
var advanced := false
var mode := OptionButton.new()
var speed_buttons := []
var saved_camera_mode:=""
var summary := Label.new()
var notice := Label.new()
var bar := HBoxContainer.new()
var controls := HBoxContainer.new()
var play: Button
var build := PanelContainer.new()
var palette := GridContainer.new()
var collections:=OptionButton.new()
var thumbs := {}
var timer := 0.0
var traffic := false
var clock_month := 0
var creative_elapsed := 0.0
var current_world := {}
var season_event := ""
var last_season := -1
var festival := Node3D.new()
var stamp := ""
var chosen_brand:=""
const Venues=preload("res://scripts/world/venues.gd")
var origin := Vector2.ZERO
var messages := []
var neighborhood:=preload("res://scripts/ui/neighborhood_panel.gd").new()
var alert:=Button.new()
var services:Button
var phone=preload("res://scripts/ui/citizen_phone.gd").new()
var phone_button:Button
var creator=preload("res://scripts/ui/character_creator.gd").new()
var atlas=preload("res://scripts/navigation/atlas.gd").new()
var badges:=[]

func button(parent: Control, title: String, action: Callable, accent := false) -> Button:
	var b := Button.new()
	b.text = title
	if parent==controls or title=="City life":
		var icon_key:String={"City pack":"Pack","City life":"Services","Landmarks":"Town"}.get(title,title)
		b.icon=load("res://scenes/hud/"+icon_key+".svg")
		b.tooltip_text=title
	b.focus_mode=Control.FOCUS_NONE
	b.add_theme_stylebox_override("normal",UITheme.box(Color("ebc477") if accent else Color("182b3d"),Color("294052"),12,11))
	b.add_theme_color_override("font_color",Color("192c39") if accent else Color("f4efe6"))
	b.pressed.connect(action)
	parent.add_child(b)
	return b

func setup(main) -> void:
	m=main
	ed=m.editor
	city=m.management
	m.viewport_panel.add_child(self)
	ed.add_child(festival)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=MOUSE_FILTER_IGNORE
	var top:=PanelContainer.new()
	top.add_theme_stylebox_override("panel",UITheme.box(Color("0b1521ee"),Color("36556b"),16,7))
	add_child(top)
	top.position=Vector2(14,12)
	top.add_child(bar)
	for title in ["Creative","Mayor","Harbor challenge","Market Square challenge"]:
		mode.add_item(title)
	bar.add_child(mode)
	mode.item_selected.connect(change_mode)
	summary.add_theme_color_override("font_color",Color("38d6c5"))
	bar.add_child(summary)
	play=button(bar,"Play",m.toggle_play,true)
	for rate in [1,2,4]:
		var rate_button:=button(bar,str(rate)+"×",func():
			city.speed=rate
			if not m.life.running:
				m.toggle_play())
		speed_buttons.append(rate_button)
	button(bar,"Save",m.run_command.bind("save"))
	button(bar,"Modes",welcome)
	button(bar,"Editor",toggle_editor)
	button(bar,"Audio",m.soundscape.options)
	services=button(bar,"City life",func():
		neighborhood.hide()
		build.hide()
		m.inspector.hide()
		if m.ops.ui.visible:m.ops.ui.hide()
		elif not m.ops.incident.is_empty():m.ops.ui.switch(2)
		else:m.ops.ui.page())
	add_child(notice)
	notice.position=Vector2(16,73)
	notice.add_theme_stylebox_override("normal",UITheme.box(Color("0b1521eb"),Color.TRANSPARENT,10,10))
	notice.add_theme_color_override("font_color",Color("f4efe6"))
	notice.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(controls)
	controls.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	controls.grow_horizontal=GROW_DIRECTION_BOTH
	controls.grow_vertical=GROW_DIRECTION_BEGIN
	controls.offset_top=-16
	controls.offset_bottom=-16
	button(controls,"Build",func(): show_menu(false),true)
	button(controls,"City pack",func(): show_menu(true))
	button(controls,"Landmarks",func(): build.hide(); show_menu(true,"Wonders"))
	button(controls,"Streets",func(): ed.set_tool("avenue"))
	button(controls,"Districts",func(): ed.set_tool("district"))
	button(controls,"Budget",func():
		neighborhood.hide()
		m.ops.ui.hide()
		build.hide()
		m.inspector.visible=not m.inspector.visible
		m.inspector.current_tab=2
		city.refresh())
	button(controls,"Town",func():
		m.inspector.hide()
		m.ops.ui.hide()
		if neighborhood.visible: neighborhood.hide()
		else: neighborhood.show_page(neighborhood.page))
	button(controls,"Traffic",func():traffic=not traffic)
	button(controls,"Walk",m.cinema.enter.bind("Walk"))
	button(controls,"Camera",m.cinema.open_panel)
	button(controls,"Undo",ed.undo)
	add_child(build)
	build.add_theme_stylebox_override("panel",UITheme.box(Color("142f3cf7"),Color("487284"),16,12))
	build.set_anchors_and_offsets_preset(PRESET_CENTER_BOTTOM)
	build.grow_horizontal=GROW_DIRECTION_BOTH
	build.grow_vertical=GROW_DIRECTION_BEGIN
	build.offset_top=-73
	build.offset_bottom=-73
	var scroll:=ScrollContainer.new()
	scroll.custom_minimum_size=Vector2(690,302)
	var catalog_box:=VBoxContainer.new()
	build.add_child(catalog_box)
	catalog_box.add_child(collections)
	collections.item_selected.connect(func(_idx):
		build.hide()
		show_menu(true,collections.text))
	catalog_box.add_child(scroll)
	scroll.add_child(palette)
	palette.columns=5
	build.hide()
	ed.message.connect(func(text,kind):
		if not advanced and kind!="info":
			messages=[text,3.5])
	ed.tool_changed.connect(func(t):
		if t!="stamp": stamp=""
		if t not in ["stamp","select","avenue","district"] and not advanced:
			toggle_editor())
	neighborhood.setup(self)
	preload("res://scripts/ui/road_cluster.gd").new().setup(self)
	phone.setup(self)
	phone_button=button(bar,"Phone [P]",phone.toggle,true)
	button(bar,"Map [Tab]",atlas.open)
	atlas.setup(self)
	creator.setup(self)
	add_child(alert)
	alert.position=Vector2(16,119)
	alert.pressed.connect(city.locate_problem)
	alert.hide()
	set_simple(true)
	update_info()

func set_simple(on:bool) -> void:
	advanced=not on
	for panel in [m.toolbar,m.tool_options,m.rail.get_parent(),m.inspector,m.drawer,m.status,m.map]:
		panel.visible=advanced
	if on:
		m.help.hide()
	ed.world.grid_view.configure(ed.world.spacing,ed.world.grid_origin,ed.world.world_size,ed.world.place_height,advanced and ed.world.grid_visible)
	visible=on
	if advanced:
		m._apply_drawer_height.call_deferred()

func toggle_editor() -> void:
	if ed.world.city.get("citizen",false):return
	set_simple(advanced)

func change_mode(i:int) -> void:
	phone.close()
	ed.world.city.citizen=false
	if i>=2:
		var folder:=OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://build")
		var path:=folder.path_join("Examples/"+("Harbor" if i==2 else "MarketSquare")+".world.json")
		m._guard_unsaved(func():
			if not FileAccess.file_exists(path):
				messages=["Example world missing",4]
				return
			m.cinema.leave()
			ed.open_world(path)
			ed.current_path=""
			city.set_enabled(true)
			city.state().won=false
			city.state().scenario="Harbor" if i==2 else "Market Square"
			city.state().cash=100000
			city.refresh())
	else:
		city.set_enabled(i==1)
		city.state().erase("scenario")

func show_menu(pack:bool,collection:="Ultima City") -> void:
	neighborhood.hide()
	m.inspector.hide()
	if m.ops.ui:m.ops.ui.hide()
	if build.visible and build.get_meta("pack",false)==pack:
		build.hide()
		return
	build.set_meta("pack",pack)
	thumbs.clear()
	palette.columns=5
	for b in palette.get_children():
		palette.remove_child(b)
		b.queue_free()
	var items:Dictionary=Civic.MODELS.duplicate() if not pack else {}
	collections.visible=pack
	if pack:
		collections.clear()
		collections.add_item("Ultima City")
		for group in ["Wonders","City landmarks","Power","Data & Tech","Medical"]:
			collections.add_item(group)
			if group==collection:
				collections.select(collections.item_count-1)
				for key in Landmarks.ENTRIES:
					var landmark:Dictionary=Landmarks.ENTRIES[key]
					if landmark.group==group:items[landmark.title]=Landmarks.PREFIX+key
		for group in Catalog.packs():
			if group=="Isometric Interiors" or group.begins_with("HanX "):
				collections.add_item(group)
				if group==collection:
					collections.select(collections.item_count-1)
		for id in Catalog.assets:
			if (collection=="Ultima City" and id.begins_with("Ultima City/")) or (id.begins_with("@local/") and Catalog.assets[id].pack==collection):
				items[Catalog.get_asset(id).name]=id
		palette.get_parent().scroll_vertical=0
	if items.is_empty():
		messages=["Index the Ultima City folder in Editor.",4]
		return
	for key in items:
		var id:String=items[key]
		var entry:=Catalog.get_asset(id)
		if entry.is_empty():
			continue
		var caption:String={"Amber Family House":"Amber House","Construction Tower":"Site Tower","Stone Office Building":"Stone Office","Playground Park":"Playground"}.get(key,key)
		var b:=button(palette,caption,func():
			stamp=key
			ed.arm_stamp(id)
			if not pack and key in Civic.WIDTH:
				var size:=WBUtil.arr_to_vec3(entry.size)
				ed.placement.user_scale=float(Civic.WIDTH[key])/maxf(size.x,size.z)
			else:
				ed.placement.user_scale=1.0
			build.hide())
		b.custom_minimum_size=Vector2(128,140)
		b.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
		b.vertical_icon_alignment=VERTICAL_ALIGNMENT_TOP
		b.expand_icon=true
		b.clip_text=true
		b.add_theme_font_size_override("font_size",12)
		var price:int={"structure":8000,"road":350,"vehicle":260,"nature":15}.get(entry.layer,40) if pack else 8000
		b.tooltip_text=entry.name+"   •   "+("$%d"%price if city.state().get("active",false) else "Free")
		if not pack and key in ["Warehouse","Farm"] and city.state().get("active",false):
			var award:="First block" if key=="Warehouse" else "School run"
			if award not in m.life.trade.ledger.get("awards",[]):
				b.disabled=true
				b.text=key+" 🔒"
				b.tooltip_text="Unlock at 50 residents" if key=="Warehouse" else "Unlock at 100 residents with school coverage"
		if id.begins_with(Landmarks.PREFIX):
			var d:=Landmarks.spec(id)
			var managed:bool=city.state().get("active",false)
			var locked:bool=managed and city.state().people<d.pop
			b.custom_minimum_size=Vector2(158,173)
			b.icon=load("res://scenes/landmarks/"+id.trim_prefix(Landmarks.PREFIX)+".png")
			b.text="%s\n%s"%[d.title,("%d residents"%d.pop if locked else ("$%d"%d.cost if managed else "Free"))]
			b.tooltip_text="%s  •  %d × %d m  •  %d m tall\n%s  •  %d residents  •  $%d"%[d.title,ceilf(d.size[0]),ceilf(d.size[2]),d.size[1],d.event,d.pop,d.cost]
			var service:=Landmarks.service(id)
			if Landmarks.rating(id)!="":b.tooltip_text+="\n"+Landmarks.rating(id)
			elif service!="":b.tooltip_text+="\nProvides "+service.to_lower()+" coverage"
			b.disabled=locked
			b.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
			palette.columns=4
		thumbs[id]=b
	build.show()

func prepare(rec: Dictionary) -> void:
	if rec.asset.id.begins_with(Landmarks.PREFIX):
		rec.use="Business"
		rec.layer="structure"
		return
	if stamp.begins_with("Venue/"):
		var kind:=stamp.trim_prefix("Venue/")
		if rec.asset.id==Venues.facade(kind):
			rec.layer="structure"
			rec.use="Business"
			rec.district="Commercial"
			rec.venue=kind
			rec.brand=chosen_brand
		return
	if rec.asset.id.begins_with("@local/"):
		if stamp in ["School Building","Kindergarten Building"]:
			rec.use="School"
		elif stamp.begins_with("Apartment") or stamp.begins_with("Row Houses"):
			rec.use="Homes"
		elif stamp=="Bus Stop":
			rec.layer="structure"
			rec.use="Transit"
		elif stamp.begins_with("Shop ") or stamp in ["Cafe Small","Corner Shop Building"]:
			rec.use="Business"
			rec.district="Commercial"
		return
	if stamp=="" or rec.asset.id!=Civic.MODELS.get(stamp,""):
		return
	rec.trade=stamp
	rec.layer="structure"
	rec.use=stamp if stamp in city.CAPACITY or stamp=="Homes" else "Business"
	if stamp=="Industry":
		rec.district="Industrial"
	elif stamp=="Fishing":
		rec.fishery=true
		rec.district="Coastal"
	elif stamp in ["Shop","Restaurant"]:
		rec.district="Commercial"

func update_info() -> void:
	if services:
		services.text="City life" if m.ops.incident.is_empty() else "⚠ Dispatch"
		services.tooltip_text=m.ops.incident.get("type","Transport, public works and emergencies")
	var s:Dictionary=city.state()
	var active:bool=s.get("active",false)
	mode.set_item_text(1,"Citizen" if ed.world.city.get("citizen",false) else "Mayor")
	mode.select(0 if not active else {"Harbor":2,"Market Square":3}.get(s.get("scenario",""),1))
	var month:=int(s.get("month",0)) if active else clock_month
	var hour:float=m.cinema.hour
	for b in speed_buttons:
		b.visible=size.x>=980
	mode.fit_to_longest_item=size.x>=1180
	for control in controls.get_children():
		if control is Button:
			control.text=control.tooltip_text if size.x>=1110 else ""
	var population:int=s.people if active else m.life.population
	summary.text="  %s %d   %02d:%02d    •    %d people    %s    %d%% happy   " % [MONTHS[month%12],1+month/12,int(hour),int(fmod(hour,1.0)*60),population,"$%d"%s.cash if active else "∞",city.stats.get("happy",100) if active else 100]
	if size.x<1250:
		summary.text="  %s  %02d:%02d   %d people   %s  "%[MONTHS[month%12],int(hour),int(fmod(hour,1.0)*60),population,"$%d"%s.cash if active else "∞"]
	play.text="Pause %d×"%city.speed if m.life.running else "Play"
	var text:="Click a traveler to follow   •   Click a car or building to enter   •   F2 editor"
	if ed.tool!="select":
		text=ed.tool.capitalize()+"   •   Esc to finish   •   R to rotate"
	if active and not city.stats.is_empty() and ed.tool=="select":
		text=city.advice.text
		if mode.selected>=2:
			var goals:Dictionary=city.objectives(s,city.stats)
			text="  •  ".join(goals.keys().map(func(k):return ("✓ " if goals[k] else "○ ")+k))
			if s.get("won",false):
				text="Challenge won   •   $50,000 awarded"+("   •   Modes → Campaign for Market Square" if mode.selected==2 else "")
	if season_event!="" and m.life.running and mode.selected<2 and ed.tool=="select":
		text+="    •    "+season_event
	if ed.tool=="stamp" and String(ed.placement.entry.get("id","")).begins_with(Landmarks.PREFIX):
		text=stamp+" • Face the visitor entrance toward a road • R rotate • Esc cancel"
	if stamp=="Fishing":
		text="Place a fishing boat in water within 65 m of a road.   •   Esc to finish"
	if stamp=="Restaurant":
		text="Build within 32 m of water for waterfront dining.   •   Esc to finish"
	if not messages.is_empty():
		text=messages[0]
	if mode.selected==2 and ed.tool=="select" and not s.get("won",false):
		text+="   •   %d/5 meals"%mini(5,s.get("meals",0))
	if m.cinema.mode!="":
		text=m.cinema.describe()+((m.cinema.pad.words("   •   Menu pause") if m.cinema.pad.modern else "   •   Start return") if m.cinema.pad.active else "   •   Esc to return")
	if m.life.trade.storm:
		text+="   •   Storm"
	elif m.life.trade.visitors>0:
		text+="   •   Summer visitors"
	if m.life.trade.incident>=0:
		text+="   •   Traffic incident"
	var personal=ed.world.city.get("citizen",false)
	var gamepad=m.cinema.pad
	var using_pad=gamepad.active and gamepad.modern
	phone_button.text="↑ Phone" if using_pad else "Phone [P]"
	for item in bar.get_children():
		if item is Button and item.text.begins_with("Map "):item.text=gamepad.words("Map  View") if using_pad else "Map [Tab]"
	phone_button.visible=personal
	services.visible=not personal
	mode.visible=not personal
	for child in bar.get_children():
		if child is Button and child.text=="Editor":child.visible=not personal
	controls.visible=not personal and m.cinema.mode==""
	if personal:
		var p=m.life.trade.player()
		summary.text="  Day %d    %02d:%02d   •   $%d   "%[ed.world.city.get("day",0)+1,hour,fmod(hour,1.)*60,p.cash]
		for rate in speed_buttons:rate.visible=size.x>=980 and m.cinema.mode==""
		if m.cinema.mode=="" and messages.is_empty():text=gamepad.words("A Walk    ↑ Phone    View Map    Menu Pause") if using_pad else "P   Phone    •    Jobs, GPS, home and messages"
	notice.text=text
	alert.visible=not personal and active and city.constraint!="" and m.cinema.mode=="" and not neighborhood.visible and ed.tool=="select"
	alert.text=city.advice.text+"  › Budget"
	if build.visible:
		for id in thumbs:
			if thumbs[id].icon==null:
				thumbs[id].icon=Thumbnails.get_thumbnail(id)

func _process(dt:float) -> void:
	if not is_same(current_world,ed.world.city):
		neighborhood.hide()
		current_world=ed.world.city
		clock_month=int(current_world.get("calendar",0))
		creative_elapsed=0.0
		last_season=-1
		m.cinema.hour=float(current_world.get("hour",13))
		m.cinema.lighting()
		ed.world.grid_view.configure(ed.world.spacing,ed.world.grid_origin,ed.world.world_size,ed.world.place_height,advanced and ed.world.grid_visible)
	if m.life.running and not phone.movie:
		current_world.hour=m.cinema.hour
		if not city.state().get("active",false):
			creative_elapsed+=dt*city.speed
			if creative_elapsed>=15:
				creative_elapsed-=15
				clock_month+=1
				m.life.trade.events({"month":clock_month})
				current_world.calendar=clock_month
		var calendar:int=city.state().month if city.state().get("active",false) else clock_month
		var season:=int(((calendar+1)%12)/3)
		if season!=last_season or (season_event=="" and m.life.population>0 and not (m.life.parks.is_empty() and m.life.dining.is_empty())):
			m.cinema.season=(season+3)%4
			last_season=season
			celebrate(season)
	if m.cinema.mode!=saved_camera_mode:
		saved_camera_mode=m.cinema.mode
		controls.visible=saved_camera_mode==""
		if saved_camera_mode!="":
			build.hide()
			neighborhood.hide()
		timer=0
	timer-=dt
	if not messages.is_empty():
		messages[1]-=dt
		if messages[1]<=0:
			messages.clear()
	if timer<=0 and visible:
		timer=0.2
		update_info()
		queue_redraw()

func click_problem(p:Vector2) -> bool:
	if ed.tool!="select" or m.cinema.mode!="":
		return false
	for badge in badges:
		if badge.rect.has_point(p):
			city.constraint=badge.key
			city.focus_uid=badge.uid
			city.locate_problem()
			return true
	return false

func _draw() -> void:
	if ed.world.city.get("citizen",false):
		return
	badges.clear()
	if m.cinema.mode!="":
		return
	var cam:=ed.rig.camera
	var scale_px:int=m.viewport_panel.container.stretch_shrink
	if traffic:
		var origins: Array=[]
		if m.life.trade.incident>=0 and m.life.graph.has_point(m.life.trade.incident):
			var hazard:Vector3=m.life.graph.get_point_position(m.life.trade.incident)
			if not cam.is_position_behind(hazard):
				draw_circle(cam.unproject_position(hazard)*scale_px,12,Color("ff6738"))
		for id in m.life.street_load:
			var a:Dictionary=m.life.street_load[id]
			var p:Vector3=m.life.graph.get_point_position(id)
			var q:Vector3=m.life.graph.get_point_position(a.b)
			if cam.is_position_behind(p) or cam.is_position_behind(q):
				continue
			var pt:=cam.unproject_position(p)*scale_px
			draw_line(pt,cam.unproject_position(q)*scale_px,Color("ff6048"),6,true)
			var o:=ed.world.get_object(a.origin)
			if o and origins.size()<6 and not origins.any(func(prev):return absf(pt.x-prev.x)<190 and absf(pt.y-prev.y)<32):
				origins.append(pt)
				var text:String="From "+city.title(o)
				draw_rect(Rect2(pt-Vector2(6,16),Vector2(ThemeDB.fallback_font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+12,22)),Color("4a2825ee"))
				draw_string(ThemeDB.fallback_font,pt,text,HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color.WHITE)
	if city.state().get("active",false) and m.cinema.mode=="":
		var count:=0
		var positions: Array=[]
		for uid in city.stats.get("access",{}):
			var o:=ed.world.get_object(uid)
			if not o or cam.is_position_behind(o.position):
				continue
			var pt:=cam.unproject_position(o.position+Vector3.UP*o.size.y*o.scale.y)*scale_px
			if not Rect2(Vector2(60,140),size-Vector2(220,240)).has_point(pt):
				continue
			if positions.any(func(prev):return absf(prev.x-pt.x)<162 and absf(prev.y-pt.y)<32):
				continue
			for key in ["Power","Water","Waste","School","Park"]:
				if city.stats.access[uid][key]<0.7:
					draw_rect(Rect2(pt-Vector2(4,17),Vector2(148,24)),Color("142831ea"))
					draw_string(ThemeDB.fallback_font,pt,"We need "+key.to_lower()+"!",HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("ffe09a"))
					badges.append({"rect":Rect2(pt-Vector2(4,17),Vector2(148,24)),"uid":uid,"key":key})
					positions.append(pt)
					count+=1
					break
			if count>=2:
				break

func celebrate(season:int) -> void:
	for obj in festival.get_children():
		obj.queue_free()
	season_event=""
	if m.life.population==0:
		return
	var sites:Array=m.life.parks if not m.life.parks.is_empty() else m.life.dining
	if sites.is_empty():
		return
	var site:=ed.world.get_object(sites[0])
	if not site:
		return
	festival.position=site.position
	festival.rotation.y=site.rotation.y
	var z:=0.0 if sites==m.life.parks else site.size.z*site.scale.z*0.5+3
	season_event=["Holiday lights","Flower fair","Summer market","Harvest market"][season]
	m.life.trade.log_event(season_event,site.uid)
	m.soundscape.play("Neighborhood_Opening_Ceremony",site.position)
	for side in [-1,1]:
		m.life._box(festival,Vector3(0.08,4.5,0.08),Vector3(side*4,2.25,z),Color("624733"))
		var stall:String=["Stall_Fruit","Stall_Flower","Ice_Cream_Cart","Stall_Vegetable"][season]
		var model:="@local/HanX Shop::"+stall
		m.life.decorate(festival,model if Catalog.has_asset(model) else "list1_detailed::Prop_145",Vector3(side*3,0,z-2),2.6)
		m.life.decorate(festival,"Casual Town Pack::Prop_072" if season==1 else "list2_detailed::Prop_06",Vector3(side*2,0,z-1),0.85)
	for i in 13:
		var p:=Vector3(0.64*(i-6),3.55+0.022*(i-6)*(i-6),z)
		m.life._box(festival,Vector3(0.7,0.035,0.035),p,Color("674c32"))
		var colors: Array=[[Color("ff6350"),Color("78ffbc")],[Color("ff7da8"),Color("f1af53")],[Color("ffe096"),Color("6fd3ff")],[Color("ffa53a"),Color("db6738")]][season]
		m.life._box(festival,Vector3(0.23,0.32,0.2),p-Vector3.UP*0.16,colors[i%2],true)

var start_screen:PanelContainer
func welcome() -> void:
	if is_instance_valid(start_screen):return
	if phone.tale.active() and phone.tale.state().intro:phone.tale.save_slot()
	phone.close()
	m.cinema.leave()
	m.help.hide()
	m.inspector.hide()
	build.hide()
	neighborhood.hide()
	m.ops.ui.hide()
	if m.life.running:m.toggle_play()
	start_screen=PanelContainer.new()
	add_child(start_screen)
	start_screen.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	start_screen.add_theme_stylebox_override("panel",UITheme.box(Color("0b1521"),Color.TRANSPARENT))
	var split:=HBoxContainer.new()
	split.add_theme_constant_override("separation",0)
	start_screen.add_child(split)
	var center:=CenterContainer.new()
	center.custom_minimum_size.x=clampf(size.x*.36,404,620)
	split.add_child(center)
	var cover:=TextureRect.new()
	cover.texture=load("res://scenes/hud/Waterfront.png")
	cover.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	cover.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_COVERED
	cover.size_flags_horizontal=SIZE_EXPAND_FILL
	split.add_child(cover)
	var stack:=VBoxContainer.new()
	center.add_child(stack)
	stack.add_theme_constant_override("separation",16)
	for caption in ["LOW POLY     /     WORLD BUILDER","New Avalon"]:
		var title:=Label.new()
		title.text=caption
		title.add_theme_font_size_override("font_size",16 if caption.begins_with("LOW") else 44)
		title.add_theme_color_override("font_color",Color("38d6c5") if caption.begins_with("LOW") else Color("f4efe6"))
		stack.add_child(title)
	var grid:=GridContainer.new()
	grid.columns=1
	grid.add_theme_constant_override("v_separation",9)
	stack.add_child(grid)
	for entry in [["Creative","Build without a budget"],["Mayor","Set taxes and grow local trade"],["Citizen","Move in, work and explore"],["Story","Somewhere Between Here and Tomorrow"],["Campaign","Harbor, then Market Square"]]:
		var card:=button(grid,entry[0]+"\n"+entry[1],choose_story if entry[0]=="Story" else start_role.bind(entry[0]),entry[0]=="Creative")
		card.add_theme_font_size_override("font_size",17)
		card.custom_minimum_size=Vector2(355,clampf(size.y*.085,52,82))
		card.alignment=HORIZONTAL_ALIGNMENT_LEFT
		card.icon=load("res://scenes/hud/"+{"Creative":"Build","Mayor":"Town","Citizen":"Walk","Story":"Walk","Campaign":"Districts"}[entry[0]]+".svg")
		card.add_theme_constant_override("h_separation",18)
	if FileAccess.file_exists(phone.tale.AUTO):
		button(grid,"Continue Story",continue_story,true)
	var footer:=HBoxContainer.new()
	stack.add_child(footer)
	button(footer,"Open saved world",func():dismiss(); m.run_command("open"))
	button(footer,"Return to map",dismiss)

func dismiss() -> void:
	if is_instance_valid(start_screen):
		start_screen.queue_free()
		start_screen=null

func choose_story():
	if ed.world.city.has("story") or not FileAccess.file_exists(phone.tale.AUTO):
		start_role("Story")
		return
	Dialogs.confirm(m,"New Story","A Story autosave exists. Starting over replaces the Story autosave and chapter checkpoint.",[["Continue Story","continue"],["Start over","new"]],func(answer):
		if answer=="continue":continue_story()
		if answer=="new":start_role("Story"))

func continue_story():
	m._guard_unsaved(phone.tale.reload_slot.bind(phone.tale.AUTO))

func start_role(role:String) -> void:
	if role=="Story" and not ed.world.objects.is_empty() and not ed.world.city.get("avalon",false):
		m._guard_unsaved(func():
			m.cinema.leave()
			ed.new_world()
			start_role("Story"))
		return
	dismiss()
	m.cinema.leave()
	var personal=role in ["Citizen","Story"]
	if role=="Campaign":
		change_mode(3 if city.state().get("scenario")=="Harbor" and city.state().get("won",false) else 2)
		return
	if role=="Creative":
		change_mode(0)
		return
	if ed.world.objects.is_empty():
		var folder:=OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://build")
		var path:=folder.path_join("Examples/NewAvalon.world.json" if personal else "Examples/PierDistrict.world.json")
		if FileAccess.file_exists(path):
			ed.open_world(path)
			ed.current_path=""
	change_mode(1)
	if not m.life.running:m.toggle_play()
	ed.world.city.citizen=personal
	if ed.world.city.has("story"):ed.world.city.story_enabled=role=="Story"
	if personal:
		var p=m.life.trade.player()
		phone.Life.begin(ed.world.city,p)
		m.cinema.cycle=true
		m.inspector.hide()
		build.hide()
		ed.set_tool("select")
		update_info()
		await get_tree().process_frame
		await get_tree().process_frame
		var home=ed.world.get_object(p.get("Homes",""))
		if role=="Story":phone.tale.begin()
		elif home:m.cinema.interior(home)
		else:phone.open()
	else:
		m.inspector.show()
		m.inspector.current_tab=2
		city.refresh()

