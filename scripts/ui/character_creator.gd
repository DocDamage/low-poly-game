extends Control
## A draft stays detached from the world until the player confirms it.
const Resident=preload("res://scripts/world/resident.gd")
const INK=Color("0b1521")
const SLATE=Color("182b3d")
const EDGE=Color("324b60")
const TEAL=Color("38d6c5")
const IVORY=Color("f4efe6")
const GOLD=Color("ebc477")
const DIM=Color("a8bbc9")
const TABS=["Face","Hair","Build","Outfit","Details","Gear","Looks"]
const SWATCHES={
	"Skin":["ffdbc0","edb18c","da9569","b36d49","935940","73432f","583932"],
	"Hair":["261e29","684b3d","b86836","eaac69","ded2c4","72546f","206161"],
	"Whiskers":["30272e","5a3d2d","85563a","af7140","847e7a","b3a89c","e3dad4"],
	"Iris":["312330","75564b","b48146","83aba6","5f805c","5388bf","9076bc"],
	"Cloth":["272733","445573","17645e","d8c399","c35433","953845","93669f"]
}
var hud
var phone
var draft={}
var history=[]
var saved=[]
var before={}
var locks={}
var rebuild_id=0
var rack=0
var tab=0
var spin=-.28
var closeup=false
var model
var camera
var container
var viewport
var menu
var tabs
var name_field
var degrees
var controls
var body
var prior_pause=false
var prior_mouse
var cancel_button
var on_phone=false
var on_panel=false

func label(parent,value,font_size=15,color=IVORY):
	var l=Label.new()
	l.text=value
	l.add_theme_font_size_override("font_size",font_size)
	l.add_theme_color_override("font_color",color)
	parent.add_child(l)
	return l

func row(parent,space=9):
	var h=HBoxContainer.new()
	h.add_theme_constant_override("separation",space)
	parent.add_child(h)
	return h

func style(b,active):
	b.add_theme_stylebox_override("normal",UITheme.box(TEAL if active else SLATE,TEAL if active else EDGE,9,9))
	b.add_theme_stylebox_override("hover",UITheme.box(TEAL.lightened(.1) if active else Color("24475b"),TEAL,9,9))
	b.add_theme_stylebox_override("pressed",UITheme.box(GOLD,GOLD,9,9))
	b.add_theme_color_override("font_color",INK if active else IVORY)
	b.add_theme_color_override("font_hover_color",INK if active else IVORY)
	b.add_theme_color_override("font_pressed_color",INK)

func button(parent,value,callback,active=false):
	var b=Button.new()
	b.text=value
	b.custom_minimum_size.y=42
	b.size_flags_horizontal=SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size",14)
	style(b,active)
	b.pressed.connect(callback)
	parent.add_child(b)
	return b

func setup(owner_hud):
	hud=owner_hud
	phone=hud.phone
	hud.add_child(self)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	name="CharacterCreator"
	z_index=90
	process_mode=PROCESS_MODE_ALWAYS
	mouse_filter=MOUSE_FILTER_STOP
	hide()
	body=Control.new()
	add_child(body)
	var header=VBoxContainer.new()
	body.add_child(header)
	label(header,"NEW AVALON     /     CITIZEN IDENTITY",14,TEAL)
	label(header,"Character Creator",34)
	container=SubViewportContainer.new()
	container.stretch=true
	body.add_child(container)
	container.mouse_default_cursor_shape=CURSOR_DRAG
	container.gui_input.connect(func(e):
		if e is InputEventMouseMotion and e.button_mask&MOUSE_BUTTON_MASK_LEFT:rotate_model(e.relative.x*.012)
		if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			closeup=e.button_index==MOUSE_BUTTON_WHEEL_UP
			set_view())
	viewport=SubViewport.new()
	viewport.own_world_3d=true
	viewport.transparent_bg=true
	viewport.msaa_3d=Viewport.MSAA_4X
	viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
	container.add_child(viewport)
	camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.current=true
	viewport.add_child(camera)
	var env=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color("e1ecff")
	env.environment.ambient_light_energy=.46
	viewport.add_child(env)
	for angle in [-40,140]:
		var light=DirectionalLight3D.new()
		light.rotation_degrees=Vector3(-32,angle,0)
		light.light_energy=1.04 if angle<0 else 1.33
		viewport.add_child(light)
	degrees=label(body,"",13,GOLD)
	degrees.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	controls=row(body)
	button(controls,"↶  Left",func():rotate_model(-PI/4))
	button(controls,"Zoom",func():closeup=not closeup;set_view())
	button(controls,"Right  ↷",func():rotate_model(PI/4))
	menu=PanelContainer.new()
	body.add_child(menu)
	menu.add_theme_stylebox_override("panel",UITheme.box(Color("0d1c2bf8"),EDGE,18,22))
	var stack=VBoxContainer.new()
	menu.add_child(stack)
	stack.add_theme_constant_override("separation",14)
	label(stack,"CITIZEN NAME",13,DIM)
	name_field=LineEdit.new()
	name_field.max_length=24
	name_field.placeholder_text="Full name"
	name_field.custom_minimum_size.y=44
	name_field.add_theme_stylebox_override("normal",UITheme.box(SLATE,EDGE,9,10))
	name_field.add_theme_stylebox_override("focus",UITheme.box(SLATE,TEAL,9,10))
	stack.add_child(name_field)
	tabs=row(stack,6)
	for i in TABS.size():button(tabs,TABS[i],select_tab.bind(i))
	var scroller=ScrollContainer.new()
	stack.add_child(scroller)
	scroller.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroller.size_flags_vertical=SIZE_EXPAND_FILL
	controls.name="Rotation"
	var list=VBoxContainer.new()
	list.name="Options"
	list.size_flags_horizontal=SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation",11)
	scroller.add_child(list)
	var actions=row(stack)
	button(actions,"Randomize",randomize_look)
	button(actions,"Undo",undo)
	button(actions,"Reset",reset)
	stack.add_child(HSeparator.new())
	var footer=row(stack)
	cancel_button=button(footer,"Back   Esc",finish.bind(false))
	button(footer,"Confirm character",finish.bind(true),true)
	resized.connect(layout)

func layout():
	if not body:return
	var scale_factor=minf(1.,minf(size.x/1170.,size.y/712.))
	if scale_factor<=0:return
	body.scale=Vector2.ONE*scale_factor
	var canvas=size/scale_factor
	body.size=Vector2(minf(canvas.x,1430.),minf(canvas.y,940.))
	body.position=(size-body.size*scale_factor)*.5
	var half=body.size.x*.47
	body.get_child(0).position=Vector2(48,36)
	container.position=Vector2(24,108)
	container.size=Vector2(half-48,body.size.y-224)
	controls.position=Vector2(54,body.size.y-79)
	controls.size=Vector2(half-108,44)
	degrees.position=Vector2(0,body.size.y-112)
	degrees.size.x=half
	menu.position=Vector2(half,35)
	menu.size=Vector2(body.size.x-half-42,body.size.y-70)
	queue_redraw()

func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),INK)
	var focus=body.position+body.scale*(container.position+container.size*.5)
	for i in range(48,0,-1):
		draw_circle(focus,i*container.size.y*body.scale.y/79.,Color("17414a").lerp(INK,float(i)/48.))
	var radius=minf(container.size.x,container.size.y)*body.scale.x*.43
	for r in [radius,radius*1.06]:draw_arc(focus,r,0.,TAU,128,Color("71c7c936"),1.,true)
	for i in 48:
		var d=Vector2.from_angle(i*TAU/48.)
		draw_line(focus+d*radius,focus+d*(radius+(10 if i%6==0 else 4)),Color("71c7c979"),1.5,true)

func open():
	if visible or phone.movie:return
	cancel_button.text=phone.cam.pad.prompt("Back   Esc")
	on_phone=phone.visible
	on_panel=hud.neighborhood.visible
	prior_mouse=Input.mouse_mode
	prior_pause=get_tree().paused
	if on_phone:phone.hide()
	if on_panel:hud.neighborhood.hide()
	get_tree().paused=true
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	var p=hud.m.life.trade.player()
	draft=Resident.appearance(p)
	before=draft.duplicate()
	history.clear()
	saved=p.get("closet",[]).duplicate(true)
	locks.clear()
	name_field.text=p.get("name","Alex")
	spin=-.28
	closeup=false
	show()
	move_to_front()
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	layout()
	rebuild()
	select_tab(0)
	tabs.get_child(0).grab_focus()

func finish(apply):
	if not visible:return
	if apply:
		var player=hud.m.life.trade.player()
		for key in Resident.APPEARANCE+Resident.PARTS.keys():player.erase(key)
		player.merge(draft,true)
		player.closet=saved.duplicate(true)
		if name_field.text.strip_edges()!="":player.name=name_field.text.strip_edges()
		if hud.ed.world.city.has("story"):hud.ed.world.city.story.appearance=Resident.appearance(player)
		hud.ed.history.mark_dirty()
		if phone.tale.active():phone.tale.dirty()
		var cam=hud.m.cinema
		if is_instance_valid(cam.avatar):
			var fresh=hud.m.life._person(37,false,player)
			fresh.transform=cam.avatar.transform
			fresh.visible=cam.avatar.visible
			cam.avatar.queue_free()
			cam.avatar=fresh
			cam.add_child(fresh)
	hide()
	viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
	get_tree().paused=prior_pause
	Input.mouse_mode=prior_mouse
	if on_phone:phone.open()
	if on_panel:hud.neighborhood.show_page(2)

func set_view():
	var face_y=model.head.global_position.y+.24*model.head.global_basis.y.length()
	camera.size=1.34 if closeup else maxf(2.58,face_y*1.53)
	camera.position=Vector3(0,face_y if closeup else face_y*.64,4)

func rotate_model(amount):
	spin=wrapf(spin+amount,-PI,PI)
	model.rotation.y=PI+spin
	degrees.text="%03d°     /     %s"%[posmod(roundi(rad_to_deg(spin)),360),"RS ROTATE" if phone.cam.pad.active and phone.cam.pad.modern else "DRAG TO ROTATE"]

func rebuild():
	if is_instance_valid(model):
		viewport.remove_child(model)
		model.queue_free()
	model=hud.m.life._person(37,false,draft)
	model.set_process(false)
	viewport.add_child(model)
	rotate_model(0.)
	set_view()

func snapshot():
	if history.is_empty() or history.back()!=draft:history.append(draft.duplicate())
	if history.size()>40:history.pop_front()

func undo():
	if not history.is_empty():
		draft=history.pop_back()
		rebuild()
		select_tab(tab)

func store_look(i):
	while saved.size()<=i:saved.append({})
	saved[i]=draft.duplicate()
	select_tab(tab)

func wear(look):
	snapshot()
	draft=look.duplicate()
	rebuild()
	select_tab(tab)

func reset():
	snapshot()
	draft=Resident.HARBOR.duplicate()
	rebuild()
	select_tab(tab)

func randomize_look():
	snapshot()
	var original=draft.duplicate()
	for part in Resident.PARTS:
		draft[part]=randi_range(0,Resident.PARTS[part].size()-1)
	for key in ["head_scale","build_scale","height_scale","face_length","face_width","nose_size","eye_size"]:
		draft[key]=randf_range(.94,1.09)
	draft.style=randi_range(0,Resident.STYLES.size()-1)
	draft.outfit=randi_range(0,Resident.OUTFITS.size()-1)
	draft.beard=randf()<.4
	draft.long_beard=randf()<.5
	draft.glasses=draft.Specs>0
	for key in ["Skin","Hair","Whiskers","Iris","Coat","Pants","Knit","Trim"]:
		draft[key]=SWATCHES.get(key,SWATCHES.Cloth).pick_random()
	for key in ["Shirt","Sock","Hat"]:
		if not locks.has(key):draft.erase(key+"Logo")
	for key in locks:
		if original.has(key):draft[key]=original[key]
		else:draft.erase(key)
	rebuild()
	select_tab(tab)

func edit(key,value,redraw=true):
	if redraw:snapshot()
	if key=="Specs":draft.glasses=value>0
	if key=="style" and draft.get("Hat",0) in [1,2,3,6,7,8,9,10,11]:
		draft.Hat=0
		draft.erase("HatLogo")
	if key=="outfit":
		draft.Shirt=0
		draft.erase("ShirtLogo")
	if key in ["Shirt","Sock","Hat"]:draft.erase(key+"Logo")
	draft[key]=value
	rebuild()
	if redraw:
		var list=menu.find_child("Options",true,false)
		var scroll=list.get_parent().scroll_vertical
		var owner=get_viewport().gui_get_focus_owner()
		var title=owner.text if owner is Button else ""
		select_tab(tab)
		restore_scroll.call_deferred(scroll,title,rebuild_id)

func restore_scroll(scroll,title,revision):
	if not visible or revision!=rebuild_id:return
	var list=menu.find_child("Options",true,false)
	for child in list.find_children("*","Button",true,false):
		if child.text==title and title!="" and title!="✓":
			child.grab_focus()
			break
	list.get_parent().scroll_vertical=scroll

func lock_key(key):
	if locks.has(key):locks.erase(key)
	else:locks[key]=true
	select_tab(tab)

func parts(list,keys):
	for key in keys:
		choices(list,key.to_upper(),key,Resident.PARTS[key])

func choices(list,title,key,items):
	label(list,title,13,DIM)
	var grid=GridContainer.new()
	grid.columns=3
	grid.add_theme_constant_override("h_separation",7)
	grid.add_theme_constant_override("v_separation",7)
	list.add_child(grid)
	var current=draft.get(key,1 if key=="Specs" and model.glasses else 0)
	if key=="outfit" and draft.get("Shirt",0)>0:current=-1
	for i in items.size():button(grid,items[i],edit.bind(key,i,true),current==i)

func palette(list,title,key):
	label(list,title,13,DIM)
	var line=row(list)
	var current=draft.get(key,model.knit.to_html(false)) if key.ends_with("Color") else model.get(key.to_lower()).to_html(false)
	for hex in SWATCHES.get(key,SWATCHES.Cloth):
		var b=button(line,"✓" if hex==current else "",edit.bind(key,hex,true))
		b.add_theme_stylebox_override("normal",UITheme.box(Color(hex),TEAL if hex==current else EDGE,10,6,3 if hex==current else 1))
		b.add_theme_stylebox_override("hover",UITheme.box(Color(hex),IVORY,10,6,3))
		b.add_theme_color_override("font_color",INK if Color(hex).get_luminance()>.4 else IVORY)
		b.tooltip_text=title+"   #"+hex

func slider(list,title,key,low,high):
	label(list,title,13,DIM)
	var h=HSlider.new()
	h.min_value=low
	h.max_value=high
	h.step=.01
	h.value=draft.get(key,1.)
	h.custom_minimum_size.y=36
	h.drag_started.connect(snapshot)
	h.focus_entered.connect(snapshot)
	h.value_changed.connect(func(value):edit(key,value,false))
	list.add_child(h)

const Collection=preload("res://scripts/world/outfit_catalog.gd")

func try_set(title):
	var next=draft.duplicate()
	for key in ["ShirtLogo","HatLogo","SockLogo"]:next.erase(key)
	for key in ["Hat","Bag","Layer","Neck","Sock","Cape","Outer","Specs"]:next[key]=0
	next.merge(Collection.look(title),true)
	wear(next)

func try_item(item):
	var next=draft.duplicate()
	Collection.apply_item(next,item)
	wear(next)

func switch_rack(which):
	rack=which
	select_tab(3)
	menu.find_child("Options",true,false).get_child(0).get_child(rack).grab_focus()

func select_tab(which):
	rebuild_id+=1
	if which!=tab:
		closeup=which in [0,1,4]
		set_view()
	tab=which
	for i in tabs.get_child_count():style(tabs.get_child(i),tab==i)
	var list=menu.find_child("Options",true,false)
	for child in list.get_children():
		list.remove_child(child)
		child.queue_free()
	list.get_parent().scroll_vertical=0
	match tab:
		0:
			palette(list,"SKIN TONE","Skin")
			palette(list,"EYE COLOR","Iris")
			parts(list,["Jaw","Gaze","Brow","Nose","Mouth","Mark"])
			slider(list,"FACE WIDTH","face_width",.87,1.12)
			slider(list,"FACE LENGTH","face_length",.88,1.12)
			slider(list,"EYE SIZE","eye_size",.8,1.2)
			slider(list,"NOSE SIZE","nose_size",.8,1.2)
		1:
			choices(list,"HAIR & HEADWEAR","style",Resident.STYLES)
			palette(list,"HAIR COLOR","Hair")
			parts(list,["Hat"])
			palette(list,"HEADWEAR","Knit")
		2:
			slider(list,"HEIGHT","height_scale",.89,1.12)
			slider(list,"SHOULDER WIDTH","build_scale",.85,1.24)
			slider(list,"HEAD SIZE","head_scale",.87,1.32)
		3:
			var racks=row(list,5)
			for title in ["Sets","Tops","Coats","Legs","Shoes"]:
				var index=racks.get_child_count()
				button(racks,title,switch_rack.bind(index),index==rack)
			match rack:
				0:
					label(list,"COMPLETE LOOKS",13,DIM)
					var sets=GridContainer.new()
					sets.columns=3
					list.add_child(sets)
					for title in Collection.LOOKS:button(sets,title,try_set.bind(title))
					choices(list,"BASE OUTFIT","outfit",Resident.OUTFITS)
				1:
					parts(list,["Shirt"])
					palette(list,"TOP","Coat")
					parts(list,["Layer"])
				2:
					parts(list,["Outer"])
					palette(list,"COAT","OuterColor")
					parts(list,["Cape"])
					palette(list,"CAPE","CapeColor")
				3:
					parts(list,["Leg"])
					palette(list,"TROUSERS","Pants")
					parts(list,["Sock"])
					palette(list,"SOCKS","SockColor")
				4:
					parts(list,["Shoe"])
					palette(list,"SHOES","ShoeColor")
			palette(list,"ACCENTS","Trim")
		4:
			label(list,"FACIAL HAIR",13,DIM)
			var line=row(list)
			for i in 3:
				button(line,["Clean shaven","Short beard","Full beard"][i],set_beard.bind(i),i==(0 if not model.beard else (2 if model.long_beard else 1)))
			if model.beard:palette(list,"BEARD COLOR","Whiskers")
			parts(list,["Specs","Ear"])
			palette(list,"METAL & TRIM","Trim")
		5:
			parts(list,["Cape"])
			palette(list,"CAPE","CapeColor")
			parts(list,["Neck","Bag","Hat"])
			palette(list,"ACCESSORIES","Knit")
			palette(list,"TRIM","Trim")
		6:
			label(list,"WARDROBE    /    SAVED ON CONFIRM",13,DIM)
			button(list,"Original appearance",wear.bind(before))
			for i in 5:
				var line=row(list)
				button(line,"Save look %02d"%(i+1),store_look.bind(i))
				if saved.size()>i and not saved[i].is_empty():button(line,"Wear",wear.bind(saved[i]))
			label(list,"PURCHASES",13,DIM)
			for item in hud.m.life.trade.player().get("wardrobe",{}).values():
				button(list,item.title,try_item.bind(item))
			label(list,"LOCK PARTS WHEN RANDOMIZING",13,DIM)
			var grid=GridContainer.new()
			list.add_child(grid)
			grid.columns=3
			for key in Resident.PARTS.keys()+["style","outfit","Skin","Hair","Coat","Pants","Iris","Knit","Trim"]:
				button(grid,key.capitalize(),lock_key.bind(key),locks.has(key))

func set_beard(i):
	snapshot()
	draft.long_beard=i==2
	edit("beard",i>0)

func _input(event):
	if not visible:return
	if event is InputEventKey and event.pressed and event.keycode==KEY_ESCAPE:
		finish(false)
	elif event is InputEventJoypadMotion and event.axis==JOY_AXIS_RIGHT_X and absf(event.axis_value)>.2:
		rotate_model(event.axis_value*.12)
	elif event is InputEventJoypadButton and event.pressed:
		match event.button_index:
			JOY_BUTTON_B:finish(false)
			JOY_BUTTON_START:finish(true)
			JOY_BUTTON_LEFT_SHOULDER:select_tab(posmod(tab-1,TABS.size()))
			JOY_BUTTON_RIGHT_SHOULDER:select_tab(posmod(tab+1,TABS.size()))
			_:return
	else:return
	get_viewport().set_input_as_handled()
