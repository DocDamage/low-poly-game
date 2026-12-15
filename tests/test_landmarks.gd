extends SceneTree

var errors:=0
var out:String
func _initialize():
	var args:=OS.get_cmdline_user_args()
	out=args[args.find("--out")+1].replace("\\","/")
	if not OS.get_user_data_dir().replace("\\","/").begins_with(out+"/user/"):
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(110).timeout.connect(func():quit(2))

func check(ok:bool,caption:String):
	print("PASS " if ok else "FAIL ",caption)
	if not ok:errors+=1

func snap(key:String):
	if DisplayServer.get_name()=="headless":return
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	var shot:=root.get_texture().get_image()
	shot.resize(960,504)
	shot.save_png(out+"/"+key+".png")

func run():
	for i in 10:await process_frame
	var game=current_scene
	var hud=game.hud
	var ed=game.editor
	var city=game.management
	var tour=load("res://scripts/world/landmarks.gd")
	var cam=game.cinema
	hud.set_simple(true)
	ed.world.set_world_size(Vector2(8500,8500))
	var total:=0
	for group in ["Wonders","City landmarks","Power","Data & Tech","Medical"]:
		hud.build.hide()
		hud.show_menu(true,group)
		check(hud.thumbs.size()=={"Power":10,"Data & Tech":10,"Medical":4,"City landmarks":30}.get(group,24),"All cards "+group)
		await snap(group)
		for id in hud.thumbs:
			var card:Button=hud.thumbs[id]
			card.pressed.emit()
			if not ed.placement.active:continue
			var t:=Transform3D(Basis.IDENTITY,Vector3((total%6-2.5)*375,0,(total/6-6.0)*640))
			ed.placement.last={"ok":true,"transform":t}
			var uid:String=ed.place_from_preview()
			if uid!="":total+=1
	check(total==78,"All models stamp through the normal builder")
	for i in 8:await process_frame
	ed.set_tool("select")
	var buildings=ed.world.objects.values()
	check(buildings.all(func(o):return o.loaded and not o.missing and city.venue(o)=="Landmark"),"Meshes and visitor doors")
	city.set_enabled(true)
	hud.build.hide()
	hud.show_menu(true,"Wonders")
	check(hud.thumbs.values().all(func(b):return b.disabled),"Population locks")
	hud.build.hide()
	var first=buildings.front()
	var s=city.state()
	check(city.inventory()[first.uid]==125000,"Tower construction cost")
	var records=tour.record(ed.world.city,first.uid)
	records.event_month=tour.month(ed.world.city)
	var wallet=game.life.trade.player()
	var start=wallet.cash
	cam.interior(first)
	cam._move(.01)
	await snap("Esplanade")
	for i in 3:
		cam.fitout.change(cam,cam.fitout.destination(i)-cam.fitout.index)
		cam.current=cam.room.to_global(cam.fitout.stop(i))
		cam.use_room()
	check(wallet.cash==start-8 and records.receipts==8 and records.tours==1 and wallet.passport.has("Eiffel Tower"),"Event admission, three stops and passport")
	cam.leave()
	for o in buildings:
		cam.interior(o)
		if not cam.fitout.clear(cam.current):errors+=1
		cam.leave()
	ed.save_world(out+"/wonders.world.json")
	ed.open_world(out+"/wonders.world.json")
	for i in 8:await process_frame
	check(ed.world.objects.size()==78 and ed.world.missing_objects().is_empty() and ed.world.city.player.passport.has("Eiffel Tower"),"Landmarks and passport reload")
	print("FAILURES ",errors)
	quit(int(errors>0))
