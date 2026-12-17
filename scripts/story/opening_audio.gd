extends Node
## Imported human takes live apart from the generated in-world bulletins.
## A cue can span multiple shots. Never fall back to an OS voice.
const FOLDER="res://data/story/opening/"
const TAKES={
	"skim":["morning", 5.2], "brake":["goat", 6.3], "vote":["vote", 3.6],
	"rent":["june", 5.1], "lost":["lost", 3.5], "driver":["driver", 2.7],
	"denial":["denial", 2.8], "again":["again", 3.4], "print":["print", 5.9]
}
var active_takes:Dictionary=TAKES
var score:=AudioStreamPlayer.new()
var speech:=AudioStreamPlayer.new()
var radio
var takes:={}
var window:=0.
var duration:=0.
var time:=0.
var played:=""
var duck:=0.

func clip(key:String) -> AudioStream:
	for ext in [".ogg",".wav",".mp3"]:
		var path=FOLDER+key+ext
		if ResourceLoader.exists(path,"AudioStream"):
			return load(path) as AudioStream
	return null

# Sample the hardware playhead for the long cut. The fallback clock supports
# muted play, the dummy headless mixer and deterministic frame stepping.
var follow_audio=false
var latency=0.
func position(fallback:float) -> float:
	if not follow_audio or not score.playing:return fallback
	var audio_time=score.get_playback_position()+AudioServer.get_time_since_last_mix()-latency
	return maxf(0.,audio_time)

func start(station, cuts:Array,track:AudioStream=null,voice_cues:Dictionary={}):
	radio=station
	add_child(score)
	add_child(speech)
	score.bus="Music"
	speech.bus="Radio"
	speech.volume_db=-3.
	for cut in cuts:duration+=cut.seconds
	active_takes=voice_cues if not voice_cues.is_empty() else TAKES
	for pair in active_takes.values():
		var take=clip(pair[0])
		if take:
			if take.get_length()>pair[1]+.03:push_warning("Opening take too long for its cue: "+pair[0])
			takes[pair[0]]=take
	follow_audio=track!=null and DisplayServer.get_name()!="headless"
	if follow_audio:latency=AudioServer.get_output_latency()
	score.stream=track if track else clip("score")
	if not score.stream and voice_cues.is_empty():score.stream=clip("bwv847")
	radio.stop_story()
	radio.opening_mix=score.stream!=null
	if score.stream and radio.preference!="off":
		score.volume_db=-9.
		score.play()

func cue(id:String,offset:float):
	if not active_takes.has(id):return
	speech.stop()
	speech.volume_db=-3.
	var pair=active_takes[id]
	played=pair[0]
	window=pair[1]-offset
	if radio.preference=="off" or not takes.has(played):return
	speech.stream=takes[played]
	if offset<speech.stream.get_length():speech.play(offset)

func advance(dt:float):
	time+=dt
	window-=dt
	if radio.preference=="off":
		stop_players()
		return
	if window<=0.:speech.stop()
	elif window<.08:speech.volume_linear=db_to_linear(-3.)*maxf(window/.08,0.)
	else:speech.volume_db=-3.
	duck=move_toward(duck,1. if speech.playing else 0.,dt*(11. if speech.playing else 2.6))
	if score.playing:
		score.volume_linear=db_to_linear(-9.-duck*7.)
		if not follow_audio:score.volume_linear*=smoothstep(0.,.85,duration-time)

func stop_players():
	speech.stop()
	score.stop()

func stop():
	stop_players()
	radio.opening_mix=false
