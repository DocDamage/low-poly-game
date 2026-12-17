extends Node3D
## The freight loop and the mine tramway.

var world: Node3D
var freight: Node3D
var tram: Node3D
const WAGON := 60.0
const GOODS := ["aggregate", "concrete", "iron", "lime", "sand"]


func _ready() -> void:
	if not world.lay.has("trains"):
		return
	var T := load("res://train.gd")
	var q: Dictionary = world.lay.trains[0]
	freight = T.new()
	freight.label = "freight"
	freight.make(world, world.lay.routes.rail, q.cars, q.at, 1.0, .72)
	tram = T.new()
	tram.label = "tram"
	tram.top = 7.0
	tram.pull = .9
	tram.make(world, world.lay.routes.tram, ["mine_locomotive", "minecart_ore", "minecart_gem", "minecart_stone", "minecart_ore"], 180.0, .35, .5)
	for e in [["Freight engine", freight], ["Mine train", tram]]:
		add_child(e[1])
		world.sys.fleet.all.append({"asset": e[1].asset, "node": e[1], "rig": e[1], "role": "crane", "data": {}, "name": e[0]})
	world.sys.uses.kinds.merge({"freight": func(_q): return ["Freight office: load and dispatch", open],
		"weigh": func(_q): return ["Weigh the truck", weigh], "gantry": func(_q): return ["Load a container", func():
			board_goods("concrete")
			world.synth.play("clang", -14)]})
	world.sys.uses.happened.connect(_heard)


func board_goods(g: String) -> float:
	var full := 0.0
	for k in freight.cargo:
		full += freight.cargo[k]
	var n: float = world.ledger.take(g, minf(WAGON, 5 * WAGON - full))
	if n > 0:
		freight.cargo[g] = freight.cargo.get(g, 0.0) + n
		freight.show_load(true)
		world.synth.play("rumble", -14)
		world.sys.uses.event("freight_loaded", {"goods": g, "tonnes": n})
	return n


func dispatch() -> bool:
	if freight.cargo.is_empty() or freight.cruise > 0:
		return false
	freight.cruise = 14.0
	freight.laps = 0.0
	world.synth.play("horn", -8)
	world.sys.uses.event("dispatched", {})
	return true


func open() -> void:
	var rows := [[func(): return "Train: %s    %s" % ["on the road, %d%% of the lap" % int(freight.laps * 100) if freight.cruise > 0 else "standing in the yard", freight.cargo], []]]
	for g in GOODS:
		rows.append([func(): return "%s: %.0f t in the silo" % [g.capitalize(), world.ledger.d.stock.get(g, 0.0)], [["Load a wagon", board_goods.bind(g)]]])
	rows.append(["One lap takes the train past the weighbridge and off to New Avalon.", [["Send the driver", dispatch]]])
	world.hud.panel("Freight terminal", rows)


func weigh() -> void:
	for e in world.sys.fleet.all:
		if e.role == "drive" and "load_t" in e.node and e.node.load_t > 0 and e.node.global_position.distance_to(world.player.global_position) < 22:
			if e.node.goods == "ore":
				world.say("Weighbridge", "That is raw ore. The crusher wants it first.", 4)
				return
			var paid: float = world.ledger.ship({e.node.goods: e.node.load_t}, "Truck load of " + e.node.goods)
			world.say("Weighbridge", "%.0f tonnes of %s for New Avalon. $%.0f." % [e.node.load_t, e.node.goods, paid], 5)
			world.sys.uses.event("road_delivery", {"tonnes": e.node.load_t, "goods": e.node.goods})
			e.node.load_t = 0.0
			e.node.fill(0, "")
			return
	world.say("Weighbridge", "Park a loaded truck on the plate first.", 4)


func _heard(n: String, q: Dictionary) -> void:
	if n == "lap" and q.label == "freight" and not freight.cargo.is_empty():
		var paid: float = world.ledger.ship(freight.cargo, "Freight train")
		world.hud.warn("Freight delivered to New Avalon: $%.0f" % paid, 5)
		world.sys.uses.event("freight_delivered", {"cargo": freight.cargo})
		freight.cargo = {}
		freight.show_load(false)
		freight.cruise = 0.0
	elif n == "lap" and q.label == "tram":
		world.ledger.add("iron", 6.0)
		world.hud.warn("Mine train brought out 6 t of iron ore", 4)
		world.sys.uses.event("tram_run", {})
