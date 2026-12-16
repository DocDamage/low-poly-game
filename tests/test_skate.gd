extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	var story="--story-test" in OS.get_cmdline_user_args()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 8:await process_frame
	var cam=m.cinema
	cam.leave()
	cam.enter("Walk")
	var Outing=preload("res://scripts/quad/outing.gd")
	cam.hour=13.
	cam.lighting()
	Outing.start(phone,"skate",0,0)
	var trip=phone.trip
	var g=trip.game
	check(g.height(Vector2(-41,30)) < -5.0,"Deep bowl")
	check(g.height(Vector2(44,55))>5.9,"Vert deck")
	check(g.rails.size()>=20,"Grind lines")
	await shot("street")
	g.open_menu("guide")
	g.selected=1
	await shot("bowl")
	g.selected=3
	await shot("vert")
	g.button(KEY_SPACE,true)
	g.button(KEY_SPACE,false)
	trip.held[KEY_W]=true
	var high=0.
	for j in 320:
		g.step(.016,Vector2.ZERO)
		high=maxf(high,g.y)
	check(high>6.5,"Vert air %.2f"%high)
	trip.held.clear()
	g.reset(0)
	g.speed=9.
	g.button(KEY_SPACE,true)
	g.button(KEY_SPACE,false)
	trip.held[KEY_A]=true
	g.button(KEY_E,true)
	trip.held.clear()
	check(g.action=="Kickflip","Directional flip")
	for i in 10:g.step(.016,Vector2.ZERO)
	await shot("kick")
	for i in 155:g.step(.016,Vector2.ZERO)
	check(g.stats.best>0,"Landed")
	g.reset(0)
	g.p=Vector2(-57,-54)
	g.y=g.height(g.p)
	g.speed=9.
	g.try_grind()
	check(g.line>=0,"Snap")
	await shot("rail")
	g.button(KEY_SPACE,false)
	check(g.line<0 and g.air,"Pop off rail")
	g.reset(2)
	g.speed=12.
	var deep=0.
	for j in 210:
		g.step(.016,Vector2.ZERO)
		deep=minf(deep,g.y)
	check(deep< -4.,"Carve through bowl %.1f"%deep)
	g.reset(0)
	g.speed=9.
	trip.held[KEY_UP]=true
	g.step(.015,Vector2.ZERO)
	trip.held.clear()
	trip.held[KEY_DOWN]=true
	g.step(.015,Vector2.ZERO)
	trip.held.clear()
	check(g.manual==1,"Manual")
	for j in range(1,10):
		var axis=Vector2((j-1)%3-1,1-int((j-1)/3))
		trip.left=axis
		g.reset(0)
		g.speed=8.
		g.pop()
		g.button(KEY_F,true)
		g.step(.05,axis)
		check(g.action==g.GRAB_KEYS[j],"Grab "+g.action)
		g.reset(0)
		g.pop()
		g.button(KEY_E,true)
		g.step(.05,axis)
		check(g.action==g.FLIP_KEYS[j],"Flip "+g.action)
		g.reset(0)
		g.speed=9.
		g.p=Vector2(-57,-54)
		g.y=g.height(g.p)
		g.try_grind()
		g.step(.05,axis)
		check(g.action==g.RAIL_KEYS[j],"Rail "+g.action)
	trip.left=Vector2.ZERO
	g.reset(9)
	g.button(KEY_E,true)
	check(g.mode=="shop","Shop")
	for j in 7:
		g.button(KEY_RIGHT,true)
		g.button(KEY_DOWN,true)
	await shot("shop")
	var expected=g.style.duplicate()
	g.button(KEY_SPACE,true)
	g.button(KEY_SPACE,false)
	check(not g.air,"No unintended ollie on equip")
	trip.finish()
	await process_frame
	Outing.start(phone,"skate",0,0)
	g=phone.trip.game
	check(g.style==expected,"Saved board")
	check(g.rig.clips.size()==16 and g.rig.clips["Kickflip"][13][1]>3.,"Blender animation curves")
	for key in [JOY_BUTTON_X,JOY_BUTTON_X]:
		if not g.air:
			for press in [true,false]:
				var jump=InputEventJoypadButton.new()
				jump.button_index=JOY_BUTTON_A
				jump.pressed=press
				phone.trip.event(jump)
		var trick=InputEventJoypadButton.new()
		trick.button_index=key
		trick.pressed=true
		phone.trip.event(trick)
		trick.pressed=false
		phone.trip.event(trick)
	check(g.action=="Double kickflip","Gamepad double kickflip")
	phone.trip.finish()
	print("Skate failures ",errors)
	quit(errors)
func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/quad-"+id+".png")
