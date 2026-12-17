extends Node
const Book=preload("res://scripts/story/avalon_book.gd")
const Opening=preload("res://scripts/story/avalon_opening.gd")
const PanelTheme=preload("res://scripts/ui/ui_theme.gd")
var story
var phone
var hud
var cam
var panel
var heading
var goal
var toast
var tracker
var movie
var session
var photo
var title_line
var phase:float:
	get:return movie.phase if movie else 0.
var shot:int:
	get:return movie.shot if movie else -1
var replay=false
var saved_fov
var cut_time=0.
var actor_time=0.
var face
var dialogue_camera:Camera3D
var camera_origin:Vector3
var camera_target:=Vector3(0,1.49,0)
var camera_motion:=true
var overlay
var callback
var mode=""
var saved_camera
var original=[]
var buttons
var photo_time=0.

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
	n.add_theme_stylebox_override("panel",PanelTheme.box(Color(bg),Color(edge),14,pad))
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
	if phone.movie or movie:close_scene()
	if is_instance_valid(photo):photo.queue_free()
	photo=null

func title(words):
	cut_time=4.
	title_line.text=words
	title_line.show()

func tick(dt):
	var d=story.state()
	panel.visible=not phone.movie and not (cam.expedition and cam.expedition.cave) and not is_instance_valid(hud.start_screen) and not hud.neighborhood.visible and not cam.activity
	if cut_time>0:
		cut_time-=dt
		title_line.modulate.a=clampf(minf(cut_time,4.-cut_time)*1.75,0.,1.)
		title_line.visible=cut_time>0 and not phone.movie and not phone.visible
	if photo_time>0:
		photo_time-=dt
		if photo_time<=0 and is_instance_valid(photo):photo.queue_free()
	if phone.movie:
		if mode=="intro":
			if not phone.movie.visible or movie.advance(dt):end_opening()
		if mode=="talk" and is_instance_valid(face):
			actor_time+=dt
			if is_instance_valid(dialogue_camera) and camera_motion:
				var blend:=smoothstep(0.,3.5,actor_time)
				dialogue_camera.position=camera_origin.lerp(camera_origin+Vector3(.07,0,.12),blend)
				dialogue_camera.look_at(camera_target)
			face.head.rotation.x=sin(actor_time*6)*.075
			face.head.rotation.z=sin(actor_time*2)*.065
			face.perform("reach",fmod(actor_time/3,1.),0.)
		return
	if not panel.visible:return
	if story.meridian.foreground() and story.activities.target_place()=="":
		var objective=story.meridian.current()
		heading.text=story.meridian.heading()
		goal.text="Afterword — open Story for ongoing activities." if objective.is_empty() else objective.task
		var work=story.meridian.work_goal()
		if work!="":goal.text=work
		var at:Vector3=story.destination()
		tracker.text=cam.pad.prompt("Q  •  Investigate   P  •  Phone")
		if story.driving:
			goal.text=cam.pad.prompt("W / S power • Space brake • Stop at both gold lines")
			tracker.text="%s • %+.1f m"%[["Sump","Platform 7"][story.stop],cam.current.z-at.z]
		elif at.is_finite():tracker.text=story.meridian.place()+"  •  %d m  /  "%cam.current.distance_to(at)+tracker.text
		toast.visible=story.duration>0
		toast.text=story.popup
		return
	var b=story.beat()
	heading.text=("%02d   /   "%[d.chapter+1] if not d.end else "AFTERWORD   /   ")+Book.TITLES[d.chapter]
	if story.past():heading.text+="   ·   1928"
	goal.text=b.task if not d.end else {"green":"The Green is protected","vale":"Vale Homes","mayor":"Your civic quarter"}.get(d.future,"Afterword")
	var at=story.destination()
	if story.side!="":goal.text="Follow up   /   "+(story.contact if story.contact!="" else story.side)
	elif story.activities.target_place()!="":
		heading.text="ACTIVITIES   /   NEW AVALON"
		goal.text=story.activities.goal()
	elif story.wrong_era():goal.text="Return to Union   /   Change year"
	elif b.has("title"):
		heading.text+="\n"+b.title+"   ·   %d / %d"%[b.step,b.steps]
	var nav="Q  •  Investigate     Y  •  Journal"
	if at.is_finite():
		var delta=at-cam.current
		var local=Basis(Vector3.UP,-cam.heading)*delta
		var dir=["↑","↗","→","↘","↓","↙","←","↖"][posmod(roundi(atan2(local.x,-local.z)*4/PI),8)]
		var name=story.side if story.side!="" else b.place
		if Book.MAP.get(name)!=at:name=Book.MAP.find_key(at)
		nav="%s   %s   %d m"%[dir,name if name else "Stop",delta.length()] if not cam.room else "Exit to street  /  "+str(name)
		if story.activities.target_place()=="":nav+="    •    Q   Investigate"
	if story.driving:
		goal.text="W / S   Power     Space   Brake"
		nav="%+.1f m/s   •   Stop at %s   %+.1f m"%[story.speed,["Sump","Platform 7"][story.stop],cam.current.z-at.z]
	if story.overlapping():nav+="   /   Until 07:45"
	if cam.pad.active and cam.pad.modern:
		if story.driving:goal.text=cam.pad.words("RT / LT power    A brake")
		else:
			goal.text=cam.pad.prompt(goal.text)
			nav=cam.pad.words(nav.replace("Q ","X ").replace("Y  •  Journal","LB + ↓ Journal"))
	tracker.text=nav
	toast.visible=story.duration>0 or d.has("ring")
	toast.text=story.popup if story.duration>0 else ("Call from "+d.get("ring","")+"  •  P → Messages")

	if cam.pad.active and cam.pad.modern:toast.text=cam.pad.prompt(toast.text)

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
	if session:
		session.shutdown()
		session=null
	if movie:
		movie.stop()
		movie.queue_free()
		movie=null
	if not phone.movie:return
	for child in original:
		if is_instance_valid(child):child.show()
	original.clear()
	phone.movie.queue_free()
	phone.movie=null
	hud.ed.rig.camera.fov=saved_fov
	hud.ed.rig.camera.global_transform=saved_camera
	dialogue_camera=null
	mode=""
	if cam.mode!="":Input.mouse_mode=Input.MOUSE_MODE_CAPTURED

func cancel():
	match mode:
		"intro":end_opening()
		"leisure":session.back()
		"credits","field":close_scene()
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

func opening(again=false,short_cut=false):
	if phone.movie:return
	replay=again
	start_scene("intro")
	movie=Opening.new()
	hud.ed.add_child(movie)
	# Replay uses a separate apartment set if we are on a shift or away from home.
	# Entering the actual apartment here would cancel deliveries and train travel.
	var room=cam.room
	if not room or cam.room_kind!="Homes":
		room=story.stage.group(movie,Vector3(0,1450,0))
		var interior=load("res://scripts/world/interiors.gd").new()
		interior.site_id=story.player().Homes
		interior.build(room,story.main.life,"Homes","Fairhaven","Homes",interior.site_id.hash()%4)
	for node in [cam.avatar,cam.vehicle,story.stage]:
		if is_instance_valid(node) and node.visible:
			node.hide()
			original.append(node)
	movie.start(story,room.position,overlay,end_opening,short_cut)

func end_opening():
	if mode!="intro":return
	close_scene()
	story.opening_done(replay)
	if not replay:title("01    /    "+Book.TITLES[0])

# Portraits and the glass plate use the same character rig and wardrobe as the street.
func render_actor(parent,who,plate=false,framing="conversation"):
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
	if not plate:
		dialogue_camera=camera
		camera_target=Vector3(0,1.49,0)
		match framing:
			"reveal":
				camera.position=Vector3(-.20,1.53,-1.23)
				camera.fov=38.
			"decision":
				camera.position=Vector3(.27,1.42,-1.85)
				camera_target=Vector3(0,1.30,0)
				camera.fov=43.
			"historical":
				camera.position=Vector3(-.13,1.46,-1.66)
				camera_target=Vector3(0,1.36,0)
				env.background_color=Color("6d5840")
		camera.look_at(camera_target)
		camera_origin=camera.position
	if plate:
		subject.queue_free()
		subject=story.main.life._person(37,false,story.state().appearance)
		view.add_child(subject)
		subject.set_process(false)
		camera.position=Vector3(.17,1.29,-3.38)
		camera.look_at(Vector3(0,1,0))
		preload("res://scripts/story/location_art.gd").place(scenery,"Wharf")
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

func dialogue(who,words,choices,fn,show_plate=false,framing="conversation"):
	start_scene("talk")
	callback=fn
	actor_time=0.
	rectangle(overlay,"04131c67")
	var center=CenterContainer.new()
	overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.offset_top=hud.size.y*(.10 if show_plate else .33)
	var body=box(center,"0f2430f9","69b4a5",18)
	var row=HBoxContainer.new()
	body.add_child(row)
	row.add_theme_constant_override("separation",22)
	face=render_actor(row,who,false,framing)
	var content=VBoxContainer.new()
	row.add_child(content)
	content.add_theme_constant_override("separation",10)
	label(content,who.to_upper()+"   /   "+Book.PEOPLE[who][3],16,"8ce9c9")
	var speech=label(content,words,19,"ffeed7")
	speech.custom_minimum_size.x=clampf(hud.size.x*.47,360,650)
	speech.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	if show_plate:plate_card(content)
	buttons=HFlowContainer.new()
	content.add_child(buttons)
	buttons.custom_minimum_size.x=speech.custom_minimum_size.x
	for i in choices.size():
		var b=hud.button(buttons,choices[i],answer.bind(i),i==0)
		b.focus_mode=Control.FOCUS_ALL
		if i==0:b.grab_focus()
	label(content,cam.pad.prompt("Esc   /   Come back later"),12,"9eb8bf")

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
	label(stack,"With "+story.player().get("name","Alex")+", June, Frankie, Eddie, Lena and Vale\nTess, Sal, Dex, Anwar, Nia, Pearl, Cal and Bea\nExtended opening   /   Start Over     •     Short cut   /   Bach, BWV 847\nMusic   /   Morning to Midnight  ·  Satie and Bach\nWorld and cast   /   Lowpoly World Builder",16,"b8d2d9")
	hud.button(stack,"Continue free play",close_scene,true)


func meridian_credits(line: String, civic: String):
	start_scene("credits")
	rectangle(overlay,"06151ddf")
	var center=CenterContainer.new()
	overlay.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var stack=VBoxContainer.new()
	center.add_child(stack)
	stack.add_theme_constant_override("separation",20)
	label(stack,"NEW AVALON   /   THE LAST TRAIN",32,"87e8cd")
	var words=label(stack,line,22,"fff0d7")
	words.custom_minimum_size.x=minf(hud.size.x*.8,650)
	words.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label(stack,civic,18,"ffcc87")
	label(stack,"With "+story.player().get("name","Alex")+", June, Ruth, Lena, Frankie, Eddie, Nia and the people of New Avalon",16,"b8d2d9").autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	hud.button(stack,"Continue to afterword",close_scene,true)
