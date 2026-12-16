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

	var sites=load("res://scripts/quad/sites.gd")

	cam.set_process(false)
	cam.cycle=false
	cam.paused=false
	var venues=cam.venues
	Outing.start(phone,"gardens",0,0)
	var sky=venues.sky
	var garden=venues.loaded.gardens.get_node("Wildlife").flocks[0]
	var crow=garden.birds[7]
	var identity=crow.get_instance_id()
	var home=garden.global_position
	print("Tree sites ",sky.trees.size()," roofs ",sky.roofs.size()," families ",sky.groups.size())
	check(sky.groups.size()>16,"Urban families outside marked sites")
	check(sky.trees.size()>10 and sky.roofs.size()>10,"Scan current level")
	Outing.start(phone,"coast",0,0)
	await process_frame
	check(not venues.loaded.has("gardens") and is_instance_valid(crow),"Bird survives habitat unloading")
	var marine=sky.stations[sites.ORIGIN.coast][0]
	var max_crow=0.
	var max_sea=0.
	var before=sky.clock
	for n in 200:
		sky.tick(cam,.4,true)
		max_crow=maxf(max_crow,crow.global_position.distance_to(home))
		max_sea=maxf(max_sea,marine.birds[0].position.length())
	check(max_crow>250.,"Crow range %.1f m"%max_crow)
	check(max_sea>250.,"Tern range %.1f m"%max_sea)
	var goal=marine.to_global(marine.trips[0].goal)
	check(sky.world.water.has_water_cell(Vector2(goal.x,goal.z)),"Marine bird seeks actual water")
	check(not crow.visible,"Far bird culled")
	cam.current=crow.global_position
	sky.tick(cam,.5,true)
	check(crow.visible and crow.get_instance_id()==identity,"Same crow visible away from home")
	var perch=home+garden.roost(7)
	var start=crow.global_position
	cam.hour=22.
	sky.tick(cam,.5,true)
	check(crow.global_position.distance_to(start)<12.,"Dusk return starts without teleport")
	for i in 680:
		garden.step(sky.clock+i*.25,.25,22.)
	check(crow.global_position.distance_to(perch)<.3,"Back at roost %.2f"%crow.global_position.distance_to(perch))
	Outing.start(phone,"gardens",0,0)
	check(venues.loaded.gardens.get_node("Wildlife").flocks[0]==garden,"Revisit the original family")
	var visited={}
	var diving=false
	for group in [garden,marine,sky.stations[sites.ORIGIN.jungle][0]]:
		for i in 1800:
			group.step(before+300.+i*.25,.25,12.)
			if group.sea and "Dive" in group.states:diving=true
			for j in group.birds.size():
				if group.birds[j].position.length()>95:visited[group.birds[j].species]=true
	check(diving,"Pursuit diving over mapped water")
	print("Ranging species ",visited.keys())
	check(visited.size()==16,"All wild species leave the immediate area")
	var parent_id=garden.attendant
	var next=ceil((before+750.)/144.)*144.
	garden.step(next-.25,.25,12.)
	garden.step(next,.25,12.)
	check(garden.attendant!=parent_id,"Nest care alternates between adults")
	for i in 150:garden.step(next+i*.25,.25,12.)
	check(garden.birds[parent_id].position.length()>60.,"Off-duty parent can forage away from nest")
	print("Flyway failures ",errors)
	quit(errors)
