extends Node
## Cast, strike when the float dips, then hold Space to reel without snapping the line. Contests run three minutes.

const FISH := [["perch", .4, 1.1, 14], ["trout", .8, 3.2, 26], ["eel", 1.0, 3.0, 30], ["carp", 2.5, 11.0, 48], ["pike", 2.0, 14.0, 60], ["Mister Henderson", 24.0, 24.0, 400]]
var world: Node3D
var state := ""                                             # wait, bite, reel
var t := 0.0
var fish := []
var weight := 0.0
var strain := 0.0
var pull := 0.0
var contest := 0.0
var bag := 0.0
var auto := false                                           # tests reel by themselves


func _ready() -> void:
	world.sys.uses.kinds.fish = func(_q): return [func(): return "Cast a line" if state == "" else "Strike!" if state == "bite" else "...", cast]
	world.sys.uses.kinds.board = func(_q): return ["Fishing contest: best bag in three minutes", func():
		contest = 180.0
		bag = 0.0
		world.say("Old Piet", "Three minutes. Anything under my bag buys the tea.", 5)
		world.sys.uses.event("contest", {})]


func cast() -> void:
	if state == "":
		state = "wait"
		t = randf_range(2.5, 7.0)
		world.synth.play("whoosh", -18)
	elif state == "bite":
		state = "reel"
		strain = .3
		pull = 0.0


func _process(dt: float) -> void:
	if contest > 0:
		contest -= dt
		if contest <= 0:
			var won := bag > 8.0
			world.ledger.pay(350 if won else 40, "Fishing contest")
			world.hud.warn("Contest over: %.1f kg. %s" % [bag, "First place" if won else "Piet wins again"], 6)
			world.sys.uses.event("contest_done", {"won": won})
	if state == "":
		return
	if world.player.velocity.length() > 2.5 and not auto:
		state = ""
		return
	t -= dt
	match state:
		"wait":
			if t < 0:
				state = "bite"
				t = 1.3
				var r := randf()
				fish = FISH[5] if r > .985 else FISH[int(r * 4.99)]
				weight = randf_range(fish[1], fish[2])
				world.synth.play("water", -12)
				world.hud.warn("The float dips! Press E", 1.2)
		"bite":
			if t < 0:
				state = ""
				world.say("", "Gone. It took the bait and left a bubble.", 3)
		"reel":
			var on: bool = world.player.key(KEY_SPACE) or auto and strain < .75
			strain = clampf(strain + dt * ((.55 + .3 * sin(Time.get_ticks_msec() * .004)) if on else -.6), 0, 1)
			pull += dt * (.28 if on else -.06)
			world.hud.warn("Reel: hold Space    line %s    %d%%" % ["|".repeat(int(strain * 20)), int(pull * 100)], .3)
			if strain >= 1.0:
				state = ""
				world.say("", "The line snaps. Somewhere below, a fish tells the story.", 4)
			elif pull >= 1.0:
				state = ""
				bag += weight
				world.ledger.pay(fish[3], "Sold a " + fish[0])
				world.say("", "%s, %.1f kg." % [fish[0].capitalize(), weight], 4)
				world.synth.play("coin", -12)
				world.sys.uses.event("caught", {"fish": fish[0], "kg": weight})
