extends RefCounted
const Fashion=preload("res://scripts/world/outfit_catalog.gd")
const Life=preload("res://scripts/world/citizen_life.gd")
var phone
var selected=""
var section=""
var kind_filter=""
var saved_only=false
var trade
var world
var player

func show(owner):
	phone=owner
	trade=phone.main.life.trade
	if world!=phone.hud.ed.world or not is_same(player,trade.player()):
		selected=""
		section=""
		kind_filter=""
		saved_only=false
		world=phone.hud.ed.world
	player=trade.player()
	var here=phone.cam.room_uid if phone.cam.room else ""
	var row=HBoxContainer.new()
	phone.rows.add_child(row)
	phone.action("Directory",browse.bind(""),row)
	phone.action("My wardrobe",owned,row)
	if here!="" and Fashion.business(phone.cam.room_kind):phone.action("Shop here",branch.bind(here),row)
	if saved_only:
		phone.note("PURCHASES    /    Wear an item",true)
		var saved=player.get("wardrobe",{})
		if saved.is_empty():phone.note("Visit a shop and choose Shop here.")
		for product in saved.values():phone.action(product.title,equip.bind(product))
		return
	if selected=="" and here!="" and kind_filter=="" and Fashion.business(phone.cam.room_kind):selected=here
	var store=world.get_object(selected)
	if not store or not store.visible:
		directory()
		return
	var kind=trade.life.venue(store)
	var title=trade.life.title(store)
	var book=trade.book(selected)
	phone.note(title+"    /    $"+str(player.cash),true)
	if selected!=here:phone.action("Directions to store",phone.navigate.bind(selected))
	if book.get("closed",false):
		phone.note("Closed")
		return
	if section=="":
		if kind in Fashion.Venues.FOOD:
			var menu=Fashion.Venues.Street.items(kind,title)
			for i in menu.size():phone.action("%s    $%d"%[menu[i],trade.price(selected,i)],order.bind(selected,i))
		for dept in Fashion.departments(kind):phone.action(Fashion.LABELS.get(dept,dept),choose.bind(dept))
		return
	phone.action("‹ All departments",choose.bind(""))
	phone.note(Fashion.LABELS.get(section,section).to_upper(),true)
	for product in Fashion.stock(kind,title,section):
		var has_item=player.get("wardrobe",{}).has(product.id)
		phone.action(product.title+("    /    Wear" if has_item else "    $"+str(product.price)),purchase.bind(selected,section,product.id))

func directory():
	var kinds={}
	var list=[]
	for uid in world.objects:
		var o=world.objects[uid]
		if not o.visible or o.layer!="structure":continue
		var kind=trade.life.venue(o)
		if not Fashion.business(kind):continue
		kinds[kind]=true
		if kind_filter==kind:list.append(o)
	if kind_filter=="" or list.is_empty():
		phone.note("FIND A STORE    /    Enter to buy",true)
		phone.note("Boutiques sell full collections. Visit salons for hairstyles and sporting goods stores for beachwear.")
		var names=kinds.keys()
		names.sort()
		for name in names:phone.action(name,browse.bind(name))
	else:
		list.sort_custom(func(a,b):return a.position.distance_squared_to(phone.cam.current)<b.position.distance_squared_to(phone.cam.current))
		phone.note(kind_filter+"    /    Nearest first",true)
		for o in list:phone.action(trade.life.title(o),branch.bind(o.uid))

func owned():
	saved_only=true
	phone.open("Stores")

func browse(kind):
	saved_only=false
	selected=""
	kind_filter=kind
	section=""
	if kind=="":selected="directory"
	phone.open("Stores")

func branch(uid):
	saved_only=false
	selected=uid
	section=""
	phone.open("Stores")

func choose(dept):
	section=dept
	phone.open("Stores")

func at_counter(uid):
	var o=world.get_object(uid)
	if not o or not o.visible or not phone.cam.room or phone.cam.room_uid!=uid:
		phone.change("Enter this shop to buy. Choose Directions to mark it.")
		return false
	if trade.book(uid).get("closed",false):
		phone.change("This shop is closed.")
		return false
	return true

func order(uid,i):
	if not at_counter(uid):return
	var o=world.get_object(uid)
	var kind=trade.life.venue(o)
	if not kind in Fashion.Venues.FOOD:return
	var product=Fashion.Venues.Street.items(kind,trade.life.title(o))[i]
	if player.cash<trade.price(uid,i):phone.change("Not enough cash.")
	elif trade.sale(uid,"",false,i):
		player.needs.Hunger=minf(100.,player.needs.Hunger+25.)
		phone.change(product+" served.")
	else:phone.change("Awaiting delivery.")

func purchase(uid,dept,code):
	var wardrobe=player.get_or_add("wardrobe",{})
	if wardrobe.has(code):
		equip(wardrobe[code])
		return
	if not at_counter(uid):return
	var o=world.get_object(uid)
	var title=trade.life.title(o)
	for product in Fashion.stock(trade.life.venue(o),title,dept):
		if product.id!=code:continue
		if player.cash<product.price:
			phone.change("Not enough cash.")
			return
		var book=trade.book(uid)
		Life.post(world.city,player,-product.price,title+" / "+product.title)
		book.sales+=1
		book.revenue+=product.price
		book.gross+=product.price
		book.visits=int(book.get("visits",0))+1
		var state=phone.main.management.state()
		if state.get("active",false):state.sales_tax=int(state.get("sales_tax",0))+roundi(product.price*.12)
		wardrobe[code]=product
		trade.log_event(title+" sold "+product.title,uid)
		trade.receipt(uid,product.title,product.price)
		trade.refresh(uid)
		phone.main.soundscape.play("Interiors_Cash_Register",phone.cam.current)
		equip(product,"Purchased and equipped")
		return

func equip(product,message="Wearing"):
	Fashion.apply_item(player,product)
	if world.city.has("story"):world.city.story.appearance=Fashion.Cast.appearance(player)
	if phone.tale.active():phone.tale.dirty()
	var cam=phone.cam
	if is_instance_valid(cam.avatar):
		var old=cam.avatar
		var fresh=phone.main.life._person(37,false,player)
		fresh.transform=old.transform
		fresh.visible=old.visible
		cam.avatar=fresh
		cam.add_child(fresh)
		old.queue_free()
	phone.change(message+"   /   "+product.title)
