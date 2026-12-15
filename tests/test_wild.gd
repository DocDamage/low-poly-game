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
	tap(JOY_BUTTON_DPAD_UP)
	steps(2)
	var trail=cam.trail
	check(trail.herd.size()>=27 and trail.banks.size()>0,"river habitat")
	await snap("river")
	check(not trail.subject().is_empty(),"photo subject")
	tap(JOY_BUTTON_DPAD_DOWN)
	check(not trail.photos.is_empty(),"capture")
	trail.photos=[]
	trail.read_album()
	check(trail.photos[0].label.contains("Bramble") and FileAccess.file_exists("user://"+trail.photos[0].file),"album persisted")
	tap(JOY_BUTTON_RIGHT_STICK)
	steps(2)
	await snap("photographer")
	tap(JOY_BUTTON_RIGHT_STICK)
	steps(2)
	tap(JOY_BUTTON_DPAD_LEFT)
	await snap("album")
	tap(JOY_BUTTON_B)
	tap(JOY_BUTTON_RIGHT_SHOULDER)
	steps(30)
	await snap("comet")
	tap(JOY_BUTTON_DPAD_DOWN)
	check(trail.herd[0].delay>0,"comet encounter")
	tap(JOY_BUTTON_RIGHT_SHOULDER)
	trail.herd[1].body.position=trail.ground(trail.ORIGIN+Vector3(0,0,-7))
	trail.herd[1].task="watching"
	trail.herd[1].speed=0
	trail.herd[1].timer=6
	cam.crouch=true
	steps(42)
	await snap("nova")
	tap(JOY_BUTTON_DPAD_DOWN)
	check(trail.herd[1].delay>0,"nova encounter")
	var predator=trail.herd[11]
	predator.hunger=.95
	trail.herd[3].body.position=predator.body.position+Vector3.RIGHT
	trail.decide(predator,.2)
	check(trail.herd[3].delay>0 and predator.task=="pouncing","predation")
	var thirsty=trail.herd[5]
	thirsty.body.position=trail.banks[0]
	thirsty.timer=0.
	thirsty.thirst=.98
	thirsty.speed=0.
	trail.decide(thirsty,.2)
	trail.decide(thirsty,.2)
	check(thirsty.task=="drinking","river drinking")
	var squirrel=trail.herd[7]
	squirrel.body.position=cam.current+Vector3.RIGHT*.75
	trail.decide(squirrel,.18)
	check(squirrel.task=="fleeing","player reaction")
	squirrel.body.position=squirrel.goal
	trail.decide(squirrel,.18)
	check(squirrel.task=="hiding","take cover")
	cam.current=trail.banks[3]-Vector3.RIGHT*7
	cam.heading=-PI/2
	cam.pitch=-.15
	steps(1)
	await snap("lake")
	tap(JOY_BUTTON_DPAD_UP)
	check(trail.gear==null and trail.away.is_empty(),"leave trail")
	cam.leave()
	for id in ["pier_luna","pier_mesa"]:
		var site=game.editor.world.get_object(id)
		cam.interior(site)
		cam.current=cam.room.position+Vector3(0,0,1.42)
		steps(1)
		await snap(id)
		cam.current=cam.room.position+Vector3(0,0,-1.2)
		cam.use_room()
		check(game.life.trade.player().inventory.has("Moon Mint" if id=="pier_luna" else "Canyon Gold"),id)
		cam.leave()
	print("FAILURES ",errors)
	quit(errors)
