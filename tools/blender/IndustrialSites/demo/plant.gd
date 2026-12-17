extends Node3D
## Crushing, screening and sorting: ore in, five products out. Machines stop when there is no ore, no power or a fault.

const RECIPES := {
	"Road stone": {"aggregate": .62, "sand": .22, "lime": .08, "iron": .04, "concrete": .04},
	"Concrete mix": {"concrete": .48, "aggregate": .22, "sand": .18, "lime": .08, "iron": .04},
	"Iron rich": {"iron": .46, "aggregate": .34, "sand": .14, "lime": .06}}
const MACHINES := ["conveyor", "jaw", "cone", "gyratory", "fine", "roll", "ball", "sag", "vibrating", "trommel", "apron", "grizzly", "optical", "xray", "rock_elevator", "crusher", "secondary", "radial", "pulley", "belt", "processing"]
const HOPPER := Vector3(-250, 0, 430)
var world: Node3D
var ore := 160.0
var recipe := "Road stone"
var rate := 4.0                                             # tonnes a second at full feed
var feed := 1.0
var fault := ""
var made := 0.0
var running := true
var pumps := false


func _ready() -> void:
	var k: Dictionary = world.sys.uses.kinds
	for n in ["crusher", "console", "control"]:
		k[n] = func(_q): return ["Crusher control", open]
	k.sorter = func(_q): return ["Set the sorter", open]
	k.sorting = func(_q): return ["Set the sorter", open]
	k.pump = func(q): return ["Start the pump", func():
		pumps = true
		world.synth.play("engine", -12)
		world.say("", "The pump coughs, catches and begins to draw.", 4)
		world.sys.uses.event("pumped", q)]
	k.chute = func(_q): return ["Fill a truck from the silo", chute]
	world.sys.uses.happened.connect(func(n, q):
		if n == "tipped":
			if q.goods == "ore" and q.at.distance_to(HOPPER) < 22.0:
				tip(q.tonnes)
			elif q.empty:
				world.say("", "That load went on the ground. The hopper is by the crusher, under the yellow frame.", 5))


func tip(t: float) -> void:
	ore += t
	world.sys.uses.event("ore", {"tonnes": t})


func open() -> void:
	var rows := [
		[func(): return "Raw ore waiting: %.0f t" % ore, []],
		[func(): return "Line: %s    made today: %.0f t" % ["stopped, " + fault if fault else "running" if running else "waiting for ore", made], [["Clear fault", repair]]],
		[func(): return "Feeder: %d%%" % int(feed * 100), [["Slower", func(): feed = maxf(0, feed - .25)], ["Faster", func(): feed = minf(1.5, feed + .25)]]]]
	for r in RECIPES:
		rows.append([func(): return ("> " if recipe == r else "") + r + ": " + ", ".join(RECIPES[r].keys()), [["Use", func():
			recipe = r
			world.sys.uses.event("recipe", {"name": r})]]])
	world.hud.panel("Crusher and sorter control", rows)


func repair() -> void:
	if fault:
		fault = ""
		world.synth.play("servo", -12)
		world.sys.uses.event("repaired", {"what": "plant"})


func chute() -> void:
	for e in world.sys.fleet.all:
		if e.role == "drive" and e.node.ROOM.has(e.asset) and e.node.global_position.distance_to(world.player.global_position) < 18 and e.node.goods != "ore":
			var g := "aggregate"
			for k in world.ledger.d.stock:
				if world.ledger.d.stock[k] > world.ledger.d.stock[g]:
					g = k
			if e.node.load_t > 0:
				g = e.node.goods
			var n: float = e.node.fill(world.ledger.take(g, e.node.ROOM[e.asset] - e.node.load_t), g)
			world.say("", "%.0f tonnes of %s aboard. Take it over the weighbridge." % [n, g], 5)
			world.synth.play("rumble", -10)
			world.sys.uses.event("truck_loaded", {"goods": g, "tonnes": n})
			return
	world.say("", "Bring an empty truck under the chute first.", 4)


func _process(dt: float) -> void:
	var on: bool = fault == "" and ore > 0 and feed > 0 and world.sky.power > .5
	if on:
		var t: float = minf(ore, rate * feed * (1.5 if world.ledger.own("crusher") else 1.0) * dt * .25)
		ore -= t
		made += t
		for g in RECIPES[recipe]:
			world.ledger.add(g, t * RECIPES[recipe][g] * (1.1 if world.ledger.own("sorting") else 1.0))
	if on != running:
		running = on
		for m in MACHINES:
			world.motion.set_run(m, 1.0 if on else 0.0)
