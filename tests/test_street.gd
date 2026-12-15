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
	var Venues=load("res://scripts/world/venues.gd")
	var Street=load("res://scripts/world/high_street.gd")
	var game=current_scene
	var hud=game.hud
	var life=game.life
	var cam=game.cinema
	var trade=life.trade
	hud.set_simple(true)
	hud.welcome()
	await snap("Modes")
	hud.start_role("Citizen")
	for i in 30:await process_frame
	check(life.running and hud.neighborhood.visible and hud.neighborhood.page==2,"Citizen onboarding")
	if life.running:game.toggle_play()
	hud.neighborhood.hide()
	var menus:={}
	for kind in Venues.FOOD:
		for title in Venues.BRANDS[kind]:
			menus["|".join(Street.items(kind,title))]=true
	check(menus.size()==80,"Distinct food menus")
	check(Venues.RETAIL.all(func(k):return Street.items(k,"").size()==3),"Retail catalogs")
	var o=game.editor.world.get_object("pier_sushi")
	var b=trade.book(o.uid)
	b.fish=10
	cam.hour=13
	cam.lighting()
	cam.interior(o)
	cam._move(.1)
	await snap("Inside")
	cam.current=cam.room.position+Vector3(-2.45,0,5.25)
	cam.pitch=-.49
	cam._move(.1)
	await snap("Board")
	var wallet=trade.player()
	var before=wallet.cash
	var amount=trade.price(o.uid,1)
	cam.choice=1
	cam.use_room()
	check(wallet.cash==before-amount and b.fish==9 and wallet.inventory.has(Street.items("Sushi",cam.room_name)[1]),"Displayed dish goes to inventory at quoted price")
	b.fish=2
	check(trade.price(o.uid,1)==amount+3,"Scarcity premium")
	cam.leave()
	cam.enter("Walk")
	cam.current=o.position+o.basis.z.normalized()*(o.size.z*o.scale.z*.5+7)
	cam.heading=o.rotation.y
	cam.pitch=.11
	cam._move(.01)
	await snap("Outside")
	cam.leave()
	var p=life.residents[0].profile
	hud.neighborhood.conversation(0)
	var retail=trade.shops.back()
	var shop=trade.book(retail)
	shop.reserve=1
	shop.gross=0
	var s=game.management.state()
	var data=game.management.analyze()
	var age=p.age
	for i in 12:trade.settle(s,data)
	check(shop.closed and not trade.sale(retail,""),"Bankruptcy closes till")
	check(p.age==age+1 and p.history.size()>0,"Birthdays and history")
	var parent=life.residents[0].profile
	var partner=life.residents[5].profile
	parent.age=27
	parent.spouse=5
	partner.age=26
	partner.spouse=0
	data.beds=maxi(data.beds,trade.ledger.profiles.size()+1)
	trade.ledger.months=23
	trade.settle(s,data)
	check(trade.ledger.get("births",[]).size()>0,"Household expects a child when housing is available")
	var index=trade.ledger.profiles.size()
	var newborn={"hunger":0,"social":80,"energy":75,"friend":1}
	trade.initialize_person(newborn,index)
	trade.ledger.profiles[str(index)]=newborn
	check(newborn.age==0 and index in parent.children and index in partner.children,"Parent and child histories linked")
	var student=life.residents[2].profile
	student.age=17
	trade.ledger.months=35
	trade.settle(s,data)
	life.rebuild()
	check(not life.residents[2].child and student.work!="" and student.work not in life.schools,"Student graduates into workforce")
	game.editor.save_world(out+"/street.world.json")
	game.editor.open_world(out+"/street.world.json")
	for i in 8:await process_frame
	print("Reload ",life.w.city.player.cash,"/",wallet.cash," age ",life.w.city.neighborhood.profiles["0"].age,"/",p.age," children ",life.w.city.neighborhood.profiles["0"].children," expected ",index)
	check(life.w.city.player.cash==wallet.cash and life.w.city.neighborhood.profiles["0"].age==p.age and index in life.w.city.neighborhood.profiles["0"].children,"Save and reload personal finances and history")
	print("FAILURES ",errors)
	quit(int(errors>0))