extends Node
## Short, filtered noise effects. A looping air stream follows speed. The
## one-shots follow simulation events, including during held-button play.
const RATE=22050
static var clips={}
var bed=AudioStreamPlayer.new()
var tap=AudioStreamPlayer.new()
var impact=AudioStreamPlayer.new()
var sport=""
var previous={}
var cool=0.

func _ready():
	for player in [bed,tap,impact]:add_child(player)
	if clips.is_empty():
		clips["air"]=noise(1.5,.048,true)
		clips["spray"]=noise(.39,.42)
		clips["thud"]=noise(.16,.084)
		clips["burst"]=noise(.105,.75)
		clips["click"]=noise(.041,.57)
	bed.stream=clips.air

static func noise(seconds:float,cutoff:float,repeat:=false) -> AudioStreamWAV:
	var stream=AudioStreamWAV.new()
	stream.format=AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate=RATE
	var rng=RandomNumberGenerator.new()
	rng.seed=roundi(17192*seconds)
	var n=roundi(RATE*seconds)
	var data=PackedByteArray()
	data.resize(2*n)
	var value=0.
	var low=0.
	for i in n:
		var t=float(i)/n
		var edge=minf(1.,minf(i,n-1-i)/36.)
		var fall=1. if repeat else pow(1.-t,3.)
		var a=cutoff*(1. if repeat else .15+.85*fall)
		value+=a*(rng.randf_range(-1.,1.)-value)
		low+=.012*(value-low)
		var sample=clampf((value-low)*edge*fall/sqrt(cutoff),-1.,1.)
		data.encode_s16(i*2,roundi(sample*30000.))
	stream.data=data
	if repeat:
		stream.loop_mode=AudioStreamWAV.LOOP_FORWARD
		stream.loop_end=n
	return stream

func stop():
	for player in [bed,tap,impact]:player.stop()
	previous.clear()

func start(id:String,cabinet:bool):
	stop()
	sport=id
	cool=0.
	for player in [bed,tap,impact]:
		player.bus="Interface" if cabinet else "World effects"
	if id in ["plane","dive","ski","bungee","sprint"]:
		bed.volume_db=-65.
		bed.play()

func one(player,key:String,db:float,speed:=1.):
	player.stream=clips[key]
	player.volume_db=db
	player.pitch_scale=speed
	player.play()

func change(key:String,value:float) -> float:
	var before=previous.get(key,value)
	previous[key]=value
	return value-before

func rush(strength:float):
	strength=clampf(strength,0.,1.)
	bed.volume_db=linear_to_db(.0005+.15*strength)
	bed.pitch_scale=.64+strength*.85

func update(game,dt:float,pressed:bool,secondary:bool):
	cool-=dt
	match sport:
		"plane":
			rush(game.speed/68.)
			if change("gate",game.index)>0.:one(impact,"spray",-16.,.69)
		"dive":
			rush(game.sink/51.)
			if pressed and game.deployed and game.opening<.15:one(impact,"spray",-9.,.56)
		"ski":
			var ski=game.sport
			rush(ski.speed/34.)
			var landed=change("air",float(ski.air>0.))<0.
			if landed or change("gate",ski.gate)>0.:one(impact,"spray",-10. if landed else -15.,.78)
		"bungee":
			rush(absf(game.sport.velocity.y)/28.)
			if change("rebound",game.sport.bounce)>0.:one(impact,"thud",-12.,.54)
		"parkour":
			var runner=game.course
			if change("ground",float(runner.floor_id>=0))>0.:one(impact,"thud",-12.,.72)
			if runner.floor_id>=0 and runner.vel.length()>1.5 and cool<=0.:
				one(tap,"thud",-22.,1.4)
				cool=clampf(1.7/runner.vel.length(),.155,.41)
		"climb":
			if change("hold",game.course.contact.y)!=0.:one(impact,"thud",-16.)
			if secondary:one(tap,"spray",-20.,1.75)
		_:
			if sport=="sprint":
				rush(game.speed/58.)
				if change("crash",game.impact)>0.:one(impact,"thud",-9.,.66)
			elif sport!="tiles":
				if change("lives",game.hull if sport=="flux" else game.lives)<0.:
					one(impact,"thud",-9.,.58)
			if sport in ["flux","swarm"] and change("fire",game.fire_wait)>0.:
				one(tap,"burst",-22.,1.45)
			elif pressed or secondary:one(tap,"click",-17.)
			if sport!="sprint" and change("points",game.score)>0. and cool<=0.:
				one(impact,"burst",-16.,.72)
				cool=.1
