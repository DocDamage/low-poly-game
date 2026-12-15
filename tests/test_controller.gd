extends SceneTree
var cam
var out:String
var errors:=0
func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(condition:bool,label:String):
	print("PASS " if condition else "FAIL ",label)
	if not condition:errors+=1

func axis(index:int,value:float):
	var event:=InputEventJoypadMotion.new()
	event.device=77
	event.axis=index
	event.axis_value=value
	current_scene._input(event)

func press(index:int,down:=true):
	var event:=InputEventJoypadButton.new()
	event.device=77
	event.button_index=index
	event.pressed=down
	current_scene._input(event)

func tap(index:int):
	press(index)
	press(index,false)

func steps(count:int):
	for i in count:cam._move(1./60.)

func snap(label:String):
	for i in 6:await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/"+label+".png")

func run():
	for i in 10:await process_frame
	print("Physical controllers ",Input.get_connected_joypads())
	var game=current_scene
	cam=game.cinema
	game.hud.set_simple(true)
	game.editor.open_world(ProjectSettings.globalize_path("res://build/Examples/PierDistrict.world.json"))
	for i in 30:await process_frame
	game.toggle_play()
	var shop=game.editor.world.get_object("pier_fern")
	tap(JOY_BUTTON_START)
	check(cam.mode=="Walk","Start walk")
	cam.descent=0.
	cam.current=Vector3(210.,0,-102.)
	cam.heading=0.
	cam.pitch=.22
	steps(1)
	await snap("storefront")
	axis(JOY_AXIS_LEFT_X,.08)
	check(cam.pad.stick(JOY_AXIS_LEFT_X)==Vector2.ZERO,"dead zone")
	axis(JOY_AXIS_LEFT_X,0.)
	axis(JOY_AXIS_LEFT_Y,-.55)
	steps(20)
	check(cam.current.z< -102.1 and cam.velocity.length()<3.,"analog walk")
	axis(JOY_AXIS_LEFT_Y,-1.)
	press(JOY_BUTTON_A)
	steps(15)
	check(cam.velocity.length()>5.,"sprint")
	press(JOY_BUTTON_A,false)
	axis(JOY_AXIS_LEFT_Y,0.)
	steps(25)
	tap(JOY_BUTTON_X)
	steps(16)
	check(cam.jump_y>.45,"jump")
	steps(50)
	check(cam.jump_y==0,"land")
	tap(JOY_BUTTON_LEFT_STICK)
	steps(18)
	check(cam.duck==1,"crouch")
	tap(JOY_BUTTON_LEFT_STICK)
	tap(JOY_BUTTON_RIGHT_STICK)
	axis(JOY_AXIS_RIGHT_X,.78)
	steps(20)
	check(cam.third_person and absf(cam.heading)>.3 and cam.avatar.visible,"orbit third person")
	axis(JOY_AXIS_RIGHT_X,0.)
	cam.heading=0.
	cam.pitch=-.11
	cam.current=Vector3(210.,0,-107.5)
	cam.doorway()
	check(cam.door_uid==shop.uid,"door")
	tap(JOY_BUTTON_DPAD_RIGHT)
	check(cam.room_kind=="Dispensary","enter")
	cam.current=cam.room.to_global(Vector3(0,0,1.17))
	steps(1)
	await snap("third")
	tap(JOY_BUTTON_RIGHT_STICK)
	cam.current=cam.room.to_global(Vector3(0,0,-1.18))
	cam.pitch=.12
	steps(1)
	await snap("counter")
	var wallet=game.life.trade.player()
	var start=wallet.cash
	var stock=game.life.trade.book(shop.uid).goods
	for i in 3:
		tap(JOY_BUTTON_DPAD_RIGHT)
		check(wallet.get("inventory",{}).has(["Harbor Haze","Violet Tide","Fog Tea"][i]),"purchase "+str(i))
		tap(JOY_BUTTON_DPAD_UP)
	check(wallet.cash<start and game.life.trade.book(shop.uid).goods==stock-3,"wallet and stock")
	tap(JOY_BUTTON_B)
	check(cam.mode=="Walk" and not cam.room,"back outside")
	var car=game.editor.world.get_object("20c2210b95761")
	cam.current=car.position+Vector3.RIGHT
	tap(JOY_BUTTON_Y)
	check(cam.mode=="Drive","enter parked vehicle")
	cam.current=Vector3(220.,0,-102.)
	cam.heading=-PI*.5
	axis(JOY_AXIS_TRIGGER_RIGHT,.8)
	steps(50)
	check(cam.speed>5.,"accelerate")
	axis(JOY_AXIS_LEFT_X,.35)
	steps(10)
	check(cam.heading< -PI*.5,"steering")
	axis(JOY_AXIS_LEFT_X,0.)
	axis(JOY_AXIS_TRIGGER_RIGHT,0.)
	axis(JOY_AXIS_TRIGGER_LEFT,.8)
	steps(16)
	check(cam.speed<6.,"brake")
	axis(JOY_AXIS_TRIGGER_LEFT,0.)
	press(JOY_BUTTON_RIGHT_SHOULDER)
	steps(25)
	press(JOY_BUTTON_RIGHT_SHOULDER,false)
	check(cam.speed==0,"handbrake")
	tap(JOY_BUTTON_RIGHT_STICK)
	steps(1)
	check(cam.cockpit and not cam.vehicle.visible,"driver view")
	tap(JOY_BUTTON_Y)
	check(cam.mode=="Walk" and car.visible,"park and exit")
	axis(JOY_AXIS_LEFT_X,1.)
	cam.pad.connection(77,false)
	check(cam.pad.stick(0)==Vector2.ZERO and not cam.pad.active,"disconnect")
	cam.leave()
	var cinema=game.editor.world.objects.values().filter(func(o):return o.extra.get("venue")=="Cinema")
	if not cinema.is_empty():
		cam.interior(cinema.front())
		tap(JOY_BUTTON_Y)
		var screen=cam.room.get_node("MovieScreen")
		check(screen.player.is_playing(),"controller movie")
		tap(JOY_BUTTON_RIGHT_SHOULDER)
		check(not screen.player.is_playing(),"controller browse")
		cam.leave()
	cam.pad.options(game)
	await snap("controller")
	print("FAILURES ",errors)
	quit(errors)
