extends Node3D
## A temporary activity owns the camera, never the street controller. The story
## keeps its original location, time, active lead and checkpoint on exit.
const List=preload("res://scripts/leisure/catalog.gd")
const Lobby=preload("res://scripts/arcade/lobby.gd")
var fx=preload("res://scripts/leisure/action_audio.gd").new()
var story
var cam:Camera3D
var hud
var scene
var lobby
var current_id=""
var selection=0
var status:Label
var controls:Label
var header
var footer
var bezel
var display
var result_panel
var done=false
var closing=false
var old_projection
var old_near
var old_far
var action_down=false
var alt_down=false
var grace=0.
var paused=false
var pause_panel
var board_high=0
var last_hint=""

func open(s,id:String):
	story=s
	add_child(fx)
	cam=s.hud.ed.rig.camera
	old_projection=cam.projection
	old_near=cam.near
	old_far=cam.far
	s.ui.start_scene("leisure")
	s.ui.session=self
	for node in [s.cam.avatar,s.cam.vehicle,s.stage]:
		if is_instance_valid(node) and node.visible:
			node.hide()
			s.ui.original.append(node)
	cam.projection=Camera3D.PROJECTION_PERSPECTIVE
	cam.far=maxf(cam.far,4200.)
	s.cam.pad.reset()
	hud=s.ui.overlay
	hud.resized.connect(layout)
	process_priority=17
	if id=="arcade":menu()
	else:play(id)

func actor(parent):
	var n=story.stage.actor("",parent)
	n.set_process(false)
	return n

func block(parent,size:Vector3,at:Vector3,tint:String,light=false):
	return story.stage.block(parent,size,at,tint,light)

func clear_round():
	fx.stop()
	for node in [scene,lobby,header,footer,bezel,result_panel,pause_panel]:
		if is_instance_valid(node):
			node.hide()
			node.queue_free()
	scene=null
	lobby=null
	bezel=null
	display=null
	result_panel=null
	pause_panel=null
	paused=false
	header=null
	footer=null

func menu():
	clear_round()
	current_id="arcade"
	lobby=Lobby.new()
	hud.add_child(lobby)
	lobby.setup(List.GAMES,story.state().activities.get("records",{}),selection,play)
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func banner(top:bool):
	var box=story.ui.box(hud,"071629ef","427382",9)
	if top:
		box.anchor_right=1.
		box.offset_bottom=54
	else:
		box.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
		box.offset_top=-49
		box.offset_bottom=0
	return box

func play(id:String):
	if closing:return
	clear_round()
	done=false
	grace=.32
	current_id=id
	board_high=int(story.activities.record(id).get("best",0))
	Input.mouse_mode=Input.MOUSE_MODE_HIDDEN
	var cabinet=List.GAMES.has(id)
	fx.start(id,cabinet)
	if cabinet:
		selection=List.GAMES.keys().find(id)
		bezel=story.ui.rectangle(hud,"090e1e")
		bezel.mouse_filter=Control.MOUSE_FILTER_IGNORE
		display=Control.new()
		display.size=Vector2(720,480)
		display.clip_contents=true
		bezel.add_child(display)
		scene=List.GAMES[id].new()
		display.add_child(scene)
		scene.size=display.size
	else:
		scene=List.SPORTS[id].new()
		add_child(scene)
	header=banner(true)
	var row=HBoxContainer.new()
	header.add_child(row)
	story.ui.label(row,"  "+List.title(id).to_upper()+"     ",18,"70f1d2")
	status=story.ui.label(row,"",17,"fff1ce")
	status.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	status.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	story.ui.label(row,"  HI %06d     P  Pause     Esc  Back  "%board_high,14,"adc4df")
	footer=banner(false)
	controls=story.ui.label(footer,"",16,"eefaff")
	controls.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	controls.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	layout()
	if cabinet:
		text(List.GAMES[id].TIP,"")
		scene.setup(self)
	else:scene.setup(self,id)

func layout():
	if not is_instance_valid(display):return
	var available=Vector2(hud.size.x-42.,hud.size.y-126.)
	var zoom=maxf(.05,minf(available.x/720.,available.y/480.))
	display.scale=Vector2.ONE*zoom
	display.position=(hud.size-display.size*zoom)*.5+Vector2.DOWN*3.

func text(hint:String,stats:String):
	if done or closing:return
	controls.text=hint
	status.text=stats
	last_hint=hint

func back():
	if paused:
		toggle_pause()
		return
	if List.GAMES.has(current_id):menu()
	else:
		story.activities.cancel()
		story.ui.close_scene()

func shutdown():
	closing=true
	clear_round()
	cam.projection=old_projection
	cam.near=old_near
	cam.far=old_far
	story.cam.pad.reset()
	queue_free()

func result(score:int,summary:String,won:bool):
	if done or closing:return
	done=true
	fx.stop()
	var best=score>board_high
	var payout=story.activities.post_score(current_id,maxi(0,score),won)
	var heading="PERSONAL BEST" if best else ("COURSE CLEAR" if won else "RUN COMPLETE")
	result_panel=modal(heading,summary,"%d pts    /    Best %d"%[score,maxi(board_high,score)]+("    /    +$%d"%payout if payout else ""),false)

func modal(title:String,detail:String,extra:String,hold:bool):
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	var bg=story.ui.rectangle(hud,"03071dbb")
	bg.mouse_filter=Control.MOUSE_FILTER_STOP
	var center=CenterContainer.new()
	bg.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var plate=story.ui.box(center,"101831fa","74ebdb",23)
	var col=VBoxContainer.new()
	plate.add_child(col)
	col.add_theme_constant_override("separation",12)
	story.ui.label(col,List.title(current_id).to_upper(),16,"72f6dd")
	story.ui.label(col,title,30,"fff3c7")
	var line=story.ui.label(col,detail,17,"dce6f6")
	line.custom_minimum_size.x=430
	line.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	story.ui.label(col,extra,16,"f7a7d0")
	var retry=story.hud.button(col,"Resume" if hold else "Play again",toggle_pause if hold else play.bind(current_id),true)
	retry.focus_mode=Control.FOCUS_ALL
	retry.grab_focus()
	var leave=story.hud.button(col,"Cabinets" if List.GAMES.has(current_id) else "Return to street",leave_round)
	leave.focus_mode=Control.FOCUS_ALL
	return bg

func leave_round():
	paused=false
	back()

func toggle_pause():
	if closing or done or not scene:return
	paused=not paused
	fx.bed.stream_paused=paused
	if paused:
		pause_panel=modal("PAUSED",last_hint,"WASD / left stick     Space / A     Shift / X",true)
	else:
		pause_panel.queue_free()
		pause_panel=null
		grace=.2
		Input.mouse_mode=Input.MOUSE_MODE_HIDDEN

func _input(e):
	if closing or not scene or done:return
	if (e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_P) or (e is InputEventJoypadButton and e.pressed and e.button_index==JOY_BUTTON_START):
		toggle_pause()
		get_viewport().set_input_as_handled()

func _process(dt):
	if paused or done or not scene or closing:return
	var axis=Vector2(
		float(Input.is_physical_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-float(Input.is_physical_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)),
		float(Input.is_physical_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))-float(Input.is_physical_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
	var act=Input.is_key_pressed(KEY_SPACE)
	var alt=Input.is_key_pressed(KEY_SHIFT)
	for device in Input.get_connected_joypads():
		var stick=Vector2(Input.get_joy_axis(device,JOY_AXIS_LEFT_X),Input.get_joy_axis(device,JOY_AXIS_LEFT_Y))
		if stick.length()>.22:axis+=stick
		axis+=Vector2(float(Input.is_joy_button_pressed(device,JOY_BUTTON_DPAD_RIGHT))-float(Input.is_joy_button_pressed(device,JOY_BUTTON_DPAD_LEFT)),float(Input.is_joy_button_pressed(device,JOY_BUTTON_DPAD_DOWN))-float(Input.is_joy_button_pressed(device,JOY_BUTTON_DPAD_UP)))
		act=act or Input.is_joy_button_pressed(device,JOY_BUTTON_A)
		alt=alt or Input.is_joy_button_pressed(device,JOY_BUTTON_X)
	var pressed=act and not action_down
	var secondary=alt and not alt_down
	action_down=act
	alt_down=alt
	grace-=dt
	if grace>0:return
	# Split long frames, but deliver each button edge only once.
	var left=minf(.125,dt)
	while left>0.00001 and not done and scene:
		var step=minf(1./60.,left)
		scene.step(step,axis.limit_length(),pressed,act,secondary)
		if not done:fx.update(scene,step,pressed,secondary)
		left-=step
		pressed=false
		secondary=false
