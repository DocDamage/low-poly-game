extends RefCounted

const MeridianCity=preload("res://scripts/meridian/city_state.gd")
const WEEK = 7
const YEAR = 84
const RENT = 175

static func begin(city:Dictionary,p:Dictionary):
	city.get_or_add("life_version",1)
	city.get_or_add("day",0)
	p.get_or_add("needs",{"Energy":100,"Hunger":100,"Hygiene":100,"Mood":80,"Social":80})
	p.get_or_add("properties",[])
	p.get_or_add("groceries",4)
	p.get_or_add("inventory",{})
	p.get_or_add("transactions",[])
	p.get_or_add("balance",p.cash)
	p.get_or_add("rank_by_job",{})
	if city.get("avalon",false) and not p.has("Homes"):
		p.Homes="20c22110ce865"
		p.lease=p.Homes
		p.rent_due=int(city.day)+7

static func record(city:Dictionary,p:Dictionary,source:String):
	var amount=int(p.cash)-int(p.get("balance",p.cash))
	if amount==0:return
	p.balance=p.cash
	p.transactions.push_front({"day":city.day,"source":source,"amount":amount,"balance":p.cash})

static func post(city:Dictionary,p:Dictionary,amount:int,source:String):
	record(city,p,"Local purchase or earnings")
	p.cash+=amount
	record(city,p,source)

static func advance(main,hours:float):
	var city=main.editor.world.city
	var t=main.life.trade
	var p=t.player()
	begin(city,p)
	var previous=main.cinema.hour
	var end=previous+hours
	if city.get("avalon",false) and floori(previous*4)!=floori(end*4):
		var trip=main.hud.phone.trip
		if not trip or not trip.on_campus:
			var start=int(city.day)*1440.+previous*60.
			var term=load("res://scripts/quad/campus/term.gd").new()
			term.settle(p.get_or_add("campus_passport",{}),start,start+hours*60.)
	main.cinema.hour=fposmod(end,24.)
	city.hour=main.cinema.hour
	for key in p.needs:
		var rate=float({"Energy":3,"Hunger":4,"Hygiene":2,"Mood":.6,"Social":1}[key])
		p.needs[key]=maxf(0,float(p.needs[key])-hours*rate)
	for i in floori(end/24.):
		city.day=int(city.day)+1
		if city.has("neighborhood"):city.neighborhood.harvested=[]
		if p.has("lease") and city.day>=p.rent_due:
			p.rent_due+=WEEK
			post(city,p,-RENT,"Apartment rent")
			t.log_event("Rent paid • $175")
		if city.get("avalon",false) and city.day%7==4:t.log_event("Tonight at 20:00 • Concert at Lyric Hall","avalon_Lyric")
		if p.has("pet"):
			p.pet.hunger=maxi(0,p.pet.hunger-20)
		for a in main.life.residents:
			var profile:Dictionary=a.profile
			if not profile.has("age"):continue
			var birthday=int(profile.get_or_add("birthday",(int(a.index)*37+17)%YEAR))
			if city.day%YEAR==birthday:
				profile.age+=1
				if profile.get("trust",0)>=2:t.log_event(a.title+" invites you to a birthday celebration today.")
				if profile.age in [5,18]:main.life.invalidate()
		if city.day%WEEK==0 and main.management.state().get("active",false):
			main.management.month()
		main.editor.history.mark_dirty()
	if city.get("avalon",false):
		var messages:=MeridianCity.tick(city,int(city.day),main.cinema.hour)
		var observed:=MeridianCity.observe_weather(MeridianCity.state(city),int(city.day),float(main.editor.world.water.setting("rain")),t.storm)
		if observed!="":messages.append(observed)
		var ops=main.ops
		if is_instance_valid(ops):
			var emergency:=MeridianCity.storm_response(MeridianCity.state(city),int(city.day),t.storm,ops.records.get("auto",false) and ops.incident.is_empty() and not ops.sites.is_empty())
			if emergency!="":ops.emergency(emergency)
			if emergency!="":main.editor.history.mark_dirty()
		for message in messages:t.log_event(message)
		if not messages.is_empty():main.editor.history.mark_dirty()
	if city.has("story"):main.hud.phone.tale.crossed_seven(previous,hours)
	record(city,p,"Local purchase or earnings")

static func pay(main,duty:String,base:int)->int:
	var city=main.editor.world.city
	var p=main.life.trade.player()
	begin(city,p)
	var count=int(p.rank_by_job.get(duty,0))
	var wage=base+15*mini(5,count/3)
	p.rank_by_job[duty]=count+1
	post(city,p,wage,duty+" shift")
	if city.get("avalon",false):MeridianCity.job(MeridianCity.state(city),duty,count+1,wage,int(city.day))
	if (count+1)%3==0 and count<15:main.life.trade.log_event("Promotion • "+duty)
	main.editor.history.mark_dirty()
	return wage

