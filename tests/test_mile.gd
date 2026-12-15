extends SceneTree
var out:String
var errors:=0

func _initialize():
	var args=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(ok:bool,what:String):
	if not ok:errors+=1
	print("PASS " if ok else "FAIL ",what)

func shot(key:String):
	for i in 10:await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out+"/"+key+".png")

func run():
	for i in 10:await process_frame
	var game=current_scene
	game.hud.set_simple(true)
	game.editor.open_world(ProjectSettings.globalize_path("res://build/Examples/WorldExhibition.world.json"))
	for i in 20:await process_frame
	game.toggle_play()
	var cam=game.cinema
	var sites:={}
	for o in game.editor.world.objects.values():
		if o.layer=="structure":sites[o.asset_id.get_file()]=o
	cam.interior(sites.Mile)
	var shops=cam.room.get_node("Shops")
	var channel
	for child in game.soundscape.get_children():
		if child is SubViewport:channel=child
	channel.check=0.
	channel.segment=1
	channel.advance()
	cam.pitch=.15
	cam._move(.01)
	await shot("walk")
	var wallet=game.life.trade.player()
	check(shops.counters.size()==6,"six stores")
	for shop in shops.counters:
		cam.current=cam.room.to_global(shop.pos-Vector3.RIGHT*signf(shop.pos.x)*1.5)
		check(cam.fitout.clear(cam.current) and cam.counter()==shop,shop.brand+" counter")
		var cash=wallet.cash
		cam.use_room()
		check(wallet.cash<cash and wallet.inventory.has(shops.Street.items(shop.kind,shop.brand)[0]),shop.brand+" purchase")
		if shop.brand=="McDoodles":
			cam.heading=PI*.5
			cam.pitch=.19
			cam._move(.01)
			await shot("burger")
			var event=InputEventKey.new()
			event.keycode=KEY_T
			event.pressed=true
			cam._input(event)
			check(cam.room_action.contains("chat"),"clerk conversation")
			wallet.inventory["Maple ring"]=1
			cam._input(event)
			check(cam.room_action.contains("give"),"clerk asks for a product")
			cam._input(event)
			check(wallet.inventory.get("Maple ring",-1)==0,"delivery completed")
	cam.current=cam.room.to_global(Vector3(0,0,22))
	cam.heading=PI*.5
	cam.pitch=.46
	cam._move(.01)
	channel.segment=0
	channel.advance()
	await shot("notice")
	channel.advance()
	await shot("advert")
	channel.advance()
	await create_timer(1.).timeout
	check(channel.player.is_playing() and not game.soundscape.music.stream_paused,"ambient movie")
	await shot("video")
	cam.leave()
	cam.enter("Walk")
	cam.current=sites.Pearl.position+Vector3(0,0,135)
	cam.pitch=.38
	cam.heading=0.
	cam._move(.01)
	channel.segment=1
	channel.advance()
	channel.check=0.
	await shot("pearl")
	check(channel.active,"exterior dome channel")
	cam.leave()
	cam.interior(sites.Empire)
	cam._move(.01)
	await shot("hall")
	cam.leave()
	print("FAILURES ",errors)
	quit(errors)

