extends PanelContainer
var ops
var hud
var body:=VBoxContainer.new()
var pick:OptionButton
var detail:Label
var status:Label
var finance:Label
var event:OptionButton
var build:OptionButton
var error:Label
var panel:=0
var selected_build:=0
var throttle:=0.0
var signature:=""
var scroll:=ScrollContainer.new()
var preview:MeshInstance3D

func setup(manager) -> void:
	ops=manager
	hud=ops.game.hud
	hud.add_child(self)
	set_anchors_preset(PRESET_LEFT_WIDE)
	offset_left=14
	offset_right=466
	offset_top=104
	offset_bottom=-86
	add_theme_stylebox_override("panel",UITheme.box(Color("102733fa"),Color("55818b"),14,14))
	var box:=VBoxContainer.new()
	add_child(box)
	var tabs:=HBoxContainer.new()
	box.add_child(tabs)
	for i in 3:hud.button(tabs,["Services","Build","Dispatch"][i],switch.bind(i))
	hud.button(tabs,"×",hide)
	scroll.size_flags_vertical=SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	body.size_flags_horizontal=SIZE_EXPAND_FILL
	scroll.add_child(body)
	preview=MeshInstance3D.new()
	preview.mesh=BoxMesh.new()
	var mat:=StandardMaterial3D.new()
	mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	preview.material_override=mat
	ops.add_child(preview)
	preview.hide()
	visibility_changed.connect(func():preview.hide())
	hide()

func switch(index:int) -> void:
	panel=index
	page()

func note(value:String,accent:=false) -> Label:
	var label:=Label.new()
	label.text=value
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_color_override("font_color",Color("85edd1") if accent else Color("e2ebef"))
	body.add_child(label)
	return label

func row() -> HBoxContainer:
	var box:=HBoxContainer.new()
	body.add_child(box)
	return box

func notice(msg:String) -> void:
	if is_instance_valid(error):error.text=msg

func page() -> void:
	hud.build.hide()
	hud.neighborhood.hide()
	preview.hide()
	for c in body.get_children():
		body.remove_child(c)
		c.queue_free()
	scroll.scroll_vertical=0
	show()
	signature=ops.incident.get("type","")+str(ops.incident.get("sent",false))
	match panel:
		0:
			if ops.sites.is_empty():
				note("Start by building a facility at the center of the map.")
				hud.button(body,"Build a facility",switch.bind(1),true)
				return
			pick=OptionButton.new()
			body.add_child(pick)
			for n in ops.sites.values():pick.add_item(n.title)
			pick.select(ops.sites.keys().find(ops.selected))
			pick.item_selected.connect(func(i):
				ops.selected=ops.sites.keys()[i]
				page())
			var n=ops.sites[ops.selected]
			detail=note("",true)
			finance=note("")
			var buttons:=row()
			hud.button(buttons,"Map",func():ops.focus(n.position,ops.SITES[n.kind][1]*.8))
			hud.button(buttons,n.control(),func():ops.invoke(n);page(),true)
			if n.kind!="Port":
				hud.button(buttons,"Walk",func():
					ops.focus(n.position+Vector3(0,0,ops.SITES[n.kind][2]*.4))
					ops.game.cinema.enter("Walk")
					ops.game.cinema.heading=0
					hide())
			var actors:Dictionary=n.actors.duplicate()
			if n.kind in ["Rail","Metro"]:
				var names:=[]
				for station in n.stations:names.append(station.title)
				note("Line   •   "+"  →  ".join(names))
				if ops.sites.values().any(func(site):return site.kind==n.kind and site.data.get("branch",false)):
					hud.button(body,"Serve main terminal" if ops.records.get(n.kind+"_branch",false) else "Serve branch terminal",func():
						var key:String=n.kind+"_branch"
						ops.records[key]=not ops.records.get(key,false)
						ops.rebuild()
						hud.ed.history.mark_dirty()
						page())
				if n.transfer:note("Transfer   •   "+n.transfer.title,true)
				actors.merge(n.head.actors)
				if not n.head.train:note("Build a second stop on the same line to start service.")
				if n.kind=="Rail":
					note("Port stock   •   %d units awaiting freight"%ops.records.goods)
					hud.button(body,"Resume passenger trains" if n.head.data.get("suspended",false) else "Hold passenger trains",func():
						n.head.data.suspended=not n.head.data.get("suspended",false)
						hud.ed.history.mark_dirty()
						page())
			if actors.size():note("Follow a vehicle   •   V switches views",true)
			for label in actors:
				var a:Dictionary=actors[label]
				var line:=row()
				var b:Button=hud.button(line,label,ops.enter_ride.bind(a))
				b.size_flags_horizontal=SIZE_EXPAND_FILL
				b.clip_text=true
				hud.button(line,"Ride",ops.enter_ride.bind(a,true))
			hud.button(body,"Close facility  •  Undo to restore",ops.remove_site)
		1:
			note("Place at the center of the map",true)
			build=OptionButton.new()
			body.add_child(build)
			for site in ops.SITES.values():build.add_item("%s   •   %d × %d m   •   $%d"%site)
			build.select(selected_build)
			build.item_selected.connect(func(i):selected_build=i;page())
			if selected_build<2:
				var alignment:=OptionButton.new()
				for option in ["Straight","Curved extension","Branch from penultimate stop"]:alignment.add_item(option)
				body.add_child(alignment)
				alignment.select(ops.alignment_mode)
				alignment.item_selected.connect(func(i):ops.alignment_mode=i)
			note("Pan to clear, level ground. Curves need 80 m plus twice the lateral offset. Choose a branch terminal in the line panel. Rail and metro transfer within 62 m. Cargo piers need open water.")
			status=note("",true)
			hud.button(body,"Place facility",func():
				if ops.place(ops.SITES.keys()[selected_build]):switch(0),true)
		2:
			note("Emergency management",true)
			var toggle:=CheckBox.new()
			toggle.text="Automatic incidents and dispatch"
			toggle.button_pressed=ops.records.auto
			toggle.toggled.connect(func(on):ops.records.auto=on;hud.ed.history.mark_dirty())
			body.add_child(toggle)
			status=note("")
			if ops.incident.is_empty():
				event=OptionButton.new()
				body.add_child(event)
				for key in ops.EVENTS:event.add_item(key)
				note("Start an incident to test your services. Damage and dispatch costs come out of the city budget.")
				hud.button(body,"Start incident",func():
					ops.emergency(event.text)
					if not ops.game.life.running:ops.game.toggle_play()
					ops.focus(ops.response.position)
					page())
			else:
				hud.button(body,"Go to incident",func():ops.focus(ops.response.position))
				if not ops.incident.sent:
					hud.button(body,"Send crew   •   $150" if ops.first("Response") else "Call mutual aid   •   $500",func():ops.dispatch();page(),true)
				elif ops.roster.size():hud.button(body,"Follow response",ops.enter_ride.bind(ops.roster.back()))
	error=note("")
	note("Activity log",true)
	for msg in ops.records.reports:note(msg)
	refresh()

func refresh() -> void:
	if panel==0 and ops.sites.has(ops.selected):
		var n=ops.sites[ops.selected]
		detail.text=n.detail()
		finance.text="Served %d   •   Earned $%d   •   Spent $%d"%[n.data.count,n.data.earned,n.data.spent]
	elif panel==1:
		var key:String=ops.SITES.keys()[selected_build]
		var p:Vector3=ops.location(key)
		var issue:String=ops.problem(key,p)
		preview.mesh.size=Vector3(ops.SITES[key][1],.44,ops.SITES[key][2])
		preview.position=p+Vector3.UP*.21
		preview.material_override.albedo_color=Color("da543788") if issue else Color("46d9ba88")
		preview.show()
		status.text="%d, %d   •   "%[p.x,p.z]+(issue if issue else "Ready")
	elif panel==2:
		if signature!=ops.incident.get("type","")+str(ops.incident.get("sent",false)):
			page()
			return
		var d:Dictionary=ops.incident
		status.text="All clear" if d.is_empty() else "%s   •   $%d cost\n%s"%[d.type,d.loss,("Crew ETA %ds"%maxi(0,ceili(d.time-d.travel)) if d.sent else "Awaiting dispatch")]

func _process(dt:float) -> void:
	if not visible:return
	if ops.game.cinema.mode!="":
		hide()
		return
	throttle-=dt
	if throttle<=0:
		throttle=.32
		refresh()
