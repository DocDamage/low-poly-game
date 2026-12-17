extends Node3D
## Six units, eight gates, one river. Water through the runners becomes megawatts; the city wants a share that changes by the hour.

const RATED := 130.0                                        # cubic metres a second through one open unit
const SILL := 158.0
var world: Node3D
var units := []
var gates := []
var inflow := 520.0
var level := 169.5
var line_up := true                                         # breakers to the city
var demand := 600.0
var alarm := ""
var saved := 0.0


func _ready() -> void:
	for k in 6:
		units.append({"n": k + 1, "guide": .75 if k < 4 else 0.0, "want": .75 if k < 4 else 0.0, "rpm": 150.0 if k < 4 else 0.0, "on": k < 4, "fault": "", "mw": 0.0})
	for e in world.sys.fleet.role("gate"):
		gates.append({"n": int(e.data.unit), "open": 0.0, "want": 0.0, "jam": false, "gate": e.rig.get_meta("parts").swing_gate, "sheet": null})
	for e in world.sys.fleet.role("spill"):
		for g in gates:
			if g.n == int(e.data.unit):
				g.sheet = e.node
				e.node.visible = false
	for e in world.sys.fleet.role("gate") + world.sys.fleet.role("intake"):
		world.sys.fleet.still(e.node, e.asset)
	var k: Dictionary = world.sys.uses.kinds
	for n in ["control", "console"]:
		k[n] = func(_q): return ["Station control", open]
	k.gates = func(_q): return ["Spillway gate levers", open_gates]
	k.sync = func(_q): return ["Synchronising panel", open]
	k.governor = func(_q): return ["Adjust the governor", open]
	k.unit = func(q): return ["Unit %d: tune and reset" % int(q.get("unit", 1)), service.bind(int(q.get("unit", 1)) - 1)]
	for n in ["valve", "pump"]:
		k[n] = func(q): return ["Turn the valve" if n == "valve" else "Start the drainage pump", func():
			world.synth.play("servo", -14)
			world.sys.uses.event(n + "_turned", q)]
	k.rov = func(_q): return ["Pilot the inspection vehicle", func(): world.sys.uses.board(world.sys.fleet.find("rov").node)]
	k.flow = func(_q): return null
	_paint()


func open() -> void:
	var rows := [[func(): return "Output %.0f MW    city wants %.0f MW    line %s" % [total(), demand, "closed" if line_up else "TRIPPED"], [["Spillway", open_gates], ["Auto balance", balance]]],
		[func(): return "Lake %.2f m    in %.0f    turbines %.0f    spill %.0f m3/s" % [level, inflow, through(), spill()], []]]
	for u in units:
		rows.append([func(): return "Unit %d    %3.0f%% gate    %3.0f rpm    %3.0f MW    %s" % [u.n, u.guide * 100, u.rpm, u.mw, u.fault if u.fault else "on line" if u.on else "off line"],
			[["-", func(): u.want = maxf(0, u.want - .1)], ["+", func(): u.want = minf(1, u.want + .1)], ["Breaker", sync.bind(u)]]])
	world.hud.panel("Station control", rows)


func open_gates() -> void:
	var rows := [[func(): return "Lake %.2f m. Full is 169.5. Spilling %.0f m3/s." % [level, spill()], [["All open", set_gates.bind(1.0)], ["All shut", set_gates.bind(0.0)]]]]
	for g in gates:
		rows.append([func(): return "Gate %d    %3.0f%%%s" % [g.n, g.open * 100, "    JAMMED" if g.jam else ""], [["Lower", func(): g.want = maxf(0, g.want - .25)], ["Raise", func(): g.want = minf(1, g.want + .25)]]])
	world.hud.panel("Spillway gates", rows)


func set_gates(v: float) -> void:
	for g in gates:
		g.want = v
	world.synth.play("horn", -10)
	world.sys.uses.event("gates", {"open": v})


## Close the breaker only near synchronous speed.
func sync(u: Dictionary) -> bool:
	if u.on:
		u.on = false
		u.want = 0.0
		return true
	if u.fault or absf(u.rpm - 150.0) > 6.0:
		world.hud.warn("Unit %d is not in step: %.0f rpm, needs 150" % [u.n, u.rpm] if not u.fault else "Unit %d: %s" % [u.n, u.fault])
		return false
	u.on = true
	world.synth.play("clunk", -6)
	world.sys.uses.event("synced", {"unit": u.n})
	return true


func service(i: int) -> void:
	var u: Dictionary = units[i]
	if u.fault:
		world.say("", "You bleed the %s on unit %d and reset the trip." % [u.fault, u.n], 5)
		u.fault = ""
		world.sys.uses.event("repaired", {"what": "unit", "unit": u.n})
	else:
		world.say("", "Unit %d: bearing cool, brushes clean, %.0f rpm. It hums." % [u.n, u.rpm], 4)
	world.synth.play("servo", -12)


func balance() -> void:
	var need := demand / maxf(1.0, RATED * 1.0 * power_per_m3())
	for u in units:
		u.want = clampf(need, 0, 1) if not u.fault else 0.0
		need -= u.want


func power_per_m3() -> float:
	return .0098 * .91 * (level - 5.0) * (1.06 if world.ledger.own("runner") else 1.0)


func total() -> float:
	return units.reduce(func(a, u): return a + u.mw, 0.0)


func through() -> float:
	return units.reduce(func(a, u): return a + u.guide * RATED, 0.0)


func spill() -> float:
	return gates.reduce(func(a, g): return a + g.open * 34.0 * pow(maxf(0.0, level - SILL), 1.5) * .6, 0.0)


func _process(dt: float) -> void:
	var h: float = world.sky.hour
	demand = 480.0 + 190.0 * exp(-pow((h - 8.0) / 2.2, 2)) + 320.0 * exp(-pow((h - 19.0) / 2.6, 2)) + 60.0 * sin(h) + world.ledger.growth() * 1.5
	for u in units:
		if u.fault:
			u.want = 0.0
			u.on = false
		u.guide = move_toward(u.guide, u.want, dt * .12)
		var goal: float = 150.0 if u.on else u.guide * 600.0
		u.rpm = lerpf(u.rpm, minf(goal, 190.0), dt * .35)
		u.mw = u.guide * RATED * power_per_m3() if u.on and line_up else 0.0
		world.motion.want["generator_unit_%d" % u.n] = u.rpm / 150.0
	world.motion.want["turbine_pit"] = through() / (6.0 * RATED) * 1.4
	for g in gates:
		g.open = move_toward(g.open, g.open if g.jam else g.want, dt * .1)
	var hours := dt * 60.0 / 3600.0
	level = clampf(level + (inflow - through() - spill()) * hours * 3600.0 / 3.6e6, 150.0, 172.5)
	world.ledger.supply(total(), through() + spill(), demand, hours)
	_paint()
	saved += dt
	if saved > 20.0:
		saved = 0.0
		var hour_pay: float = minf(total(), demand) * .06 + minf(through(), 400.0) * .02 * (1.33 if world.ledger.own("filter") else 1.0)
		world.ledger.pay(hour_pay, "Power and water")
		world.ledger.save()
	alarm = "Lake is over the gates" if level > 170.6 else "Lake is low" if level < 161 else ""
	if alarm and fmod(saved, 5.0) < dt:
		world.hud.warn(alarm)


func _paint() -> void:
	world.water.shift(0, level)
	var flow := 0.0
	for g in gates:
		g.gate.rotation.x = g.open * .95
		if g.sheet:
			g.sheet.visible = g.open > .02
			for p in g.sheet.find_children("*", "MeshInstance3D", true, false):
				p.set_instance_shader_parameter("amount", clampf(g.open * 1.3, .1, 1.0))
		flow += g.open
	world.water.bodies[1].push = .4 + through() / 700.0 + flow * .35
	world.water.bodies[0].push = flow * 3.0
