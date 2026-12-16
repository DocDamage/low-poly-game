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
	var world=m.editor.world
	var rope=cam.tether
	var start=cam.current
	var top=start+Vector3(0,12,0)
	rope.connect_at(cam,rope.mark(cam,top),false)
	for ii in 48:rope.step(cam,.016,Vector3.RIGHT,true)
	check(cam.current.y>start.y+1. and cam.current.x>start.x,"climb and swing")
	rope.release(cam)
	cam.current=start
	cam.parkour.reset(start)
	cam.interior(world.get_object("high_20"))
	cam.pitch=.91
	cam._move(.016)
	check(rope.cast(cam,24.)!=null,"indoor anchor")
	rope.key(cam,KEY_X)
	for ii in 8:
		cam._move(.016)
		rope.tick(cam,.016)
	check(rope.attached,"grapple")
	rope.release(cam)
	cam.pitch=-.04
	cam.heading=PI/2
	cam._move(.016)
	rope.tie(cam)
	cam.heading=-PI/2
	cam._move(.016)
	rope.tie(cam)
	check(rope.bindings.size()==1,"rope secured")
	rope.tick(cam,.016)
	rope.tie(cam)
	check(rope.bindings.is_empty(),"rope untied")
	cam.leave()
	cam.enter("Walk")
	phone.open("Nightlife")
	phone.open("Contractors")
	phone.open("Current")
	phone.close()
	cam.cycle=false
	for id in ["28","4","9","19","22","18","8","12","3","13","20","10","1","29","32","44","5","42","30","31","37","35","39","0"]:
		cam.interior(world.get_object("high_"+id))
		var w=cam.wings
		check(w!=null,"wing "+id)
		if not w:continue
		for door in w.doors:
			cam.current=cam.room.position+door[0]-Vector3.BACK*.88
			if door[1]=="Night":
				cam.hour=10
				cam.use_room()
				check(w.wing=="","closed")
				cam.hour=22
			cam.use_room()
			check(w.wing==door[1],"entered "+door[1])
			if w.wing=="Night":
				check(w.music.playing and w.dancers.size()>0,"dj")
				if id=="20":
					await shot("floor")
					for floor_index in 3:
						cam.current=cam.room.position+Vector3(9,32+w.deck*4,10)
						cam.use_room()
						check(w.deck==(floor_index+1)%3,"lift")
						if floor_index==0:
							cam.current=cam.room.position+Vector3(0,36,6.4)
							cam.pitch=-.47
							await shot("balcony")
				if id=="29":
					for x in [-6,11]:
						cam.current=cam.room.position+Vector3(x,32,0)
						cam.use_room()
						var g=w.game
						check(g!=null,"game")
						if g:
							g.shoot()
							if x<0:
								for ii in 360:
									if g.moving:g.physics(1./240.)
								check(g.balls[1].p!=Vector2(655,320) or g.balls[1].out,"break")
							else:check(g.score[0]==251,"bull")
							await shot(g.kind)
							var key=InputEventKey.new()
							key.keycode=KEY_Q
							key.pressed=true
							g._input(key)
							await process_frame
			if w.wing=="Store":
				cam.current=cam.room.position+Vector3(-2,32,4.4)
				cam.use_room()
				check(w.deck==1,"department")
			if w.wing=="Trade":
				cam.hour=21
				w.tick(.02)
				check(not w.clerk.body.visible,"shift ended")
				cam.hour=11
				cam.heading=-.45
				await shot("firm")
			if w.wing=="WC":await shot("wash")
			if w.wing!="":w.leave_wing()
		await process_frame
	print("Night failures ",errors)
	quit(errors)

func shot(id):
	for i in 5:
		current_scene.cinema._move(.016)
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/night-"+id+".png")
