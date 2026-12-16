extends SceneTree
## Full game check for the generated New Avalon map, the traffic loop and
## input routing. Use the isolated test_street_encounters for behavior tests.
var failed := 0

func check(ok:bool, label:String) -> void:
	print("PASS " if ok else "FAIL ",label)
	if not ok:failed += 1

func _initialize() -> void:
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func run() -> void:
	for i in 12:await process_frame
	var main = current_scene
	main.hud.set_simple(true)
	await main.hud.start_role("Citizen")
	for i in 25:await process_frame
	var city:Dictionary = main.editor.world.city
	var street = main.encounters
	var life = main.life
	var cam = main.cinema
	main.hud.phone.tale.outside(Vector3.ZERO)
	for i in 3:await process_frame
	street.rng.seed = 111
	street.set_process(false)
	check(not street._blocked() and street._outside(),"Street encounters enabled")
	var sites := {}
	var shoulders := {}
	for district in city.district_centers:
		var xy = city.district_centers[district]
		var id:int = life.graph.get_closest_point(Vector3(xy[0],0.,xy[1]))
		cam.current = life.graph.get_point_position(id)
		for direction in 12:
			cam.heading = direction * PI / 6.
			var site:Dictionary = street._pavement()
			if site:
				sites[district] = true
				if street._shoulder_clear(site):shoulders[district] = true
	check(sites.size() == city.district_centers.size(),"Pavement near every district center")
	check(shoulders.size() > 1,"Delivery van has room to move in multiple districts")
	cam.current = Vector3(-1470.,0.,-10.)
	cam.heading = 0.
	street._process(4.)
	check(street.meeting != null,"Meeting near Fairhaven")
	if street.meeting:
		var scene = street.meeting
		street._process(4.)
		cam.current = scene.bodies[0].global_position + Vector3.RIGHT
		street._process(.1)
		check(street.can_interact() and street.caption.visible and "[T]" in street.caption.text,"Action prompt near speaker")
		check(cam.pad.binding(cam,JOY_BUTTON_DPAD_LEFT) == KEY_T,"Controller prioritizes talk over album")
		var press := InputEventKey.new()
		press.pressed = true
		press.keycode = KEY_T
		cam.play_input(press)
		check(scene.helped and not street.can_interact(),"Keyboard intervention")
		cam.current = Vector3(300.,0.,80.)
		street._process(.2)
		check(not street.meeting,"Fast travel clears the scene")
	var walkers:Array = life.routing.values().filter(func(a):return street._eligible(a))
	check(not walkers.is_empty(),"Morning commuters on foot")
	if walkers:
		cam.current = walkers[0].node.position + Vector3.RIGHT
		street._process(.2)
		var joy := InputEventJoypadButton.new()
		joy.button_index = JOY_BUTTON_DPAD_LEFT
		joy.device = 77
		joy.pressed = true
		cam._input(joy)
		var walker:Dictionary = street.chatting
		check(not walker.is_empty(),"D-pad greets a commuter")
		if walker:
			var last:Vector3 = walker.node.position
			life._advance(walker,.1)
			check(walker.node.position == last,"Commuter pauses")
			street._process(4.)
			check(not walker.has("street_chat"),"Commuter resumes route")
	print("New Avalon encounter failures ",failed)
	quit(failed)
