extends Node
## Plays every mission on the job board from start to pay packet, through the same prompts and panels a player uses.

var c: Node
var w: Node3D


func run() -> void:
	w = c.world
	w.ledger.d.done = []
	for j in w.sys.jobs.JOBS[w.site]:
		var before: float = w.ledger.d.money
		w.sys.jobs.begin(j[0])
		await call(w.site + "_" + j[0])
		await c.wait(.3)
		var done: bool = w.site + j[0] in w.ledger.d.done
		c.expect("mission can be finished: " + j[1], done and w.ledger.d.money > before, "" if done else "stuck at: " + w.sys.jobs.now.steps[w.sys.jobs.step][0])
		w.sys.jobs.now = {}
		w.sys.uses.board(null)
		w.sys.events.end()
		w.hud.close()


func at(use: String, n := 0) -> Vector3:
	return w.v3(w.lay.uses.filter(func(q): return q.use == use)[n].at, .1)


## Press a button on the open panel by the words on its row.
func click(row: String, button: String) -> void:
	for h in w.hud.box.find_children("*", "HBoxContainer", true, false):
		var label: Array = h.find_children("*", "Label", true, false)
		if label and label[0].text.contains(row):
			for b in h.find_children("*", "Button", true, false):
				if b.text == button:
					b.pressed.emit()
					return


func park(e: Dictionary, p: Vector3) -> void:
	e.node.freeze = true
	e.node.global_transform = Transform3D(Basis(), p + Vector3.UP * .3)


func quarry_haul() -> void:
	var truck: Dictionary = c.fleet("haul_truck_240t")
	var dig: Dictionary = w.sys.fleet.role("excavator")[0]
	w.sys.uses.board(truck.node)
	await c.go(dig.node.global_position + Vector3(0, 1, 9))
	w.sys.uses.board(dig.node)
	for i in 3:
		await c.hold([KEY_S], 1.2)
		await c.hold([KEY_Z if i else KEY_Q], .6)
		await c.hold([KEY_SPACE], .3)
		if dig.node.held > 0:
			break
	await c.hold([KEY_W], 3.0)
	var t: Vector3 = dig.node.teeth()
	park(truck, Vector3(t.x, w.ground(Vector3(t.x, -100, t.z), 0, 80).y, t.z))
	await c.hold([KEY_C], .3)
	await c.go(Vector3(-262, 1, 420))
	truck.node.global_transform = Transform3D(Basis(Vector3.UP, PI / 2), Vector3(-262, .4, 430))
	w.sys.uses.board(truck.node)
	await c.hold([KEY_R], 5.0)


func quarry_road() -> void:
	var e: Dictionary = c.fleet("articulated_dumper")
	e.node.load_t = 0.0
	w.ledger.add("concrete", 200)
	park(e, at("chute", 2) + Vector3(0, 0, 8))
	await c.press(at("chute", 2))
	park(e, at("weigh", 1) + Vector3(6, 0, 4))
	await c.press(at("weigh", 1))


func quarry_sort() -> void:
	w.ledger.add("iron", 100)
	await c.go(at("sorting"))
	w.sys.uses.press()
	click("Iron rich", "Use")
	w.hud.close()
	await c.go(at("freight"))
	w.sys.uses.press()
	click("Iron", "Load a wagon")
	click("One lap", "Send the driver")
	w.sys.trains.freight.laps = .999
	await c.wait(4.0)


func quarry_blast() -> void:
	await c.press(at("charge"))
	await c.press(at("blast"))
	await c.wait(6.0)


func quarry_lost() -> void:
	for n in 2:
		for p in w.sys.people.get_children():
			if "follow" in p:
				p.follow = false
		await c.press(at("rescue", n) + Vector3(.8, 0, 0))


func quarry_tram() -> void:
	await c.go(w.sys.trains.tram.post())
	w.sys.uses.board(w.sys.trains.tram)
	w.sys.trains.tram.laps = .985
	await c.hold([KEY_W], 12.0)


func climb(l: Dictionary) -> void:
	await c.go(l.foot + l.out + Vector3.UP * .3)
	c.p.grab(l)
	c.p.line.t = .9
	await c.hold([KEY_W], 14.0)
	await c.settle()
	w.sys.ropes.down(w.sys.ropes.drops[0])
	await c.hold([KEY_S], 34.0)


func quarry_climb() -> void:
	await climb(w.sys.ropes.climbs[0])


func dam_climb() -> void:
	await climb(w.sys.ropes.climbs[-1])


func dive(p: Vector3) -> void:
	c.p.tank = true
	await c.go(p)
	await c.wait(1.0)
	c.p.tank = false


func quarry_dive() -> void:
	await dive(Vector3(-520, -46, -190))


func quarry_repair() -> void:
	await c.press(at("repair"))
	await c.press(at("bench"))


func dam_sync() -> void:
	var u: Dictionary = w.sys.hydro.units[5]
	u.want = .25
	await c.wait(14.0)
	w.sys.hydro.sync(u)


func dam_patrol() -> void:
	var l: Dictionary = w.sys.lifts.cars[0]
	w.sys.lifts.send(l, 0)
	await c.go(l.node.position + Vector3.UP * .2)
	w.sys.lifts.send(l, 1)
	await c.wait(10.0)
	w.sys.lifts.send(l, 0)
	await c.wait(10.0)
	for n in 3:
		await c.press(at("reading", n * 2))


func dam_outage() -> void:
	await c.press(at("restore"))


func dam_leak() -> void:
	await c.press(w.sys.events.spot)
	await c.press(at("pump", 6))


func dam_hikers() -> void:
	var e: Dictionary = c.fleet("rescue_helicopter")
	var home: Vector3 = w.v3(e.data.at)
	await c.go(home + Vector3(5, .5, 0))
	w.sys.uses.board(e.node)
	await c.settle()
	var h: Vector3 = w.sys.events.HIKERS
	for p in [Vector3(h.x, 600, h.z), Vector3.INF, home + Vector3.UP * 3]:
		if p == Vector3.INF:
			p = w.sys.rescue.hikers[0].node.position + Vector3.UP * 14
		e.node.linear_velocity = Vector3.ZERO
		e.node.global_position = p
		e.node.drive = {"to": p if p.y > 200 else home + Vector3.UP * 2}
		await c.settle()
		await c.wait(7.0)
	e.node.drive = {}


func dam_rotor() -> void:
	var k: Node3D = w.sys.cranes.list.filter(func(x): return x.asset == "bridge_crane_160")[0]
	await c.go(k.post() + Vector3.UP * .2)
	w.sys.uses.board(k)
	var item: Node3D = w.sys.cranes.loads[0]
	var pad: Vector3 = w.sys.cranes.pads[0].at
	for leg in [[item.global_position + Vector3(0, 0, 0), 3.5], [pad, 6.0]]:
		for i in 3600:
			var d: Vector3 = leg[0] - k.hook()
			k.move(clampf(d.x, -1, 1), clampf(-d.z, -1, 1), clampf(d.y + leg[1], -1, 1), .0166)
		k.grip()
		await c.wait(2.0)


func dam_inspect() -> void:
	await dive(Vector3(-141, 150, 23))


func dam_bell() -> void:
	await dive(Vector3(-460, 132, -744))
	for f in w.sys.finds.left.filter(func(f): return f.q.group == "records").slice(0, 3):
		w.sys.finds.take(f)


func dam_lab() -> void:
	for f in w.sys.finds.left.filter(func(f): return f.q.group == "keycard"):
		w.sys.finds.take(f)
	w.sys.finds.opened = false
	await c.press(at("labdoor") + Vector3(-1.2, 0, 0))
	await c.press(at("core"))
