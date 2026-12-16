extends Node3D
const Trades=preload("res://scripts/world/trades.gd")
const Venues=preload("res://scripts/world/venues.gd")
const Visits={"Gym":"Workout","Cinema":"Film ticket","Hotel":"Room night","Arcade":"Game tokens","Bank":"Account service","Hospital":"Checkup","Workshop":"Tune-up","Station":"Travel pass","Office":"Consultation","Civic hall":"Records search"}
const ISSUES=["Storm debris","Cracked foundation","Loose steel railing","Broken door frame","Leaking pipe","Faulty lights","Broken ventilation","Missing shingles","Hole in drywall","Damaged plaster","Peeling paint","Loose cabinet"]
var cam
var life
var world
var orders=[]
var wait=4.
var venue_cache=[]
var buildings=0

class Visit extends "res://scripts/world/rebuild.gd":
	var index
	var home
	var profile
	var customer
	var price
	var called=false
	var paid=false
	var returning=false
	var note=""
	func book(service,a,problem):
		parent=service
		world=service.world
		index=problem
		home=a.home
		obj=world.get_object(home)
		bounds=obj.world_aabb()
		customer=a.title
		profile=a.profile
		price=17+index
		address=parent.life.title(obj)
		var office=world.get_object("high_"+Trades.LIST[index][0])
		if not office or not office.visible:return false
		var graph=parent.life.graph
		var a0=graph.get_closest_point(office.position)
		var b0=graph.get_closest_point(obj.position)
		if a0<0 or b0<0:return false
		route=graph.get_point_path(a0,b0)
		if route.is_empty():return false
		van=preload("res://scripts/world/avalon_motor.gd").new().build("Courier",Color("088a92"),5.2)
		service.add_child(van)
		van.position=route[0]+Vector3.UP*.16
		transit=true
		called=true
		note=customer+" called "+Trades.LIST[index][1]+" • "+ISSUES[index]
		service.life.trade.log_event(note,home)
		service.life.trade.remember(profile,note)
		return true
	func mobilize():
		if returning:return
		site=Node3D.new()
		parent.add_child(site)
		var axis=obj.basis.orthonormalized()
		site.transform=Transform3D(axis,obj.position+axis.z*(obj.size.z*obj.scale.z*.5+1.38)+axis.x*1.54)
		var worker=Worker.new()
		site.add_child(worker)
		worker.setup(parent.life,index)
		crew[index]=worker
		Kit.put(site,"Barrier",Vector3(0,0,4.34 if index==0 else 1.5))
		note=Trades.LIST[index][1]+" • "+Trades.LIST[index][6]+" at "+address
		parent.life.trade.log_event(note,home)
	func advance(dt):
		if not is_instance_valid(obj) or not obj.visible or world!=parent.world:return true
		if transit:
			travel(dt)
			return returning and not transit
		work+=dt
		crew[index].animate(work)
		if work<16:return false
		if profile.cash<price:
			note="Awaiting payment • "+customer
			return false
		profile.cash-=price
		var account=Trades.account(world,index)
		account.fees+=price
		account.completed+=1
		account.last=address
		var spending=profile.get_or_add("purchases",{})
		spending[Trades.LIST[index][2]]=1+spending.get(Trades.LIST[index][2],0)
		var condition=world.city.household_maintenance[home]
		condition.issue=-1
		condition.last=world.city.day
		condition.condition=100
		note=Trades.LIST[index][1]+" finished "+ISSUES[index].to_lower()+" • $"+str(price)
		parent.life.trade.log_event(note,home)
		parent.life.trade.remember(profile,note)
		paid=true
		site.queue_free()
		site=null
		crew.clear()
		route.reverse()
		segment=1
		returning=true
		transit=true
		return false
	func cancel():
		if is_instance_valid(site):site.queue_free()
		if is_instance_valid(van):van.queue_free()

func start(sim,camera):
	life=sim
	cam=camera
	life.add_child(self)
	reset()

func reset():
	for j in orders:j.cancel()
	orders.clear()
	world=life.w
	venue_cache.clear()
	buildings=0

func request(a,i):
	if i<0 or i>=ISSUES.size() or not a.has("profile") or a.child or not world.get_object(a.home):return false
	if a.profile.cash<17+i:return false
	if orders.any(func(j):return j.home==a.home or j.index==i):return false
	if life.trade.book("high_"+Trades.LIST[i][0]).get("closed",false):return false
	var j=Visit.new()
	if not j.book(self,a,i):return false
	orders.append(j)
	var state=world.city.get_or_add("household_maintenance",{}).get_or_add(a.home,{})
	state.issue=i
	state.condition=24
	return true

func tick(dt):
	if world!=life.w:reset()
	if not world.city.has("life_version"):return
	for j in orders.duplicate():
		if j.advance(dt):
			j.cancel()
			orders.erase(j)
	wait-=dt
	if wait>0 or life.routing.is_empty():return
	wait=9.
	if buildings!=world.objects.size():
		buildings=world.objects.size()
		venue_cache.clear()
		for uid in life.locations:
			var o=world.get_object(uid)
			if not o or not o.visible:continue
			var kind=life.venue(o)
			if kind in Visits or kind in Venues.SERVICES or kind in Venues.RETAIL:venue_cache.append(uid)
	if not (cam.hour>=7 and cam.hour<17) or orders.size()>=4:return
	var homes=world.city.get_or_add("household_maintenance",{})
	for a in life.routing.values():
		if not a.has("profile") or not a.has("home") or a.child:continue
		var state=homes.get_or_add(a.home,{"issue":-1,"last":-1,"condition":35+posmod(a.home.hash(),65)})
		if state.last==world.city.day:continue
		if state.issue<0:
			state.condition-=1
			if state.condition>35:continue
			state.issue=posmod(a.home.hash()+int(world.city.day),ISSUES.size())
		if request(a,int(state.issue)):break

func appointment(a,hour):
	if venue_cache.is_empty() or a.child or hour<16.8 or hour>19.8 or a.profile.get("appointment_day",-1)==world.city.day:return ""
	var i=posmod(a.index*17+int(world.city.day),venue_cache.size())
	var id=venue_cache[i]
	var o=world.get_object(id)
	if not o or not o.visible or id==a.work or not life.locations.has(id) or life.trade.book(id).get("closed",false):return ""
	if life.venue(o)=="Dispensary" and a.profile.age<21:return ""
	if a.profile.cash<15:return ""
	return id

func visit(a,o):
	var kind=life.venue(o)
	if not kind in Visits and not kind in Venues.SERVICES:return false
	if not a.get("traveled",false) or a.profile.get("appointment_day",-1)==world.city.day:return false
	var name_of_service=Visits.get(kind,"")
	if kind in Venues.SERVICES:name_of_service=Venues.SERVICES[kind][1]
	var b=life.trade.book(o.uid)
	if b.get("closed",false):return false
	if kind in Visits:
		if a.profile.cash<8:return false
		a.profile.cash-=8
		b.sales+=1
		b.gross+=8
		b.revenue+=8
		var purchases=a.profile.get_or_add("purchases",{})
		purchases[kind]=purchases.get(kind,0)+1
		life.trade.receipt(o.uid,name_of_service,8)
	else:
		if not life.trade.sale(o.uid,a.title,false,0,a.profile):return false
	a.profile.appointment_day=world.city.day
	a.profile.social=minf(100,a.profile.social+14)
	if kind in ["Spa","Hotel","Hospital"]:a.profile.energy=100
	if kind=="Salon":a.profile.style=posmod(a.index+int(world.city.day),28)
	a.activity=name_of_service
	a.dwell=8.
	life.trade.remember(a.profile,name_of_service+" at "+life.title(o))
	return true
