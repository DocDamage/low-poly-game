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
	var Motor=load("res://scripts/world/avalon_motor.gd")
	var w=m.editor.world
	var lots=[]
	for o in w.objects.values():
		if o.layer!="vehicle":continue
		if Motor.matches(o):lots.append(o)
	check(lots.size()>0 and lots.all(func(o):return o.has_node("Model/AvalonMotor") and o.loaded),"Parked fleet %d"%lots.size())
	check(lots.any(func(o):return "Box Truck" in o.display_name and Motor.lot_style(o) in ["Parcel","Frost"]),"Commercial fleet")
	check(m.life.cars.size()>0 and m.life.cars.all(func(a):return a.node.get_script()==Motor),"Moving fleet %d"%m.life.cars.size())
	for role in ["car","truck","bus","van","garbage"]:
		var n=m.life._model(role,5.)
		check(n.get_script()==Motor,role)
		n.free()
	if not lots.is_empty():
		var car=lots.front()
		var body=car.get_node("Model/AvalonMotor")
		check(cam.drive_car(car),"Enter parked car")
		var driving=cam.vehicle.get_node("AvalonMotor")
		check(body.body.name==driving.body.name and body.enamel.albedo_color==driving.enamel.albedo_color,"Body and paint preserved")
		cam.leave()
	quit(errors)
