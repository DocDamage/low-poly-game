extends Control
## Modal map. The simulation keeps its existing play/pause state on close.
const GPS=preload("res://scripts/navigation/gps.gd")
const Art=preload("res://scripts/navigation/cartography.gd")
const BG=Color("0b1521f5")
const EDGE=Color("394d62")
const WHITE=Art.TEXT
const MINT=Art.MINT
const MUTED=Art.SECOND
const LILAC=Art.ROUTE
var gps=GPS.new()
var art=Art.new()
var hud
var phone
var cam
var mini
var search=LineEdit.new()
var panel_width=315.
var center=Vector2.ZERO
var zoom=.22
var fit=.2
var previous_mouse
var was_paused=false
var pressed=Vector2.INF
var drag=false
var hover=Vector2(-1,-1)
var hits=[]
var pins=[]
var results=[]
var scroll=0
var list_limit=0
var route_tab=false
var stick=Vector2.ZERO
var controller=false
var selected_row=-1
var district_mode=false
var zoom_keys={}
var icons=true
const FILTERS={"All":[],"Story":["story"],"Transit":["train","plane","fuel"],"Shops":["food","shop"],"Leisure":["park","star","fish","arcade"],"Living":["work","home"]}
var category="All"


func setup(parent):
	hud=parent
	phone=hud.phone
	cam=hud.m.cinema
	gps.setup(hud)
	art.setup(gps)
	mini=preload("res://scripts/navigation/radar.gd").new()
	hud.add_child(mini)
	mini.setup(self)
	hud.add_child(self)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	name="CityAtlas"
	z_index=80
	hide()
	process_mode=Node.PROCESS_MODE_ALWAYS
	mouse_filter=MOUSE_FILTER_STOP
	focus_mode=FOCUS_ALL
	add_child(search)
	search.placeholder_text="Search places and districts"
	search.clear_button_enabled=true
	search.add_theme_font_size_override("font_size",14)
	search.add_theme_color_override("font_color",WHITE)
	search.add_theme_color_override("font_placeholder_color",MUTED)
	search.add_theme_stylebox_override("normal",UITheme.box(Color("192d40"),EDGE,9,10))
	search.add_theme_stylebox_override("focus",UITheme.box(Color("192d40"),MINT,9,10))
	search.text_changed.connect(func(_s):district_mode=false;filter_places())
	search.text_submitted.connect(func(_s):
		if results.size():select(results[0],false))
	resized.connect(func():
		if visible:layout(false))

func shortcut(e):
	if e is InputEventKey:return e.pressed and e.keycode==KEY_TAB and not e.echo and not e.ctrl_pressed
	return e is InputEventJoypadButton and e.pressed and e.button_index==JOY_BUTTON_BACK and e.device>=0 and Input.is_joy_button_pressed(e.device,JOY_BUTTON_LEFT_SHOULDER)

func available():
	return not phone.expeditions.cave and hud.visible and not hud.advanced and not phone.movie and not cam.activity and not is_instance_valid(hud.start_screen) and not (cam.trail and cam.trail.album) and not hud.m.cinema.touring

func refresh_level():
	if hud.ed.avenues.dirty:hud.ed.avenues.rebuild()
	if gps.life.dirty:gps.life.rebuild()
	gps.refresh(true)
	art.update()
	art.directory()
	var keep_route=route_tab and not gps.stops.is_empty()
	filter_places()
	route_tab=keep_route

func open(with_pad=false):
	if visible or not available():return
	if phone.visible:phone.close()
	previous_mouse=Input.mouse_mode
	was_paused=get_tree().paused
	route_tab=false
	pressed=Vector2.INF
	drag=false
	stick=Vector2.ZERO
	category="All"
	selected_row=-1
	zoom_keys.clear()
	district_mode=false
	controller=with_pad or (cam.pad.active and cam.pad.modern)
	hover=Vector2(-1,-1)
	cam.pad.reset()
	search.clear()
	refresh_level()
	layout(true)
	show()
	move_to_front()
	get_tree().paused=true
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	grab_focus()
	queue_redraw()

func close(go=false):
	if not visible:return
	hide()
	search.release_focus()
	get_tree().paused=was_paused
	Input.mouse_mode=previous_mouse
	cam.pad.reset()
	if go and gps.marker().size() and (cam.room or cam.mode=="") and phone.tale.zone=="":
		var p=gps.origin()
		cam.leave()
		hud.ed.rig.target=Vector3(p.x,gps.world.ground_y(p),p.y)
		cam.enter("Walk")
	mini.queue_redraw()

func layout(reset):
	panel_width=clampf(size.x*.246,250.,356.)
	search.position=Vector2(34,103)
	search.size=Vector2(panel_width-32,40)
	var span=gps.world.world_size
	fit=minf((size.x-panel_width-102)/span.x,(size.y-116)/span.y)
	var avalon=gps.world.city.get("avalon",false) and span==Vector2(4000,4000)
	if avalon:fit=minf((size.x-panel_width-102)/3850.,(size.y-112)/3230.)
	fit=maxf(fit,.03)
	if span==Vector2(5680,5680) and gps.world.city.has("expedition_sites"):fit=minf((size.x-panel_width-120)/5680.,(size.y-130)/4350.)
	if reset:
		zoom=fit
		center=Vector2(0,-305) if avalon else (Vector2(0,-640) if span==Vector2(5680,5680) and gps.world.city.has("expedition_sites") else Vector2.ZERO)
	queue_redraw()

func pivot():return Vector2((size.x+panel_width)*.5,size.y*.5-10)
func project(p):return pivot()+(p-center)*zoom
func unproject(p):return center+(p-pivot())/zoom
func clamp_center():
	var limit=gps.world.world_size*.5
	center=center.clamp(-limit,limit)
	queue_redraw()

func magnify(factor,focus):
	var before=unproject(focus)
	zoom=clampf(zoom*factor,fit*.82,maxf(6.,fit*6.))
	center+=before-unproject(focus)
	clamp_center()

func filter_places():
	var query=search.text.strip_edges().to_lower()
	results=[]
	var kinds=FILTERS[category]
	if district_mode:
		for name in art.boroughs:
			if query!="" and query not in name.to_lower():continue
			var entry=gps.point(art.districts[name],name,"pin")
			entry.district=true
			results.append(entry)
		scroll=0
		route_tab=false
		queue_redraw()
		return
	if gps.auto_stop.size() and query=="" and (kinds.is_empty() or gps.auto_stop.kind in kinds):results.append(gps.auto_stop)
	if gps.world.get_object("avalon_Quad") and (category=="Leisure" or (category=="All" and query!="")) and query in "fail university campus gate":
		results.append(gps.point(gps.at,"Fail University · Campus gate","park","avalon_Quad"))
	if cam.mode=="Walk" and not cam.room and (category=="Leisure" or (category=="All" and query!="")):
		for item in [["Fail University","campus",0,"students lectures library"],["Nine Bells · 9 holes","golf",9,"links"],["Nine Bells · 18 holes","golf",18,"links"],["Four Surcharges · Billa Billa","billa",0,"resort beach kayak spa"],["Dizzy World","dizzy",0,"theme park rides coaster amusement mascots"],["Kickturn Skatepark","skate",0,"skateboard pool bowl deck lab halfpipe"],["Overdue Island","isle",0,"dinosaurs safari tour towers expedition prehistoric island"],["Little Elsewhere","elsewhere",0,"aliens resettlement quarter shops residents"],["Channel 3½","tv",0,"public access television studio talk show"],["Happy Returns","haunt",0,"haunted amusement park ghosts rides"]]:
			if query!="" and query not in (item[0]+" "+item[1]+" "+item[3]).to_lower():continue
			var trip=gps.point(preload("res://scripts/quad/sites.gd").gate(item[1]),"Quick travel · "+item[0],"park")
			trip.travel=item[1]
			trip.holes=item[2]
			results.append(trip)
	for stop in art.spots:
		if kinds.size() and stop.kind not in kinds:continue
		var region=art.closest(gps.position(stop))
		if query=="" or query in (stop.title+" "+stop.kind+" "+stop.get("category","")+" "+stop.get("alias","")+" "+region).to_lower():
			results.append(stop)
	scroll=0
	route_tab=false
	queue_redraw()

func select(stop,append,frame=true):
	if stop.has("travel"):
		close()
		load("res://scripts/quad/outing.gd").start(phone,stop.travel,stop.holes,0)
		return
	if stop.get("district",false):
		focus_borough(stop.title)
		return
	if not append and stop==gps.auto_stop and (stop.kind=="story" or not cam.shift.is_empty()):
		gps.clear()
	elif not gps.plot(stop,append):
		queue_redraw()
		return
	search.release_focus()
	grab_focus()
	route_tab=not gps.stops.is_empty()
	scroll=0
	var a=gps.at
	var b=gps.position(stop)
	var reach=(a-b).abs()
	if frame and not append:
		center=(a+b)*.5
		zoom=clampf(minf((size.x-panel_width-166)/maxf(reach.x,240.),(size.y-220)/maxf(reach.y,240.)),fit,1.15)
	queue_redraw()

func plot_at(p,append):
	var pos=unproject(p)
	if not gps.world.world_rect().has_point(pos):
		gps.message("Outside city limits")
		queue_redraw()
		return
	var title=art.closest(pos)
	var stop=gps.point(pos,title+" pin")
	for item in pins:
		if item.rect.has_point(p):
			stop=item.stop
			break
	# Select a footprint at street zoom even when its label has been culled.
	if stop.kind=="pin" and zoom>.6:
		for o in gps.world.query_aabb(AABB(Vector3(pos.x-1,-500,pos.y-1),Vector3(2,1000,2))):
			if o.visible and o.layer=="structure" and BuilderWorld.footprint_rect(o).has_point(pos):
				stop=gps.building(o)
				break
	select(stop,append,false)

func focus_borough(title):
	if not art.districts.has(title):return
	district_mode=false
	category="All"
	search.text=title
	filter_places()
	selected_row=-1
	center=art.districts[title]
	zoom=clampf((size.y-200)/260.,1.1,3.8)
	icons=true
	grab_focus()
	queue_redraw()

func action(key,append=false):
	if key.begins_with("district/"):
		focus_borough(key.trim_prefix("district/"))
		return
	if key=="expansion":
		district_mode=not district_mode
		selected_row=-1
		category="All"
		search.clear()
		filter_places()
		layout(true)
		return
	if key.begins_with("filter/"):
		district_mode=false
		category=key.get_slice("/",1)
		icons=true
		filter_places()
		grab_focus()
		return
	match key:
		"close":close()
		"go":close(true)
		"plus":magnify(1.55,pivot())
		"minus":magnify(1./1.55,pivot())
		"icons":icons=not icons
		"fit":layout(true)
		"player":
			center=gps.at
			zoom=maxf(zoom,.9)
		"places","route":
			route_tab=key=="route"
			scroll=0
		"clear":
			gps.clear()
			search.clear()
			filter_places()
		"undo":gps.remove(gps.stops.size()-1)
		_:
			var i=int(key.get_slice("/",1))
			match key.get_slice("/",0):
				"item":
					if i<results.size():select(results[i],append)
				"remove":gps.remove(i)
				"focus":
					if i>=gps.stops.size():return
					center=gps.position(gps.stops[i])
					zoom=maxf(zoom,1.)
	if gps.stops.is_empty():route_tab=false
	if visible:grab_focus()
	queue_redraw()

func _input(e):
	if not visible:return
	if e is InputEventJoypadMotion:
		if e.axis in [JOY_AXIS_TRIGGER_LEFT,JOY_AXIS_TRIGGER_RIGHT]:
			if e.axis_value<.3:zoom_keys.erase(e.axis)
			elif e.axis_value>.7 and not zoom_keys.has(e.axis):
				zoom_keys[e.axis]=true
				selected_row=-1
				action("fit" if e.axis==JOY_AXIS_TRIGGER_LEFT else "player")
		if e.axis==JOY_AXIS_RIGHT_Y:
			if absf(e.axis_value)<.3:zoom_keys.erase(e.axis)
			elif absf(e.axis_value)>.7 and not zoom_keys.has(e.axis):
				zoom_keys[e.axis]=true
				action("icons")
		if e.axis==JOY_AXIS_LEFT_X:stick.x=e.axis_value
		if e.axis==JOY_AXIS_LEFT_Y:stick.y=e.axis_value
		if stick.length()>.24:controller=true
		get_viewport().set_input_as_handled()
	elif e is InputEventJoypadButton and e.pressed:
		controller=true
		match e.button_index:
			JOY_BUTTON_B,JOY_BUTTON_BACK,JOY_BUTTON_TOUCHPAD:close()
			JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_RIGHT:
				selected_row=-1
				var categories=FILTERS.keys()
				action("filter/"+categories[posmod(categories.find(category)+(1 if e.button_index==JOY_BUTTON_DPAD_RIGHT else -1),categories.size())])
			JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN:
				var rows=gps.stops if route_tab else results
				if rows.size():
					var step=1 if e.button_index==JOY_BUTTON_DPAD_DOWN else -1
					selected_row=posmod(selected_row+step,rows.size()) if selected_row>=0 else (0 if step>0 else rows.size()-1)
					scroll=clampi(scroll,selected_row-maxi(1,list_limit)+1,selected_row)
					if not rows[selected_row].has("travel"):center=gps.position(rows[selected_row])
					queue_redraw()
			JOY_BUTTON_LEFT_STICK:
				if not art.boroughs.is_empty() and not route_tab and (district_mode or gps.stops.is_empty()):
					action("expansion")
					return
				selected_row=-1
				action("places" if route_tab or gps.stops.is_empty() else "route")
			JOY_BUTTON_A,JOY_BUTTON_X:
				var append=e.button_index==JOY_BUTTON_X
				if selected_row>=0 and route_tab:
					action(("remove/" if append else "focus/")+str(selected_row))
				elif selected_row>=0 and selected_row<results.size():select(results[selected_row],append)
				else:plot_at(pivot(),append)
				selected_row=-1
			JOY_BUTTON_Y:
				selected_row=-1
				action("clear")
			JOY_BUTTON_START:close(true)
			JOY_BUTTON_LEFT_SHOULDER:action("minus")
			JOY_BUTTON_RIGHT_SHOULDER:action("plus")
		get_viewport().set_input_as_handled()
	elif e is InputEventKey and e.pressed and not e.echo:
		if e.keycode in [KEY_ESCAPE,KEY_TAB]:
			close()
		elif search.has_focus():return
		else:
			match e.keycode:
				KEY_ENTER,KEY_KP_ENTER:close(true)
				KEY_EQUAL,KEY_PLUS,KEY_KP_ADD:action("plus")
				KEY_MINUS,KEY_KP_SUBTRACT:action("minus")
				KEY_F:action("player")
				KEY_H:action("icons")
				KEY_HOME:action("fit")
				KEY_BACKSPACE:action("undo")
				KEY_DELETE:action("clear")
				KEY_SLASH:
					route_tab=false
					search.show()
					search.grab_focus()
					queue_redraw()
				_:return
		get_viewport().set_input_as_handled()

func _process(dt):
	if not visible:return
	if hud.ed.avenues.dirty or gps.life.dirty or art.outdated():refresh_level()
	if controller and stick.length()>.24:
		selected_row=-1
		center+=stick.limit_length()*dt*460./zoom
		clamp_center()
	if gps.status_time>0.:
		gps.status_time=maxf(0.,gps.status_time-dt)
		if gps.status_time==0.:queue_redraw()

func hit(p):
	for item in hits:
		if item.rect.has_point(p):return item.key
	if sidebar().has_point(p):return "panel"
	return ""

func _gui_input(e):
	if not visible:return
	if e is InputEventMouseMotion:
		if e.relative.length_squared()<.01:return
		controller=false
		hover=e.position
		if pressed.is_finite():
			if pressed.distance_to(hover)>4:drag=true
			if drag:
				center-=e.relative/zoom
				clamp_center()
		mouse_default_cursor_shape=CURSOR_DRAG if drag else (CURSOR_POINTING_HAND if hit(hover)!="" else CURSOR_CROSS)
		queue_redraw()
	elif e is InputEventMouseButton:
		var p=e.position
		var key=hit(p)
		if e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			var up=e.button_index==MOUSE_BUTTON_WHEEL_UP
			if sidebar().has_point(p):
				scroll=clampi(scroll+(-3 if up else 3),0,maxi(0,(gps.stops.size() if route_tab else results.size())-list_limit))
				queue_redraw()
			else:magnify(1.3 if up else 1./1.3,p)
		elif e.button_index==MOUSE_BUTTON_RIGHT and e.pressed:action("undo")
		elif e.button_index==MOUSE_BUTTON_LEFT:
			if e.pressed:
				grab_focus()
				pressed=Vector2.INF
				if key=="":pressed=p
				elif key!="panel":action(key,e.shift_pressed)
			else:
				if pressed.is_finite() and not drag and key=="":plot_at(p,e.shift_pressed)
				pressed=Vector2.INF
				drag=false
		accept_event()

func sidebar():return Rect2(18,18,panel_width,size.y-36)

func button(key,rect,label,active=false):
	var over=rect.has_point(hover)
	hits.append({"rect":rect,"key":key})
	art.panel(rect,(MINT.lightened(.15) if over else MINT) if active else (Color("2b4357") if over else BG),MINT if active else EDGE,9)
	art.text(rect.position+Vector2(0,rect.size.y*.5+5),label,14,Art.INK if active else WHITE,true,HORIZONTAL_ALIGNMENT_CENTER,rect.size.x)

func _draw():
	if not visible:return
	hits=[]
	pins=[]
	art.begin(self,center,zoom,pivot())
	art.base()
	var map_bounds=Rect2(panel_width+30,5,size.x-panel_width-40,size.y-66)
	var occupied_names=[]
	for title in art.districts:
		var expanded=art.boroughs.has(title)
		if district_mode and not expanded:continue
		var pos=art.project(art.districts[title])+Vector2(0,-clampf(zoom*101,32.,95.))
		if not map_bounds.has_point(pos) or zoom>1.65:continue
		var pts=12 if zoom<.22 else 14
		var w=art.bold.get_string_size(title.to_upper(),HORIZONTAL_ALIGNMENT_LEFT,-1,pts).x+14
		var bounds=Rect2(pos-Vector2(w*.5,16),Vector2(w,22))
		if occupied_names.any(func(other):return other.intersects(bounds)):continue
		occupied_names.append(bounds)
		if expanded:
			art.panel(bounds,Color("0b2430f5"),MINT,5)
			hits.append({"rect":bounds,"key":"district/"+title})
		art.text(pos-Vector2(w*.5,0),title.to_upper(),pts,MINT if expanded else Color("e3eef8"),true,HORIZONTAL_ALIGNMENT_CENTER,w,0 if expanded else 4)
	if gps.world.city.get("avalon",false) and zoom<.6:
		art.text(project(Vector2(0,1360))-Vector2(100,0),"A V A L O N    B A Y",13,Color("75a6bf"),true,HORIZONTAL_ALIGNMENT_CENTER,200)
	art.route()
	var spacing=clampf(65.-zoom*44.,39.,61.) if search.text=="" else 34.
	var taken=[project(gps.at)]
	for stop in gps.stops:taken.append(project(gps.position(stop)))
	if gps.auto_stop.size():taken.append(project(gps.position(gps.auto_stop)))
	for item in results:
		if not icons:break
		if item.has("travel") or item==gps.auto_stop or item.kind=="pin":continue
		if item.has("category") and search.text=="" and category=="All":
			if zoom<.38 and item.kind not in ["fuel","star"]:continue
			if zoom<.75 and item.kind in ["work","home","shop"]:continue
		var p=project(gps.position(item))
		if not map_bounds.has_point(p):continue
		var occupied=occupied_names.any(func(rect):return rect.grow(10).has_point(p))
		for other in taken:
			if other.distance_squared_to(p)<spacing*spacing:
				occupied=true
				break
		if occupied:continue
		if search.text=="" and gps.stops.size() and zoom<.65 and near_route(p):continue
		taken.append(p)
		var rect=Rect2(p-Vector2.ONE*15,Vector2.ONE*30)
		pins.append({"rect":rect,"stop":item})
		art.beacon(p,item.kind)
		if pins.size()>105:break
	if zoom>.78 or category!="All" or search.text!="":
		var labels=[]
		for item in pins:
			var p=item.rect.get_center()
			var label=item.stop.title
			var width=minf(168,art.font.get_string_size(label,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x+14)
			for side in [1,-1]:
				var r=Rect2(p.x+(18 if side==1 else -18-width),p.y-11,width,22)
				if not map_bounds.encloses(r) or labels.any(func(b):return b.intersects(r)):continue
				if taken.any(func(q):return r.grow(15).has_point(q)):continue
				if gps.stops.size() and near_route(r.get_center()):continue
				labels.append(r)
				art.panel(r,BG,Color.TRANSPARENT,5)
				art.text(r.position+Vector2(7,16),label,13,WHITE,false,HORIZONTAL_ALIGNMENT_LEFT,width-10)
				break
			if labels.size()>=22:break
	if gps.auto_stop.size():
		var p=project(gps.position(gps.auto_stop))
		if p.distance_to(project(gps.at))<20:p+=Vector2(21,-16)
		art.beacon(p,gps.auto_stop.kind)
		pins.push_front({"rect":Rect2(p-Vector2.ONE*15,Vector2.ONE*30),"stop":gps.auto_stop})
	for i in gps.stops.size():art.pin(project(gps.position(gps.stops[i])),i+1)
	art.player(project(gps.at))
	for item in pins:
		if not drag and item.rect.has_point(hover):
			var p=item.rect.get_center()
			var w=minf(260,art.font.get_string_size(item.stop.title,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x+26)
			var rect=Rect2(clampf(p.x-w*.5,0,size.x-w),maxf(0,p.y-55),w,34)
			art.panel(rect,BG,MINT,8)
			art.text(rect.position+Vector2(10,22),item.stop.title,15,WHITE,false,HORIZONTAL_ALIGNMENT_LEFT,w-16)
			break
	draw_side()
	draw_controls()

func near_route(p):
	var point=unproject(p)
	for leg in gps.legs:
		for i in range(1,leg.path.size()):
			var v=Geometry2D.get_closest_point_to_segment(point,leg.path[i-1],leg.path[i])
			if point.distance_squared_to(v)*zoom*zoom<361:return true
	return false

func draw_side():
	var panel=sidebar()
	var w=panel_width-32
	art.panel(panel,BG,EDGE,16)
	var p=Vector2(52,61)
	art.panel(Rect2(34,40,40,40),MINT,Color.TRANSPARENT,11)
	art.stroke(p,[-12,8,-5,-9,0,3,7,-9,15,8,8,8,5,3,0,10,-6,2,-8,8,-12,8],Art.INK,2.6)
	var label="New Avalon" if gps.world.city.get("avalon",false) else gps.world.world_name
	art.text(Vector2(87,60),label,23,WHITE,true,HORIZONTAL_ALIGNMENT_LEFT,w-55)
	var era="1928" if phone.tale.active() and phone.tale.past() else ("STORY" if phone.tale.active() else "CITY MAP")
	art.text(Vector2(88,80),"%s  /  %.2f km²  /  %d areas"%[era,gps.world.world_rect().get_area()/1000000.,art.districts.size()],12,MINT,true)
	search.visible=not route_tab
	var start=99 if route_tab else 153
	if not route_tab:
		var i=0
		for group in FILTERS:
			button("filter/"+group,Rect2(34+(i%3)*(w+4)/3,start+floori(i/3.)*35,(w-8)/3,30),group,group==category)
			i+=1
		start+=76
	var count=gps.stops.size()
	if count:
		button("places",Rect2(34,start,w*.49,33),"Places",not route_tab)
		button("route",Rect2(34+w*.51,start,w*.49,33),"Stops  ·  %d"%count,route_tab)
		start+=46
	var rows=gps.stops if route_tab else results
	var lower=panel.end.y-(129 if gps.marker().size() else 55)
	var heading="NEW DISTRICTS" if district_mode else "WAYPOINTS" if route_tab else ("SEARCH RESULTS" if search.text!="" else "DESTINATIONS")
	art.text(Vector2(35,start+14),heading,12,MUTED,true)
	art.text(Vector2(34,start+14),str(rows.size()),12,MUTED,false,HORIZONTAL_ALIGNMENT_RIGHT,w)
	start+=26
	list_limit=maxi(1,int((lower-start)/48))
	scroll=clampi(scroll,0,maxi(0,rows.size()-list_limit))
	for i in range(scroll,mini(scroll+list_limit,rows.size())):
		var stop=rows[i]
		var y=start+(i-scroll)*48
		var rect=Rect2(28,y,w+10,47)
		if controller and selected_row==i:art.panel(rect,Color("21384d"),MINT,8)
		elif rect.has_point(hover):art.panel(rect,Color("21384d"),Color.TRANSPARENT,8)
		var pos=gps.position(stop)
		var spot=Vector2(50,y+23)
		if route_tab:art.pin(spot,i+1)
		else:
			var c=art.tint(stop.kind)
			draw_circle(spot,15,Color(c,.13),true,-1,true)
			art.icon(spot,stop.kind,c)
		var room=w-46-(30 if route_tab else 0)
		art.text(Vector2(75,y+20),stop.title,15,WHITE,true,HORIZONTAL_ALIGNMENT_LEFT,room)
		var region="%d new buildings"%art.boroughs[stop.title] if stop.get("district",false) else art.closest(pos)
		var sub=region+"  ·  "+GPS.distance(pos.distance_to(gps.at))
		if stop.has("travel"):sub="Field trip   •   Select to travel"
		art.text(Vector2(75,y+37),sub,12,MUTED,false,HORIZONTAL_ALIGNMENT_LEFT,room)
		if route_tab:button("remove/"+str(i),Rect2(w+1,y+9,28,28),"×")
		hits.append({"key":("focus/" if route_tab else "item/")+str(i),"rect":rect})
	if rows.is_empty():art.text(Vector2(36,start+26),"No matching places",14,MUTED)
	if rows.size()>list_limit:
		var bar=float(list_limit*48)/rows.size()
		art.panel(Rect2(w+39,start+scroll*bar,3,list_limit*bar),Color("65859d"),Color.TRANSPARENT,1)
	var bottom=panel.end.y
	draw_line(Vector2(35,lower+4),Vector2(34+w,lower+4),EDGE)
	if gps.marker().size():
		var caption="ROUTE"
		if not gps.legs.any(func(leg):return leg.path.is_empty()):
			caption+="   /   ~%d MIN"%maxi(1,ceili(gps.remaining/(720. if cam.mode=="Drive" else 90.)))
		art.text(Vector2(35,bottom-99),caption,12,LILAC,true)
		art.text(Vector2(35,bottom-99),GPS.distance(gps.remaining),15,WHITE,true,HORIZONTAL_ALIGNMENT_RIGHT,w)
		var info=gps.marker().title
		if gps.legs.any(func(leg):return leg.path.is_empty()):info="No road connection"
		art.text(Vector2(35,bottom-75),info,14,WHITE,false,HORIZONTAL_ALIGNMENT_LEFT,w)
		var clearable=count or phone.target!=""
		if clearable:button("clear",Rect2(34,bottom-57,w*.32,40),"Clear")
		button("go",Rect2(34+(w*.35 if clearable else 0),bottom-57,w*(.65 if clearable else 1.),40),cam.pad.words("Menu Go") if controller else "Follow GPS  ↵",true)
	else:art.text(Vector2(35,bottom-20),"↑↓ Browse   •   R3 Search" if controller else "Pick a place or click the map",14,MINT,true,HORIZONTAL_ALIGNMENT_LEFT,w)

func draw_controls():
	if not art.boroughs.is_empty():
		var expand_label="All destinations" if district_mode else "%d new districts"%art.boroughs.size()
		if controller and (district_mode or gps.stops.is_empty()):expand_label="L3   "+expand_label
		button("expansion",Rect2(panel_width+33,18,172,39),expand_label,not district_mode)
		if size.x>1020:
			art.panel(Rect2(panel_width+214,18,188,39),BG,EDGE,9)
			art.text(Vector2(panel_width+228,43),"%d buildings   /   +%d"%[art.building_count,art.expanded.size()],14,MINT,true)
	var right=size.x-63
	button("icons",Rect2(size.x-236,18,101,39),("Icons RS" if icons else "Show RS") if controller else ("Icons   H" if icons else "Show   H"),icons)
	button("close",Rect2(size.x-127,18,108,39),cam.pad.words("B Close") if controller else "Close   Esc")
	var north=Vector2(right+22,113)
	draw_circle(north,23,BG,true,-1,true)
	art.text(north+Vector2(-5,-4),"N",13,WHITE,true)
	draw_colored_polygon(PackedVector2Array([north+Vector2(-6,13),north,north+Vector2(6,13),north+Vector2(0,10)]),MINT)
	button("plus",Rect2(right,size.y*.5-84,42,39),"+")
	button("minus",Rect2(right,size.y*.5-40,42,39),"−")
	button("fit",Rect2(right,size.y*.5+4,42,39),cam.pad.words("LT") if controller else "Fit")
	button("player",Rect2(right,size.y*.5+48,42,39),cam.pad.words("RT") if controller else "◎")
	var w=size.x-panel_width-55
	var h=Rect2(panel_width+35,size.y-64,w,46)
	art.panel(h,BG,EDGE,12)
	var hints="Click   Set pin     Shift + click   Add stop     Right click   Undo     Drag   Pan     Wheel   Zoom"
	if controller:
		hints=cam.pad.words("↑↓ list   ←→ filter   R3 search   A pin   X add   Y clear   Menu go" if not route_tab else "L3 places   ↑↓ stops   X remove   LB / RB zoom   Menu go")
		var c=pivot()
		draw_arc(c,8,0,TAU,24,WHITE,2,true)
		draw_circle(c,2,MINT)
	if w<740 and not controller:hints="Click to pin    Shift adds    Drag to pan    Wheel zooms"
	if gps.status_time>0:hints=gps.status
	art.text(h.position+Vector2(15,28),hints,13,WHITE,false,HORIZONTAL_ALIGNMENT_LEFT,w-146)
	var step=10.
	for d in [20,50,100,200,500,1000,2000]:
		if d*zoom<90:step=d
	var q=h.end-Vector2(16,13)
	art.stroke(q,[0,-4,0,0,-step*zoom,0,-step*zoom,-4],MUTED,1.5)
	art.text(q-Vector2(103,8),GPS.distance(step),12,MUTED,false,HORIZONTAL_ALIGNMENT_RIGHT,103)
