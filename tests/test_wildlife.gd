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
	var atlas=m.hud.atlas
	atlas.open()
	atlas.action("filter/Leisure")
	atlas.close()

	var Animal=load("res://scripts/quad/wildlife/animal.gd")
	cam.cycle=false
	cam.hour=12.
	cam.lighting()
	cam.set_process(false)
	m.editor.rig.set_process(false)
	var visitor=m.editor.rig.camera
	m.hud.hide()
	if not cam.venues:
		cam.venues=load("res://scripts/quad/districts.gd").new()
		cam.add_child(cam.venues)
	visitor.far=1600
	visitor.make_current()
	var stops=atlas.art.spots.filter(func(r):return r.title.begins_with("Zoo ·"))
	check(stops.size()==30,"30 zoo map entries")
	for id in sites.WILD:
		Outing.start(phone,id,0,0)
		await process_frame
		var place=cam.venues.loaded[id].get_node("Wildlife")
		check(place.get_world_3d()==cam.get_world_3d(),"City world "+id)
		match id:
			"jungle":
				check(place.residents.size()>75,"Jungle population")
				await snap(visitor,place,Vector3(2,3,304),Vector3(0,3,281),"trail")
				await snap(visitor,place,Vector3(128,101,356),Vector3(-51,0,140),"forest")
			"zoo":
				check(place.pens.size()==30 and place.residents.size()==60,"Resident pairs")
				check(Animal.rigs.size()==61,"Blender rigs (44 wildlife + 9 Overdue Island dinosaurs + 8 Little Elsewhere residents)")
				check(atlas.gps.plot(stops[0]),"Route to keeper station")
				await snap(visitor,place,Vector3(142,111,157),Vector3.ZERO,"zoo")
				for i in place.pens.size():
					var pen=place.pens[i]
					cam.current=place.to_global(pen[0])
					place.tick(cam,.01)
					check(place.focus==i and place.use() and pen[2].visible,"Call "+pen[1][0].species)
					for creature in pen[1]:
						for step in 170:
							if creature.bird:creature.approach(creature.target,.1,6.)
							else:creature.roam(step*.1,.1,12.,6.,Vector3.ZERO)
						check(creature.position.distance_to(creature.target)<.1,"Reach trough "+creature.species)
					if i in [0,1,2,4,5]:
						var pos=pen[0]
						await snap(visitor,place,pos+Vector3(4,2.8,-3.35),pos+Vector3(0,1.38,-6.65),pen[1][0].species)
				check(place.use() and place.sightings.size()>0,"Save observation")
				cam.cycle=true
				cam.hour+=.6
				place.tick(cam,.1)
				check(place.feeding.is_empty(),"Keeper cooldown")
				cam.cycle=false
			"reserve":
				check(place.residents.size()>60 and sites.protected_area(sites.ORIGIN.reserve),"Protected free range")
				var a=place.residents[0]
				cam.current=place.to_global(a.position+Vector3(0,0,12))
				place.tick(cam,.05)
				var start=a.position
				var behaviors={}
				for j in 540:
					a.roam(j*.1,.1,12.,42.,Vector3.ZERO)
					behaviors[a.task]=true
				check("walk" in behaviors and "rest" in behaviors and "graze" in behaviors,"Daytime routine")
				var tiger=place.residents[6]
				tiger.roam(0.,.1,12.,42.,Vector3.ZERO)
				check(tiger.species=="Tiger" and tiger.task=="rest","Daytime tiger rest")
				tiger.roam(0.,.1,23.,42.,Vector3.ZERO)
				check(tiger.task=="walk","Night patrol")
				check(start.distance_to(a.position)>1,"Herd moves")
				await snap(visitor,place,a.position+Vector3(5,3,6),a.position+Vector3.UP,"reserve")
			"gardens":
				var flock=place.flocks[0]
				start_cycle(flock)
				var seen={}
				for j in 1440:
					flock.step(j*.1,.1,11.)
					for state in flock.states:seen[state]=true
					if j==700:await snap(visitor,place,Vector3(5,3.36,4),Vector3(4,3.02,3),"nest")
				for state in ["Build","Feed chicks","Perch","Fly","Feeder","Forage"]:check(seen.has(state),state)
				print("deliveries ", flock.deliveries," twigs ",flock.construction)
				check(flock.deliveries>0 and flock.construction==4,"Completed nest and fed chicks")
				place.tick(cam,.05)
				check(place.use() and flock.refill_until>place.clock,"Refill")
				await snap(visitor,place,Vector3(3,3,9),Vector3(1,2.1,3),"garden")
			"coast":
				var flock=place.flocks[0]
				start_cycle(flock)
				for j in 133:flock.step(j*.1,.1,13.)
				check("Fly" in flock.states and "Fish" in flock.states,"Flight and fishing")
				await snap(visitor,place,Vector3(10,5,-10),Vector3(0,4,21),"coast")
	print("Wildlife failures ",errors)
	quit(errors)

func snap(view,place,eye,target,key):
	current_scene.cinema.venues.prompt.hide()
	view.global_position=place.to_global(eye)
	view.look_at(place.to_global(target))
	view.make_current()
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/wild-"+key+".png")


# These scripted cycles start at t=0. Persistent families may already have
# scheduled departures on the live city clock before the test takes control.
func start_cycle(flock):
	flock.age=-1.
	flock.construction=0
	flock.deliveries=0
	flock.attendant=0
	for trip in flock.trips:
		trip.active=false
		trip.depart=-1.
		trip.count=0
