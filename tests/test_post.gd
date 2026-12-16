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
	var H=preload("res://scripts/leisure/heron.gd")
	var world=m.editor.world
	for i in H.BOATS.size():
		var b=H.berth(i)
		var shallow=999.
		for z in 75:
			for x in [-2,0,2]:
				var p=b+Vector2(x,z)
				shallow=minf(shallow,world.water.water_depth(p))
		print("depth ",i," ",shallow)
		check(shallow>.3,"berth clearance")
	cam.current=Vector3(1400,.116,926)
	for i in 4:await process_frame
	var c=m.editor.rig.camera
	cam.set_process(false)
	var overview=c
	var previous=c.global_transform
	overview.make_current()
	for pos in [H.PORT,H.BASE]:
		cam.current=Vector3(pos.x,0,pos.y)
		cam.posts.update_posts(cam,cam.current,"")
		if phone.tale.stage:phone.tale.stage.county.tick(.016)
		var view=cam.current+(Vector3(52,46,86) if pos==H.PORT else Vector3(86,36,127))
		var point=cam.current+(Vector3.ZERO if pos==H.PORT else Vector3(83,1,40))
		for j in 16:
			await process_frame
			overview.global_position=view
			overview.look_at(point)
			cam.paused=true
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://build/"+("post" if pos==H.PORT else "fort")+".png")
	overview.global_transform=previous
	cam.paused=false
	cam.set_process(true)
	c.make_current()
	for key in ["Jet","Skua","Arrow","Shrike"]:
		var id=phone.Rentals.MODELS[key][0]
		phone.open("Rentals")
		phone.rent(id,key,id!="fly")
		var session=phone.tale.ui.session
		var scene=session.scene
		cam.fleet_tick(.016)
		if H.military(key):
			check(cam.arcade_pulse!=null and cam.arcade_pulse.active_model==key,"arcade active")
		if id=="fly":
			scene.toggle_acro=true
			scene.step(1.74,Vector2.RIGHT,false,false,false)
			check(scene.aerobatics and scene.body.basis.y.y>.98 and not scene.done,"full roll")
			scene.step(3.255,Vector2.UP,false,false,false)
			check(scene.body.basis.y.y>.98 and not scene.done,"loop")
		else:
			var ski=scene.sport
			for i in 590:
				scene.step(.016,Vector2.UP,false,true,ski.air>0 and not ski.spinning)
				if ski.landings>0:break
			check(ski.tricks==1 and ski.landings==1,key+" jump + flip")
		session.leave_round()
		await process_frame
	cam.current=Vector3(0,0,0)
	check(cam.test_drive("Marten"),"ground fleet")
	cam.fleet_tick(.016)
	var pulse=cam.arcade_pulse
	check(pulse and pulse.active_model=="Marten","ground pulse")
	pulse.tick(.02,"Marten",cam.vehicle,1.33,false,true)
	check(not pulse.shots.is_empty(),"pulse launched")
	pulse.hurt()
	check(pulse.integrity==80,"vehicle shield")
	var site_count=get_nodes_in_group("breakable_sites").size()
	var tested=false
	for obj in world.objects.values():
		if obj.layer!="structure" or not obj.visible or not obj.loaded or obj.size.y<4:continue
		pulse.hit(obj,obj.position+Vector3.UP,4)
		var debris=pulse.get_child(-1)
		check(not obj.visible and debris.pieces>0,"building fragments")
		pulse.end_round()
		var job=pulse.jobs.back()
		check(!obj.visible,"damage persists after exit")
		job.step(60.,job.bounds.get_center())
		check(not job.site,"no instant rebuild")
		job.step(31.,Vector3.ONE*8000.)
		if job.transit:
			check(job.route.size()>1,"crew route")
			job.step(3600.,Vector3.ONE*8000.)
		for phase in 6:
			job.step(6. if phase==1 else 15.99,job.bounds.end+Vector3.ONE*9.)
			if phase==1:
				cam.set_process(false)
				cam.paused=true
				for frame in 6:
					await process_frame
					c.global_position=job.staging.to_global(Vector3(3.5,3.1,5.92))
					c.look_at(job.staging.to_global(Vector3(0,1,0)))
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png("res://build/crew-site.png")
				cam.paused=false
				cam.set_process(true)
				job.step(9.99,job.bounds.end+Vector3.ONE*9.)
			check(job.crew.size()==3,"crew on site")
		job.step(.2,Vector3.ONE*8000.)
		pulse.jobs.erase(job)
		check(obj.visible,"restored original")
		check(world.city.contractors.size()>=12,"contractor accounts")
		tested=true
		break
	check(tested,"building found")
	for building in get_nodes_in_group("breakable_sites"):
		if building.uid=="WestwatchBuilding2":
			pulse.hit(building,building.world_aabb().get_center(),4)
			check(not building.visible and pulse.get_child(-1).pieces>0,"naval tower fragments")
			pulse.end_round()
			var dock=pulse.jobs.back()
			check(!building.visible,"damage persists after exit")
			dock.step(60.,dock.bounds.get_center())
			check(not dock.site,"no instant rebuild")
			dock.step(31.,Vector3.ONE*8000.)
			if dock.transit:
				check(dock.route.size()>1,"crew route")
				dock.step(3600.,Vector3.ONE*8000.)
			for phase in 6:
				dock.step(15.99,dock.bounds.end+Vector3.ONE*9.)
				check(dock.crew.size()==3,"crew on site")
			dock.step(.2,Vector3.ONE*8000.)
			pulse.jobs.erase(dock)
			check(building.visible,"tower restored")
	check(site_count>=12,"post and base structures")
	print("Post failures ",errors)
	quit(errors)
