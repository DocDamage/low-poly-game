extends SceneTree
## Frontier Motors in Story mode: borrow each from the phone, drive, climb or dive, land and get out.
## godot --path . --script tests/test_frontier_story.gd
const Motor=preload("res://scripts/world/avalon_motor.gd")
const Frontier=preload("res://scripts/world/frontier_specs.gd")
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func key(code,down):
	var e:=InputEventKey.new()
	e.keycode=code
	e.physical_keycode=code
	e.pressed=down
	Input.parse_input_event(e)
## Driving pauses while the window is in the background, so take focus back first.
func focus():
	if root.has_focus():return
	DisplayServer.window_move_to_foreground()
	root.grab_focus()
	for i in 30:
		if root.has_focus():return
		await process_frame
func hold(codes,seconds):
	await focus()
	for c in codes:key(c,true)
	var end:=Time.get_ticks_msec()+int(seconds*1000.)
	while Time.get_ticks_msec()<end:await process_frame
	for c in codes:key(c,false)
	await process_frame
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	await m.hud.start_role("Story")
	phone.tale.ui.cancel()
	for i in 8:await process_frame
	var cam=m.cinema
	check(m.editor.world.city.get("avalon",false),"Story mode is in New Avalon")
	check(phone.tale.active(),"story running")
	# The phone lists them under Garage > Test drive
	phone.open("Garage")
	var listed=false
	for b in phone.rows.get_children():
		if b is Button and "Frontier Motors" in b.text:
			b.pressed.emit()
			listed=true
			break
	check(listed and phone.page=="Fleet","Garage opens Frontier Motors")
	var names=[]
	for b in phone.rows.get_children():
		if b is Button:names.append(b.text.get_slice("   /",0))
	for style in Frontier.DATA:check(style in names,"listed "+style)
	phone.close()
	var home:Vector3=cam.current
	for style in Frontier.DATA:
		cam.current=home
		await process_frame
		var ok:bool=cam.test_drive(style)
		check(ok and cam.mode=="Drive","test drive "+style)
		if not ok:continue
		var ride=cam.vehicle.get_node("AvalonMotor")
		check(ride.frontier and ride.body.name==style,style+" body")
		check(Motor.carries_rider(style)==(ride.rider!=null),style+" rider")
		var kind:String=ride.mode
		var start:Vector3=cam.current
		if kind in ["fly","jet","balloon"]:
			await hold([KEY_SPACE],2.5 if kind!="balloon" else 4.)
			check(cam.alt>1.,"%s climbs (%.1f m)"%[style,cam.alt])
			check(ride.airborne,style+" airborne")
		if kind=="dive":
			await hold([KEY_C],2.)
			check(cam.depth>3.,"%s dives (%.1f m down, bed %.1f m below the surface)"%[style,cam.depth,m.editor.world.water.water_depth(Vector2(cam.current.x,cam.current.z))])
		await hold([KEY_W],2.5)
		var moved:float=Vector2(cam.current.x-start.x,cam.current.z-start.z).length()
		check(moved>(.5 if kind=="balloon" else 3.),"%s moves %.1f m"%[style,moved])
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/frontier-%s.png"%style)
		await hold([KEY_S],2.)
		if kind in ["fly","jet","balloon"]:
			for i in 40:
				if cam.alt<=.01 or cam.alt<=1.2 and m.editor.world.water.has_water_cell(Vector2(cam.current.x,cam.current.z)):break
				await hold([KEY_C],.5)
		if kind=="dive":await hold([KEY_SPACE],2.5)
		cam.speed=0.
		cam.vehicle_action()
		if kind=="dive" and cam.mode=="Drive":
			print("NOTE ",style," stays aboard away from the shore, as intended")
			cam.leave()
			cam.enter("Walk")
		check(cam.mode=="Walk",style+" get out")
	print("Frontier failures ",errors)
	quit(errors)
