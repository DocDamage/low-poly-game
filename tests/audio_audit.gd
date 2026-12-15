extends Node
## Same harness for the editor and the embedded Windows pack. Run on a test profile.
var failed:=0
var peak:=-200.0

func check(ok:bool,label:String) -> void:
	print("PASS " if ok else "FAIL ",label)
	if not ok:failed+=1

func measure(bus:String,seconds:float) -> float:
	var end:=Time.get_ticks_msec()+roundi(1000*seconds)
	var db:=-200.0
	while Time.get_ticks_msec()<end:
		await get_tree().process_frame
		for channel in AudioServer.get_bus_channels(0):
			var idx:=AudioServer.get_bus_index(bus)
			db=maxf(db,maxf(AudioServer.get_bus_peak_volume_left_db(idx,channel),AudioServer.get_bus_peak_volume_right_db(idx,channel)))
			peak=maxf(peak,maxf(AudioServer.get_bus_peak_volume_left_db(0,channel),AudioServer.get_bus_peak_volume_right_db(0,channel)))
	return db

func begin(audio) -> void:
	var game=audio.main
	var lib=audio.library
	var cam=audio.cam
	var ed=audio.ed
	for i in 18:await get_tree().process_frame
	print("Audio run ",OS.get_executable_path()," ",AudioServer.get_mix_rate()," Hz ",AudioServer.get_driver_name())
	var count:=0
	var valid:=true
	for folder in lib.counts:
		check(lib.counts[folder]==400,folder+" • "+str(lib.counts[folder]))
	for event in lib.events:
		for take in lib.events[event]:
			var wav=lib.stream(take)
			if not wav or wav.format!=AudioStreamWAV.FORMAT_16_BITS or absf(wav.get_length()-float(take.seconds))>0.05 or bool(wav.loop_mode)!=take.loop or (take.loop and wav.loop_end!=roundi(wav.get_length()*wav.mix_rate)):
				valid=false
				print("Bad stream ",take.id)
			count+=1
	check(valid and count==1200 and lib.events.size()==295,"PCM, duration, loop settings and event groups • "+str(count))
	var rotations:={"Actions_Place_House":6,"Actions_Lay_Road":9,"Streets_Car_Pass":12}
	for event in rotations:
		var good:=true
		var last:=""
		for round_num in 3:
			var ids:={}
			for i in rotations[event]:
				var t=lib.pick(event)
				if last==t.id:good=false
				last=t.id
				ids[last]=true
			if ids.size()!=rotations[event]:good=false
		check(good,event+" shuffle bags")
	audio.options()
	check(audio.popup.visible and "Alexander Holm" in FileAccess.get_file_as_string("res://Music/Music_Credits.txt"),"Audio controls and credits")
	audio.popup.hide()
	var music:AudioStreamPlayer=audio.music
	check(music.playing and music.stream.loop and music.stream.loop_offset==0 and absf(music.stream.get_length()-1920)<0.01,"Full 32 minute native loop")
	var start:=music.get_playback_position()
	game.toggle_play()
	game.management.speed=4
	await measure("Music",0.5)
	game.toggle_play()
	await measure("Music",0.4)
	check(music.pitch_scale==1 and music.get_playback_position()>start+0.6,"Music independent of pause and 4x speed")
	audio.test_mode=true
	for p in audio.movers.values():p.player.stop()
	audio.traffic()
	for pool in audio.pools.values():
		for p in pool:p.stop()
	var eye:=Vector3(0,3,0)
	audio.listener.global_transform=Transform3D(Basis.IDENTITY,eye)
	audio.zoom=0
	var ui=audio.play("Interface_Confirm")
	check(ui is AudioStreamPlayer and ui.bus=="Interface","Centered UI")
	var motor=audio.point()
	var motor_take=lib.pick("Motors_Small_Car")
	motor.stream=lib.stream(motor_take)
	motor.max_distance=motor_take.range_m
	motor.volume_db=motor_take.gain_db
	motor.global_position=eye+Vector3.FORWARD*3
	motor.play()
	var close:=await measure("World effects",0.9)
	motor.global_position=eye+Vector3.FORWARD*75
	await measure("World effects",0.3)
	var far:=await measure("World effects",0.9)
	check(close>-82 and close>far+6,"3D distance falloff %.2f / %.2f dB"%[close,far])
	motor.queue_free()
	check(not ui.playing,"One-shot finishes")
	audio.fade(3)
	audio.bed("district","Districts_Downtown_Midday")
	audio.fade(3)
	audio.bed("district","Districts_Suburb_Night")
	audio.fade(1.25)
	var b=audio.beds.district
	check(b.pair[0].playing and b.pair[1].playing and absf(b.pair[0].volume_linear/b.gains[0]-b.pair[1].volume_linear/b.gains[1])<0.01,"Equal power midpoint")
	audio.fade(1.26)
	check(not b.pair[1-b.index].playing,"Previous district retired")
	var at=ed.world.get_object("pier_sushi")
	if at:
		cam.interior(at)
		cam._move(0.01)
		await get_tree().process_frame
		audio.listen()
		audio.scan()
		check(b.want=="Neighborhood_Restaurant","Interior mix")
		cam.leave()
		ed.rig.target=at.position
		ed.rig.distance=16
		ed.rig.snap_to_target()
		audio.listen()
		audio.life.trade.storm=true
		audio.scan()
		audio.fade(3)
		check(audio.beds.rain.event=="Weather_Heavy_Rain" and audio.beds.wind.event=="Weather_Gale","Independent weather layers")
		# A moving engine follows the actual vehicle and retires on despawn.
		var temp:=Node3D.new()
		ed.add_child(temp)
		temp.global_position=audio.listener.global_position
		var agent:={"vehicle":"van","node":temp,"speed":3.0}
		audio.life.cars.push_front(agent)
		audio.life.running=true
		audio.traffic()
		var motor_player=audio.movers[temp].player if audio.movers.has(temp) else null
		temp.position.x+=1
		audio.test_mode=false
		audio._process(0.01)
		check(is_instance_valid(motor_player) and motor_player.playing and motor_player.global_position==temp.global_position,"Vehicle tracking")
		audio.life.cars.erase(agent)
		temp.free()
		audio._process(0.01)
		check(is_instance_valid(motor_player) and not motor_player.playing,"Stop on despawn")
		audio.life.running=false
		audio.test_mode=true
		audio.zoom=150
		check(audio.district()=="Districts_City_Overview","City overview")
		audio.zoom=0
		audio.life.trade.storm=false
		audio.wet=0
		cam.hour=23
		check(audio.district()=="Districts_Downtown_Night","Downtown at night")
		cam.hour=12
		audio.life.trade.storm=true
		audio.scan()
		b.age=101
		audio.fade(3)
		var old=b.pair[b.index].stream
		audio.bed("district",b.event)
		check(old!=b.pair[b.index].stream,"Long stay rotation")
		audio.fade(3)
		var last_name:String=audio.district()
		var crowd:=AudioEffectRecord.new()
		var districts:=AudioServer.get_bus_index("Districts")
		AudioServer.add_bus_effect(districts,crowd)
		crowd.set_recording_active(true)
		for event in ["Neighborhood_Restaurant","Interiors_Crowd","Interiors_Conversation"]:
			audio.bed("district",event)
			audio.fade(3)
			await measure("Districts",1.5)
		crowd.set_recording_active(false)
		crowd.get_recording().save_to_wav("user://voices.wav")
		audio.bed("district",last_name)
		audio.fade(3)
	var record:=AudioEffectRecord.new()
	var idx:=AudioServer.get_bus_index("Music")
	AudioServer.add_bus_effect(idx,record)
	await measure("Music",0.25)
	record.set_recording_active(true)
	music.seek(1912)
	var busy:=AudioEffectRecord.new()
	AudioServer.add_bus_effect(0,busy)
	busy.set_recording_active(true)
	audio.test_mode=false
	game.toggle_play()
	audio.life.trade.storm=true
	for i in 6:
		var pos:Vector3=audio.focus
		audio.committed("Place House",[],[{"uid":"audit","layer":"structure","asset":{"id":"House"},"position":[pos.x,pos.y,pos.z]}])
		audio.play("Streets_Car_Pass",pos+Vector3.RIGHT*3,"passes")
		audio.play("Interface_Confirm")
		await measure("Master",0.58)
	await measure("Master",13.4)
	record.set_recording_active(false)
	busy.set_recording_active(false)
	var result:=record.get_recording()
	var mix:=busy.get_recording()
	check(result!=null and result.save_to_wav("user://seam.wav")==OK and mix!=null and mix.save_to_wav("user://mix.wav")==OK,"Captured music and full mix")
	check(music.playing and music.get_playback_position()>7 and music.get_playback_position()<15,"Loop played through seam • "+str(music.get_playback_position()))
	check(peak< -1 and peak> -55,"Busy scene peak %.2f dBFS"%peak)
	print("AUDIO FAILURES ",failed)
	get_tree().quit(failed)

