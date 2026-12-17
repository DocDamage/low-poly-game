extends SceneTree
var failures:=0
func check(ok:bool,label:String)->void:
	if not ok:failures+=1;push_error(label)
	else:print("PASS ",label)
func _initialize()->void:call_deferred("run")
func fixture(parent:Node3D,at:Vector3,size:Vector3)->void:
	var b:=StaticBody3D.new();b.position=at
	var shape:=CollisionShape3D.new();var box:=BoxShape3D.new()
	box.size=size;shape.shape=box;b.add_child(shape);parent.add_child(b)
func run()->void:
	var demo:Node=load("res://demo.tscn").instantiate();root.add_child(demo)
	await process_frame
	for prefix in ["TH","CT","EN"]:
		demo.load_destination(prefix)
		await process_frame
		await physics_frame
		check(demo.story.markers.size()>=4,prefix+" story markers")
		check(is_instance_valid(demo.story.quest_item),prefix+" modelled objective prop")
		check(demo.navigation.rangers.size()>=2,prefix+" NPCs installed")
		var nav:Node=demo.navigation
		var route:Dictionary=nav.rangers[0]
		check(route.path.size()>1,prefix+" A* route")
		if prefix=="EN":
			nav.set_blocked(0,1,true)
			check(nav.graph.get_point_path(0,1).size()>2,"NPC graph reroutes around closed edge")
			nav.set_blocked(0,1,false)
		var start:Vector3=route.body.position
		var initial:Array[Vector3]=[]
		for actor in demo.wildlife.actors:initial.append(actor.position)
		for i in range(35):await physics_frame
		check(start.distance_to(route.body.position)>.05,prefix+" NPC traverses physics route")
		if prefix!="CT":
			check(demo.wildlife.actors.size()>=5,prefix+" wildlife spawned")
			var moved:=0
			for i in range(initial.size()):
				if initial[i].distance_to(demo.wildlife.actors[i].position)>.03:moved+=1
			check(moved>0,prefix+" wildlife moves")
		var story:Node=demo.story
		var old:int=story.progress
		story.interact(Vector3(999,999,999))
		check(story.progress==old,prefix+" interaction proximity gate")
		for index in range(story.markers.size()):
			if story.progress>=story.markers.size():break
			if prefix=="EN" and story.progress==4:
				check(not demo.climate.profiles[7].operational,"Genesis mission triggers climate fault")
				var before:Vector2=demo.climate.profiles[7].value
				demo.climate._physics_process(8.0)
				check(before.distance_to(demo.climate.profiles[7].value)>1,"Fault drifts climate")
				var console:Vector3=demo.climate.center(7)+Vector3(6,0,19)
				demo.climate.toggle_near(console)
				check(demo.climate.profiles[7].operational,"Console restores climate")
				demo.climate._physics_process(15.0)
			story.interact(story.markers[story.progress].global_position)
		check(story.progress==story.markers.size(),prefix+" objective chain completed")
		check(story.evidence.size()==story.markers.size(),prefix+" evidence inventory")
	# Isolated physical fixture for vault and crouch tests.
	demo.load_destination("TH");await process_frame
	var p:CharacterBody3D=demo.player
	fixture(demo.world,Vector3(502,-.5,0),Vector3(18,1,18))
	fixture(demo.world,Vector3(502,.4,-1.05),Vector3(1.6,.8,1.0))
	p.global_position=Vector3(502,.03,0);p.rotation=Vector3.ZERO;p.velocity=Vector3.ZERO
	for i in range(10):await physics_frame
	var park:Node=p.parkour
	park.set_crouch(true);check(park.crouched,"Crouch capsule")
	park.set_crouch(false);check(not park.crouched,"Stand clearance")
	var can:bool=park.try_mantle(Vector3.FORWARD)
	check(can,"Vault detects obstacle and safe top")
	for i in range(48):await physics_frame
	check(p.global_position.y>.55 and p.global_position.z<-.6,"Vault physically clears obstacle")
	fixture(demo.world,Vector3(520,1,-1),Vector3(2,7,1))
	p.global_position=Vector3(520,1,0);p.velocity=Vector3.ZERO
	await physics_frame
	var stamina:float=park.stamina
	park.jump_latched=false
	check(park.update(.1,Vector3.FORWARD,Vector3.FORWARD,true,false,false) and park.mode=="climb","Climb detects tall vertical wall")
	check(park.stamina<stamina and p.velocity.y>0,"Climb consumes stamina and generates upward motion")
	fixture(demo.world,Vector3(532.65,2,0),Vector3(.4,8,8))
	p.global_position=Vector3(532,2,0);p.velocity=Vector3.ZERO
	await physics_frame
	park.jump_latched=false;park.stamina=100
	check(park.update(.1,Vector3.FORWARD,Vector3.FORWARD,false,true,false) and park.mode=="wallrun","Airborne sprint detects side wall")
	print("EXTENDED_TEST failures=",failures)
	quit(1 if failures else 0)
