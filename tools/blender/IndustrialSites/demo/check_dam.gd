extends Node
## Titan: turbines, gates, lifts, galleries, boats, diving, crane, helicopter, cable car and the laboratory.

var c: Node


func run() -> void:
	var w: Node3D = c.world
	var info: Dictionary = w.lay.info
	c.expect("published sizes", info.gallery_m >= 2500 and info.units == 6 and info.levels == 12 and info.gates == 8 and info.buildings >= 16, info)
	await hydro(w)
	await inside(w)
	await lake(w)
	await high(w)


func hydro(w: Node3D) -> void:
	var h: Node3D = w.sys.hydro
	c.expect("eight gates and six units", h.gates.size() == 8 and h.units.size() == 6)
	await c.go(w.v3(w.lay.spawn))
	await c.wait(4.0)
	c.expect("station makes power", h.total() > 200.0, "%.0f MW" % h.total())
	var u: Dictionary = h.units[4]
	u.want = .25
	await c.wait(14.0)
	var ok: bool = h.sync(u)
	u.want = .8
	await c.wait(6.0)
	c.expect("a unit starts and synchronises", ok and u.mw > 60.0, "%.0f rpm %.0f MW" % [u.rpm, u.mw])
	h.set_gates(1.0)
	await c.wait(11.0)
	c.expect("spillway opens", h.spill() > 3000.0 and h.gates[0].sheet.visible and h.gates[0].gate.rotation.x > .8, "%.0f m3/s" % h.spill())
	c.expect("opening the gates drives the river", w.water.bodies[1].push > 2.0, w.water.bodies[1].push)
	h.set_gates(0.0)
	for k in ["outage", "leak", "jam"]:
		w.sys.events.start(k)
		await c.wait(.4)
		if k == "outage":
			c.expect("outage cuts the line", h.total() == 0.0)
			w.sys.events.restore()
		else:
			w.sys.events.keep[-1].call.call()
		await c.wait(.3)
		c.expect("event can be settled: " + k, w.sys.events.now.is_empty())
	w.sys.events.start("inflow")
	h.set_gates(1.0)
	await c.wait(11.0)
	c.expect("a flood can be passed", w.sys.events.now.is_empty())
	h.set_gates(0.0)


func inside(w: Node3D) -> void:
	for l in w.sys.lifts.cars:
		await c.go(l.node.position + Vector3.UP * .3)
		w.sys.lifts.send(l, 12)
		for i in 16:
			await c.wait(2.0)
			if "--trace" in OS.get_cmdline_user_args():
				print(l.y, " ", c.p.global_position - l.node.position, " ", c.p.velocity)
		c.expect(l.q.name + " climbs to the crest", absf(c.p.global_position.y - 180.0) < .6, "%.2f" % c.p.global_position.y)
		await c.settle()
		var a: Vector3 = c.p.global_position
		c.p.yaw = l.q.rz + PI
		await c.hold([KEY_W], 3.0)
		c.expect("and its doors let you out", c.p.global_position.distance_to(a) > 7.0 and absf(c.p.global_position.y - 180.0) < 1.5, c.p.global_position)
		var missed := []
		for k in l.q.stops.size():
			w.sys.lifts.send(l, k)
			l.y = l.q.stops[k][0]
			l.node.position.y = l.y
			await c.wait(.1)
			if l.at != k:
				missed.append(k)
		c.expect("and it serves all twelve levels", missed.is_empty(), missed)
	var fell := []
	for q in w.lay.tunnels:
		var at: Vector3 = w.v3(q, .3)
		await c.go(at)
		if c.p.global_position.distance_to(at) > 4.0:
			fell.append(q)
	c.expect("every gallery and tunnel cell has a floor", fell.is_empty(), "%d cells %s" % [w.lay.tunnels.size(), fell.slice(0, 5)])
	await c.press(w.v3(c.use("reading").at) + Vector3(0, .1, .0))
	c.expect("instrument can be read", c.heard.has("reading"))
	var crane: Node3D = w.sys.cranes.list.filter(func(x): return x.asset == "bridge_crane_160")[0]
	await c.go(crane.post() + Vector3.UP * .2)
	w.sys.uses.board(crane)
	var load_at: Vector3 = w.sys.cranes.loads[0].global_position
	for i in 2400:
		var d: Vector3 = load_at - crane.hook()
		crane.move(clampf(d.x, -1, 1), clampf(-d.z, -1, 1), clampf(d.y + 3.5, -1, 1), .0166)
		if i % 60 == 0:
			await get_tree().physics_frame
	crane.grip()
	c.expect("crane grips the rotor", crane.held != null, crane.gauge())
	var to: Vector3 = w.sys.cranes.pads[0].at
	for i in 3600:
		var d: Vector3 = to - crane.hook()
		crane.move(clampf(d.x, -1, 1), clampf(-d.z, -1, 1), clampf(d.y + 6.0, -1, 1), .0166)
		if i % 60 == 0:
			await get_tree().physics_frame
	crane.grip()
	await c.wait(2.0)
	c.expect("crane sets the rotor down on its mark", c.heard.has("crane_set"), crane.gauge())
	w.sys.uses.board(null)


func lake(w: Node3D) -> void:
	for a in ["boat_race_red", "jetski_orange", "boat_fishing", "rowboat", "tour_boat"]:
		var e: Dictionary = c.fleet(a)
		w.sys.uses.board(e.node)
		await c.settle()
		await c.wait(2.0)
		e.node.global_position = Vector3(40 + e.node.rad * 6, w.water.bodies[0].level, -600)
		e.node.linear_velocity = Vector3.ZERO
		await c.settle()
		await c.wait(2.0)
		var y: float = e.node.global_position.y - w.water.bodies[0].level
		var d: float = await c.drive(e, 5.0)
		c.expect(a + " floats and goes", absf(y) < 1.2 and d > 4.0, "rides at %.2f m, %.0f m covered" % [y, d])
	var rov: Node3D = c.fleet("rov").node
	await c.press(w.v3(c.use("rov").at, .1))
	await c.hold([KEY_C], 6.0)
	c.expect("ROV dives while the pilot stays dry", w.player.ride == rov and rov.depth() > 8.0, rov.gauge())
	w.sys.uses.board(null)
	c.expect("pilot is back at the console", c.p.global_position.distance_to(w.v3(c.use("rov").at)) < 3.0)
	await c.go(Vector3(-460, w.water.bodies[0].level - 1.0, -700))
	c.p.tank = true
	await c.hold([KEY_C], 16.0)
	c.expect("dives to the drowned village", c.p.sunk > 34.0, "%.1f m" % c.p.sunk)
	var rec: Array = w.sys.finds.left.filter(func(f): return f.q.group == "records")
	w.sys.finds.take(rec[0])
	c.expect("a village record can be collected", c.heard.has("record"))
	await c.go(Vector3(0, 80, -900))
	await c.hold([KEY_C], 12.0)
	c.expect("depth limit holds at 80 m", c.p.sunk < 92.0, "%.1f m" % c.p.sunk)
	c.p.tank = false
	w.sys.fishing.auto = true
	w.sys.fishing.cast()
	for i in 1800:
		await get_tree().process_frame
		if w.sys.fishing.state == "bite":
			w.sys.fishing.cast()
		if w.sys.fishing.state == "":
			break
	c.expect("a fish can be landed", c.heard.has("caught"), c.heard.get("caught"))
	for q in w.lay.races:
		await c.race(q)


func high(w: Node3D) -> void:
	var e: Dictionary = c.fleet("rescue_helicopter")
	var home: Vector3 = e.node.global_position
	await c.go(home + Vector3(5, .5, 0))
	w.sys.uses.board(e.node)
	e.node.drive = {"to": home + Vector3.UP * 25}
	await c.wait(9.0)
	c.expect("helicopter lifts off", e.node.global_position.y > home.y + 14, e.node.gauge())
	var at: Vector3 = w.sys.events.HIKERS
	e.node.global_position = Vector3(at.x, 600, at.z)
	e.node.drive = {"to": e.node.global_position}
	await c.settle()
	await c.wait(1.0)
	var y: float = w.sys.rescue.hikers[0].node.position.y if w.sys.rescue.hikers else 0.0
	e.node.global_position.y = y + 14
	e.node.linear_velocity = Vector3.ZERO
	e.node.drive = {"to": e.node.global_position}
	await c.wait(7.0)
	c.expect("hikers are winched aboard", c.heard.has("winched"), "ground at %.0f m" % y)
	e.node.global_position = home + Vector3.UP * 4
	e.node.drive = {"to": home + Vector3.UP * 2}
	await c.settle()
	await c.wait(2.0)
	c.expect("and brought home", c.heard.has("landed"))
	e.node.drive = {}
	w.sys.uses.board(null)
	await c.go(w.sys.cable.path.at(0) + Vector3.DOWN * 4)
	w.sys.cable.ride(0)
	await c.wait(44.0)
	c.expect("cable car reaches the crest", c.heard.has("cablecar") and c.p.global_position.y > 178, c.p.global_position)
	var d: float = await c.drive(c.fleet("service_van"), 3.0)
	c.expect("service van drives", d > 4.0, "%.1f m" % d)
	var climb: Dictionary = w.sys.ropes.climbs[-1]
	await c.go(climb.foot + climb.out + Vector3.UP * .3)
	c.p.grab(climb)
	c.p.line.t = .9
	await c.hold([KEY_W], 14.0)
	await c.settle()
	await c.wait(.5)
	c.expect("the face of the dam can be climbed", c.heard.has("climbed") and c.p.global_position.y > 178, c.p.global_position)
	w.sys.ropes.down(w.sys.ropes.drops[0])
	await c.hold([KEY_S], 14.0)
	c.expect("and roped down", c.p.global_position.y < 150.0, c.p.global_position)
	c.p.mode = "walk"
	for f in w.sys.finds.left.filter(func(f): return f.q.group == "keycard"):
		w.sys.finds.take(f)
	await c.press(w.v3(c.use("labdoor").at, .2) + Vector3(-1.2, 0, 0))
	c.expect("keycard opens the laboratory", c.heard.has("lab_open"))
	await c.press(w.v3(c.use("core").at, .2))
	c.expect("the machine at the end can be started", c.heard.has("core"))
