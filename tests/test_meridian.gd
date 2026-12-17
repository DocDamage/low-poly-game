extends SceneTree
const Campaign=preload("res://scripts/meridian/campaign.gd")
const Chapter=preload("res://scripts/meridian/scenes.gd")
const Ending=preload("res://scripts/meridian/endings.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const Football=preload("res://scripts/meridian/football.gd")

var checks=0
var failures=0

func check(value: bool, what: String) -> void:
	checks+=1
	if not value:
		failures+=1
		push_error(what)

func _initialize() -> void:
	var story={"chapter":0,"index":0,"evidence":["legacy"]}
	var d:=Campaign.state(story)
	var list:=Campaign.objectives()
	check(list.size()==168,"168 objectives")
	check(Campaign.missions().size()==56,"56 mission families")
	check(list[20].chapter==1 and list[21].chapter==2 and list[42].chapter==3,"ordered chapter boundaries")
	var old=Campaign.state({"meridian":{"version":1,"enabled":true,"cursor":21,"completed":list.slice(0,21).map(func(x):return x.id),"affiliation":"independent"}})
	check(old.version==3 and Campaign.current(old).id=="M06_O01" and old.completed.size()==21,"old completed chapter continues without replay")
	check(not Campaign.complete(d,"M01_O01","",[],"June",0,0),"cannot advance before Story initializes")
	check(Campaign.adopt(story) and d.enabled and story.story_revision=="meridian","main Story initializes without opt-in")
	check(not Campaign.complete(d,"M02_O01","",[],"June",0,0),"out of order blocked")
	var legacy={"chapter":3,"index":4,"era":0,"evidence":["existing case"]}
	check(not Campaign.adopt(legacy) and legacy.chapter==3 and legacy.index==4,"established legacy save preserved")
	var old_pilot={"chapter":0,"index":0,"era":0,"meridian":{"version":2,"enabled":false,"cursor":63,"completed":list.slice(0,63).map(func(x):return x.id),"affiliation":"law"}}
	check(Campaign.adopt(old_pilot) and old_pilot.meridian.enabled and Campaign.current(old_pilot.meridian).id=="M16_O01","paused pilot migrates into main Story at correct objective")
	var player={"rank_by_job":{"Taxi":3,"Restaurant":0}}
	for i in list.size():
		var current:=Campaign.current(d)
		var scene:=Chapter.row(current.id)
		check(current.id==list[i].id and scene.size()==6,"step order "+current.id)
		check(scene[3] is Array and not scene[3].is_empty(),"nonempty choices "+current.id)
		if current.id=="M02_O02":
			Campaign.start_work(d,player,"Taxi")
			check(not Campaign.paid(d,player),"no credit from prior rank")
			player.rank_by_job.Taxi+=1
			check(Campaign.paid(d,player),"paid rank verifies actual shift")
		if current.id=="M05_O01":
			Campaign.start_work(d,player,"Restaurant")
			check(not Campaign.served(d,player),"unearned restaurant work")
			Campaign.record_activity(d,"fish")
			check(not Campaign.served(d,player),"one catch insufficient")
			Campaign.record_activity(d,"fish")
			check(Campaign.served(d,player),"two actual fish-sale signals")
		check(Campaign.complete(d,current.id,"test",scene[5],scene[1],1,60+i),"complete "+current.id)
		check(not Campaign.complete(d,current.id,"test",scene[5],scene[1],1,60+i),"reject repeated signal "+current.id)
		# WorldIO stores dictionaries as JSON. Exercise numeric roundtrip at every step.
		story=JSON.parse_string(JSON.stringify(story))
		d=Campaign.state(story)
	check(Campaign.current(d).is_empty() and d.completed.size()==168,"eight chapters finished")
	check(story.chapter==0 and story.index==0 and story.evidence==["legacy"],"legacy state untouched")
	check(d.evidence.has("INVESTIGATOR_BACKGROUND_CONFIRMED") and d.evidence.has("R1"),"final proofs")
	var finale:=Ending.state(d)
	finale.passengers_safe=60
	finale.stable=true
	finale.meridian_off=true
	finale.safeguards=true
	finale.public_budget=true
	finale.mercer_active=true
	d.routes={"R2":"street","R3":"street","R4":"street"}
	check(Ending.rating(d)==4,"four corroborated evidence categories")
	for category in Ending.CATEGORIES:
		check(Ending.reviewable(d,category),"reviewable "+category)
	finale.selected=[]
	check(Ending.rating(d)==0 and Ending.civic_lock(d,"green")!="" and Ending.civic_lock(d,"trustee")=="","trustee remains available with limited proof")
	finale.selected=Ending.CATEGORIES.keys()
	check(Ending.civic_lock(d,"shadow")=="","street eligible with active agreement")
	finale.handoff="legal"
	check(Ending.civic_lock(d,"shadow")!="","legal referral revokes street eligibility")
	finale.handoff=""
	check(Ending.personal_lock(d,"bridge")!="","bridge cannot bypass four anchors")
	finale.anchors=Ending.ANCHORS.duplicate()
	d.bonds.June=3
	d.bonds.Ruth=3
	check(Ending.personal_lock(d,"bridge")=="","earned bridge eligible")
	for civic in Ending.CIVIC:
		check(Ending.civic_lock(d,civic)=="","eligible configured civic "+civic)
		for personal in Ending.PERSONAL:
			var trial: Dictionary=d.duplicate(true)
			check(Ending.select_civic(trial,civic) and Ending.select_personal(trial,personal) and Ending.commit(trial,3),"atomic combination "+civic+"/"+personal)
			check(not Ending.commit(trial,4),"duplicate finale rejected")
	var residents:=City.residents()
	var districts={}
	for person in residents:districts[person.district]=true
	check(residents.size()==116 and districts.size()==29,"authored resident directory coverage")
	check(City.schedule({"start":22,"end":6,"job":"night watch"},2,false)=="night watch","overnight shift")
	check(City.schedule(residents[0],10,true)=="Shelter / remote contact","storm schedule")
	var city={"avalon":true,"day":0}
	var sim:=City.state(city)
	City.job(sim,"Taxi",1,55,0)
	City.job(sim,"Taxi",1,55,0)
	check(sim.career.Taxi.earnings==55,"idempotent career event")
	check(not City.start_contract(sim,"street","Delivery",0,0),"street route requires affiliation")
	sim.affiliation="street"
	check(City.start_contract(sim,"street","Delivery",0,0),"accept street contact")
	check(not City.start_contract(sim,"independent","Taxi",1,0),"one contract at a time")
	City.job(sim,"Taxi",2,70,0)
	check(not sim.contract.is_empty(),"wrong job doesn't settle contract")
	City.job(sim,"Delivery",1,65,0)
	check(sim.contract.is_empty() and int(sim.route_progress.street.reputation)==1,"real job settled street contact")
	check(City.start_contract(sim,"independent","Taxi",2,1),"accept independent contact")
	check(City.cancel_contract(sim,1) and int(sim.route_progress.independent.cancelled)==1,"decline contact")
	check(City.observe_weather(sim,1,.9,true)!="","storm bulletin")
	check(City.observe_weather(sim,1,.9,true)=="","no repeated bulletin")
	City.incident_open(sim,1,"Flash flood",[1,0,2],0)
	City.incident_open(sim,1,"Flash flood",[1,0,2],0)
	check(sim.repairs.size()==1,"unique incident")
	check(City.incident_cleared(sim,1,300,0),"assessment")
	check(not City.incident_cleared(sim,1,300,0),"no duplicate assessment")
	check(City.fund(sim,"1",999,0)==0,"wait for assessment")
	check(City.fund(sim,"1",10,1)==0,"insufficient funds")
	check(City.fund(sim,"1",999,1)==105,"valid sponsorship")
	check(City.fund(sim,"1",999,1)==0,"no duplicate debit")
	City.tick(city,2,10)
	check(sim.repairs["1"].phase=="closed","recovery closes")
	check(City.file_review(sim,"M07_O03",{"worker":"sealed"},2,0),"file confidential review")
	check(not City.file_review(sim,"M07_O03",{"worker":"approved_disclosure"},2,1),"cannot refile to expose witness")
	check(City.file_review(sim,"M14_O03",{"resident":"approved_disclosure"},2,1),"file permitted public review")
	City.tick(city,3,8)
	check(sim.case_reviews.M07_O03.phase=="acknowledged" and not sim.event_ids.has("review:M07_O03"),"sealed case acknowledged without public news")
	check(sim.case_reviews.M14_O03.phase=="acknowledged" and sim.event_ids.has("review:M14_O03"),"approved review posts anonymized notice")
	check(sim.district_consequences.Westbrook["review:M14_O03"]=="acknowledged","district docket persists")
	var games:=Football.fixtures()
	var pairs={}
	check(games.size()==14,"14 fixture weeks")
	for week in games:
		var teams={}
		for pair in week:
			pairs["%d:%d"%pair]=true
			teams[pair[0]]=true
			teams[pair[1]]=true
		check(week.size()==4 and teams.size()==8,"four unique games per week")
	check(pairs.size()==56,"full home/away round robin")
	check(Football.roster().size()==53,"53 roster entries")
	var league={}
	check(Football.advance(league,6,12).is_empty(),"before kickoff")
	Football.advance(league,6,16)
	var first=Football.state(league).seasons["0"].results.duplicate(true)
	check(first.size()==4,"four Sunday results")
	Football.advance(league,6,20)
	check(Football.state(league).seasons["0"].results==first,"no duplicate or reroll")
	league=JSON.parse_string(JSON.stringify(league))
	Football.advance(league,111,20)
	var season: Dictionary=Football.state(league).seasons["0"]
	check(season.results.size()==59,"56 regular plus three playoff games")
	check(int(season.champion)>=0,"champion decided")
	var standings:=Football.standings(season)
	for row in standings:check(int(row.wins)+int(row.losses)+int(row.ties)==14,"14 games per team")
	for match_data in season.results.values():
		for side in 2:
			var stat: Dictionary=match_data.stats[side]
			check(int(stat.touchdowns)*7+int(stat.field_goals)*3==int(match_data.score[side]),"box score reconciles")
	for match_data in season.results.values():
		var side: int=[int(match_data.home),int(match_data.away)].find(0)
		if side<0:continue
		var sum_pass=0
		var sum_rush=0
		var sum_receive=0
		var fg=0
		for row in match_data.harbor_players.values():
			sum_pass+=int(row.passing)
			sum_rush+=int(row.rushing)
			sum_receive+=int(row.receiving)
			fg+=int(row.field_goals)
		check(sum_pass==int(match_data.stats[side].pass_yards) and sum_receive==sum_pass,"passing/reception totals reconcile")
		check(sum_rush==int(match_data.stats[side].rush_yards) and fg==int(match_data.stats[side].field_goals),"rushing/field goal totals reconcile")
	print("Meridian: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
