extends "res://tests/test_controller.gd"
func run():
	for i in 10:await process_frame
	var game=current_scene
	cam=game.cinema
	game.hud.set_simple(true)
	game.editor.open_world(ProjectSettings.globalize_path("res://build/Examples/PierDistrict.world.json"))
	for i in 30:await process_frame
	game.toggle_play()
	tap(JOY_BUTTON_START)
	steps(2)
	tap(JOY_BUTTON_LEFT_SHOULDER)
	steps(2)
	var trail=cam.trail
	await snap("pasture")
	for i in 5:
		tap(JOY_BUTTON_Y)
		var dog=trail.herd[trail.friend_id]
		dog.body.position=cam.current+Vector3(1.45,0,-2.1)
		steps(2)
		tap(JOY_BUTTON_B)
		check(dog.task=="Sit",dog.kind+" sit")
	tap(JOY_BUTTON_Y)
	cam.current=trail.banks[3]-Vector3.RIGHT*1.5
	cam.heading=-PI/2
	cam.pitch=-.27
	steps(2)
	await fish("shore")
	cam.leave()
	check(game.life.vessels.size()>0,"boats")
	if game.life.vessels.size()>0:
		cam.enter("Follow")
		cam.following=game.life.vessels[0]
		cam.onboard=true
		steps(2)
		await fish("boat")
		cam.leave()
	var port=game.ops.first("Port")
	if port:
		for title in ["Breakwater tug","Freight barge","Island ferry"]:
			cam.enter("Follow")
			cam.following=port.actors[title]
			cam.following.node.show()
			cam.onboard=true
			steps(2)
			await fish(title.split(" ")[1])
			cam.leave()
	for kind in ["Homes","Office"]:
		for obj in game.editor.world.objects.values():
			if obj.layer=="structure" and game.management.venue(obj)==kind:
				cam.interior(obj)
				cam.current=cam.room.position+Vector3(-2.88 if kind=="Homes" else 0.,0,4.1)
				cam.heading=0
				cam.pitch=-.64
				steps(1)
				await snap(kind)
				cam.leave()
				break
	print("FAILURES ",errors)
	quit(errors)

func fish(label:String):
	tap(JOY_BUTTON_DPAD_RIGHT)
	var f=cam.angling
	check(f and f.bite>=0,label+" cast")
	if not f or f.bite<0:return
	if label=="boat":
		var start:Vector3=f.target
		current_scene.life._animate(.16)
		steps(1)
		check(f.target.distance_to(start)>.01,"float follows moving boat")
	steps(63)
	check(f.water.has_water_cell(Vector2(f.target.x,f.target.z)),label+" water")
	await snap(label)
	f.bite=.01
	steps(1)
	for j in f.species+2:tap(JOY_BUTTON_DPAD_RIGHT)
	check(f.landing>0 and current_scene.life.trade.player().inventory.has(f.FISH[f.species]),label+" catch")
	steps(80)
	check(not f.active(),label+" finished")
