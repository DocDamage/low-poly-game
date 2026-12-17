extends SceneTree
const Cut=preload("res://scripts/story/meridian_opening_cut.gd")
const Book=preload("res://scripts/story/avalon_book.gd")
const City=preload("res://scripts/meridian/city_state.gd")
const Practice=preload("res://scripts/meridian/football_practice.gd")
const Music=preload("res://scripts/meridian/music_career.gd")
const Market=preload("res://scripts/meridian/market_signals.gd")
const Factions=preload("res://scripts/meridian/factions.gd")
const Paths=preload("res://scripts/meridian/career_paths.gd")
const Episode=preload("res://scripts/meridian/ending_episode.gd")
const Programs=preload("res://scripts/meridian/city_programs.gd")
var checks=0
var failures=0
func check(ok:bool,msg:String)->void:
	checks+=1
	if not ok:failures+=1;push_error(msg)
func _initialize()->void:
	for cuts in [Cut.short_cut(),Cut.long_cut()]:
		check(cuts[0].id=="lens" and cuts[-1].id=="title","both cuts start on Ruth and close on title")
		var voice:Dictionary={}
		var elapsed:=0.
		for row in cuts:
			check(float(row.seconds)>0.,"positive shot duration")
			if row.has("at"):check(absf(float(row.at)-elapsed)<.001,"absolute cue aligns with edit clock")
			if row.has("anchor"):check(Book.MAP.has(row.anchor),"actual location anchor "+row.anchor)
			if row.has("cameo"):check(Book.PEOPLE.has(row.cameo[0]),"existing actor")
			if row.has("take"):
				check(not voice.has(row.take),"voice cue plays only once")
				voice[row.take]=true
			elapsed+=row.seconds
		check(voice.size()==Cut.voice_windows(cuts).size(),"distinct human take manifest")
	check(absf(Cut.duration(Cut.long_cut())-347.6)<.001,"full song length")
	check(Cut.duration(Cut.short_cut())>60 and Cut.duration(Cut.short_cut())<100,"complete short edit")
	var city:Dictionary={}
	var sim:=City.state(city)
	check(Practice.start(sim,"real_Bowl",5),"start one drive")
	check(not Practice.start(sim,"real_Bowl",5),"can't duplicate drive")
	check(not Practice.play(sim,"different_Bowl","Inside run"),"wrong venue blocked")
	check(not Practice.play(sim,"real_Bowl","Field goal"),"illegal field goal range blocked")
	for i in range(20):
		if Practice.data(sim).drives.result!="":break
		check(Practice.play(sim,"real_Bowl","Short pass"),"real play accepted")
		var a:Dictionary=Practice.data(sim).drives
		check(a.clock>=0 and a.yard>=0 and a.yard<=100 and a.down>=1 and a.down<=4,"gridiron invariants")
	check(Practice.data(sim).drives.result!="" and Practice.data(sim).history.size()==1,"one result")
	check(not Practice.play(sim,"real_Bowl","Punt"),"no duplicate score")
	check(Practice.clear(sim,"real_Bowl"),"completed drill can start again")
	check(not Music.book(sim,"lyric","Lyric",1),"unearned booking blocked")
	for day in [1,2,3]:
		check(Music.record(sim,"lyric","Lyric",day,12.)=="rehearsal","native rehearsal")
		check(Music.record(sim,"lyric","Lyric",day,13.)=="","same day rehearsal cannot farm")
	check(Music.release(sim,3),"earned session record")
	check(not Music.release(sim,3),"repeat release blocked")
	check(Music.book(sim,"lyric","Lyric",3),"book actual venue")
	check(Music.data(sim).booking.day==4,"Friday booking")
	check(Music.tick(sim,4)!="" and Music.tick(sim,4)=="","one announcement")
	check(Music.record(sim,"another_lyric","Lyric",4,20.)=="rehearsal","wrong venue doesn't complete show")
	check(Music.record(sim,"lyric","Lyric",4,18.)=="rehearsal","early doesn't complete show")
	check(Music.record(sim,"lyric","Lyric",4,20.)=="show","actual completed booked session")
	check(Music.record(sim,"lyric","Lyric",4,21.)=="","no second show")
	check(Music.data(sim).shows.size()==1,"real completed music booking")
	var book={}
	for i in 6:Market.sale(book,4,8)
	for i in 9:Market.shortage(book,4)
	Market.delivery(book,4,20)
	check(Market.weekly(book,4).sales==6 and Market.weekly(book,4).receipts==48 and Market.weekly(book,4).delivered==20,"native market metrics")
	check(Market.demand_grade(book,4)=="Supply constrained","real scarcity signal")
	check(Market.weekly(book,12).sales==0,"old demand excluded")
	sim.affiliation="street"
	check(City.start_contract(sim,"street","Delivery",0,5,"questionable"),"street contract")
	City.job(sim,"Delivery",1,75,5)
	check(Factions.data(sim).standing.mercer.contracts==1 and Factions.data(sim).districts.Waterfront.scrutiny==2,"real shift affects fictional organization")
	City.tick(city,6,8.)
	var id:String=Paths.data(sim).cases.keys()[0]
	check(Paths.respond(sim,id,"cooperate",6),"actual review")
	check(Factions.data(sim).hearings[id].status=="referred" and Factions.data(sim).districts.Waterfront.scrutiny==1,"consequence persistent")
	City.incident_open(sim,12,"Flash flood",[0,0,0],6)
	check(City.incident_cleared(sim,12,300,6),"actual response cleared")
	check(City.physical_damage(sim,"12","real_lot"),"eligible physical closure")
	check(not City.physical_damage(sim,"12","another_lot"),"cannot duplicate closure")
	check(City.fund(sim,"12",10000,7)>0,"funded once")
	City.tick(city,8,9.)
	check(sim.repairs["12"].phase=="work_scheduled","physical repair not auto-closed by clock")
	check(not City.physical_closed(sim,"12","wrong_lot",8),"wrong parcel cannot restore")
	check(City.physical_closed(sim,"12","real_lot",8),"real rebuild closes once")
	check(not City.physical_closed(sim,"12","real_lot",8),"duplicate rebuild rejected")
	for civic in Episode.EPISODES:
		var s:=City.state({})
		check(City.commit_governance(s,{"civic":civic,"personal":"present","day":0}),"civic resolution")
		var spec:=Episode.spec(s)
		Programs.credit(s,spec.event,"old",0)
		check(Episode.begin(s,1,0),"scripted branch accepted")
		check(Episode.progress(s)==0 and not Episode.close(s,1,0),"old credits can't finish")
		for n in int(spec.target):Programs.credit(s,spec.event,"new",2)
		check(Episode.close(s,2,1),"actual activity completes "+civic)
		check(not Episode.close(s,3,0),"ending disposition immutable")
		var roundtrip:Dictionary=JSON.parse_string(JSON.stringify(s))
		check(Episode.data(roundtrip).status=="complete","episode JSON save")
	var past:=City.state({})
	City.commit_governance(past,{"civic":"green","personal":"past","day":1})
	check(Episode.spec(past).is_empty() and not Episode.begin(past,2,0),"1928 no modern episode")
	print("City production: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
