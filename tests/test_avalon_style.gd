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
	var life=m.life
	var player=life.trade.player()
	var world=m.editor.world
	var types={}
	var brands={}
	for o in world.objects.values():
		if o.layer!="structure" or not o.visible:continue
		var kind=life.venue(o)
		if not phone.retail.Fashion.business(kind):continue
		types.get_or_add(kind,o.uid)
		if kind=="Burgers":brands[life.title(o)]=o.uid
	print("STORES ",types.keys()," BURGERS ",brands)
	phone.open("Stores")
	phone.open("Current")
	var social=phone.social
	var residents=social.posts.filter(func(entry):return entry.author.begins_with("npc/"))
	check(residents.size()>0,"live residents")
	if residents.size()>0:
		var entry=residents.front()
		var agent=life.routing[int(entry.author.get_slice("/",1))]
		check(agent.destination==entry.uid and agent.title==entry.name,"real trip")
		social.toggle("following",entry)
		social.toggle("liked",entry)
		social.toggle("saved",entry)
		social.select("Saved")
		check(social.account.saved.has(entry.key) and social.account.following.has(entry.author),"follow & save")
		social.select("Nearby")
	await shot("current")
	for post in residents:
		var actor=life.routing[int(post.author.get_slice("/",1))]
		if not actor.node.is_visible_in_tree():continue
		social.live(post)
		check(cam.mode=="Follow" and cam.following.title==post.name,"live resident view")
		cam.leave()
		cam.enter("Walk")
		break
	phone.close()
	var store=brands.get("McDoodles",types.get("Burgers",types.values()[0]))
	cam.interior(world.get_object(store))
	phone.open("Stores")
	phone.retail.branch(store)
	var t=life.trade
	var book=t.book(store)
	print("Initial food ",book.produce+book.fish)
	check(book.produce>0,"opening supply")
	var supply=book.produce
	book.produce=0
	phone.retail.order(store,0)
	check(not player.inventory.has("Grin & Fry It"),"out of stock")
	book.produce=supply
	var initial=player.cash
	phone.retail.order(store,0)
	check(player.cash<initial,"food purchase")
	if brands.has("McDoodles"):check(player.inventory.has("Grin & Fry It"),"pun menu")
	phone.retail.choose("Merch")
	await shot("merch")
	var title=life.title(world.get_object(store))
	var item=phone.retail.Fashion.stock(cam.room_kind,title,"Merch")[0]
	initial=player.cash
	var revenue=book.revenue
	var sales=book.sales
	phone.retail.purchase(store,"Merch",item.id)
	check(player.cash==initial-item.price and book.sales==sales+1 and book.revenue==revenue+item.price,"store accounting")
	check(player.wardrobe.has(item.id) and player.ShirtLogo==title.get_slice(" #",0),"equipped merch")
	phone.retail.purchase(store,"Merch",item.id)
	check(player.cash==initial-item.price,"owned item free to rewear")
	phone.open("Current")
	check(social.posts.any(func(post):return post.uid==store and item.title in post.body),"receipt linked to seller")
	social.check_in()
	check(social.account.checkins.front().uid==store,"actual check-in")
	phone.open("Creator")
	var c=m.hud.creator
	c.select_tab(3)
	await shot("brand")
	for i in 5:c.switch_rack(i)
	c.switch_rack(0)
	for title_id in c.Collection.LOOKS:
		c.try_set(title_id)
		if title_id in ["Black tie","Sunset","Regalia","Alpine"]:await shot(title_id.replace(" ","-"))
	for index in 29:
		c.draft.style=index
		for key in c.Resident.PARTS:c.draft[key]=index%c.Resident.PARTS[key].size()
		c.rebuild()
	c.finish(false)
	phone.close()
	for pair in [["Boutique","Outer"],["Salon","style"],["Sporting goods","Sport & beach"],["Coffee","Merch"]]:
		var uid=types[pair[0]]
		cam.interior(world.get_object(uid))
		phone.open("Stores")
		phone.retail.branch(uid)
		phone.retail.choose(pair[1])
		var choices=c.Collection.stock(pair[0],cam.room_name,pair[1])
		var garment=choices[1] if pair[1]=="Merch" else choices.back()
		var cash=player.cash
		player.cash=0
		phone.retail.purchase(uid,pair[1],garment.id)
		check(player.cash==0 and not player.wardrobe.has(garment.id),"no overdraft")
		player.cash=cash
		phone.retail.purchase(uid,pair[1],garment.id)
		check(player.wardrobe.has(garment.id) and player.cash==cash-garment.price,"purchase "+pair[0])
		phone.close()
	book.produce=0
	var save_path="user://test_wardrobe.world.json"
	check(load("res://scripts/world/world_io.gd").save(save_path,world,m.editor.rig)==OK,"save wardrobe")
	cam.leave()
	m.editor.open_world(save_path)
	life.rebuild()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 5:await process_frame
	check(life.trade.book(store).produce==0,"no free refill on reload")
	var reloaded=life.trade.player()
	check(reloaded.get("wardrobe",{}).size()>=5 and reloaded.has("SockLogo"),"reload wardrobe")
	check(reloaded.get("current",{}).get("saved",{}).size()>0,"saved posts persist")
	print("Style failures ",errors)
	quit(errors)

func shot(id):
	for i in 3:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/style-"+id+".png")
