extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(ok,desc):
	if not ok:errors+=1
	print("PASS " if ok else "FAIL ",desc)

func run():
	for i in 14:await process_frame
	var m=current_scene
	await m.hud.start_role("Citizen")
	for i in 8:await process_frame
	var c=m.cinema
	var walk=m.life.pavement
	c.leave()
	c.enter("Walk")
	c.hour=12.
	c.cycle=false
	c.lighting()
	c.third_person=false
	c.descent=0.
	var observed={}
	for point in [Vector3(-1490,0,-6),Vector3(-2250,0,-1000),Vector3(210,0,-102),Vector3(50,0,-1000)]:
		c.current=point
		c.parkour.reset(point)
		c.heading=-PI*.5
		c.pitch=-.09
		walk.scan=0.
		walk.tick(.016,c,false)
		check(walk.groups.size()>=2,"pavement at "+str(point)+"   groups "+str(walk.groups.size()))
		var valid=true
		var moved=false
		var starts={}
		for g in walk.groups.values():
			starts[g.root]=g.actors[0].position
			observed[g.kind]=true
		for frame in 180:
			walk.tick(1./30.,c,false)
			if frame%15==0:
				for g in walk.groups.values():
					for actor in g.actors:
						if not walk.free_at(actor.global_position):valid=false
					if starts.has(g.root) and starts[g.root].distance_to(g.actors[0].position)>1.:moved=true
		check(valid and moved,"clear and moving")
		for i in 12:
			c._move(.016)
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/crowd-"+str(int(point.x))+".png")
	check(observed.size()==4,"variety "+str(observed))
	walk.tick(.016,c,true)
	check(walk.groups.size() and walk.groups.values().all(func(g):return g.actors[0].get_child_count()>=2),"rain shelters")
	c.hour=2.
	walk.tick(.016,c,false)
	check(walk.groups.size()<=7,"late night limit")
	c.leave()
	walk.tick(.016,c,false)
	check(not walk.visible,"editor")
	print("Pavement failures ",errors)
	quit(errors)
