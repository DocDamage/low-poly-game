extends RefCounted
## Snapshot real trips and books at read time. Receipts and check-ins are historical.
const Shop=preload("res://scripts/world/outfit_catalog.gd")
const SIZE=6
var phone
var world
var life
var account
var filter="Nearby"
var offset=0
var author=""
var posts=[]

func snapshot():
	var people=[]
	var shops=[]
	var books=life.trade.ledger.get("books",{})
	var now=stamp()
	for a in life.routing.values():
		if not a.has("profile") or not a.has("destination") or not a.has("activity") or a.destination==a.home:continue
		var o=world.get_object(a.destination)
		if not o or not o.visible:continue
		var label=life.title(o)
		var enroute=a.dwell<=0 and not a.has("seat")
		var text="On my way to "+label+"." if enroute else a.activity+" at "+label+"."
		if not enroute:
			match a.activity:
				"Working":text="On shift at "+label+"."
				"Eating local food","Dining","Dining inside":text="Having a bite at "+label+"."
				"Waiting for delivery","Waiting for stock":text="Waiting on a restock at "+label+"."
				"At school":text="In class at "+label+"."
				"Shopping","Browsing":text="Browsing "+label+"."
		var actor="npc/"+str(a.index)
		var proof=("Route to " if enroute else "At ")+label+"   /   "+a.activity
		people.append(make_post(actor,a.title,o,text,proof,now,actor+"/"+o.uid+"/"+a.activity+"/"+str(enroute)))
	for uid in books:
		var o=world.get_object(uid)
		if not o or not o.visible:continue
		var kind=life.venue(o)
		if not Shop.business(kind):continue
		var b=books[uid]
		var title=life.title(o)
		var sold=int(b.get("sales",0))
		var count=int(b.get("fish",0)+b.get("produce",0)) if kind in Shop.Venues.FOOD else int(b.get("goods",0))
		var message="Our "+title.get_slice(" #",0)+" tees, caps and socks are in the shop."
		if kind in ["Vintage","Boutique"]:message="Try on our new evening looks or mix your own outfit."
		elif kind in ["Spa","Salon"]:message="Choose your next cut from %d styles."%Shop.Cast.STYLES.size()
		elif kind in ["Gym","Sporting goods","Yoga"]:message="Board shorts, swimwear and court shoes are in our sports collection."
		if b.get("closed",false):message="We're closed."
		elif kind in Shop.Venues.FOOD and count>0:message="On our menu today · "+Shop.Venues.Street.items(kind,title)[0]+"."
		elif sold>0 and sold%5==0:message="We've made %d sales so far. Thanks, Avalon!"%sold
		var proof="%d sales   /   %d units delivered"%[sold,b.get("received",0)]
		shops.append(make_post("shop/"+uid,title,o,message,proof,now,uid+"/"+message))
	var trades=preload("res://scripts/world/trades.gd")
	for i in trades.LIST.size():
		var f=trades.LIST[i]
		var office=world.get_object("high_"+f[0])
		if not office or not office.visible:continue
		var message=trades.ad(phone.cam,i)
		var dest=office
		for j in trades.jobs(phone.cam):
			if (i in j.crew or (i==(j.index if j.get("called") else 0) and j.transit)) and j.obj is PlacedObject:
				dest=j.obj
				break
		shops.append(make_post("firm/"+str(i),f[1],dest,message,f[2]+" • "+life.title(office),now,f[1]+message))
	people.sort_custom(nearest)
	shops.sort_custom(nearest)
	var events=[]
	for receipt in life.trade.ledger.get("receipts",[]):
		var o=world.get_object(receipt.uid)
		if not o or not o.visible:continue
		events.append(make_post("shop/"+receipt.uid,receipt.store,o,"Sold · "+receipt.item+"   $"+str(int(receipt.price)),"Receipt #%d"%int(receipt.number),receipt.time,"sale/"+str(int(receipt.number))))
	for checkin in account.get("checkins",[]):
		if world.get_object(checkin.uid):events.push_front(checkin)
	posts=[]
	for i in maxi(events.size(),maxi(shops.size(),people.size())):
		if i<people.size():posts.append(people[i])
		if i<shops.size():posts.append(shops[i])
		if i<events.size():posts.append(events[i])

func nearest(a,b):
	return a.distance<b.distance

func stamp():
	return "Day %d  %02d:%02d"%[world.city.day+1,int(phone.cam.hour),int(fmod(phone.cam.hour,1.)*60)]

func make_post(id,title,o,text,proof,time,key):
	return {"author":id,"name":title,"uid":o.uid,"body":text,"proof":proof,"time":time,"key":key,"distance":o.position.distance_squared_to(phone.cam.current)}

func screen(owner):
	phone=owner
	life=phone.main.life
	if world!=life.w or not is_same(account,life.trade.player().get("current",{})):
		world=life.w
		filter="Nearby"
		offset=0
		author=""
	account=life.trade.player().get_or_add("current",{})
	var row=HBoxContainer.new()
	phone.rows.add_child(row)
	for key in ["Nearby","Following","Saved"]:phone.action(key,select.bind(key),row)
	var line=HBoxContainer.new()
	phone.rows.add_child(line)
	phone.action("Refresh",select.bind(filter),line)
	if phone.cam.room and world.get_object(phone.cam.room_uid):phone.action("Check in",check_in,line)
	snapshot()
	var shown=[]
	if filter=="Saved":
		for post in account.get("saved",{}).values():
			if world.get_object(post.uid):shown.append(post)
	else:
		for post in posts:
			if filter=="Following" and not account.get("following",{}).has(post.author):continue
			if filter=="Profile" and post.author!=author:continue
			shown.append(post)
	if offset>=shown.size():offset=0
	phone.note("CURRENT     /     "+filter.to_upper()+"     /     "+stamp(),true)
	if shown.is_empty():phone.note("No posts here yet. Follow a local account or save a post from Nearby.")
	for i in range(offset,mini(offset+SIZE,shown.size())):
		var post=shown[i]
		phone.rows.add_child(HSeparator.new())
		var who=HBoxContainer.new()
		phone.rows.add_child(who)
		phone.action(post.name,profile.bind(post.author),who)
		if post.author!="me":phone.action("Unfollow" if account.get("following",{}).has(post.author) else "Follow",toggle.bind("following",post),who)
		phone.note(post.body)
		phone.note(post.time+"   ·   "+post.proof,true)
		var actions=HBoxContainer.new()
		phone.rows.add_child(actions)
		phone.action("Liked" if account.get("liked",{}).has(post.key) else "Like",toggle.bind("liked",post),actions)
		phone.action("Unsave" if account.get("saved",{}).has(post.key) else "Save",toggle.bind("saved",post),actions)
		phone.action("Route",phone.navigate.bind(post.uid),actions)
		if post.author.begins_with("shop/"):phone.action("Store",visit.bind(post.uid),actions)
		elif post.author.begins_with("npc/"):phone.action("Live",live.bind(post),actions)
	if offset>0:phone.action("Previous",turn.bind(-SIZE))
	if offset+SIZE<shown.size():phone.action("More posts",turn.bind(SIZE))

func live(post):
	var id=int(post.author.get_slice("/",1))
	var a=life.routing.get(id,{})
	if a.is_empty() or a.get("title","")!=post.name:
		phone.change("This resident isn't traveling right now.")
		return
	var o=world.get_object(a.destination)
	if not o or a.destination==a.home:
		phone.change(post.name+" is off the public route.")
		return
	var actor=a.get("sitter",a.get("node"))
	if not is_instance_valid(actor) or not actor.is_visible_in_tree() or phone.cam.mode!="Walk" or phone.cam.room or phone.cam.activity or phone.tale.zone!="":
		phone.change("%s   /   %s   /   %s"%[post.name,a.activity,life.title(o)])
		return
	phone.close()
	phone.cam.enter("Follow")
	phone.cam.following=a
	phone.cam.onboard=false
	phone.cam.chase=Vector3.ZERO

func visit(uid):
	phone.retail.phone=phone
	phone.retail.world=world
	phone.retail.player=life.trade.player()
	phone.retail.branch(uid)

func turn(step):
	offset=maxi(0,offset+step)
	phone.open("Current")

func profile(key):
	author=key
	select("Profile")

func select(key):
	filter=key
	offset=0
	phone.open("Current")

func check_in():
	if not phone.cam.room:return
	var o=world.get_object(phone.cam.room_uid)
	if not o:return
	var name=life.trade.player().get("name","Alex")
	var entries=account.get_or_add("checkins",[])
	entries.push_front(make_post("me",name,o,"Checked in at "+life.title(o)+".","Visited",stamp(),"me/"+o.uid+"/"+stamp()))
	if entries.size()>24:entries.pop_back()
	phone.hud.ed.history.mark_dirty()
	profile("me")

func toggle(group,post):
	var list=account.get_or_add(group,{})
	var id=post.author if group=="following" else post.key
	if list.has(id):list.erase(id)
	else:list[id]=post.duplicate() if group=="saved" else true
	phone.hud.ed.history.mark_dirty()
	phone.open("Current")
