extends Node
## Every sound in the try-out is synthesised on first use, so the project needs no audio files.

const RATE := 22050
var bank := {}
var voices: Array[AudioStreamPlayer] = []
var turn := 0
var quiet := false


func _ready() -> void:
	for i in 14:
		var v := AudioStreamPlayer.new()
		add_child(v)
		voices.append(v)


func play(name: String, volume := -8.0) -> void:
	if quiet or name == "":
		return
	if not bank.has(name):
		bank[name] = _effect(name)
	_emit(bank[name], volume)


func note(inst: String, midi: int, volume := -10.0) -> void:
	if quiet:
		return
	var key := "%s%d" % [inst, midi]
	if not bank.has(key):
		bank[key] = _note(inst, 440.0 * pow(2.0, (midi - 69) / 12.0))
	_emit(bank[key], volume)


func _emit(stream: AudioStreamWAV, volume: float) -> void:
	var v := voices[turn]
	turn = (turn + 1) % voices.size()
	v.stream = stream
	v.volume_db = volume
	v.play()


func _wav(seconds: float, wave: Callable) -> AudioStreamWAV:
	var n := int(seconds * RATE)
	var data := PackedByteArray()
	data.resize(n * 2)
	for i in n:
		var t := float(i) / RATE
		var edge := minf(1.0, minf(t * 200.0, (seconds - t) * 60.0))
		data.encode_s16(i * 2, int(clampf(wave.call(t) * edge, -1.0, 1.0) * 30000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.data = data
	return w


func _note(inst: String, f: float) -> AudioStreamWAV:
	match inst:
		"drum":
			return _wav(.4, func(t): return sin(TAU * (f * .9 * t + 2.2 * (1.0 - exp(-t * 26.0)))) * exp(-t * 9.0) + randf_range(-.4, .4) * exp(-t * 70.0))
		"voice":
			return _wav(.95, func(t):
				var p = f * t + .012 * f / 5.5 * sin(TAU * 5.5 * t) * minf(1.0, t * 3.0)
				return (sin(TAU * p) * .5 + sin(TAU * p * 2.0) * .22 + sin(TAU * p * 3.0) * .12) * minf(1.0, t * 9.0) * minf(1.0, (.95 - t) * 5.0) * .8)
		"organ":
			return _wav(.42, func(t): return (sin(TAU * f * t) + .5 * sin(TAU * f * 2.0 * t) + .35 * sin(TAU * f * 3.0 * t) + .2 * sin(TAU * f * 4.0 * t)) * .34 * minf(1.0, t * 40.0))
		"piano":
			return _wav(1.1, func(t): return (sin(TAU * f * t) * .6 + sin(TAU * f * 2.0 * t) * .25 * exp(-t * 3.0) + sin(TAU * f * 3.01 * t) * .13 * exp(-t * 6.0)) * exp(-t * 3.2))
		"samba":
			return _wav(.3, func(t): return (sin(TAU * f * t) * .5 + sin(TAU * f * 2.0 * t) * .3) * exp(-t * 11.0) + randf_range(-.35, .35) * exp(-t * 34.0))
	return _wav(.8, func(t): return (sin(TAU * f * t) * .5 + sin(TAU * f * 2.0 * t) * .28 * exp(-t * 4.0) + sin(TAU * f * 4.0 * t) * .16 * exp(-t * 9.0)) * exp(-t * 4.5))


func _effect(name: String) -> AudioStreamWAV:
	match name:
		"coin": return _wav(.4, func(t): return sin(TAU * (1320.0 if t > .07 else 990.0) * t) * exp(-t * 8.0) * .5)
		"chime": return _wav(1.2, func(t): return (sin(TAU * 784.0 * t) + sin(TAU * 1176.0 * t) * .6 + sin(TAU * 1568.0 * t) * .4) * exp(-t * 3.2) * .34)
		"zap": return _wav(1.1, func(t): return randf_range(-1, 1) * (.35 + .65 * float(fmod(t * 47.0, 1.0) < .3)) * exp(-t * 2.2) * .7)
		"buzz": return _wav(1.4, func(t): return (fmod(t * 100.0, 1.0) - .5) * .5 * (.7 + .3 * sin(t * 31.0)) + randf_range(-.12, .12))
		"whoosh": return _wav(.9, func(t): return randf_range(-1, 1) * sin(PI * t / .9) ** 2 * .35)
		"servo": return _wav(.5, func(t): return sin(TAU * (300.0 * t + 240.0 * t * t)) * .22 + sin(TAU * 1210.0 * t) * .05)
		"rattle": return _wav(.8, func(t): return randf_range(-1, 1) * exp(-fmod(t, .085) * 85.0) * .5)
		"water": return _wav(1.6, func(t): return randf_range(-1, 1) * (.16 + .08 * sin(t * 23.0)) + sin(TAU * (520.0 + 160.0 * sin(t * 31.0)) * t) * .04)
		"horn": return _wav(1.8, func(t): return (sin(TAU * 98.0 * t) + sin(TAU * 147.0 * t) * .7 + sin(TAU * 196.0 * t) * .5 + sin(TAU * 294.0 * t) * .3) * .36 * minf(1.0, t * 8.0))
		"bell": return _wav(3.0, func(t): return (sin(TAU * 220.0 * t) + sin(TAU * 528.0 * t) * .6 * exp(-t) + sin(TAU * 662.0 * t) * .4 * exp(-t * 2.0) + sin(TAU * 1108.0 * t) * .25 * exp(-t * 4.0)) * exp(-t * 1.3) * .42)
		"stamp": return _wav(.3, func(t): return sin(TAU * 92.0 * t) * exp(-t * 22.0) + randf_range(-.5, .5) * exp(-t * 60.0))
		"saw": return _wav(1.6, func(t): return randf_range(-1, 1) * absf(sin(t * 7.5)) * .34)
		"propeller": return _wav(2.0, func(t): return (fmod(t * (28.0 + 22.0 * minf(t, 1.0)), 1.0) - .5) * .6)
		"shake": return _wav(.9, func(t): return randf_range(-1, 1) * exp(-fmod(t, .15) * 26.0) * .4)
		"cloth": return _wav(.5, func(t): return randf_range(-1, 1) * sin(PI * t / .5) * .16)
		"clunk": return _wav(.5, func(t): return (sin(TAU * 70.0 * t) + sin(TAU * 143.0 * t) * .5) * exp(-t * 11.0))
		"rumble": return _wav(1.6, func(t): return (sin(TAU * 41.0 * t) + randf_range(-.4, .4)) * .5 * sin(PI * t / 1.6))
		"boom": return _wav(1.2, func(t): return randf_range(-1, 1) * exp(-t * 4.5) * .6 + sin(TAU * 55.0 * t) * exp(-t * 6.0) * .6)
		"clang": return _wav(.9, func(t): return (sin(TAU * 1870.0 * t) + sin(TAU * 2793.0 * t) * .7 + sin(TAU * 4211.0 * t) * .5) * exp(-t * 7.0) * .3 + randf_range(-.5, .5) * exp(-t * 90.0))
		"hoof": return _wav(.3, func(t): return (sin(TAU * 88.0 * t) + randf_range(-.3, .3)) * (exp(-t * 34.0) + (.7 * exp(-(t - .12) * 34.0) if t > .12 else 0.0)))
		"fanfare": return _wav(1.5, func(t):
			var f: float = 392.0 if t < .18 else 523.0 if t < .36 else 659.0 if t < .54 else 784.0
			return (sin(TAU * f * t) + sin(TAU * f * 2.0 * t) * .6 + sin(TAU * f * 3.0 * t) * .4) * .26 * minf(1.0, (1.5 - t) * 3.0))
		"laugh": return _wav(2.2, func(t): return randf_range(-1, 1) * (.3 + .7 * absf(sin(t * 15.0))) * .3 * sin(PI * t / 2.2))
		"engine": return _wav(1.2, func(t): return (fmod(t * 62.0, 1.0) - .5) * .5 * (.8 + .2 * sin(t * 120.0)))
		"door": return _wav(.35, func(t): return sin(TAU * (140.0 + 60.0 * t) * t) * exp(-t * 14.0) * .5 + randf_range(-.12, .12) * exp(-t * 12.0))
	return _wav(.09, func(t): return sin(TAU * 880.0 * t) * exp(-t * 45.0) * .6)
