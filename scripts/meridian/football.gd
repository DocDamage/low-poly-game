extends RefCounted
## Deterministic professional football with optional Harbor Kings game plans.
## The same official results drive standings, statistics and championships.
const Programs=preload("res://scripts/meridian/city_programs.gd")
const TACTICS=["Balanced","Air attack","Ground control","Aggressive"]
const TEAMS = ["Harbor Kings","Granite City Foundry","Ashport Breakers","Cedar Valley Stags","Lakebridge Ospreys","Iron Bay Riveters","Fairpoint Foxes","Northgate Comets"]
const DAYS_PER_SEASON = 112
const KICKOFF = 13
const FINAL_HOUR = 16
const ROSTER = "res://data/meridian/harbor_kings.json"
static var named_roster: Array=[]

static func fixtures() -> Array:
	var ring = [0,1,2,3,4,5,6,7]
	var weeks: Array = []
	for week in 7:
		var games: Array = []
		for i in 4:
			var a: int = ring[i]
			var b: int = ring[7-i]
			games.append([b,a] if (week+i)%2 else [a,b])
		weeks.append(games)
		var last = ring.pop_back()
		ring.insert(1,last)
	for week in 7:
		var reversed: Array = []
		for game in weeks[week]:reversed.append([game[1],game[0]])
		weeks.append(reversed)
	return weeks

static func new_season(number: int) -> Dictionary:
	return {"number":number,"results":{},"champion":-1}

static func state(sim: Dictionary) -> Dictionary:
	return sim.get_or_add("football",{"seasons":{},"last_day":-1})

static func drive(rng: RandomNumberGenerator, rating: int, defense: int) -> Dictionary:
	var roll := rng.randi_range(0,99)+rating-defense
	var yards := clampi(rng.randi_range(4,75)+(rating-defense),0,90)
	var points := 7 if roll>=68 else (3 if roll>=48 else 0)
	return {"points":points,"yards":yards,"pass_yards":int(yards*.62),"rush_yards":yards-int(yards*.62),"turnover":roll<12}

static func match_result(season: int, week: int, index: int, pair: Array, playoff: bool, plans: Dictionary={}) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed=71173+season*17011+week*127+index*13+int(pair[0])*19+int(pair[1])
	var strength=[82,81,78,75,80,77,74,79]
	var scores=[0,0]
	var stats=[{"yards":0,"pass_yards":0,"rush_yards":0,"turnovers":0,"touchdowns":0,"field_goals":0},{"yards":0,"pass_yards":0,"rush_yards":0,"turnovers":0,"touchdowns":0,"field_goals":0}]
	var drives: Array = []
	var player_stats: Dictionary={}
	var harbor_side: int=pair.find(0)
	for n in 24:
		var side:=n%2
		var d:=drive(rng,strength[pair[side]]+(2 if side==0 else 0),strength[pair[1-side]])
		if side==harbor_side:
			var tactic: String=plans.get(str(int(n/6)),"Balanced")
			# Adjust the existing drive, never add a second score or team.
			var roll:=posmod(season*31+week*17+n*53+index*23,100)
			match tactic:
				"Air attack":
					d.pass_yards=int(d.yards*.82)
					d.rush_yards=d.yards-d.pass_yards
					if roll<15:d.points=0;d.turnover=true
					elif roll>80 and not d.turnover:d.points=7
				"Ground control":
					d.rush_yards=int(d.yards*.73)
					d.pass_yards=d.yards-d.rush_yards
					if d.turnover and roll<50:d.turnover=false
					if d.points==0 and not d.turnover and roll>=70:d.points=3
				"Aggressive":
					if roll<23:d.points=0;d.turnover=true
					elif roll>=72 and not d.turnover:d.points=7
		scores[side]+=d.points
		for key in ["yards","pass_yards","rush_yards"]:stats[side][key]+=d[key]
		stats[side].turnovers+=int(d.turnover)
		if d.points==7:stats[side].touchdowns+=1
		elif d.points==3:stats[side].field_goals+=1
		drives.append({"quarter":1+int(n/6),"team":pair[side],"points":d.points,"yards":d.yards,"turnover":d.turnover})
		if side==harbor_side:credit_drive(player_stats,d,rng)
	if playoff and scores[0]==scores[1]:
		var side:=rng.randi_range(0,1)
		scores[side]+=3
		stats[side].field_goals+=1
		if side==harbor_side:credit_drive(player_stats,{"pass_yards":0,"rush_yards":0,"points":3},rng)
		drives.append({"quarter":5,"team":pair[side],"points":3,"yards":0,"turnover":false})
	var winner:int=pair[0] if scores[0]>scores[1] else (pair[1] if scores[1]>scores[0] else -1)
	return {"week":week,"home":pair[0],"away":pair[1],"score":scores,"stats":stats,"drives":drives,"winner":winner,"harbor_players":player_stats}

static func standings(season: Dictionary) -> Array:
	var table: Array = []
	for team in TEAMS.size():table.append({"team":team,"wins":0,"losses":0,"ties":0,"pf":0,"pa":0})
	for result in season.results.values():
		if int(result.week)>=14:continue
		for i in 2:
			var row: Dictionary=table[int(result.home) if i==0 else int(result.away)]
			row.pf+=int(result.score[i])
			row.pa+=int(result.score[1-i])
			if result.score[i]>result.score[1-i]:row.wins+=1
			elif result.score[i]<result.score[1-i]:row.losses+=1
			else:row.ties+=1
	# Deterministic standings: winning percentage (equal games at end), point differential, PF, team ID.
	table.sort_custom(func(a,b):
		var ascore: int=2*int(a.wins)+int(a.ties)
		var bscore: int=2*int(b.wins)+int(b.ties)
		if ascore!=bscore:return ascore>bscore
		if a.pf-a.pa!=b.pf-b.pa:return a.pf-a.pa>b.pf-b.pa
		if a.pf!=b.pf:return a.pf>b.pf
		return a.team<b.team)
	return table

static func week_games(season: Dictionary, week: int) -> Array:
	if week<14:return fixtures()[week]
	if week==14:
		var s:=standings(season)
		return [[s[0].team,s[3].team],[s[1].team,s[2].team]]
	if week==15 and season.results.has("14:0") and season.results.has("14:1"):
		var first: int=season.results["14:0"].winner
		var second: int=season.results["14:1"].winner
		var ranking:=standings(season).map(func(row):return row.team)
		return [[first,second] if ranking.find(first)<ranking.find(second) else [second,first]]
	return []

static func advance(sim: Dictionary, day: int, hour: float) -> Array:
	var league:=state(sim)
	var notices: Array=[]
	# Catch up skipped days, but don't resolve today's fixture before kickoff.
	var first:=maxi(maxi(0,day-day%DAYS_PER_SEASON-DAYS_PER_SEASON*3),int(league.last_day))
	for date in range(first,day+1):
		if date%7!=6 or (date==day and hour<FINAL_HOUR):continue
		var number:=int(date/DAYS_PER_SEASON)
		var week:=int((date%DAYS_PER_SEASON)/7)
		var season: Dictionary=league.seasons.get_or_add(str(number),new_season(number))
		var games:=week_games(season,week)
		for i in games.size():
			var key: String="%d:%d"%[week,i]
			if season.results.has(key):continue
			var plans: Dictionary=season.get("plans",{}).get(key,{})
			var match_data:=match_result(number,week,i,games[i],week>=14,plans)
			if not plans.is_empty() and 0 in games[i]:
				Programs.credit(sim,"football:managed",str(number)+":"+key,date)
			match_data["plans"]=plans.duplicate()
			season.results[key]=match_data
			if week==15:season.champion=match_data.winner
			if 0 in games[i] or week==15:
				notices.append("Football • %s %d–%d %s"%[TEAMS[match_data.home],match_data.score[0],match_data.score[1],TEAMS[match_data.away]])
		# Keep last four seasons; old scores are not used for current standings.
		if number>3:league.seasons.erase(str(number-4))
	league.last_day=day
	return notices

static func roster() -> Array:
	if named_roster.is_empty():
		var data=JSON.parse_string(FileAccess.get_file_as_string(ROSTER))
		if data is Array:named_roster=data
	return named_roster

static func pick(positions: Array, rng: RandomNumberGenerator) -> Dictionary:
	var candidates:=roster().filter(func(p):return p.position in positions)
	if candidates.is_empty():return {}
	return candidates[rng.randi_range(0,candidates.size()-1)]

static func player_row(stats: Dictionary, athlete: Dictionary) -> Dictionary:
	var key:=str(int(athlete.number))
	return stats.get_or_add(key,{"passing":0,"rushing":0,"receiving":0,"passing_td":0,"rushing_td":0,"receiving_td":0,"field_goals":0})

static func credit_drive(stats: Dictionary, d: Dictionary, rng: RandomNumberGenerator) -> void:
	var qb:=pick(["QB"],rng)
	var runner:=pick(["RB","FB"],rng)
	var receiver:=pick(["WR","TE"],rng)
	var kicker:=pick(["K"],rng)
	if qb.is_empty() or runner.is_empty() or receiver.is_empty() or kicker.is_empty():return
	var pass_row:=player_row(stats,qb)
	var rush_row:=player_row(stats,runner)
	var receive_row:=player_row(stats,receiver)
	pass_row.passing+=int(d.pass_yards)
	rush_row.rushing+=int(d.rush_yards)
	receive_row.receiving+=int(d.pass_yards)
	if int(d.points)==7:
		if rng.randi_range(0,1)==0:
			pass_row.passing_td+=1
			receive_row.receiving_td+=1
		else:rush_row.rushing_td+=1
	elif int(d.points)==3:
		player_row(stats,kicker).field_goals+=1

static func season_players(season: Dictionary) -> Dictionary:
	var totals: Dictionary={}
	for result in season.results.values():
		for jersey in result.get("harbor_players",{}):
			var stats: Dictionary=result.harbor_players[jersey]
			var row: Dictionary=totals.get_or_add(jersey,{})
			for stat in stats:row[stat]=int(row.get(stat,0))+int(stats[stat])
	return totals

## Plans may be edited before their quarter begins, never after its deadline.
## The date/clock come from the single city simulation, not wall time.
static func harbor_fixture(season: Dictionary, week: int) -> int:
	var games:=week_games(season,week)
	for i in games.size():
		if 0 in games[i]:return i
	return -1

static func quarter_start(q: int) -> float:
	return KICKOFF+q*.75

static func plan(sim: Dictionary, day: int, hour: float, quarter: int, tactic: String) -> bool:
	if quarter<0 or quarter>=4 or tactic not in TACTICS:return false
	var number:=int(day/DAYS_PER_SEASON)
	var week:=int((day%DAYS_PER_SEASON)/7)
	var league:=state(sim)
	var season: Dictionary=league.seasons.get_or_add(str(number),new_season(number))
	var i:=harbor_fixture(season,week)
	if i<0:return false
	var key: String="%d:%d"%[week,i]
	if season.results.has(key) or (day%7==6 and hour>=quarter_start(quarter)):return false
	season.get_or_add("plans",{}).get_or_add(key,{})[str(quarter)]=tactic
	return true

static func live_drives(season: Dictionary, day: int, hour: float) -> Array:
	var week:=int((day%DAYS_PER_SEASON)/7)
	var i:=harbor_fixture(season,week)
	if i<0:return []
	var key: String="%d:%d"%[week,i]
	if season.results.has(key):return season.results[key].drives
	if day%7!=6 or hour<KICKOFF:return []
	var pair: Array=week_games(season,week)[i]
	var result:=match_result(int(season.number),week,i,pair,week>=14,season.get("plans",{}).get(key,{}))
	return result.drives.slice(0,clampi(int((hour-KICKOFF)*8),0,24))
