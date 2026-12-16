extends Node
## Controller owner for the Story viewport, including paused overlays.
var main
var hud
var cam
var phone
var pad
var pause_panel
var settings_panel
var scheme=0
var detected_ps=false
var keyboard
var field
var preview
var draft=""
var caps=false
var cursor=0
var repeat_axis=Vector2.ZERO
var scroll_axis=0.
var repeat_time=0.
var last_root
var last_index=0
var pressed_at={}
var stopping=false
var radio_tap=-1000
var lights=-1
var signal_side=0
var signal_time=0.
var vehicle_id=0
var free_look=0.
const DIR={JOY_BUTTON_DPAD_LEFT:Vector2.LEFT,JOY_BUTTON_DPAD_RIGHT:Vector2.RIGHT,JOY_BUTTON_DPAD_UP:Vector2.UP,JOY_BUTTON_DPAD_DOWN:Vector2.DOWN}
const LETTERS="abcdefghijklmnopqrstuvwxyz0123456789 .'-"

func setup(game):
	main=game
	hud=game.hud
	phone=hud.phone
	cam=game.cinema
	pad=cam.pad
	scheme=int(Settings.get_value("pad_story_labels",0))
	process_mode=PROCESS_MODE_ALWAYS
	game.add_child(self)
	game.get_window().focus_exited.connect(clear)
	Input.joy_connection_changed.connect(func(_id,on):
		if not on and pad.device==-1:clear())
	if Input.get_connected_joypads().size():
		own(Input.get_connected_joypads()[0])

func own(id):
	if id!=pad.device:
		clear()
		pad.device=id
	var title=Input.get_joy_name(id).to_lower() if id in Input.get_connected_joypads() else ""
	detected_ps="playstation" in title or "dual" in title or "sony" in title or "ps5" in title or "ps4" in title
	pad.ps=detected_ps if scheme==0 else scheme==2
	pad.active=true

func clear():
	pad.reset()
	pressed_at.clear()
	repeat_axis=Vector2.ZERO
	scroll_axis=0.
	free_look=0.
	stopping=false

func _input(e):
	if e is InputEventKey and e.pressed and e.keycode==KEY_ESCAPE and (keyboard or pause_panel):
		if keyboard:
			keyboard.queue_free()
			keyboard=null
		else:resume()
		get_viewport().set_input_as_handled()
		return
	if route(e):get_viewport().set_input_as_handled()

func route(e):
	if phone and phone.trip:return false
	if cam and cam.wings and cam.wings.game:return false
	if not (e is InputEventJoypadButton or e is InputEventJoypadMotion):return false
	if not phone.tale.active() and not is_instance_valid(hud.start_screen) and not keyboard:return false
	if e.device!=pad.device and ((e is InputEventJoypadMotion and absf(e.axis_value)<.32) or (e is InputEventJoypadButton and not e.pressed)):return true
	own(e.device)
	pad.modern=phone.tale.active()
	var pressed=e is InputEventJoypadButton and e.pressed
	var key=e.button_index if e is InputEventJoypadButton else -1
	# A press can open a new overlay before its release reaches the street.
	if not pressed and key>=0 and (keyboard or menu_root() or hud.atlas.visible):
		pad.held.erase(key)
		pressed_at.erase(key)
	if keyboard:
		type_event(e)
		return true
	if hud.atlas.visible:
		if pressed and key==JOY_BUTTON_RIGHT_STICK:
			hud.atlas.selected_row=-1
			hud.atlas.action("places")
			edit(hud.atlas.search)
		else:hud.atlas._input(e)
		return true
	if phone.movie and phone.tale.ui.session:
		var session=phone.tale.ui.session
		if pressed and key==JOY_BUTTON_START:
			session.toggle_pause()
			return true
		if not session.paused and not session.done:
			if pressed and key==JOY_BUTTON_Y and (session.rental or session.current_id=="plane"):
				session.back()
				return true
			if session.rental and key==JOY_BUTTON_LEFT_SHOULDER:
				if pressed:pad.held[key]=true
				return true
			if session.current_id in ["fly","plane"] and key==JOY_BUTTON_B:return true
			if pressed and key==JOY_BUTTON_B:
				session.back()
				return true
			if session.lobby:session.lobby._input(e)
			return true
	if phone.movie and phone.tale.ui.mode in ["intro","credits"]:
		if pressed and key in [JOY_BUTTON_A,JOY_BUTTON_B,JOY_BUTTON_START]:phone.tale.ui.cancel()
		return true
	var root=menu_root()
	if root:
		if root==hud.creator and (key in [JOY_BUTTON_B,JOY_BUTTON_START,JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER] or (e is InputEventJoypadMotion and e.axis==JOY_AXIS_RIGHT_X)):
			if e is InputEventJoypadMotion:free_look=e.axis_value
			else:hud.creator._input(e)
			return true
		if pressed and key==JOY_BUTTON_B:
			if settings_panel:hide_settings()
			elif pause_panel:resume()
			elif phone.movie:phone.tale.ui.cancel()
			elif hud.neighborhood.visible:
				hud.neighborhood.hide()
				phone.open()
			elif phone.visible:
				if phone.page=="Home":phone.close()
				else:phone.open()
			elif is_instance_valid(hud.start_screen):hud.dismiss()
			return true
		if pressed and key==JOY_BUTTON_START and pause_panel:
			resume()
			return true
		if pressed and key in [JOY_BUTTON_BACK,JOY_BUTTON_TOUCHPAD] and phone.visible and hud.atlas.available():
			hud.atlas.open(true)
			return true
		if pressed and key==JOY_BUTTON_X and phone.visible and phone.page=="Archive":
			var fields=phone.rows.find_children("*","LineEdit",true,false)
			if fields.size():fields[0].text=phone.tale.player().get("name","Alex")
			return true
		if pressed and key==JOY_BUTTON_Y and phone.visible:
			phone.close()
			return true
		menu_event(root,e)
		return true
	if phone.movie:return true
	if pressed and key==JOY_BUTTON_START:
		if cam.activity:play(KEY_ESCAPE)
		else:pause()
		return true
	if cam.activity:
		if pressed and cam.activity.mode=="music" and key in [JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_RIGHT,JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_A,JOY_BUTTON_Y]:
			play({JOY_BUTTON_DPAD_LEFT:KEY_1,JOY_BUTTON_DPAD_UP:KEY_2,JOY_BUTTON_DPAD_RIGHT:KEY_3,JOY_BUTTON_DPAD_DOWN:KEY_4,JOY_BUTTON_A:KEY_5,JOY_BUTTON_Y:KEY_H}[key])
		elif pressed and key==JOY_BUTTON_LEFT_STICK:play(KEY_I)
		else:pad.receive(cam,e)
		return true
	if pressed and key==JOY_BUTTON_DPAD_UP:
		clear()
		phone.open("Expeditions" if phone.expeditions.cave else "Home")
		return true
	if phone.expeditions.cave:
		phone.expeditions.cave_input(e)
		return true
	if pressed and key in [JOY_BUTTON_BACK,JOY_BUTTON_TOUCHPAD]:
		if hud.atlas.available():
			clear()
			hud.atlas.open(true)
		return true
	if e is InputEventJoypadMotion:
		if e.axis>=0 and e.axis<pad.axes.size():pad.axes[e.axis]=e.axis_value
		return true
	if not pressed:
		var duration=Time.get_ticks_msec()-pressed_at.get(key,Time.get_ticks_msec())
		var was_down=pad.held.has(key)
		var pressed_left=pressed_at.has(key)
		pad.held.erase(key)
		pressed_at.erase(key)
		if was_down and key==JOY_BUTTON_B and cam.mode=="Walk" and not cam.room and phone.tale.zone=="":
			if duration>=450:play(KEY_B)
			else:play(KEY_C)
		if was_down and key==JOY_BUTTON_RIGHT_STICK and duration<320:play(KEY_V)
		if was_down and pressed_left and key==JOY_BUTTON_DPAD_LEFT and duration<460:radio_or_signal()
		if key==JOY_BUTTON_Y:stopping=false
		return true
	if pad.held.has(key):return true
	pad.held[key]=true
	pressed_at[key]=Time.get_ticks_msec()
	street(key)
	return true

func play(key):
	if key==KEY_NONE:return
	var event=InputEventKey.new()
	event.keycode=key
	event.pressed=true
	cam.play_input(event)

func street(key):
	var line=pad.traversal(cam,key)
	if line!=KEY_NONE:
		play(line)
		return
	var tale=phone.tale
	if key==JOY_BUTTON_DPAD_DOWN:
		if pad.held.has(JOY_BUTTON_LEFT_SHOULDER):phone.open("Journal")
		elif cam.room and cam.room_kind=="Landmark":
			pressed_at.erase(key)
			play(pad.binding(cam,key))
		else:hud.atlas.mini.expanded=not hud.atlas.mini.expanded
		return
	if key==JOY_BUTTON_X and not (cam.trail and cam.trail.album):
		if pad.held.has(JOY_BUTTON_LEFT_SHOULDER):play(KEY_R)
		else:tale.interact()
		return
	if tale.zone!="":
		if key==JOY_BUTTON_B:tale.exit_zone()
		elif key==JOY_BUTTON_LEFT_STICK:pad.run=not pad.run
		elif key==JOY_BUTTON_Y:tale.interact()
		return
	if cam.mode=="":
		if key in [JOY_BUTTON_A,JOY_BUTTON_Y]:cam.enter("Walk")
		return
	if cam.mode=="Drive":
		match key:
			JOY_BUTTON_LEFT_STICK:main.soundscape.play("Streets_Long_Horn",cam.current)
			JOY_BUTTON_B:lights=int(not lights_on())
			JOY_BUTTON_Y:
				if absf(cam.speed)<=1.5:cam.vehicle_action()
				else:stopping=true
			JOY_BUTTON_DPAD_RIGHT:turn_signal(1)
			JOY_BUTTON_RIGHT_SHOULDER:main.soundscape.radio.skip_clip()
		return
	if cam.mode=="Follow":
		if key==JOY_BUTTON_RIGHT_SHOULDER:play(KEY_R)
		elif key in [JOY_BUTTON_Y,JOY_BUTTON_A]:play(KEY_E)
		elif key==JOY_BUTTON_B:
			if phone.dispatch.active():phone.dispatch.cancel()
			else:play(KEY_ESCAPE)
		return
	if cam.trail and cam.trail.album:
		play({JOY_BUTTON_B:KEY_ESCAPE,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT,JOY_BUTTON_LEFT_SHOULDER:KEY_LEFT,JOY_BUTTON_RIGHT_SHOULDER:KEY_RIGHT}.get(key,KEY_NONE))
		return
	if cam.trail and not cam.room and not cam.swim.active:
		if pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.3:
			if key==JOY_BUTTON_LEFT_SHOULDER:
				play(KEY_H)
				return
			if key==JOY_BUTTON_RIGHT_SHOULDER:
				play(KEY_I if cam.trail.gear else KEY_U)
				return
		if cam.trail.gear:
			if key==JOY_BUTTON_DPAD_LEFT:
				pressed_at.erase(key)
				play(KEY_J)
				return
			if key in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER]:
				play(KEY_LEFT if key==JOY_BUTTON_LEFT_SHOULDER else KEY_RIGHT)
				return
			if key==JOY_BUTTON_Y:
				play(KEY_K if pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.3 else KEY_P)
				return
	if key==JOY_BUTTON_Y:
		if pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.3:play(KEY_T)
		elif cam.room:play(KEY_E)
		elif (cam.next_post_ride()!="" or cam.nearby_vehicle()) and not cam.swim.active:play(KEY_F)
		else:play(KEY_E)
	elif key==JOY_BUTTON_A:play(KEY_SPACE)
	elif key==JOY_BUTTON_LEFT_STICK:
		pad.run=not pad.run
		if pad.run:cam.crouch=false
	elif key==JOY_BUTTON_B and cam.room:play(KEY_E if cam.landmark_view else KEY_ESCAPE)
	elif key==JOY_BUTTON_DPAD_RIGHT:
		if cam.room or main.encounters.can_interact():play(KEY_T)
		else:play(KEY_E)
	elif cam.room:
		if key==JOY_BUTTON_RIGHT_SHOULDER and pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.3 and cam.room_kind!="Landmark":play(KEY_L)
		elif key in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER] and not cam.counter() and cam.room_kind!="Landmark" and not cam.room.has_node("MovieScreen"):play(KEY_1+posmod(cam.choice+(1 if key==JOY_BUTTON_RIGHT_SHOULDER else -1),3))
		elif key==JOY_BUTTON_LEFT_SHOULDER and cam.counter():play(KEY_1+posmod(cam.room.get_node("Shops").choice-1,3))
		elif key==JOY_BUTTON_RIGHT_SHOULDER and cam.counter():play(KEY_1+posmod(cam.room.get_node("Shops").choice+1,3))
		elif key==JOY_BUTTON_LEFT_SHOULDER and cam.room.has_node("MovieScreen") and pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.3:play(KEY_M)
		elif key==JOY_BUTTON_RIGHT_SHOULDER and cam.room_kind=="Landmark" and pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.3:play(KEY_X)
		elif key in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER]:play(pad.binding(cam,key))
	elif key==JOY_BUTTON_RIGHT_SHOULDER and not cam.swim.active:play(KEY_R)

func lights_on():
	return cam.night if lights<0 else lights==1

func turn_signal(side):
	signal_side=0 if signal_side==side else side
	signal_time=6.

func radio_or_signal():
	var radio=main.soundscape.radio
	var now=Time.get_ticks_msec()
	if now-radio_tap<350:
		radio.select("auto" if radio.preference=="off" else "off")
		signal_side=0
	elif cam.mode=="Drive":turn_signal(-1)
	elif cam.room:play(KEY_T)
	else:
		radio.tune_car(1)
		radio.select(radio.car_station)
	radio_tap=now

func menu_root():
	if settings_panel:return settings_panel
	if pause_panel:return pause_panel
	if hud.creator.visible:return hud.creator
	if phone.movie:return phone.movie
	if phone.visible:return phone
	if hud.neighborhood.visible:return hud.neighborhood
	if is_instance_valid(hud.start_screen):return hud.start_screen
	return null

func _process(dt):
	if not phone.tale.active() and not is_instance_valid(hud.start_screen):
		if pad.modern:clear()
		pad.modern=false
		return
	pad.modern=phone.tale.active()
	var root=menu_root()
	if phone.movie and phone.tale.ui.mode=="intro" and phone.tale.ui.movie and pad.active:
		var film=phone.tale.ui.movie
		if film.get("titles"):film.titles.skip_button.text=pad.words("Menu Skip")
	if root!=last_root:
		clear()
		last_root=root
		last_index=0
		if root and pad.active and (not phone.movie or phone.tale.ui.mode!="intro"):focus_first(root)
	if keyboard:return
	if root:
		if hud.creator.visible and absf(free_look)>.2:hud.creator.rotate_model(free_look*dt*2.8)
		if absf(scroll_axis)>.23:
			var scroller=phone.scroll if phone.visible else (hud.neighborhood.scroll if hud.neighborhood.visible else null)
			if scroller:scroller.scroll_vertical+=roundi(dt*scroll_axis*540.)
		if repeat_axis!=Vector2.ZERO:
			repeat_time-=dt
			if repeat_time<=0:
				navigate(root,repeat_axis)
				repeat_time=.145
		return
	if hud.atlas.visible:return
	if stopping and cam.mode=="Drive" and absf(cam.speed)<=1.5:
		stopping=false
		cam.vehicle_action()
	if not cam.vehicle or vehicle_id!=cam.vehicle.get_instance_id():
		lights=-1
		signal_side=0
		vehicle_id=cam.vehicle.get_instance_id() if cam.vehicle else 0
	signal_time-=dt
	if signal_time<=0:signal_side=0
	for key in [JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_DPAD_LEFT]:
		if pressed_at.has(key) and Time.get_ticks_msec()-pressed_at[key]>460:
			if key==JOY_BUTTON_DPAD_DOWN:phone.open("GPS")
			else:phone.open("Radio")
			clear()
			break

func controls(root):
	var out=[]
	for item in root.find_children("*","Control",true,false):
		if not item.is_visible_in_tree() or item.is_queued_for_deletion():continue
		if item is BaseButton and not item.disabled or item is LineEdit or item is TextEdit or item is Slider:
			item.focus_mode=Control.FOCUS_ALL
			if not item.has_meta("pad_focus"):
				item.set_meta("pad_focus",true)
				item.add_theme_stylebox_override("focus",UITheme.box(Color("38d6c526"),Color("61ffe2"),9,4,3))
			out.append(item)
	return out

func focus_first(root):
	var items=controls(root)
	if items.is_empty():return
	var i=items.find(get_viewport().gui_get_focus_owner())
	if i<0:i=clampi(last_index,0,items.size()-1)
	focus_item(items,i)

func focus_item(items,i):
	last_index=i
	var target=items[i]
	target.grab_focus()
	var p=target.get_parent()
	while p:
		if p is ScrollContainer:p.ensure_control_visible(target)
		p=p.get_parent()

func menu_event(root,e):
	if e is InputEventJoypadMotion:
		if e.axis==JOY_AXIS_RIGHT_Y:scroll_axis=e.axis_value
		if e.axis in [JOY_AXIS_LEFT_X,JOY_AXIS_LEFT_Y]:
			var dir=Vector2.RIGHT if e.axis==JOY_AXIS_LEFT_X else Vector2.DOWN
			if absf(e.axis_value)>.57:
				dir*=signf(e.axis_value)
				if dir!=repeat_axis:
					repeat_axis=dir
					repeat_time=.36
					navigate(root,dir)
			elif absf(dir.dot(repeat_axis))>0:repeat_axis=Vector2.ZERO
		return
	var b=e.button_index
	if not e.pressed:
		if DIR.has(b) and repeat_axis==DIR[b]:repeat_axis=Vector2.ZERO
		return
	if DIR.has(b):
		repeat_axis=DIR[b]
		repeat_time=.38
		navigate(root,DIR[b])
		return
	var items=controls(root)
	if items.is_empty():return
	var i=items.find(get_viewport().gui_get_focus_owner())
	if i<0:
		focus_first(root)
		return
	if b in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER]:
		focus_item(items,posmod(i+(1 if b==JOY_BUTTON_RIGHT_SHOULDER else -1),items.size()))
	if b!=JOY_BUTTON_A:return
	var target=items[i]
	if target is LineEdit or target is TextEdit:edit(target)
	elif target is OptionButton:cycle(target,1)
	elif target is ColorPickerButton:
		target.color=Color.from_hsv(fposmod(target.color.h+.09,1.),.72,.87)
		target.color_changed.emit(target.color)
	elif target is BaseButton:
		if target.toggle_mode:target.button_pressed=not target.button_pressed
		target.pressed.emit()
		if is_instance_valid(root) and root==menu_root():restore_focus.call_deferred(root)

func restore_focus(root):
	if is_instance_valid(root) and root==menu_root() and not keyboard:focus_first(root)

func cycle(target,step):
	if target.item_count==0:return
	for n in range(1,target.item_count+1):
		var i=posmod(target.selected+n*step,target.item_count)
		if not target.is_item_disabled(i) and not target.is_item_separator(i):
			target.select(i)
			target.item_selected.emit(i)
			return

func navigate(root,dir):
	var items=controls(root)
	var i=items.find(get_viewport().gui_get_focus_owner())
	if i<0:
		focus_first(root)
		return
	var current=items[i]
	if dir.x and current is Slider:
		current.value+=current.step*dir.x
		return
	if dir.x and current is OptionButton:
		cycle(current,int(dir.x))
		return
	var best=INF
	var chosen=-1
	var origin=current.get_global_rect().get_center()
	for j in items.size():
		var delta=items[j].get_global_rect().get_center()-origin
		var along=delta.dot(dir)
		if along<3.:continue
		var cross=absf(delta.cross(dir))
		if dir.x and cross>maxf(12.,current.size.y*.48):continue
		var cost=along+cross*.65
		if cost<best:
			best=cost
			chosen=j
	if chosen>=0:focus_item(items,chosen)

func overlay():
	var shade=ColorRect.new()
	shade.process_mode=PROCESS_MODE_ALWAYS
	shade.color=Color("06101de6")
	shade.z_index=200
	hud.add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center=CenterContainer.new()
	shade.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var col=VBoxContainer.new()
	col.add_theme_constant_override("separation",9)
	center.add_child(col)
	return col

func caption(col,words,pts=16):
	var label=Label.new()
	label.text=words
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",pts)
	col.add_child(label)
	return label

func pause():
	clear()
	var col=overlay()
	pause_panel=col.get_parent().get_parent()
	get_tree().paused=true
	caption(col,"NEW AVALON     /     PAUSED",24)
	caption(col,pad.words("LS move   L3 run   RS look   R3 camera   A jump   B crouch   Y use   X investigate"))
	caption(col,pad.words("↑ Phone   ↓ Radar   Hold ↓ GPS   LB + ↓ Journal   LT + Y talk   RB fishing"))
	caption(col,pad.words("RT accelerate   LT reverse   A drift   Y exit   B lights   L3 horn   Hold ← radio"))
	caption(col,pad.words("Menus   D-pad move   A select   B back   LB / RB cycle   RS scroll"))
	hud.button(col,"Resume",resume,true)
	hud.button(col,"Map",func():resume();hud.atlas.open(true)).disabled=not hud.atlas.available()
	hud.button(col,"Phone",func():resume();phone.open())
	hud.button(col,"Journal",func():resume();phone.open("Journal"))
	var status=caption(col,"")
	hud.button(col,"Save story",func():status.text="Story saved" if phone.tale.save_slot() else "Save unavailable")
	hud.button(col,"Controller settings",settings)
	if cam.trail and not cam.room and not phone.expeditions.cave and phone.tale.zone=="" and cam.mode=="Walk":
		var row=HBoxContainer.new()
		col.add_child(row)
		for shortcut in [["River Trail",KEY_H],["Pasture",KEY_U],["Album",KEY_J]]:
			var choice=shortcut[1]
			hud.button(row,shortcut[0],func():resume();play(choice))
	hud.button(col,"Modes",func():resume();hud.welcome())
	focus_first(pause_panel)

func settings():
	pause_panel.hide()
	var col=overlay()
	settings_panel=col.get_parent().get_parent()
	caption(col,"CONTROLLER",24)
	caption(col,"Use the D-pad to adjust. Changes save automatically.")
	var labels=OptionButton.new()
	for name in ["Automatic prompts","Xbox prompts","PlayStation prompts"]:labels.add_item(name)
	labels.select(scheme)
	labels.item_selected.connect(func(index):
		scheme=index
		pad.ps=detected_ps if scheme==0 else scheme==2
		Settings.set_value("pad_story_labels",index))
	col.add_child(labels)
	for setting in ["sensitivity","deadzone"]:
		var key=setting
		var title="Look speed" if key=="sensitivity" else "Dead zone"
		var label=caption(col,title+"   %d%%"%roundi(pad.get(key)*100.))
		var slider=HSlider.new()
		slider.min_value=35 if key=="sensitivity" else 6
		slider.max_value=200 if key=="sensitivity" else 38
		slider.value=pad.get(key)*100.
		slider.value_changed.connect(func(value):
			pad.set(key,value/100.)
			label.text=title+"   %d%%"%value
			Settings.set_value("pad_"+key,value/100.))
		col.add_child(slider)
	for setting in ["invert","rumble"]:
		var key=setting
		var toggle=CheckButton.new()
		toggle.text="Invert vertical look" if key=="invert" else "Vibration"
		toggle.button_pressed=pad.get(key)
		toggle.toggled.connect(func(value):
			pad.set(key,value)
			Settings.set_value("pad_"+key,value)
			if key=="rumble" and value:pad.pulse(.34,.14))
		col.add_child(toggle)
	hud.button(col,"Back",hide_settings)
	last_index=0
	focus_first(settings_panel)

func hide_settings():
	settings_panel.hide()
	settings_panel.queue_free()
	settings_panel=null
	resume()
	pause()

func resume():
	if not pause_panel:return
	if settings_panel:
		settings_panel.hide()
		settings_panel.queue_free()
		settings_panel=null
	pause_panel.hide()
	pause_panel.queue_free()
	pause_panel=null
	get_tree().paused=false
	clear()

func edit(control):
	clear()
	field=control
	draft=field.text
	cursor=0
	caps=false
	var col=overlay()
	keyboard=col.get_parent().get_parent()
	caption(col,"TEXT ENTRY",21)
	preview=caption(col,"",23)
	var grid=GridContainer.new()
	grid.columns=10
	col.add_child(grid)
	for i in LETTERS.length():
		var key=Button.new()
		key.custom_minimum_size=Vector2(48,42)
		grid.add_child(key)
	caption(col,pad.words("A type   X erase   Y case   RB space   Menu done   B cancel"))
	show_keys()

func show_keys():
	preview.text=draft.right(36)+"_"
	var grid=preview.get_parent().get_child(2)
	for i in LETTERS.length():
		var key=grid.get_child(i)
		key.text="␣" if LETTERS[i]==" " else (LETTERS[i].to_upper() if caps else LETTERS[i])
		key.add_theme_stylebox_override("normal",UITheme.box(Color("198976" if i==cursor else "182b3d"),Color("38d6c5" if i==cursor else "294052"),6))

func type_event(e):
	if not e is InputEventJoypadButton or not e.pressed:return
	var b=e.button_index
	if DIR.has(b):cursor=posmod(cursor+int(DIR[b].x+10*DIR[b].y),LETTERS.length())
	elif b==JOY_BUTTON_X:draft=draft.left(maxi(0,draft.length()-1))
	elif b==JOY_BUTTON_Y:caps=not caps
	elif b==JOY_BUTTON_RIGHT_SHOULDER:draft+=" "
	elif b==JOY_BUTTON_A:draft+=LETTERS[cursor].to_upper() if caps else LETTERS[cursor]
	elif b in [JOY_BUTTON_START,JOY_BUTTON_B]:
		keyboard.hide()
		keyboard.queue_free()
		keyboard=null
		if is_instance_valid(field):
			if b==JOY_BUTTON_START:
				field.text=draft
				if field is LineEdit:field.text_changed.emit(field.text)
			if hud.atlas.visible:hud.atlas.grab_focus()
			else:field.grab_focus()
		return
	show_keys()
