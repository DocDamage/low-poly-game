extends RefCounted
const City=preload("res://scripts/meridian/city_state.gd")
const Football=preload("res://scripts/meridian/football.gd")
const Life=preload("res://scripts/world/citizen_life.gd")
var district=""
var phone

func setup(owner) -> void:phone=owner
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
	phone.note("Dispatch, response vehicles and closures are owned by the existing Operations system. Follow-up recovery records are simulated and do not replace actual construction or collapse meshes.")
	var day: int=phone.hud.ed.world.city.get("day",0)
	if sim.repairs.is_empty():phone.note("No recorded Meridian recovery incidents.")
	for id in sim.repairs.keys():
		var row: Dictionary=sim.repairs[id]
		phone.note("%s • %s • %s"%[row.get("district","Citywide"),row.type,row.phase.replace("_"," ")],true)
		if row.phase=="assessment":
			phone.note("Assessment ready on day %d • estimated $%d"%[int(row.ready_day)+1,row.cost])
			if day>=int(row.ready_day):
				phone.action("Sponsor recovery • $%d"%row.cost,fund.bind(str(id)))
		elif row.phase=="work_scheduled":phone.note("Simulated work completes day %d"%(int(row.ready_day)+1))

func fund(id: String) -> void:
	var city: Dictionary=phone.hud.ed.world.city
	var p: Dictionary=phone.main.life.trade.player()
	var sim:=City.state(city)
	var cost:=City.fund(sim,id,int(p.cash),int(city.day))
	if cost==0:return phone.change("Recovery is not ready, already funded, or funds are insufficient.")
	Life.post(city,p,-cost,"Emergency recovery sponsorship")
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
	phone.note("Results are simulated offscreen. Stadium spectator and on-field football gameplay still require a verified stadium and animations.")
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
	phone.action("Marina & watercraft rentals",phone.open.bind("Rentals"))
	phone.action("Bird watching / wildlife field notes",phone.open.bind("Field trips"))
	phone.action("Reef, wreck & cave expeditions",phone.open.bind("Expeditions"))
	phone.action("Football league",phone.open.bind("Football"))
	if phone.tale.active():phone.action("Story / historical investigations",phone.open.bind("Story"))
	var aquarium=false
	for o in phone.hud.ed.world.objects.values():
		if "Aquarium" in o.display_name or "Blue Lagoon" in o.display_name:
			aquarium=true
			phone.action("Route to "+o.display_name,phone.navigate.bind(o.uid))
	if not aquarium:phone.note("Blue Lagoon aquarium: existing catalog exhibit system, but no aquarium placement found in this world.")
	phone.note("Seasonal calendar • "+(sim.festival if sim.festival!="" else "No event scheduled today"))
	phone.note("Calendar entries are announcements until a verified venue event is booked.")


func show_contacts(sim: Dictionary) -> void:
	phone.note("Career contacts • persistent reputation",true)
	phone.note("Normal paid job completion advances contact standing; affiliation is separate from conduct. Street contacts are currently fictional freight/service contracts, not a crime or wanted-level system.")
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
		for job in City.ROUTES[route]:phone.action("Accept "+job+" contract",accept_contact.bind(route,job))

func accept_contact(route: String, job: String) -> void:
	var p: Dictionary=phone.main.life.trade.player()
	if not phone.cam.shift.is_empty() or p.has("order") or p.get("on_duty",false):return phone.change("Finish the current shift or order first.")
	var city: Dictionary=phone.hud.ed.world.city
	var rank: int=p.get("rank_by_job",{}).get(job,0)
	if not City.start_contract(City.state(city),route,job,rank,int(city.day)):return phone.change("Contract unavailable.")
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
