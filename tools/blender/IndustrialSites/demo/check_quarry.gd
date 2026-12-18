extends Node
## Ironridge: trucks, digger, plant, trains, mine, diving, racing, blasting and faults.

var c: Node


func run() -> void:
	var w: Node3D = c.world
	var info: Dictionary = w.lay.info
	c.expect("published sizes", info.tunnel_m >= 3000 and info.rail_m >= 2000 and info.buildings >= 14 and info.depth_m == 150, info)
	for a in ["haul_truck_240t", "articulated_dumper", "quarry_pickup", "bulldozer", "mountain_bike", "offroad_buggy", "wheel_loader"]:
		var d: float = await c.drive(c.fleet(a), 4.0)
		c.expect(a + " drives", d > 5.0 and d < 120.0, "%.1f m" % d)
	var truck: Dictionary = w.sys.fleet.all.filter(func(e): return e.asset == "haul_truck_240t" and e.role == "drive")[0]
	var dig: Dictionary = w.sys.fleet.role("excavator")[0]
	await c.go(dig.node.global_position + Vector3(0, 1, 9))
	w.sys.uses.board(dig.node)
	await c.hold([KEY_S], 2.2)
	await c.hold([KEY_Q], .6)
	await c.hold([KEY_SPACE], .3)
	c.expect("excavator scoops", dig.node.held > 0, dig.node.gauge())
	await c.hold([KEY_W], 3.0)
	var t: Vector3 = dig.node.teeth()
	truck.node.freeze = true
	truck.node.global_position = Vector3(t.x, w.ground(Vector3(t.x, -100, t.z), 0, 80).y + .2, t.z)
	await c.hold([KEY_C], .3)
	c.expect("bucket fills the truck", truck.node.load_t > 0, truck.node.gauge())
	w.sys.uses.board(null)
	truck.node.fill(100, "ore")
	await c.go(Vector3(-262, 1, 420))
	truck.node.global_transform = Transform3D(Basis(Vector3.UP, PI / 2), Vector3(-262, .4, 430))
	var ore: float = w.sys.plant.ore
	w.sys.uses.board(truck.node)
	await c.hold([KEY_R], 5.0)
	c.expect("truck tips ore into the hopper", c.heard.has("ore") and truck.node.load_t <= 0, "%.0f to %.0f t" % [ore, w.sys.plant.ore])
	w.sys.uses.board(null)
	var iron: float = w.ledger.d.stock.iron
	w.sys.plant.recipe = "Iron rich"
	await c.wait(3.0)
	c.expect("plant turns ore into products", w.ledger.d.stock.iron > iron, "%.1f t more iron" % (w.ledger.d.stock.iron - iron))
	await trains(w)
	await mine(w)
	await edge(w)
	await faults(w)


func trains(w: Node3D) -> void:
	var tr: Node3D = w.sys.trains
	var money: float = w.ledger.d.money
	w.ledger.add("iron", 100)
	tr.board_goods("iron")
	c.expect("train loads and leaves", tr.dispatch())
	tr.freight.s += 0.0
	await c.wait(4.0)
	c.expect("freight train moves", tr.freight.v > 1.0, "%.1f m/s" % tr.freight.v)
	tr.freight.laps = .999
	await c.wait(2.0)
	c.expect("freight reaches New Avalon", w.ledger.d.money > money and w.ledger.d.sent.get("iron", 0) > 0, w.ledger.d.sent)
	await c.go(tr.tram.post() + Vector3.UP * .2)
	w.sys.uses.board(tr.tram)
	await c.hold([KEY_W], 5.0)
	c.expect("mine train drives", tr.tram.v > 2.0, "%.1f m/s" % tr.tram.v)
	tr.tram.v = 0.0
	w.sys.uses.board(null)


func mine(w: Node3D) -> void:
	var l: Dictionary = w.sys.lifts.cars[0]
	await c.go(l.node.position + Vector3.UP * .3)
	c.expect("stands in the mine cage", absf(c.p.global_position.y - l.y) < .5, c.p.global_position)
	w.sys.lifts.send(l, 2)
	await c.wait(34.0)
	c.expect("cage reaches the deep level", absf(c.p.global_position.y + 150.0) < 1.0, "%.1f" % c.p.global_position.y)
	await c.settle()
	var a: Vector3 = c.p.global_position
	c.p.yaw = PI / 2
	await c.hold([KEY_W], 5.0)
	c.expect("player walks out of the cage", c.p.global_position.distance_to(a) > 6.0 and absf(c.p.global_position.y + 150.0) < 1.0, c.p.global_position)
	c.expect("mine is dark", w.underground(c.p.global_position))
	var fell := []
	for q in w.lay.tunnels:
		var at: Vector3 = w.v3(q, .4)
		await c.go(at)
		if c.p.global_position.distance_to(at) > 4.0:
			fell.append(q)
	c.expect("every tunnel cell has a floor", fell.is_empty(), "%d cells %s" % [w.lay.tunnels.size(), fell.slice(0, 5)])
	await c.press(w.v3(c.use("rescue").at, .2) + Vector3(.8, 0, 0))
	c.expect("lost miner can be rescued", c.heard.has("rescued"))


func edge(w: Node3D) -> void:
	var lake: Dictionary = w.water.bodies[0]
	await c.go(Vector3(-500, lake.level - 1.0, -180))
	c.expect("player floats in the flooded quarry", c.p.mode == "swim", c.p.global_position)
	c.p.tank = true
	await c.hold([KEY_C], 22.0)
	c.expect("dives toward the 45 m bed", c.p.sunk > 34.0 and c.p.sunk < 47.0, "%.1f m" % c.p.sunk)
	c.p.tank = false
	var climb: Dictionary = w.sys.ropes.climbs[0]
	await c.go(climb.foot + climb.out + Vector3.UP * .3)
	c.p.grab(climb)
	await c.hold([KEY_W], 22.0)
	await c.wait(.5)
	c.expect("climbs a pit bench", c.heard.has("climbed") and c.p.global_position.y > climb.top.y - 2.0, "%.1f m up" % (c.p.global_position.y - climb.foot.y))
	await c.settle()
	w.sys.ropes.down(w.sys.ropes.drops[0])
	await c.hold([KEY_S], 12.0)
	c.expect("ropes back down", c.heard.has("descended"), c.p.global_position)
	await races(w)


func races(w: Node3D) -> void:
	for q in w.lay.races:
		await c.race(q)


func faults(w: Node3D) -> void:
	await c.go(Vector3(141, -149, -52))
	w.sys.pitwork.charge = true
	w.sys.pitwork.blast()
	await c.wait(6.0)
	c.expect("blast throws rock", c.heard.has("blasted"))
	for k in 70:
		w.sys.pitwork.throw("boulder_granite_2", Vector3(236, -110, -100) + Vector3(k % 7, k / 7, 0) * 3.0)
	await c.wait(.2)
	var live: int = w.sys.pitwork.loose.filter(is_instance_valid).size()
	c.expect("loose boulders stay capped at %d (live %d)" % [w.sys.pitwork.LOOSE_LIMIT, live], live <= w.sys.pitwork.LOOSE_LIMIT)
	for k in ["slide", "breakdown", "outage"]:
		w.sys.events.start(k)
		await c.wait(.4)
		var off: bool = {"slide": w.sys.pitwork.blocked != Vector3.INF, "breakdown": w.sys.plant.fault != "", "outage": w.sys.events.now.kind == "outage"}[k]
		w.sys.events.keep[0].call.call()
		await c.wait(.4)
		c.expect("event can be settled: " + k, off and w.sys.events.now.is_empty())
	w.sys.events.start("flood")
	await c.wait(6.0)
	c.expect("deep level floods", w.sys.rescue.rise > .1)
	await c.press(w.v3(c.use("pump").at, .2))
	w.sys.uses.event("pumped", {})
	c.expect("pump drains it", w.sys.events.now.is_empty())
	var moved: Vector3 = w.sys.pitwork.trucks[0].node.position
	await c.wait(12.0)
	c.expect("automatic ore trucks keep running", w.sys.pitwork.trucks.any(func(t): return t.v > 1.0) or moved != w.sys.pitwork.trucks[0].node.position)
	await c.go(w.v3([-575, -372, 4]))
	for i in 600:
		await get_tree().process_frame
		if w.sys.nav.baked:
			break
	c.expect("navigation mesh bakes", w.sys.nav.baked > 0)
