extends RefCounted
const Factions=preload("res://scripts/meridian/factions.gd")
const Book=preload("res://scripts/story/avalon_book.gd")
const Programs=preload("res://scripts/meridian/city_programs.gd")
const Paths=preload("res://scripts/meridian/career_paths.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const Football=preload("res://scripts/meridian/football.gd")
const Life=preload("res://scripts/world/citizen_life.gd")
var district=""
var phone
var episode=preload("res://scripts/meridian/episode_page.gd").new()
var venues=preload("res://scripts/meridian/venue_page.gd").new()

func setup(owner) -> void:
	phone=owner
	venues.setup(self)
	episode.setup(self)
func open_page(tab: String) -> void:
	var city: Dictionary=phone.hud.ed.world.city
	if not city.get("avalon",false):return
	var sim:=City.state(city)
	match tab:
		"City pulse":
			phone.note("NEW AVALON • LIVING CITY",true)
			if not sim.governance.is_empty():
				phone.note("Ratified civic plan • "+preload("res://scripts/meridian/endings.gd").LABELS.get(sim.governance.civic,sim.governance.civic))
			phone.note("Current weather: "+("Storm restrictions" if phone.main.life.trade.storm else ("Rain" if float(phone.hud.ed.world.water.setting("rain"))>.05 else "Normal conditions")))
			phone.note("Seasonal calendar: "+(sim.festival if sim.festival!="" else "No scheduled festival today"))
			phone.note("Affiliation: "+(sim.affiliation if sim.affiliation!="" else "Independent / undecided"))
			if not sim.governance.is_empty():phone.action("Afterword • ongoing assignments",phone.open.bind("Afterword"))
			phone.action("Residents & schedules",phone.open.bind("Resident directory"))
			phone.action("Emergency recovery",phone.open.bind("Recovery"))
			phone.action("Football • Sunday scores and fixtures",phone.open.bind("Football"))
			phone.action("Destinations • activities and attractions",phone.open.bind("Destination calendar"))
			phone.action("Jobs • career progression",phone.open.bind("Jobs"))
			phone.action("Career contacts • contracts and standing",phone.open.bind("Career contacts"))
			phone.action("Business management",phone.panel.bind(1))
			for job in sim.career:
				var row: Dictionary=sim.career[job]
				phone.note("%s • %d shifts • Grade %d • $%d recorded pay"%[job,row.shifts,row.grade,row.earnings])
			if not sim.case_reviews.is_empty():
				phone.note("Investigation docket • private player records",true)
				for review in sim.case_reviews.values():
					phone.note("%s • %s • %s"%[review.district,review.title,review.phase])
			phone.note("Recent city records",true)
			for e in sim.events.slice(0,12):phone.note("Day %d • %s"%[int(e.day)+1,e.text])
		"Resident directory":show_residents()
		"Recovery":show_recovery(sim)
		"Football":show_league(sim,int(city.get("day",0)))
		"Destination calendar":show_destinations(city,sim)
		"Career contacts":show_contacts(sim)
		"Afterword":show_programs(sim)
		"Game plan":show_game_plan(sim,int(city.get("day",0)))
		"Football practice":venues.show_practice()
		"Music career":venues.show_music()
		"Continuing story":episode.show_episode()

func show_residents() -> void:
	var roster:=City.residents()
	phone.note("Resident directory • authored schedules",true)
	phone.note("116 named resident profiles. These are schedule records, not a claim that every resident has a streamed physical actor. Use Neighbors for live existing residents.")
	phone.action("Live Neighbors",phone.panel.bind(0))
	var districts: Array=[]
	for person in roster:
		if person.district not in districts:districts.append(person.district)
	if district=="":
		for d in districts:phone.action(d,select_district.bind(d))
		return
	phone.action("‹ All districts",select_district.bind(""))
	phone.note(district,true)
	for person in roster:
		if person.district!=district:continue
		phone.note(person.name+" • "+person.tier,true)
		phone.note(City.schedule(person,phone.cam.hour,phone.main.life.trade.storm))
		phone.note(person.motivation)

func select_district(value: String) -> void:
	district=value
	phone.open("Resident directory")

func show_recovery(sim: Dictionary) -> void:
	phone.note("Emergency recovery • operations follow-up",true)
	phone.note("Dispatch and response vehicles use native Operations. Eligible physical damage persists until native reconstruction crews finish; other incidents retain municipal recovery records.")
	var day: int=phone.hud.ed.world.city.get("day",0)
	phone.note("Completed physical contractor rebuilds • "+str(Programs.data(sim).counts.get("physical_rebuild",0)))
	if sim.repairs.is_empty():phone.note("No recorded Meridian recovery incidents.")
	for id in sim.repairs.keys():
		var row: Dictionary=sim.repairs[id]
		phone.note("%s • %s • %s"%[row.get("district","Citywide"),row.type,row.phase.replace("_"," ")],true)
		if row.phase=="assessment":
			phone.note("Assessment ready on day %d • estimated $%d"%[int(row.ready_day)+1,row.cost])
			if day>=int(row.ready_day):
				phone.action("Sponsor recovery • $%d"%row.cost,fund.bind(str(id)))
		elif row.phase=="work_scheduled":
			phone.note("Contractor dispatch eligible day %d; closes after actual reconstruction."%(int(row.ready_day)+1) if row.has("physical_uid") else "Municipal work completes day %d"%(int(row.ready_day)+1))
		if row.has("physical_uid") and row.phase!="closed":
			var parcel=phone.hud.ed.world.get_object(row.physical_uid)
			if parcel:phone.note("Closed parcel • "+parcel.display_name)

func fund(id: String) -> void:
	var city: Dictionary=phone.hud.ed.world.city
	var p: Dictionary=phone.main.life.trade.player()
	var sim:=City.state(city)
	var cost:=City.fund(sim,id,int(p.cash),int(city.day))
	if cost==0:return phone.change("Recovery is not ready, already funded, or funds are insufficient.")
	Life.post(city,p,-cost,"Emergency recovery sponsorship")
	var budget: Dictionary=city.get("economy",{})
	if budget.get("active",false):budget.cash=int(budget.get("cash",0))+cost
	phone.main.life.trade.log_event("Recovery sponsored • "+sim.repairs[id].type)
	phone.hud.ed.history.mark_dirty()
	if phone.tale.active():phone.tale.dirty()
	phone.open("Recovery")

func show_league(sim: Dictionary, day: int) -> void:
	var league:=Football.state(sim)
	var season_num:=int(day/Football.DAYS_PER_SEASON)
	var week:=int((day%Football.DAYS_PER_SEASON)/7)
	var season: Dictionary=league.seasons.get(str(season_num),Football.new_season(season_num))
	phone.note("ATLANTIC CIVIC FOOTBALL LEAGUE",true)
	phone.note("Season %d • Week %d • Sunday %02d:00 • Final scores after %02d:00"%[season_num+1,week+1,Football.KICKOFF,Football.FINAL_HOUR])
	phone.note("Manage Harbor Kings quarter strategies before kickoff and track the official live score.")
	phone.action("Game plan • live play calling",phone.open.bind("Game plan"))
	phone.action("Practice • two-minute drive",phone.open.bind("Football practice"))
	var stadiums:=placed_landmarks("Bowl")
	for o in stadiums:phone.action("Route to "+o.display_name,phone.navigate.bind(o.uid))
	if stadiums.is_empty():phone.note("Metropolitan Stadium is in the asset catalog but is not placed in this world.")
	if int(season.champion)>=0:phone.note("Champion • "+Football.TEAMS[int(season.champion)],true)
	for row in Football.standings(season):
		phone.note("%s • %d-%d-%d  PF %d PA %d"%[Football.TEAMS[row.team],row.wins,row.losses,row.ties,row.pf,row.pa])
	phone.note("Current week's fixtures",true)
	var games:=Football.week_games(season,week)
	for i in games.size():
		var pair: Array=games[i]
		var result: Dictionary=season.results.get("%d:%d"%[week,i],{})
		var score: String=" vs " if result.is_empty() else " %d–%d "%[result.score[0],result.score[1]]
		phone.note(Football.TEAMS[pair[0]]+score+Football.TEAMS[pair[1]])
		if not result.is_empty():
			for side in 2:
				var stat: Dictionary=result.stats[side]
				phone.note("%s • %d passing / %d rushing yards • %d turnovers"%[Football.TEAMS[pair[side]],stat.pass_yards,stat.rush_yards,stat.turnovers])
	var harbor:=Football.roster()
	var totals:=Football.season_players(season)
	phone.note("Harbor Kings • 53-player roster and simulated season totals",true)
	for player in harbor:
		phone.note("#%d %s  •  %s  •  %d OVR"%[player.number,player.name,player.position,player.rating])
		var stats: Dictionary=totals.get(str(int(player.number)),{})
		if not stats.is_empty():
			phone.note("Pass %d / rush %d / receive %d yd • Pass TD %d / rush TD %d / receive TD %d • FG %d"%[stats.passing,stats.rushing,stats.receiving,stats.passing_td,stats.rushing_td,stats.receiving_td,stats.field_goals])

func show_destinations(city: Dictionary, sim: Dictionary) -> void:
	phone.note("DESTINATIONS • New Avalon",true)
	phone.action("Music & live entertainment",phone.open.bind("Nightlife"))
	phone.action("Music career • rehearsals and bookings",phone.open.bind("Music career"))
	phone.action("Marina & watercraft rentals",phone.open.bind("Rentals"))
	phone.action("Bird watching / wildlife field notes",phone.open.bind("Field trips"))
	phone.action("Reef, wreck & cave expeditions",phone.open.bind("Expeditions"))
	phone.action("Football league",phone.open.bind("Football"))
	if phone.tale.active():phone.action("Story / historical investigations",phone.open.bind("Story"))
	for o in placed_landmarks("Lyric"):phone.action("Route to "+o.display_name,phone.navigate.bind(o.uid))
	var aquarium:=placed_landmarks("Lagoon")
	for o in aquarium:phone.action("Route to "+o.display_name,phone.navigate.bind(o.uid))
	var counts: Dictionary=Programs.data(sim).counts
	phone.note("Activity record • %d reef exhibits • %d marine activities • %d music activities • %d wildlife observations"%[counts.get("aquarium",0),counts.get("marine",0),counts.get("music",0),counts.get("wildlife",0)])
	if aquarium.is_empty():phone.note("Blue Lagoon aquarium: existing catalog exhibit system, but no aquarium placement found in this world.")
	phone.note("Seasonal calendar • "+(sim.festival if sim.festival!="" else "No event scheduled today"))
	phone.note("Calendar entries are announcements until a verified venue event is booked.")


func show_contacts(sim: Dictionary) -> void:
	phone.note("Career contacts • persistent reputation",true)
	phone.note("Normal paid job completion advances contact standing; affiliation is separate from conduct.")
	var paths:=Paths.data(sim)
	phone.note("Legitimate • "+Paths.tier(int(paths.lawful))+" / Street • "+Paths.tier(int(paths.street))+" / Scrutiny "+str(paths.scrutiny))
	var orgs:=Factions.data(sim)
	for id in Factions.GROUPS:
		var group: Dictionary=Factions.GROUPS[id]
		var standing:Dictionary=orgs.standing.get(id,{})
		var territory:Dictionary=orgs.districts.get(group.district,{})
		phone.note("%s • %s • standing %d • district scrutiny %d"%[group.name,group.district,standing.get("trust",0),territory.get("scrutiny",0)])
	phone.note("Active road patrol units • "+str(phone.main.life.cars.filter(func(a):return a.get("vehicle","")=="patrol").size()))
	for id in paths.cases:
		var row: Dictionary=paths.cases[id]
		phone.note(row.subject+" • "+row.status)
		if row.status=="review":
			if near_hearing():
				phone.action("Attend review • cooperate",resolve_case.bind(str(id),"cooperate"))
				phone.action("Attend review • withdraw",resolve_case.bind(str(id),"withdraw"))
			else:
				phone.note("Visit the civic district to meet the review liaison.")
				if phone.hud.ed.world.get_object("avalon_Capitol"):phone.action("Route to Council",phone.navigate.bind("avalon_Capitol"))
	phone.note("Disputed authorizations are fictional investigation records; no automatic arrest, payout or conviction.")
	if not sim.contract.is_empty():
		phone.note("%s • %s • complete one paid shift"%[sim.contract.route,sim.contract.job])
		phone.action("Open Jobs",phone.open.bind("Jobs"))
		phone.action("Decline contact contract",cancel_contact)
		return
	var routes: Array=["independent"]
	if sim.affiliation in ["law","street"]:routes.append(sim.affiliation)
	for route in routes:
		var row: Dictionary=sim.route_progress.get(route,{"completed":0,"reputation":0})
		phone.note("%s • %d completed • standing %d"%[route.capitalize(),row.completed,row.reputation],true)
		for job in City.ROUTES[route]:
			phone.action("Accept "+job+" contract",accept_contact.bind(route,job,"ordinary"))
			if route=="street" and Paths.available(sim,route,"questionable"):
				phone.action("Accept disputed "+job+" contract",accept_contact.bind(route,job,"questionable"))

func accept_contact(route: String, job: String, conduct: String="ordinary") -> void:
	var p: Dictionary=phone.main.life.trade.player()
	if not phone.cam.shift.is_empty() or p.has("order") or p.get("on_duty",false):return phone.change("Finish the current shift or order first.")
	var city: Dictionary=phone.hud.ed.world.city
	var rank: int=p.get("rank_by_job",{}).get(job,0)
	if not City.start_contract(City.state(city),route,job,rank,int(city.day),conduct):return phone.change("Contract unavailable.")
	p.offer=job
	phone.hud.ed.history.mark_dirty()
	if phone.tale.active():phone.tale.dirty()
	phone.open("Jobs")

func cancel_contact() -> void:
	var city: Dictionary=phone.hud.ed.world.city
	if not City.cancel_contract(City.state(city),int(city.day)):return
	phone.hud.ed.history.mark_dirty()
	if phone.tale.active():phone.tale.dirty()
	phone.open("Career contacts")

func placed_landmarks(key: String) -> Array:
	var found: Array=[]
	for o in phone.hud.ed.world.objects.values():
		if o.visible and o.asset_id=="@site/Landmark/"+key:found.append(o)
	return found

func changed(tab: String) -> void:
	phone.hud.ed.history.mark_dirty()
	if phone.tale.active():phone.tale.dirty()
	phone.open(tab)

func near_hearing()->bool:
	if phone.cam.room:return phone.cam.room_uid=="avalon_Capitol"
	return phone.cam.mode=="Walk" and phone.cam.current.distance_to(Book.MAP.Council)<15.

func resolve_case(id: String, action: String) -> void:
	if not near_hearing():return
	var city: Dictionary=phone.hud.ed.world.city
	if Paths.respond(City.state(city),id,action,int(city.day)):changed("Career contacts")

func show_programs(sim: Dictionary) -> void:
	phone.note("AFTERWORD • community assignments",true)
	phone.action("Continuing story • ending-specific episode",phone.open.bind("Continuing story"))
	if sim.governance.is_empty():
		phone.note("Available after the main story's civic resolution.")
		return
	var data:=Programs.data(sim)
	for name in Programs.PROGRAMS:
		var spec: Dictionary=Programs.PROGRAMS[name]
		var row: Dictionary=data.assignments.get(name,{})
		phone.note(name+" • "+str(data.credits.get(name,0))+" completed",true)
		phone.note(spec.description)
		if row.get("status","")=="active":
			var n:=Programs.progress(sim,name)
			phone.note("%d / %d"%[mini(n,int(spec.target)),spec.target])
			if n>=int(spec.target):phone.action("Acknowledge completion",program_action.bind(name,true))
			else:phone.action("Open "+spec.app,phone.open.bind(spec.app))
		else:phone.action("Start assignment",program_action.bind(name,false))

func program_action(name: String, acknowledge: bool) -> void:
	var city: Dictionary=phone.hud.ed.world.city
	var sim:=City.state(city)
	var accepted:=Programs.acknowledge(sim,name,int(city.day)) if acknowledge else Programs.accept(sim,name,int(city.day))
	if accepted:
		if acknowledge:
			City.add_event(sim,"afterword:%s:%d"%[name,Programs.data(sim).credits[name]],int(city.day),name+" assignment completed")
			phone.main.life.trade.log_event(name+" assignment completed")
		changed("Afterword")

func show_game_plan(sim: Dictionary, day: int) -> void:
	var league:=Football.state(sim)
	var number:=int(day/Football.DAYS_PER_SEASON)
	var week:=int((day%Football.DAYS_PER_SEASON)/7)
	var season: Dictionary=league.seasons.get(str(number),Football.new_season(number))
	var index:=Football.harbor_fixture(season,week)
	phone.note("HARBOR KINGS • Coach's game plan",true)
	if index<0:
		phone.note("No Harbor Kings fixture this week.")
		return
	var pair: Array=Football.week_games(season,week)[index]
	var key: String="%d:%d"%[week,index]
	var result: Dictionary=season.results.get(key,{})
	var plans: Dictionary=season.get("plans",{}).get(key,{})
	var hour: float=phone.cam.hour
	var drives:=Football.live_drives(season,day,hour)
	var scores: Array=[0,0]
	for drive in drives:scores[pair.find(int(drive.team))]+=int(drive.points)
	phone.note("%s %d – %d %s"%[Football.TEAMS[pair[0]],scores[0],scores[1],Football.TEAMS[pair[1]]],true)
	phone.note("Final" if not result.is_empty() else ("Live • %d drives"%drives.size() if day%7==6 and hour>=Football.KICKOFF else "Sunday 13:00 kickoff"))
	phone.note("Air attack favors passing; ground control favors rushing; aggressive play raises risk and reward. Locked quarters cannot be changed.")
	for q in 4:
		phone.note("Q%d • %s"%[q+1,plans.get(str(q),"Balanced")],true)
		if result.is_empty() and (day%7!=6 or hour<Football.quarter_start(q)):
			for tactic in Football.TACTICS:phone.action(tactic,choose_tactic.bind(q,tactic))
	for drive in drives.slice(maxi(0,drives.size()-6)):
		phone.note("Q%d • %s • %d yd • %s"%[drive.quarter,Football.TEAMS[drive.team],drive.yards,"Turnover" if drive.turnover else str(drive.points)+" pts"])
	phone.action("Refresh score",phone.open.bind("Game plan"))

func choose_tactic(quarter: int,tactic: String) -> void:
	var city: Dictionary=phone.hud.ed.world.city
	if Football.plan(City.state(city),int(city.day),phone.cam.hour,quarter,tactic):changed("Game plan")
	else:phone.change("That quarter is already locked or no fixture is available.")
