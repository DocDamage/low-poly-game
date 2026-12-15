extends "res://tests/test_controller.gd"

func stand(x,z,yaw,tilt):
	cam.current=cam.room.to_global(Vector3(x,0,z))
	cam.pitch=-tilt
	cam.heading=yaw
	steps(1)
	check(cam.fitout.clear(cam.current),"clear standing point")

func run():
	for i in 10:await process_frame
	var game=current_scene
	cam=game.cinema
	game.hud.set_simple(true)
	game.editor.open_world(ProjectSettings.globalize_path("res://build/Examples/PierDistrict.world.json"))
	for i in 30:await process_frame
	game.toggle_play()
	var places:={}
	for obj in game.editor.world.objects.values():
		if obj.layer=="structure":places[game.management.venue(obj)]=obj
	var wallet=game.life.trade.player()
	var start=wallet.cash
	cam.interior(places.Farm)
	var garden=cam.room.get_node("Harvest")
	var before=garden.stock.produce
	for i in 3:
		stand(-1.08,2.68-i*2.1,PI/2,.29)
		tap(JOY_BUTTON_DPAD_RIGHT)
		check(garden.plots[i].get("seed")==i,"plant "+str(i))
		tap(JOY_BUTTON_DPAD_RIGHT)
		check(garden.plots[i].has("left"),"water "+str(i))
		tap(JOY_BUTTON_DPAD_UP)
	cam.leave()
	cam.interior(places.Farm)
	garden=cam.room.get_node("Harvest")
	check(garden.plots[2].has("left"),"garden restored")
	garden.tick(cam,17.)
	stand(-.36,3.77,.88,.32)
	await snap("beds")
	for i in 3:
		stand(-1.1,2.68-i*2.1,PI/2,.28)
		tap(JOY_BUTTON_DPAD_RIGHT)
	check(garden.stock.produce==before+15 and wallet.cash==start+30,"harvest stock and pay")
	cam.leave()
	cam.interior(places.Fishery)
	var pool=cam.room.get_node("Harvest")
	before=pool.stock.fish
	stand(0.,-1.36,0.,.38)
	tap(JOY_BUTTON_DPAD_RIGHT)
	check(pool.get_parent().get_children().any(func(n):return n is MeshInstance3D and n.mesh.resource_path.ends_with("/AnglerPool.res") and n.get_surface_override_material(1)!=null),"translucent water")
	check(pool.bite>0,"cast")
	pool.tick(cam,5.)
	pool.tick(cam,3.)
	check(pool.bite<0 and pool.stock.fish==before,"missed bite")
	tap(JOY_BUTTON_DPAD_RIGHT)
	pool.tick(cam,.86)
	steps(1)
	await snap("pool")
	tap(JOY_BUTTON_RIGHT_STICK)
	steps(1)
	await snap("fishing")
	check(cam.avatar.visible and cam.avatar.arms[1].rotation.x>.5,"fishing pose")
	tap(JOY_BUTTON_RIGHT_STICK)
	pool.tick(cam,5.)
	var portions=pool.species+1
	for i in portions+1:tap(JOY_BUTTON_DPAD_RIGHT)
	pool.tick(cam,.55)
	steps(1)
	check(pool.school[pool.species].position.y>1.6,"landing animation")
	await snap("landing")
	check(pool.stock.fish==before+portions and wallet.cash==start+30+4*portions,"land and pay")
	cam.leave()
	cam.interior(places.Dispensary)
	stand(0.,2.12,0.,.05)
	await snap("shop")
	stand(1.97,1.28,-1.17,.26)
	await snap("merch")
	cam.leave()
	print("FAILURES ",errors)
	quit(errors)
