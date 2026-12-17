extends RefCounted
## Saved stock belongs to buildings. A van reserves goods until it unloads.
const MarketSignals=preload("res://scripts/meridian/market_signals.gd")
const Street=preload("res://scripts/world/high_street.gd")
var displays:={}
var processors:=[]
var life
var ledger := {}
var sources := []
var depots := []
var shops := []
var dry_goods:=[]
var coast := []
var storm := false
var incident := -1
var visitors := 0

func setup(owner) -> void:
	life=owner

func reset() -> void:
	ledger=life.w.city.get_or_add("neighborhood",{})
	# Seed only new areas. The simulation takes over after the first month.
	if life.w.city.has("expedition_sites"):
		var initial:=preload("res://scripts/expedition/expedition_sites.gd").DISTRICTS
		var local:Dictionary=ledger.get_or_add("streets",{})
		for place in initial:
			if local.has(place):continue
			var rating:int=initial[place][0]
			local[place]={"value":rating,"rent":12+int(rating*.6),"safety":65,
				"status":"Wealthy" if rating>=75 else ("Neglected" if rating<=30 else "Stable"),"low":rating<=30}
	if life.w.city.has("in_transit") and life.get_tree().current_scene.cinema.shift.is_empty():
		var parcel=life.w.city.in_transit
		book(parcel.from)[parcel.item]+=parcel.amount
		life.w.city.erase("in_transit")
	# JSON numbers come back as floats. Array membership and routing keys use integers.
	for profile in ledger.get("profiles",{}).values():
		for key in ["friend","spouse","age","rank","tenure"]:
			if profile.has(key):profile[key]=int(profile[key])
		for key in ["children","parents","family"]:
			if profile.has(key):profile[key]=profile[key].map(func(id):return int(id))
	for pair in ledger.get("births",[]):
		pair[0]=int(pair[0])
		pair[1]=int(pair[1])
	for list in [processors,sources,depots,shops,dry_goods,coast]:
		list.clear()
	for parcel in ledger.get("freight",{}).values():
		var origin:=book(parcel.from)
		origin[parcel.item]+=parcel.amount
	ledger.freight={}
	events(life.get_tree().current_scene.management.state())

func book(uid:String) -> Dictionary:
	var b:Dictionary=ledger.get_or_add("books",{}).get_or_add(uid,{"fish":0,"produce":0,"sales":0,"revenue":0,"received":0})
	b.get_or_add("goods",0)
	b.get_or_add("crop",0)
	b.get_or_add("reserve",180)
	b.get_or_add("cost",0)
	b.get_or_add("gross",0)
	return b

func hires(uid:String) -> int:
	var b:Dictionary=ledger.get("books",{}).get(uid,{})
	var sales:int=b.get("sales",0)
	if life.w.city.get("avalon",false) and b.has("market_signals"):
		var row:=MarketSignals.weekly(b,int(life.w.city.get("day",0)))
		if row.tracked:sales=int(row.sales)
	return mini(6,sales/5+int(b.get("staff",0)))

func describe(uid:String) -> String:
	var b:=book(uid)
	var stock:="%d goods"%b.goods if uid in dry_goods else "%d fish • %d produce"%[b.fish,b.produce]
	if uid in depots:stock+=" • %d goods"%b.goods
	stock+=" • %d raw • $%d reserve • $%d last profit"%[b.crop,b.reserve,b.get("profit",0)]
	if b.get("closed",false):stock="BANKRUPT • "+stock
	var description: String="%s • %d received\n%d sales • $%d earned • %d extra jobs" % [stock,b.received,b.sales,b.revenue,hires(uid)]
	if life.w.city.get("avalon",false):
		var day:int=life.w.city.get("day",0)
		var row:=MarketSignals.weekly(b,day)
		description+="\n7-day demand: %s • %d sales • %d shortages • %d delivered • service %d/100"%[MarketSignals.demand_grade(b,day),row.sales,row.shortages,row.delivered,int(row.quality)]
	return description

func log_event(message:String,uid:String="") -> void:
	var journal:Array=ledger.get_or_add("journal",[])
	journal.push_front({"day":life.w.city.get("day",0),"message":message,"uid":uid})
	journal.resize(mini(16,journal.size()))
	if not life.w.city.has("life_version"):return
	var key=str(int(life.w.city.day))
	var archive:Dictionary=ledger.get_or_add("editions",{})
	var stories:Array=archive.get_or_add(key,[])
	if not stories.has(message):
		stories.push_front(message)
		if stories.size()>32:stories.pop_back()
	archive.erase(str(int(key)-84))
	if message.begins_with("Promotion") or "welcomes you" in message or "invites you" in message or message.begins_with("Rent paid"):
		var inbox:Array=player().get_or_add("mail",[])
		inbox.push_front(journal.front().duplicate())
		if inbox.size()>100:inbox.pop_back()

func register(o:PlacedObject) -> void:
	var kind:String=o.extra.get("trade","")
	var label:=o.display_name.to_lower()
	if o.extra.get("fishery",false):
		if life.w.water.is_water(Vector2(o.position.x,o.position.z),0.2):
			sources.append(o.uid)
	elif o.extra.get("processor",false):
		processors.append(o.uid)
	elif kind=="Farm" or "barn" in label or "farm" in label:
		sources.append(o.uid)
	elif kind=="Warehouse" or "warehouse" in label or o.extra.get("district")=="Industrial":
		depots.append(o.uid)
	elif life.is_food(o):
		if o.uid.begins_with("high_"):
			var opening:=book(o.uid)
			if not opening.get("opened",false):
				opening.opened=true
				if opening.sales==0 and opening.received==0 and opening.produce+opening.fish==0:
					opening.produce=12
		if life.waterfront(o):
			coast.append(o.uid)
	elif life.venue(o) in preload("res://scripts/world/venues.gd").RETAIL:
		if life.venue(o)=="Dispensary":
			var opening:=book(o.uid)
			if not opening.get("opened",false):
				opening.opened=true
				opening.goods+=18
		shops.append(o.uid)
		if life.venue(o)!="Market":
			dry_goods.append(o.uid)

func destinations(uid:String) -> Array:
	if uid in processors:return depots.filter(func(id):return not book(id).get("closed",false))
	var markets:=shops.filter(func(id):return id not in dry_goods and not book(id).get("closed",false))
	if uid in sources:
		if life.w.get_object(uid).extra.get("fishery",false):
			return coast+depots+life.dining+markets
		if not processors.is_empty() and not depots.is_empty():return processors
		return depots+markets+life.dining
	var stops:Array=markets+life.dining+dry_goods.filter(func(id):return not book(id).get("closed",false))
	if not stops.is_empty():
		var split:int=depots.find(uid)*stops.size()/maxi(1,depots.size())
		return stops.slice(split)+stops.slice(0,split)
	return stops

func produce(hour:float) -> void:
	var last:float=ledger.get("hour",hour)
	ledger.hour=hour
	if hour<last-12:
		ledger.harvested=[]
	if hour<6 or life.population==0:
		return
	var city=life.get_tree().current_scene.management
	if city.state().get("active",false) and (city.stats.get("utility",0)<=0 or city.stats.get("workers",0)==0):
		return
	for uid in processors:
		var mill:=book(uid)
		if mill.crop>0 and mill.produce<48 and life.residents.any(func(p):return p.work==uid):
			var batch:=mini(12,mill.crop)
			mill.crop-=batch
			mill.produce+=batch
			mill.cost+=batch
			log_event("Processed %d portions"%batch,uid)
	var done:Array=ledger.get_or_add("harvested",[])
	if not dry_goods.is_empty():
		for uid in depots:
			var stamp:String="merchandise_"+uid
			if stamp not in done and book(uid).goods<24:
				done.append(stamp)
				book(uid).goods+=24
				if city.state().get("active",false):
					city.state().freight_due=int(city.state().get("freight_due",0))+96
	if not sources.any(func(id):return not life.w.get_object(id).extra.get("fishery",false)):
		for uid in depots:
			if uid not in done and book(uid).produce<12:
				done.append(uid)
				book(uid).produce+=12
				if city.state().get("active",false):
					city.state().freight_due=int(city.state().get("freight_due",0))+60
				log_event("Warehouse imported 12 produce",uid)
	for uid in sources:
		if uid in done:
			continue
		var fish:bool=life.w.get_object(uid).extra.get("fishery",false)
		if fish and storm:
			continue
		var staff:Array=life.residents.filter(func(p):return p.work==uid)
		if staff.is_empty():
			continue
		done.append(uid)
		var item:="fish" if fish else "produce"
		var b:=book(uid)
		var count:=mini(96-int(b[item]),16+staff.size()*4)
		b[item]+=count
		b.cost+=count
		log_event("%s %s %d %s" % [staff[0].title,"caught" if fish else "harvested",count,item],uid)

func load_van(a:Dictionary) -> void:
	if a.vehicle!="van" or a.origin!=a.depot:
		return
	var b:=book(a.depot)
	var item:="fish" if b.fish>0 else "produce"
	if a.destination in dry_goods:
		item="goods"
	var amount:=mini(12,b[item])
	if amount<=0:
		return
	b[item]-=amount
	ledger.freight[a.depot]={"from":a.depot,"item":item,"amount":amount}
	life.get_tree().current_scene.soundscape.play("Actions_Load_Cargo",a.node.global_position)
	a.activity="Delivering %d %s" % [amount,item]

func unload(a:Dictionary) -> bool:
	var freight:Dictionary=ledger.freight
	if not freight.has(a.depot):
		return false
	var parcel:Dictionary=freight[a.depot]
	var b:=book(a.destination)
	var cargo:String="crop" if a.destination in processors and parcel.item=="produce" else parcel.item
	b[cargo]+=parcel.amount
	var origin:=book(parcel.from)
	var rate:=2 if parcel.from in sources else (4 if parcel.from in processors else 5)
	origin.gross+=rate*parcel.amount
	origin.revenue+=rate*parcel.amount
	b.cost+=rate*parcel.amount
	refresh(a.destination)
	b.received+=parcel.amount
	if life.w.city.get("avalon",false):MarketSignals.delivery(b,int(life.w.city.get("day",0)),int(parcel.amount))
	freight.erase(a.depot)
	log_event("Van delivered %d %s to %s" % [parcel.amount,parcel.item,life.title(life.w.get_object(a.destination))],a.destination)
	return true

func receipt(uid,product,amount):
	var records=ledger.get_or_add("receipts",[])
	ledger.receipt_number=int(ledger.get("receipt_number",0))+1
	var time=life.get_tree().current_scene.cinema.hour
	var stamp="Day %d  %02d:%02d"%[life.w.city.get("day",0)+1,int(time),int(fmod(time,1.)*60)]
	records.push_front({"store":life.title(life.w.get_object(uid)),"item":product,"price":amount,"uid":uid,"time":stamp,"number":ledger.receipt_number})
	if records.size()>48:records.pop_back()

func sale(uid:String,customer:String,passenger:=false,choice:=0,profile:Dictionary={},title:="") -> bool:
	var b:=book(uid)
	if b.get("closed",false):return false
	var amount:=price(uid,choice)
	var wallet:Dictionary=player() if customer.is_empty() else profile
	if not wallet.is_empty() and wallet.get("cash",0)<amount:return false
	var o:PlacedObject=life.w.get_object(uid)
	if not o:return false
	var kind:String=life.venue(o)
	if kind=="Dispensary" and int(wallet.get("age",21))<21:return false
	var service:bool=kind in preload("res://scripts/world/venues.gd").SERVICES
	var item:="fish" if b.fish>0 else "produce"
	if uid in dry_goods or kind in Street.GOODS and kind!="Market":
		item="goods"
	if uid=="pier_sushi" and life.w.city.has("life_version"):
		if b.fish<=0:
			if life.w.city.get("avalon",false):MarketSignals.shortage(b,int(life.w.city.get("day",0)))
			return false
		item="fish"
	elif not service and b[item]<=0:
		if life.w.city.get("avalon",false):MarketSignals.shortage(b,int(life.w.city.get("day",0)))
		return false
	# Hold the last four portions for the evening shift.
	if not life.w.city.has("life_version") and uid in coast and item=="fish" and life.bus_routes>0 and not passenger and b.fish<=4:
		if b.produce<=0:
			return false
		item="produce"
	if customer.is_empty() and life.w.city.has("life_version"):
		preload("res://scripts/world/citizen_life.gd").post(life.w.city,wallet,-amount,life.title(o))
		b.visits=int(b.get("visits",0))+1
		if b.visits==3:log_event(life.title(o)+" welcomes you as a regular",uid)
	elif not wallet.is_empty():wallet.cash-=amount
	if customer.is_empty() and not service:
		var product:String=title if title else Street.items(life.venue(o),life.title(o))[choice]
		var bag:Dictionary=wallet.get_or_add("inventory",{})
		bag[product]=int(bag.get(product,0))+1
	if not service:b[item]-=1
	b.sales+=1
	if life.w.city.get("avalon",false):MarketSignals.sale(b,int(life.w.city.get("day",0)),amount)
	if kind in Street.FOOD or kind in Street.GOODS:
		receipt(uid,title if title else Street.items(kind,life.title(o))[choice],amount)
	var game=life.get_tree().current_scene
	if uid=="pier_sushi" and customer!="" and game.cinema.room_uid==uid and player().get("on_duty",false):
		var worker=player()
		worker.served=int(worker.get("served",0))+1
		if life.w.city.has("story"):game.hud.phone.tale.event("order")
		if worker.served>=3:
			worker.served=0
			worker.on_duty=false
			preload("res://scripts/world/citizen_life.gd").pay(game,"Restaurant",75)
			log_event("Eddie's dinner service completed",uid)
	if game.cinema.room and game.cinema.room_uid==uid:
		game.soundscape.play("Interiors_Cash_Register",Vector3(0,1201,-3.5))
	b.revenue+=amount
	b.gross+=amount
	if not profile.is_empty():
		var basket:Dictionary=profile.get_or_add("purchases",{})
		basket[kind]=int(basket.get(kind,0))+1
	refresh(uid)
	var s:Dictionary=life.get_tree().current_scene.management.state()
	if s.get("active",false):
		s.sales_tax=int(s.get("sales_tax",0))+roundi(amount*0.12)
		if uid in coast and item=="fish" and customer!="":
			s.meals=int(s.get("meals",0))+1
	if b.sales%5==0 and b.sales<=30:
		life.population_changed=true
		log_event("%s added a job" % life.title(life.w.get_object(uid)),uid)
	if uid in coast:
		log_event("%s bought %s • $%d" % [customer if customer!="" else "You",item,amount],uid)
	return true

func player() -> Dictionary:
	var p:Dictionary=life.w.city.get_or_add("player",{})
	p.get_or_add("cash",1800)
	return p

func refresh(uid:String) -> void:
	for update in displays.get(uid,[]):update.call()

func price(uid:String,index:=0,kind:="") -> int:
	if kind=="" and life.w.get_object(uid):kind=life.venue(life.w.get_object(uid))
	var b:=book(uid)
	var stock:int=b.fish+b.produce if kind in Street.FOOD or kind=="Market" else b.goods
	if kind in preload("res://scripts/world/venues.gd").SERVICES:stock=10
	if kind=="Dispensary":
		var catalog:=Street.shop(life.title(life.w.get_object(uid)))
		return maxi(1,catalog[2][index]+visitors+int(b.get("markup",0)))
	var base:int={"Coffee":5,"Donuts":4,"Bakery":6,"Ice cream":5,"Pizza":14,"Burgers":11,"Noodles":12}.get(kind,18 if kind in Street.FOOD else 7)
	return maxi(1,base+[0,2,-1][index]+visitors+int(b.get("markup",0))+(3 if stock<5 else 0))

func choose(a:Dictionary,options:Array) -> String:
	var winner:String=a.home
	var best:=-INF
	var start:int=a.index%options.size()
	for i in mini(12,options.size()):
		var uid:String=options[(start+i)%options.size()]
		var b:=book(uid)
		if b.get("closed",false) or uid==a.work:continue
		if price(uid,a.index%3)>a.profile.cash:continue
		var o:PlacedObject=life.w.get_object(uid)
		if not o:continue
		var kind:String=life.venue(o)
		if kind=="Dispensary" and a.profile.get("age",0)<21:continue
		var score:float=10 if kind==a.profile.get("favorite") else 0
		if b.has("franchise"):score+=4.
		if life.w.city.get("avalon",false):score+=MarketSignals.score(b,int(life.w.city.get("day",0)))
		if b.fish+b.produce+b.goods==0:score-=30
		if kind=="Dispensary":
			var preferred:String=preload("res://scripts/world/venues.gd").BRANDS[kind][a.index%3]
			if life.title(o).begins_with(preferred):score+=9.
		score-=price(uid,a.index%3 if kind=="Dispensary" else 0,kind)*(1.6 if a.profile.get("trait")=="Thrifty" else .7)
		score-=o.position.distance_to(life.w.get_object(a.home).position)*.065
		for landmark in life.attractions:
			if o.position.distance_to(preload("res://scripts/world/landmarks.gd").entrance(life.w.get_object(landmark)))<85:
				score+=9 if preload("res://scripts/world/landmarks.gd").active(life.w.city,landmark) else 3
				break
		if score>best:
			best=score
			winner=uid
	return winner

func events(s:Dictionary) -> void:
	var month:=int(s.get("month",life.w.city.get("calendar",0)))
	storm=month%12==9
	visitors=4 if month%12 in [5,6,7] else 0
	for uid in displays:refresh(uid)
	incident=-1
	if month%6==4 and life.graph.get_point_count()>0:
		var ids:PackedInt64Array=life.graph.get_point_ids()
		incident=ids[(month*31)%ids.size()]

func month(s:Dictionary,data:Dictionary) -> void:
	if not is_same(ledger,life.w.city.get("neighborhood",{})):reset()
	events(s)
	if life.started and life.population>0 and not life.dirty:
		settle(s,data)
		if life.w.city.get("avalon",false):life.population_changed=true
	if storm:
		log_event("Storm • fishing suspended, roads slower")
	if incident>=0:
		log_event("Traffic incident • slow approach")
	if int(s.month)%12==5:
		log_event("Summer visitors • $4 premium per sale")
	var awards:Array=ledger.get_or_add("awards",[])
	var tasks:={"First block":s.people>=50,"School run":s.people>=100 and data.coverage.School>0,"Catch of the day":s.get("meals",0)>=5,"Harbor landmark":s.get("meals",0)>=20 and data.happy>=80 and data.coverage.Transit>0}
	for district in data.districts:
		var d:Dictionary=data.districts[district]
		if d.beds>=20 and d.jobs>=5 and d.services>=1 and s.people>=50:
			tasks[district+" village"]=true
	for key in tasks:
		if tasks[key] and not key in awards:
			awards.append(key)
			if life.get_tree().current_scene.soundscape.available("award",900):life.get_tree().current_scene.soundscape.play("Interface_Unlock" if key in ["First block","School run"] else "Interface_Milestone")
			log_event("Achievement • "+key)
			s.cash+=1000

func remember(p:Dictionary,event:String) -> void:
	var history:Array=p.get_or_add("history",[])
	history.push_front("M%d  %s"%[ledger.get("months",0),event])
	if history.size()>36:history.pop_back()

func initialize_person(p:Dictionary,i:int) -> void:
	if p.has("age"):return
	p.age=6+i%11 if i%5==2 else 19+i%44
	p.trait=["Thrifty","Outgoing","Curious","Ambitious"][i%4]
	p.goal=["Open a shop","Become mayor","Start a family","Get promoted"][i%4]
	var favorites:=Street.FOOD.keys()+Street.GOODS.keys()
	if p.age<21:favorites.erase("Dispensary")
	p.favorite=favorites[i%favorites.size()]
	p.cash=120
	p.rank=1
	p.spouse=-1
	p.children=[]
	p.history=[]
	if not ledger.get("births",[]).is_empty():
		var parents:Array=ledger.births.pop_front()
		p.parents=parents
		p.age=0
		p.home=ledger.profiles[str(parents[0])].home
		for parent in parents:
			var adult:Dictionary=ledger.profiles[str(parent)]
			adult.children.append(i)
			remember(adult,"Child born • resident %d"%i)
	remember(p,"Joined the neighborhood")

func district(uid:String) -> String:
	var o:PlacedObject=life.w.get_object(uid)
	return o.extra.get("district","Old town") if o else "Old town"

func settle(s:Dictionary,data:Dictionary) -> void:
	ledger.months=int(ledger.get("months",0))+1
	var player_data:=player()
	var streets:Dictionary=ledger.get_or_add("streets",{})
	var staff:={}
	var vacancies:={}
	for person in life.residents:
		staff[person.work]=int(staff.get(person.work,0))+1
		vacancies[person.home]=int(vacancies.get(person.home,life.capacity(life.w.get_object(person.home),45)))-1
	for uid in life.locations:
		if uid not in vacancies and life.get_tree().current_scene.management.role(life.w.get_object(uid))=="Homes":
			vacancies[uid]=life.capacity(life.w.get_object(uid),45)
	var commerce:={}
	for uid in sources+depots+processors+life.dining+shops:
		var b:=book(uid)
		if b.get("closed",false):continue
		var retail:bool=uid in life.dining or uid in shops

		b.profit=b.gross-b.cost-(6+mini(5,staff.get(uid,0)) if retail else 2)
		b.reserve+=b.profit
		var area:=district(uid)
		commerce[area]=int(commerce.get(area,0))+signi(b.profit)
		b.gross=0
		b.cost=0
		if b.reserve<=0 and retail:
			b.closed=true
			log_event(life.title(life.w.get_object(uid))+" went bankrupt",uid)
			life.invalidate()
			refresh(uid)
		elif b.get("owner","")=="player" and b.profit>0:
			var dividend:=int(b.profit*.5)
			b.reserve-=dividend
			if life.w.city.has("life_version"):
				preload("res://scripts/world/citizen_life.gd").post(life.w.city,player_data,dividend,"Dividend • "+life.title(life.w.get_object(uid)))
			else:player_data.cash+=dividend
	
	for key in data.districts:
		var d:Dictionary=data.districts[key]
		var area:Dictionary=streets.get_or_add(key,{"value":50})
		area.safety=clampi(45+d.services*7+int(s.funding*.2)-int(life.average_queue*30)-(20 if s.cash<0 else 0),0,100)
		area.value=clampi(area.value+clampi(commerce.get(key,0),-3,3)+signi(area.safety-65)+signi(15-s.tax),0,100)
		area.rent=12+int(area.value*.6)
		area.status="Wealthy" if area.value>=75 else ("Neglected" if area.value<=30 else ("Revitalized" if area.get("low",false) else "Stable"))
		if area.value<=30:area.low=true
		for planter in life.landscaping.get(key,[]):
			if is_instance_valid(planter):
				planter.visible=area.status!="Neglected"
				planter.scale.y=1.3 if area.status=="Wealthy" else 1.
	for person in life.residents:
		var p:Dictionary=person.profile
		var area:Dictionary=streets.get(district(person.home),{})
		if area.is_empty():continue
		if ledger.months%12==0:
			if not life.w.city.has("life_version"):p.age+=1
			if p.age>=21 and p.spouse<0 and p.friend in p.family:
				for j in range(5,mini(19,life.residents.size())):
					var candidate:Dictionary=life.residents[(person.index+j)%life.residents.size()]
					if candidate.profile.age<21 or candidate.profile.spouse>=0 or candidate.home==person.home or candidate.profile.friend not in candidate.profile.family:continue
					if related(p,candidate.profile,person.index,candidate.index):continue
					p.met=ledger.months
					candidate.profile.met=ledger.months
					p.friend=candidate.index
					candidate.profile.friend=person.index
					remember(p,"Met "+candidate.title)
					remember(candidate.profile,"Met "+p.title)
					break
			if p.age==5:life.invalidate()
			if p.age==18:
				remember(p,"Came of age")
				life.invalidate()
			if p.age>=21 and p.spouse<0 and p.friend<life.residents.size() and p.get("met",-1)!=ledger.months:
				var other:Dictionary=life.residents[p.friend].profile
				if other.age>=21 and other.spouse<0 and other.friend==person.index and p.friend not in p.family and not related(p,other,person.index,p.friend):
					p.spouse=p.friend
					other.spouse=person.index
					remember(p,"Married "+other.title)
					remember(other,"Married "+person.title)
			elif p.spouse>person.index and p.spouse<life.residents.size() and p.children.size()<2 and p.age<50:
				var births:Array=ledger.get_or_add("births",[])
				var needed:int=ledger.profiles.size()+births.size()+1
				if births.size()<4 and needed<=data.beds and not births.any(func(pair):return pair[0]==person.index):
					births.append([person.index,p.spouse])
					s.people=maxi(needed,s.people)
					life.population_changed=true
		if person.child:
			if person.work!="" and not p.has("school"):
				p.school=person.work
				remember(p,"Enrolled at "+life.title(life.w.get_object(person.work)))
			p.cash+=8
			continue
		if person.work!="":
			p.tenure=int(p.get("tenure",0))+1
			if p.tenure%(6 if p.trait=="Ambitious" else 12)==0 and p.rank<5:
				p.rank+=1
				remember(p,"Promoted to grade %d"%p.rank)
			p.cash+=roundi((70+15*p.rank)*(1-s.tax*.01))
		if p.has("shop"):
			var store:=book(p.shop)
			if store.get("owner","")==str(person.index) and store.get("profit",0)>0:
				var payout:=int(store.profit*.5)
				store.reserve-=payout
				p.cash+=payout
		p.cash-=area.rent
		if p.goal=="Become mayor" and p.rank>=4 and ledger.months%48==0 and ledger.get("mayor",-1)!=person.index and ledger.get("election",-1)!=ledger.months:
			ledger.mayor=person.index
			ledger.election=ledger.months
			remember(p,"Elected mayor")
			log_event(p.title+" elected mayor")
		if p.goal=="Open a shop" and p.cash>=700 and not p.has("shop"):
			for uid in shops+life.dining:
				var store:=book(uid)
				if not store.has("owner") and not store.get("closed",false):
					p.shop=uid
					p.cash-=500
					store.owner=str(person.index)
					store.reserve+=500
					remember(p,"Bought "+life.title(life.w.get_object(uid)))
					break
		if (ledger.months+person.index)%6==0:
			var best:=housing(person.home,person,streets)+12
			var choice:String=person.home
			for uid in vacancies:
				if vacancies[uid]<=0:continue
				var score:=housing(uid,person,streets)
				if score>best:
					best=score
					choice=uid
			if choice!=person.home:
				vacancies[choice]-=1
				vacancies[person.home]+=1
				p.home=choice
				remember(p,"Moved to "+district(choice))
				life.population_changed=true

func housing(uid:String,person:Dictionary,areas:Dictionary) -> float:
	var d:Dictionary=areas.get(district(uid),{})
	if d.is_empty():return -INF
	var score:float=d.safety-d.rent*(1.5 if person.work=="" or person.profile.cash<80 else .45)
	if person.work!="":
		var path:PackedVector3Array=life.graph.get_point_path(life.locations[uid],life.locations[person.work])
		if path.is_empty():return -INF
		for i in range(1,path.size()):score-=path[i].distance_to(path[i-1])*.18
	return score

func related(a:Dictionary,b:Dictionary,i:int,j:int) -> bool:
	var parents:Array=a.get("parents",[])
	var others:Array=b.get("parents",[])
	return i==j or j in parents or i in others or parents.any(func(id):return id in others)


func export_surplus(port) -> void:
	var room:=16
	for uid in depots:
		var b:=book(uid)
		if not b.get("exports",false) or b.produce<=12:continue
		var units:=mini(room,b.produce-12)
		b.produce-=units
		room-=units
		var rate:=7+int(ledger.get("months",0))%3
		b.gross+=units*rate
		b.revenue+=units*rate
		port.earn(units,units,"regional exports")
		log_event("Port exported %d portions to Bay County at $%d each"%[units,rate],uid)
		if room==0:break

