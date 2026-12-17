extends Node
## The owner's desk: stock, power, staff, upgrades and what New Avalon has received.

const L := preload("res://ledger.gd")
const WAGE := 4.0
const START := {"quarry": 24.0, "dam": 18.0}
var world: Node3D
var clock := 0.0


func open() -> void:
	var led: RefCounted = world.ledger
	var d: Dictionary = led.d
	var rows := [
		[func(): return "Cash $%.0f    staff here %d    wages $%.0f a shift" % [d.money, d.staff[world.site], d.staff[world.site] * WAGE], [["Hire", hire.bind(1)], ["Let one go", hire.bind(-1)]]],
		[func(): return "Stock: " + ", ".join(d.stock.keys().map(func(g): return "%s %.0f t" % [g, d.stock[g]])), [["Send 50 t mixed", sell]]],
		[func(): return "Sent to New Avalon: %.0f t    %.0f MWh    %.0f Ml water" % [d.sent.values().reduce(func(a, b): return a + b, 0.0), d.mwh, d.water_ml], []],
		[func(): return "City growth %.0f%%    power served %d%%    jobs done %d" % [led.growth(), int(d.served * 100), d.jobs], [["Jobs", world.sys.jobs.open]]]]
	for k in L.UPGRADES:
		var u: Array = L.UPGRADES[k]
		if u[2] == world.site:
			rows.append(["%s: %s%s" % [u[0], u[3], "    Owned" if led.own(k) else ""], [] if led.own(k) else [["$%d" % u[1], buy.bind(k)]]])
	rows.append([func(): return "Latest: " + "; ".join(d.log.slice(0, 3)), []])
	world.hud.panel("Operations: " + world.hud.place.text, rows)


func buy(k: String) -> void:
	if world.ledger.buy(k):
		world.synth.play("fanfare", -14)
		if k == "fleet" and world.sys.has("pitwork"):
			world.sys.pitwork.more()
		world.sys.uses.event("bought", {"what": k})
		open()
	else:
		world.hud.warn("Not enough cash")


func hire(n: int) -> void:
	world.ledger.d.staff[world.site] = maxi(6, int(world.ledger.d.staff[world.site]) + n)


func sell() -> void:
	var load := {}
	for g in L.GOODS:
		var t: float = world.ledger.take(g, 10.0)
		if t > 0:
			load[g] = t
	if load:
		world.ledger.ship(load, "Mixed load")
		world.sys.uses.event("shipped", load)


func shop() -> void:
	world.hud.panel("Gift shop", [["A rubber duck in a hard hat", [["$12", _gift.bind(12, "Duck")]]], ["A tin of genuine Ironridge gravel", [["$6", _gift.bind(6, "Gravel")]]], ["A postcard of the dam, slightly damp", [["$2", _gift.bind(2, "Postcard")]]]])


func _gift(cost: int, what: String) -> void:
	if world.ledger.spend(cost, what):
		world.synth.play("coin", -14)
		world.sys.uses.event("gift", {"what": what})


## Wages go out and visitors pay in once a shift. A bigger crew keeps the plant quicker.
func _process(dt: float) -> void:
	clock += dt
	if world.sys.has("plant"):
		world.sys.plant.rate = 4.0 * clampf(world.ledger.d.staff.quarry / START.quarry, .4, 2.0)
	if clock > 60.0:
		clock = 0.0
		var d: Dictionary = world.ledger.d
		var wages: float = d.staff[world.site] * WAGE
		var gate: float = 110.0 + world.ledger.growth() * 2.0 + (60.0 if world.ledger.own("lookout") and world.site == "dam" else 0.0)
		d.wages += wages
		world.ledger.pay(gate - wages, "Visitors less wages")
		world.ledger.save()
