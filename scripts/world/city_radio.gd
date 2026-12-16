extends Node
## One tuned station, with brief interruptions for confirmed local events.
const Pack=preload("res://CityRadioPack/RadioPack.gd")
var pack:=Pack.new()
var player:=AudioStreamPlayer.new()
var voice:=AudioStreamPlayer.new()
var bulletin:=AudioStreamPlayer.new()
var tuning:=AudioStreamPlayer.new()
var station:Dictionary={}
var positions:Dictionary={}
var pools:Dictionary={}
var preference:="auto"
var car_station:="pop"
var clip:=""
var interrupted:=""
var muted_for_movie:=false
var opening_mix:=false
var source:OptionButton
var now_playing:Label
var skip:Button
var audio
var previous_weather:=-1
var incident:=-2
var cooldown:=0

func setup(sound):
	audio=sound
	for speaker in [player,bulletin,tuning,voice]:
		add_child(speaker)
		speaker.bus="Radio"
		speaker.volume_db=-8
	tuning.volume_db=-18
	player.finished.connect(advance)
	bulletin.finished.connect(end_report)
	if not pack.load_pack():return
	positions=Settings.get_value("radio_positions",{}).duplicate()
	car_station=Settings.get_value("radio_car_station","pop")
	if pack.get_station(car_station).is_empty():car_station="pop"
	preference=Settings.get_value("radio_source","auto")
	if preference not in ["auto","ost","off"] and pack.get_station(preference).is_empty():preference="auto"

func select(id:String):
	preference=id
	Settings.set_value("radio_source",id)
	sync(muted_for_movie)
	if station and not muted_for_movie:
		tuning.stream=pack.load_audio("v2_fx_tuner_short_burst")
		tuning.play()
	refresh()

func tune_car(direction:int):
	var choices:=pack.stations.filter(func(s):return not s.opt_in_recommended)
	if choices.is_empty():return
	var index:=choices.find_custom(func(s):return s.id==station.get("id",""))
	car_station=choices[posmod(index+direction,choices.size())].id
	Settings.set_value("radio_car_station",car_station)
	if preference=="auto" or preference in ["ost","off"]:
		select("auto")
		if source:source.select(0)
	else:
		select(car_station)
		if source:source.select(3+pack.stations.find(station))

func skip_clip():
	if station.is_empty():return
	bulletin.stop()
	end_report()
	advance()

func sync(watching:bool):
	watching=watching or opening_mix
	muted_for_movie=watching
	var cam=audio.cam
	var wanted:=preference
	if wanted=="auto":
		wanted=car_station if cam.mode=="Drive" else ("pop" if cam.room and cam.room_kind=="Radio studio" else "ost")
	if wanted in ["off","ost"]:wanted=""
	if wanted!=station.get("id","") and (wanted=="" or not pack.stations.is_empty()):
		player.stop()
		bulletin.stop()
		tuning.stop()
		interrupted=""
		station=pack.get_station(wanted)
		clip=""
		if station:advance()
		refresh()
	var pause_music:=watching or voice.playing or preference=="off" or not station.is_empty()
	if audio.music.stream_paused!=pause_music:audio.music.stream_paused=pause_music
	if watching:tuning.stop()
	bulletin.stream_paused=watching or voice.playing
	var paused:=watching or voice.playing or interrupted!=""
	if player.stream_paused!=paused:player.stream_paused=paused

func pick(kind:String,ids:Array)->String:
	var key:String=station.id+"/"+kind
	var bag:Array=pools.get_or_add(key,[])
	if bag.is_empty():
		bag.append_array(ids)
		bag.shuffle()
		if bag.size()>1 and bag.back()==clip:bag.reverse()
	return bag.pop_back()

func advance():
	if station.is_empty():return
	var schedule:Array=station.playlist
	var index:=posmod(int(positions.get(station.id,0)),schedule.size())
	for attempt in schedule.size():
		var id:String=schedule[index]
		index=(index+1)%schedule.size()
		var entry:=pack.get_asset(id)
		if entry.is_empty() or "event_only" in entry.get("tags",[]):continue
		# Preserve the station's program order, varying the links and sponsors.
		var field:String={"ad":"eligible_ad_ids","host":"host_ids","id":"station_id_ids"}.get(entry.kind,"")
		if field!="" and not station[field].is_empty():id=pick(entry.kind,station[field])
		var stream:=pack.load_audio(id)
		if not stream:continue
		clip=id
		positions[station.id]=index
		Settings.set_value("radio_positions",positions)
		player.stream=stream
		player.play()
		player.stream_paused=muted_for_movie or interrupted!=""
		refresh()
		return

func end_report():
	interrupted=""
	player.stream_paused=muted_for_movie
	refresh()

func report(event:String):
	if station.is_empty() or muted_for_movie or interrupted!="" or Time.get_ticks_msec()<cooldown:return
	var found:=pack.get_event_clips(event)
	if found.is_empty():return
	var stream:=pack.load_audio(found.front())
	if not stream:return
	interrupted=found.front()
	player.stream_paused=true
	bulletin.stream=stream
	bulletin.play()
	cooldown=Time.get_ticks_msec()+25000
	refresh()

func observe(wet:float,storm:bool,traffic:int):
	var weather:=2 if storm else (1 if wet>.05 else 0)
	if previous_weather>=0 and weather!=previous_weather:
		report("storm_started" if weather==2 else ("storm_ended" if previous_weather==2 else ("rain_started" if weather else "rain_ended")))
	if incident!=-2 and (incident>=0)!=(traffic>=0):
		report("traffic_incident_active" if traffic>=0 else "traffic_incident_resolved")
	incident=traffic
	previous_weather=weather

func controls(rows:VBoxContainer):
	var bar:=HBoxContainer.new()
	rows.add_child(bar)
	source=OptionButton.new()
	source.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	bar.add_child(source)
	var ids:=["auto","ost","off"]
	for label in ["Auto • radio in cars and radio studios","Original soundtrack","Music and radio off"]:source.add_item(label)
	for s in pack.stations:
		ids.append(s.id)
		source.add_item("%s   %s   •   %s"%[s.frequency,s.name,"Horror" if s.id=="night_signal" else s.format])
	source.select(maxi(0,ids.find(preference)))
	source.item_selected.connect(func(i):select(ids[i]))
	skip=Button.new()
	skip.text="Skip"
	bar.add_child(skip)
	skip.pressed.connect(skip_clip)
	now_playing=Label.new()
	now_playing.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	rows.add_child(now_playing)
	refresh()

func refresh():
	if not now_playing:return
	skip.disabled=station.is_empty()
	if station.is_empty():
		now_playing.text="Off" if preference=="off" else "Morning to Midnight"
	else:
		var info:=pack.get_asset(interrupted if interrupted!="" else clip)
		now_playing.text=station.name+"   •   "+info.get("title","")
	now_playing.tooltip_text=now_playing.text

func story_report(key:String):
	if preference=="off" or muted_for_movie:return
	voice.stream=load("res://data/story/"+key+".wav")
	voice.volume_db=-3
	voice.play()
	sync(muted_for_movie)

func stop_story():
	voice.stop()
	sync(muted_for_movie)
