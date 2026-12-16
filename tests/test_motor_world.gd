extends SceneTree
const Motor=preload("res://scripts/world/avalon_motor.gd")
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
	await m.hud.start_role("Citizen")
	for i in 8:await process_frame
	var cam=m.cinema
	var tested={}
	for o in m.editor.world.objects.values():
		if not Motor.matches(o) or not o.visible:continue
		var type=o.display_name.get_slice(" ",o.display_name.count(" "))
		if tested.has(type):continue
		tested[type]=true
		if not o.loaded:o._on_asset_ready(o.asset_id,root.get_node('AssetCache').load_now(o.asset_id))
		var parked=o.get_node_or_null("Model/AvalonMotor")
		check(parked!=null,"parked "+type)
		if not parked:continue
		var forward=-parked.global_basis.z.normalized()
		var paint=parked.enamel.albedo_color
		check(cam.drive_car(o),"borrow "+type)
		var model=cam.vehicle.get_node_or_null("AvalonMotor")
		check(model and model.enamel.albedo_color==paint,"paint preserved")
		check(forward.is_equal_approx(Basis(Vector3.UP,cam.heading)*Vector3.FORWARD),"same forward")
		model.animate(.75,.75,true,true)
		check(model.phase!=0 and model.hubs[0].rotation.y!=0 and model.stops.emission_energy_multiplier>2,"wheels and brake lights")
		cam.vehicle_action()
		check(o.visible and cam.mode=="Walk" and forward.is_equal_approx(-parked.global_basis.z.normalized()),"park and exit")
	check(tested.size()>0,"found cars")
	var phone=m.hud.phone
	phone.open("Garage")
	for button in phone.rows.get_children():
		if button is Button and "Test drive" in button.text:
			button.pressed.emit()
			break
	check(phone.visible and phone.page=="Fleet","Garage opens fleet")
	for button in phone.rows.get_children():
		if button is Button and "Interstate" in button.text:
			button.pressed.emit()
			break
	check(cam.mode=="Drive" and not phone.visible,"test drive from phone")
	for i in 5:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/testdrive.png")
	cam.vehicle_action()
	for style in Motor.BODIES:
		check(cam.test_drive(style),"test drive "+style)
		if cam.mode!="Drive":break
		check(cam.vehicle.get_node("AvalonMotor").body.name==style,"correct body")
		cam.vehicle_action()
	print("Cars failures ",errors)
	quit(errors)
