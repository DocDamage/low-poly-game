extends Node
const Book=preload("res://scripts/story/avalon_book.gd")
var story
var phone
var hud
var cam
var panel
var heading
var goal
var toast
var cap
var tracker
var scene
var car
var hero
var frank
var june
var photo
var hand
var title_line
var subtitle
var blackout
var phase=0.
var shot=-1
var replay=false
var saved_fov
var cut_time=0.
var actor_time=0.
var face
var overlay
var callback
var mode=""
var saved_camera
var original=[]
var buttons
var photo_time=0.
const SHOTS=[
 [5.2,"AVALON   /   98.7 FM","Good morning, New Avalon! Traffic’s backed up on the waterfront.","morning"],
 [6.3,"ROUTE SIX","Somebody’s lost a goat on Route Six. For once, the traffic report has a scapegoat.","goat"],
 [3.6,"THE GREEN","And apparently we’re voting on another parking garage.","vote"],
 [3.9,"FAIRHAVEN   /   07:00","June   ·   Your rent is due in seven days. I take cash. And occasionally cake.",""],
 [3.6,"FAIRHAVEN   /   07:00","Where am I? And why do I owe somebody money?",""],
 [4.2,"OUTSIDE   /   FAIRHAVEN","", ""],
 [3.5,"FRANKIE","You left this in my cab last night.",""],
 [2.8,"{you}","I’ve never been in your cab.",""],
 [3.5,"FRANKIE","Yeah, that’s what you said last time.",""],
 [5.4,"PIER SEVEN   /   7 JULY 1928","That’s me. On the pier. In 1928.",""],
 [4.2,"NEW AVALON","Somewhere Between Here and Tomorrow",""]
]
func label(parent,words,size,tint):
	var n=Label.new()
	n.text=words
	n.add_theme_font_size_override("font_size",size)
	n.add_theme_color_override("font_color",Color(tint))
	n.mouse_filter=Control.MOUSE_FILTER_IGNORE
	parent.add_child(n)
	return n

func box(parent,bg="102532f2",edge="37606a",pad=13):
	var n=PanelContainer.new()
	n.add_theme_stylebox_override("panel",UITheme.box(Color(bg),Color(edge),14,pad))
	parent.add_child(n)
	return n

func setup(s):
	story=s
	phone=s.phone
	hud=s.hud
	cam=s.cam
	panel=box(hud)
	panel.position=Vector2(16,134)
	panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var v=VBoxContainer.new()
	panel.add_child(v)
	heading=label(v,"",14,"8de6ce")
	goal=label(v,"",17,"fff4da")
	tracker=label(v,"",14,"ffc873")
	for n in [goal,tracker,heading]:
		n.custom_minimum_size.x=336
		n.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	toast=label(v,"",14,"cfe7ee")
	toast.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	title_line=label(hud,"",32,"ffedc5")
	title_line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	title_line.anchor_bottom=.40
	title_line.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	title_line.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	title_line.add_theme_constant_override("outline_size",12)
	title_line.add_theme_color_override("font_outline_color",Color("091f2a"))
	panel.hide()
	title_line.hide()

func clear():
	panel.hide()
	title_line.hide()
	cut_time=0.
	if phone.movie:close_scene()
	if is_instance_valid(scene):scene.queue_free()
	if is_instance_valid(photo):photo.queue_free()
	photo=null
	shot=-1

func title(words):
	cut_time=4.
	title_line.text=words
	title_line.show()

func tick(dt):
	var d=story.state()
	panel.visible=not phone.movie and not is_instance_valid(hud.start_screen) and not hud.neighborhood.visible and not cam.activity
	if cut_time>0:
		cut_time-=dt
		title_line.modulate.a=clampf(minf(cut_time,4.-cut_time)*1.75,0.,1.)
		title_line.visible=cut_time>0 and not phone.movie and not phone.visible
	if photo_time>0:
		photo_time-=dt
		if photo_time<=0 and is_instance_valid(photo):photo.queue_free()
	if phone.movie:
		if mode=="intro":
			if not phone.movie.visible:end_opening()
			else:film(dt)
		if mode=="talk" and is_instance_valid(face):
			actor_time+=dt
			face.head.rotation.x=sin(actor_time*6)*.075
			face.head.rotation.z=sin(actor_time*2)*.065
			face.perform("reach",fmod(actor_time/3,1.),0.)
		return
	if not panel.visible:return
	var b=story.beat()
	heading.text=("%02d   /   "%[d.chapter+1] if not d.end else "AFTERWORD   /   ")+Book.TITLES[d.chapter]
	if story.past():heading.text+="   ·   1928"
	goal.text=b.task if not d.end else {"green":"The Green is protected","vale":"Vale Homes","mayor":"Your civic quarter"}[d.future]
	var at=story.destination()
	if story.side!="":goal.text="Follow up   /   "+(story.contact if story.contact!="" else story.side)
	elif story.wrong_era():goal.text="Return to Union   /   Change year"
	var nav="Q  •  Investigate     Y  •  Journal"
	if at.is_finite():
		var delta=at-cam.current
		var local=Basis(Vector3.UP,-cam.heading)*delta
		var dir=["↑","↗","→","↘","↓","↙","←","↖"][posmod(roundi(atan2(local.x,-local.z)*4/PI),8)]
		var name=story.side if story.side!="" else b.place
		if Book.MAP.get(name)!=at:name=Book.MAP.find_key(at)
		nav=("%s   %s   %d m"%[dir,name if name else "Stop",delta.length()] if not cam.room else "Exit to street  /  "+str(name))+"    •    Q   Investigate"
	if story.driving:
		goal.text="W / S   Power     Space   Brake"
		nav="%+.1f m/s   •   Stop at %s   %+.1f m"%[story.speed,["Sump","Platform 7"][story.stop],cam.current.z-at.z]
	if story.overlapping():nav+="   /   Until 07:45"
	tracker.text=nav
	toast.visible=story.duration>0 or d.has("ring")
	toast.text=story.popup if story.duration>0 else ("Call from "+d.get("ring","")+"  •  P → Messages")

func start_scene(kind):
	phone.hide()
	mode=kind
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	overlay=Control.new()
	hud.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	phone.movie=overlay
	panel.hide()
	saved_fov=hud.ed.rig.camera.fov
	saved_camera=hud.ed.rig.camera.global_transform
	original=[]
	for child in hud.get_children():
		if child is Control and child!=overlay and child.visible:
			original.append(child)
			child.hide()

func close_scene():
	if not phone.movie:return
	for child in original:
		if is_instance_valid(child):child.show()
	original.clear()
	phone.movie.queue_free()
	phone.movie=null
	hud.ed.rig.camera.fov=saved_fov
	hud.ed.rig.camera.global_transform=saved_camera
	mode=""
	if cam.mode!="":Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func cancel():
	match mode:
		"intro":end_opening()
		"credits":close_scene()
		"talk":
			callback=Callable()
			close_scene()

func rectangle(parent,tint):
	var n=ColorRect.new()
	n.color=Color(tint)
	parent.add_child(n)
	n.mouse_filter=Control.MOUSE_FILTER_IGNORE
	n.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return n

func opening(again=false):
	replay=again
	start_scene("intro")
	var stage=story.stage
	scene=stage.group(stage)
	var outside=Book.MAP.Fairhaven
	hero=stage.actor("",scene,outside+Vector3(0,.15,0))
	hero.rotation.y=PI
	frank=stage.actor("Frankie",scene,outside+Vector3(-1.7,.15,-4))
	june=stage.actor("June",scene,cam.room.position+Vector3(-.68,0,3.35))
	june.rotation.y=PI+.25
	hand=stage.block(scene,Vector3(.24,.17,.012),Vector3.ZERO,"fbe3b3")
	hand.hide()
	car=stage.motor(scene,true)
	car.rotation.y=-PI*.5
	for who in stage.cast:stage.cast[who].hide()
	car.hide()
	frank.hide()
	hero.hide()
	for bottom in [true,false]:
		var strip=rectangle(overlay,"07151cfb")
		if bottom:
			strip.anchor_top=.855
			cap=label(strip,"",15,"7ce2c4")
			cap.position=Vector2(36,15)
			subtitle=label(strip,"",22,"fff3da")
			subtitle.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			subtitle.offset_top=39
			subtitle.offset_left=36
			subtitle.offset_right=-30
			subtitle.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		else:strip.anchor_bottom=.078
	var skip=hud.button(overlay,"Skip   Esc",end_opening)
	skip.position=Vector2(22,10)
	blackout=rectangle(overlay,"050f17")
	phase=0.
	shot=-1
	next_shot()

func next_shot():
	shot+=1
	phase=0.
	if shot==SHOTS.size():return end_opening()
	var row=SHOTS[shot]
	cap.text=story.personalize(row[1])
	subtitle.text=row[2]
	if row[3]!="":story.main.soundscape.radio.story_report(row[3])
	if shot==5:
		car.show()
		hero.show()
	if shot==6:frank.show()
	if shot==9:photograph(overlay)
	if shot==10 and is_instance_valid(photo):photo.queue_free()

func film(dt):
	phase+=dt
	if phase>=SHOTS[shot][0]:
		next_shot()
		if mode!="intro":return
	var t=phase/SHOTS[shot][0]
	var focus=Book.MAP.Fairhaven
	var eye=Vector3.ZERO
	var target=Vector3.ZERO
	var room=cam.room.position
	var camera=hud.ed.rig.camera
	camera.fov=48.
	camera.near=.05
	blackout.color.a=clampf(1.-minf(t,1.-t)*9,0.,1.)
	match shot:
		0:
			eye=Vector3(43-30*t,34-8*t,176)
			target=Vector3(-48,1,76)
		1:
			eye=Vector3(-133+19*t,10,137)
			target=Vector3(-88,2,95)
		2:
			eye=Vector3(151-22*t,81-17*t,-439)
			target=Vector3(0,10,-566)
		3,4:
			june.pose(phase,0.)
			june.perform("wave" if shot==3 else "reach",t,0.)
			cam.avatar.show()
			cam.avatar.position=cam.current
			if shot==3:
				eye=room+Vector3(.66-.34*t,1.66,5.04)
				target=june.position+Vector3.UP*1.35
			else:
				eye=room+Vector3(.81-.2*t,1.66,3.35)
				target=cam.current+Vector3.UP*1.44
		5:
			eye=focus+Vector3(5.-t,2.8,2.4)
			target=focus+Vector3(-1.6,1,-2.25)
			car.position=focus+Vector3(-1.-16*pow(1.-t,2),.18,-4.7)
			hero.position=focus+Vector3(.6,.18,2.7*maxf(0.,.55-t))
			hero.rotation.y=lerpf(0.,1.96,smoothstep(.46,.92,t))
			hero.pose(phase*7,1.-smoothstep(.32,.56,t))
		6,7,8,9:
			car.position=focus+Vector3(-1,.18,-4.7)
			frank.position=focus+Vector3(-.96,.18,.29)
			frank.rotation.y=-1.42
			hero.rotation.y=1.85
			frank.pose(phase,0.)
			hero.pose(phase,0.)
			frank.perform("reach",.55 if shot==6 else .05,0.)
			hero.perform("reach",.45 if shot==7 else .45*smoothstep(.4,.9,t),0.)
			hand.visible=shot in [6,7]
			if hand.visible:
				var from=frank.elbows[1].to_global(Vector3(0,-.28,0))
				var to=hero.elbows[1].to_global(Vector3(0,-.28,0))
				hand.global_position=from.lerp(to,smoothstep(.73,1.,t) if shot==6 else 1.)+Vector3.UP*.065
			hand.rotation=Vector3(-.35,0,-.24)
			eye=focus+Vector3(1.18-.42*t,1.84,1.68)
			target=frank.position+Vector3.UP*1.43
			if shot==7:
				eye=focus+Vector3(-1.43,1.81,1.53-.28*t)
				target=hero.position+Vector3.UP*1.39
			if shot==8:camera.fov=34.
		10:
			eye=Vector3(48,58+24*t,184+17*t)
			target=Vector3(-18,2,33)
	camera.global_position=eye
	camera.look_at(target)

func end_opening():
	if mode!="intro":return
	story.main.soundscape.radio.stop_story()
	scene.queue_free()
	shot=-1
	close_scene()
	story.opening_done(replay)
	title("01    /    "+Book.TITLES[0] if not replay else "NEW AVALON")

# Portraits and the glass plate use the same character rig and wardrobe as the street.
func render_actor(parent,who,plate=false):
	var container=SubViewportContainer.new()
	parent.add_child(container)
	container.custom_minimum_size=Vector2(286,198) if plate else Vector2(184,188)
	container.stretch=true
	var view=SubViewport.new()
	view.own_world_3d=true
	container.add_child(view)
	var scenery=Node3D.new()
	view.add_child(scenery)
	var camera=Camera3D.new()
	view.add_child(camera)
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("c5aa7a" if plate else "1c4550")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("fff3dc")
	env.ambient_light_energy=.75
	camera.environment=env
	var key=DirectionalLight3D.new()
	view.add_child(key)
	key.rotation_degrees=Vector3(-30,-32,0)
	var stage=story.stage
	var subject=stage.actor(who,view)
	subject.rotation.y=-.21
	camera.position=Vector3(0,1.53,-1.12)
	camera.look_at(Vector3(0,1.49,0))
	camera.fov=43.
	if plate:
		subject.queue_free()
		subject=story.main.life._person(37,false,story.state().appearance)
		view.add_child(subject)
		subject.set_process(false)
		camera.position=Vector3(.17,1.29,-3.38)
		camera.look_at(Vector3(0,1,0))
		stage.block(scenery,Vector3(16,.2,8),Vector3(0,-.1,0),"896148")
		for x in range(-4,5):stage.block(scenery,Vector3(.11,1.25,.11),Vector3(x,.54,1),"734d35")
		stage.block(scenery,Vector3(14,.12,.15),Vector3(0,1.04,1),"b2875f")
		for i in 10:stage.block(scenery,Vector3(1.61,1+i%3,1.5),Vector3(-9+i*2,0,9),"877767")
		var m=ShaderMaterial.new()
		m.shader=Shader.new()
		m.shader.code="""shader_type canvas_item;
void fragment(){
 vec3 rgb=texture(TEXTURE,UV).rgb;
 float y=dot(rgb,vec3(.28,.6,.12));
 float dust=fract(sin(dot(floor(UV*360.),vec2(12.91,78.23)))*43758.54);
 COLOR=vec4(vec3(1.,.85,.63)*(.14+y*.98-length(UV-.5)*.26+dust*.065),1.);
}"""
		container.material=m
		view.render_target_update_mode=SubViewport.UPDATE_ONCE
	return subject

func plate_card(parent):
	var paper=box(parent,"efdfbc","9c8157",9)
	var stack=VBoxContainer.new()
	paper.add_child(stack)
	render_actor(stack,"",true)
	label(stack,"  PIER No. 7      •      7 JUL 1928",15,"513a27")
	return paper

func photograph(parent=hud):
	photo=plate_card(parent)
	if parent!=hud:
		photo.scale=Vector2.ONE*1.65
		photo.pivot_offset=Vector2(154,116)
	photo.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	photo.grow_horizontal=Control.GROW_DIRECTION_BOTH
	photo.grow_vertical=Control.GROW_DIRECTION_BOTH
	photo.rotation=-.045
	if parent==hud:photo_time=4.

func dialogue(who,words,choices,fn):
	start_scene("talk")
	callback=fn
	actor_time=0.
	rectangle(overlay,"04131c67")
	var center=CenterContainer.new()
	overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.offset_top=hud.size.y*.33
	var body=box(center,"0f2430f9","69b4a5",18)
	var row=HBoxContainer.new()
	body.add_child(row)
	row.add_theme_constant_override("separation",22)
	face=render_actor(row,who)
	var content=VBoxContainer.new()
	row.add_child(content)
	content.add_theme_constant_override("separation",10)
	label(content,who.to_upper()+"   /   "+Book.PEOPLE[who][3],16,"8ce9c9")
	var speech=label(content,words,19,"ffeed7")
	speech.custom_minimum_size.x=clampf(hud.size.x*.47,360,650)
	speech.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	buttons=HFlowContainer.new()
	content.add_child(buttons)
	buttons.custom_minimum_size.x=speech.custom_minimum_size.x
	for i in choices.size():
		var b=hud.button(buttons,choices[i],answer.bind(i),i==0)
		b.focus_mode=Control.FOCUS_ALL
		if i==0:b.grab_focus()
	label(content,"Esc   /   Come back later",12,"9eb8bf")

func answer(index):
	if mode!="talk":return
	var action=callback
	callback=Callable()
	close_scene()
	action.call(index)

func credits(ending):
	start_scene("credits")
	rectangle(overlay,"06151ddf")
	var center=CenterContainer.new()
	overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var stack=VBoxContainer.new()
	center.add_child(stack)
	stack.add_theme_constant_override("separation",20)
	label(stack,"NEW AVALON    /    THE LAST TRAIN",32,"87e8cd")
	var line=label(stack,ending,22,"fff0d7")
	line.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	line.custom_minimum_size.x=minf(hud.size.x*.8,650)
	label(stack,story.state().press[1].line,17,"ffcc87")
	label(stack,"With "+story.player().get("name","Alex")+", June, Frankie, Eddie, Lena and Vale\nMusic   /   Morning to Midnight  ·  Satie and Bach\nWorld and cast   /   Lowpoly World Builder",16,"b8d2d9")
	hud.button(stack,"Continue free play",close_scene,true)

