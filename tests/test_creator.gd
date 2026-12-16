extends SceneTree
var errors=0
var role="Citizen"
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(ok,desc):
	if not ok:errors+=1
	print("PASS " if ok else "FAIL ",desc)

func frames(n=6):
	for i in n:await process_frame

func shot(title):
	await frames()
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/creator-"+role+"-"+title+".png")

func run():
	await frames(14)
	if "--story-test" in OS.get_cmdline_user_args():role="Story"
	var game=current_scene
	var c=game.hud.creator
	var phone=game.hud.phone
	await game.hud.start_role(role)
	if role=="Story":phone.tale.ui.cancel()
	await frames()
	var p=game.life.trade.player()
	var original=c.Resident.appearance(p)
	phone.open()
	phone.open("Creator")
	await frames()
	check(c.visible and paused and c.model.style==8 and c.model.long_beard,"phone and hero")
	await shot("front")
	c.tabs.get_child(1).pressed.emit()
	c.rotate_model(.87)
	c.closeup=true
	c.set_view()
	await shot("hair")
	c.randomize_look()
	c.finish(false)
	check(not paused and c.Resident.appearance(p)==original and phone.visible,"cancel draft")
	phone.open("Creator")
	for tab in c.TABS.size():
		c.select_tab(tab)
		await frames(2)
	c.reset()
	c.edit("style",6)
	c.edit("outfit",3)
	c.edit("Knit","17645e")
	c.edit("Skin","da9569")
	c.edit("Iris","75564b")
	c.edit("build_scale",.93)
	c.edit("head_scale",1.21)
	c.set_beard(1)
	c.edit("Specs",2)
	c.edit("Jaw",2)
	c.edit("Bag",2)
	c.edit("Mark",1)
	c.edit("Ear",4)
	c.edit("Shoe",2)
	c.edit("Neck",4)
	c.edit("Hat",5)
	c.store_look(0)
	c.randomize_look()
	c.undo()
	check(c.draft==c.saved[0],"undo and look slot")
	c.select_tab(4)
	c.name_field.text="Rowan"
	await shot("alternate")
	c.finish(true)
	phone.close()
	await frames()
	check(p.name=="Rowan" and p.style==6 and p.outfit==3 and p.glasses and p.beard and not p.long_beard,"apply")
	var cam=game.cinema
	if cam.avatar:check(cam.avatar.style==6 and cam.avatar.glasses,"live avatar")
	if role=="Story":check(phone.tale.state().appearance.style==6,"story portrait")
	var path="user://test_creator_"+role+".world.json"
	check(load("res://scripts/world/world_io.gd").save(path,game.editor.world,game.editor.rig)==OK,"save")
	cam.leave()
	game.editor.open_world(path)
	game.life.rebuild()
	await game.hud.start_role(role)
	await frames()
	phone.open()
	phone.open("Creator")
	check(c.draft.Jaw==2 and c.draft.Shoe==2 and c.saved[0].Ear==4,"parts persisted")
	check(c.model.style==6 and c.model.outfit==3 and c.model.glasses and c.model.iris.to_html(false)=="75564b","reload")
	c.reset()
	c.finish(true)
	phone.close()
	cam.leave()
	game.editor.rig.target=Vector3(0,0,-1000)
	cam.enter("Walk")
	cam.third_person=true
	cam.descent=0.
	cam.heading=0.
	for i in 12:
		cam._move(1./60.)
		await process_frame
	await shot("street")
	print("Creator failures ",errors)
	quit(errors)
