extends SceneTree
## Combat (scripts/combat): the rules on their own (hits, blocks, parries,
## dodges, grabs, combos, regeneration), then fighters on real bodies: combos
## land, a parry opens a counter, knockdowns ragdoll and get up face up or down,
## styles switch only when known, and AI opponents of every role fight on their own.

var failed := 0
var checks := 0
const DT := 1.0 / 30.0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		print("FAIL ", what)


func _initialize() -> void:
	run.call_deferred()


func body() -> Node3D:
	var R = load("res://scripts/world/resident.gd")
	var b: Node3D = R.new()
	root.add_child(b)
	b.build(37, false, R.HARBOR.duplicate())
	return b


func fighter(at: Vector3, yaw: float, style := "street", seed := 1) -> Fighter:
	var f := Fighter.new()
	root.add_child(f)
	f.setup(body(), style, at, yaw, seed)
	return f


func steps(fs: Array, seconds: float, each := Callable()) -> void:
	for i in int(seconds / DT):
		if each.is_valid():
			each.call()
		for f in fs:
			f.step(DT)


func run() -> void:
	rules()
	bodies()
	throws()
	swords()
	ai()
	print(("PASS" if failed == 0 else "FAIL") + " combat %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)


func rules() -> void:
	var d := CombatRules.data()
	for id in d.styles:
		var s: Dictionary = d.styles[id]
		for c in s.light + s.heavy + [s.grab, s.counter]:
			check(d.moves.has(c), "%s move %s has numbers" % [id, c])
		for c in s.light + s.heavy + [s.grab, s.counter, s.block, s.parry, s.stance]:
			check(ClipLibrary.library().has_animation(String(c)), "%s clip %s exists" % [id, c])
	for r in d.reactions.values():
		check(ClipLibrary.library().has_animation(String(r)), "reaction clip %s exists" % r)
	var hit := CombatRules.resolve("Punch_Cross", {})
	check(hit.result == "hit" and is_equal_approx(float(hit.damage), 7.0), "an unguarded cross hits for 7")
	var blk := CombatRules.resolve("Punch_Cross", {"blocking": true, "block_age": 1.0})
	check(blk.result == "blocked" and float(blk.damage) < 2.0, "a held guard soaks most of it (%.1f)" % blk.damage)
	var heavy := CombatRules.resolve("Box_Overhand", {"blocking": true, "block_age": 1.0})
	check(heavy.result == "blocked" and float(heavy.damage) > float(blk.damage) * 3.0, "heavy moves break through the guard")
	check(CombatRules.resolve("Punch_Cross", {"blocking": true, "block_age": 0.1}).result == "parried", "a late guard press parries")
	check(CombatRules.resolve("Punch_Cross", {"blocking": true, "block_age": 0.25}).result == "blocked", "an early guard only blocks")
	check(CombatRules.resolve("Punch_Cross", {"blocking": true, "block_age": 0.25, "parry_bonus": 0.1}).result == "parried", "Wing Chun's wider parry window")
	check(CombatRules.resolve("Punch_Cross", {"blocking": true, "block_age": 0.1, "facing_dot": -1.0}).result == "hit", "a guard does not cover the back")
	check(CombatRules.resolve("Wrestle_Suplex", {"blocking": true, "block_age": 1.0}).result == "hit", "grabs go through a guard")
	check(CombatRules.resolve("Wrestle_Suplex", {"invulnerable": true}).result == "dodged", "a dodge beats a grab")
	var st := CombatRules.style("street")
	check(CombatRules.combo_clip("street", "light", 0) == st.light[0] and CombatRules.combo_clip("street", "light", 1) == st.light[1], "light presses run down the light chain")
	check(CombatRules.combo_clip("street", "heavy", 2) == st.heavy[1], "heavy after two lights finishes with the second heavy")
	check(CombatRules.in_reach("Punch_Jab", Vector3(0, 0, -1.0)) and not CombatRules.in_reach("Punch_Jab", Vector3(0, 0, 1.0)), "blows land in front, not behind")
	check(not CombatRules.in_reach("Punch_Jab", Vector3(0, 0, -2.0)), "blows have reach")
	check(CombatRules.regen(50, 1.0, 1.0) == 50.0 and CombatRules.regen(50, 5.0, 1.0) > 50.0, "health regenerates only after a pause")


func bodies() -> void:
	# a and b face each other one metre apart: a at z=0 facing -Z, b at z=-1 facing +Z
	var a := fighter(Vector3.ZERO, 0.0)
	var b := fighter(Vector3(0, 0, -1.0), PI)
	a.opponents = [b]
	b.opponents = [a]
	a.press("light")
	steps([a, b], 0.25)
	a.press("light")
	steps([a, b], 1.2)
	check(b.health < 100.0 - 10.0, "a jab-cross combo lands (%.0f)" % b.health)
	check(a.state == "ready", "the attacker recovers (%s)" % a.state)
	# parry -> counter
	b.health = 100.0
	steps([a, b], 0.6)
	a.press("light")
	var t := a.time_to_hit()
	steps([a, b], t - 0.1)
	b.guard(true)
	steps([a, b], 0.2)
	check(a.state == "stagger", "a parried attacker reels (%s)" % a.state)
	b.guard(false)
	var countered := [false]
	b.event.connect(func(k, _f): if k == "counter": countered[0] = true)
	b.press("light")
	steps([a, b], 1.0)
	check(countered[0] and b.clip == String(CombatRules.style("street").counter), "attacking after a parry counters (%s)" % b.clip)
	# knockdown and ragdoll
	a.health = 100.0
	steps([a, b], 1.0)
	b.press("light"); steps([a, b], 0.3); b.press("light"); steps([a, b], 0.3); b.press("heavy")
	var lowest := [99.0]
	steps([a, b], 2.4, func(): lowest[0] = minf(lowest[0], (a.motion.joints.Hips as Node3D).position.y))
	check(lowest[0] < 0.35, "the knocked-down body lies on the ground (hips %.2f)" % lowest[0])
	steps([a, b], 2.5)
	check(a.state == "ready", "it gets up again (%s)" % a.state)
	# style switching
	check(not a.switch_style("wing_chun"), "an unknown style cannot be used")
	a.known_styles.append("wing_chun")
	check(a.switch_style("wing_chun") and a.style_id == "wing_chun", "a learned style switches instantly")
	steps([a, b], 0.5)
	check(a.motion.base == "Stance_Wing_Chun", "the new stance plays (%s)" % a.motion.base)
	# dodge
	var before := a.pos
	a.dodge(Vector3.BACK)
	steps([a], 0.7)
	check(a.pos.distance_to(before) > 2.0, "a dodge roll covers ground (%.1f m)" % a.pos.distance_to(before))
	# defeat
	b.health = 5.0
	b.state = "ready"
	a.pos = Vector3.ZERO; a.yaw = 0.0; b.pos = Vector3(0, 0, -1.0)
	a.switch_style("street")
	steps([a, b], 0.4)
	a.press("heavy")
	steps([a, b], 3.0)
	check(b.state == "defeated" and not b.alive(), "the last blow defeats (%s)" % b.state)
	for f in [a, b]:
		f.body.free()
		f.free()


func ai() -> void:
	for role in CombatRules.data().enemies:
		var p := fighter(Vector3.ZERO, 0.0, "street", 3)
		var e := fighter(Vector3(0, 0, -4.0), PI, String(CombatRules.data().enemies[role].style), 5)
		p.opponents = [e]
		e.opponents = [p]
		p.bounds = 4.2
		e.bounds = 4.2
		var brain := CombatAI.new(e, p, role, 11)
		var start := p.health
		var hits := [0]
		e.event.connect(func(k, _f): if k in ["grab", "counter"]: hits[0] += 1)
		steps([p, e], 25.0, func(): brain.tick(DT))
		check(p.health < start or p.state in ["down", "defeated", "getup"] or hits[0] > 0, "%s attacks on its own (player %.0f)" % [role, p.health])
		# the AI defends against a stream of player attacks
		var blocked := [0]
		e.event.connect(func(k, _f): if k in ["blocked", "parry", "dodged"]: blocked[0] += 1)
		p.health = 100.0
		if p.state == "defeated":
			p.get_up()
		steps([p, e], 2.0, func(): brain.tick(DT))
		for i in 40:
			p.walk(Vector3.ZERO, e.pos)
			if p.state == "ready" and p.pos.distance_to(e.pos) < 1.4:
				p.press("light")
			elif p.state == "ready":
				p.walk((e.pos - p.pos).normalized(), e.pos)
			steps([p, e], 0.25, func(): brain.tick(DT))
		var guards: float = float(CombatRules.data().enemies[role].block) + float(CombatRules.data().enemies[role].parry) + float(CombatRules.data().enemies[role].dodge)
		check(blocked[0] > 0 or guards < 0.25, "%s defends (%d)" % [role, blocked[0]])
		check(absf(e.pos.x) <= 4.21 and absf(e.pos.z) <= 4.21, "%s stays in the ring" % role)
		for f in [p, e]:
			f.body.free()
			f.free()


## Paired throws: the victim is carried along the path, stays above the floor,
## lands flat with no jump and takes the damage; turning throws turn the thrower's root.
func throws() -> void:
	for t in ["Throw_Shoulder", "Wrestle_Suplex", "Police_Arm_Bar", "Sidestep_Throw"]:
		var a := fighter(Vector3.ZERO, 0.0)
		var v := fighter(Vector3(0, 0, -0.8), PI, "street", 2)
		a.opponents = [v]
		v.opponents = [a]
		a._attack(t)
		var low := 9.0
		var last := Vector3.ZERO
		var jump := 0.0
		var flew := false
		for i in 96:
			a.step(DT)
			v.step(DT)
			var w: Vector3 = v.motion.joints.Hips.global_position
			if v.state == "thrown":
				flew = true
				for j in v.motion.joints.values():
					low = minf(low, (j as Node3D).global_position.y)
			elif flew and jump == 0.0:
				jump = w.distance_to(last) + 0.0001
			last = w
		check(flew, t + ": the victim is carried")
		check(low > -0.05, t + ": the thrown body stays above the floor (%.2f)" % low)
		check(jump < 0.35, t + ": no jump on landing (%.2f)" % jump)
		check(v.health < v.max_health, t + ": the landing hurts")
		check(is_equal_approx(wrapf(a.yaw, -PI, PI), wrapf(float(CombatRules.move(t).get("turn", 0.0)), -PI, PI)), t + ": the thrower ends turned by the move's turn")
		for f in [a, v]:
			f.body.queue_free()
			f.queue_free()


func _pair(style: String, gap: float) -> Array:
	var a := Fighter.new()
	root.add_child(a)
	a.known_styles = [style]
	a.setup(body(), style, Vector3.ZERO, 0.0, 1)
	var v := fighter(Vector3(0, 0, -gap), PI, "street", 2)
	a.opponents = [v]
	v.opponents = [a]
	return [a, v]


## Swords: blades in the fists, combos land, and each free special does its job.
func swords() -> void:
	for st in ["katana", "dual"]:
		var s := CombatRules.style(st)
		for c in s.light + s.heavy + s.specials.values().filter(func(x): return x is String) + s.specials.air:
			check(ClipLibrary.library().has_animation(String(c)) and not CombatRules.move(String(c)).is_empty(), st + ": clip and numbers for " + String(c))
	var p := _pair("katana", 1.6)
	var a: Fighter = p[0]
	var v: Fighter = p[1]
	check(Weapon.holding(a.motion.joints.Hand_R) and not Weapon.holding(a.motion.joints.Hand_L), "a katana sits in the right fist")
	a.known_styles.append("dual")
	a.switch_style("dual")
	check(Weapon.holding(a.motion.joints.Hand_L), "twin blades fill both fists")
	steps([a, v], 0.5)
	a.known_styles.append("street")
	a.switch_style("street")
	check(not Weapon.holding(a.motion.joints.Hand_R), "bare-handed styles put the blades away")
	check(a.special() == "", "no specials without a sword")
	steps([a, v], 0.5)
	a.switch_style("katana")
	steps([a, v], 0.5)
	# launcher and aerial combo
	var got := a.special()
	check(got == "Katana_Rising_Slash", "near foe: the special is the launcher (%s, %s, %.2f)" % [got, a.state, a.pos.distance_to(v.pos)])
	var top := [0.0]
	steps([a, v], 0.6, func(): top[0] = maxf(top[0], v.motion.joints.Hips.global_position.y))
	check(v.state == "thrown" and a._air_target() == v, "the launcher throws the foe into the air")
	var hp := v.health
	for i in 3:
		a.press("light")
		steps([a, v], 0.45, func(): top[0] = maxf(top[0], v.motion.joints.Hips.global_position.y))
	check(v.health < hp, "light presses run the aerial combo")
	check(top[0] > 1.8, "the foe flies high (%.2f)" % top[0])
	steps([a, v], 3.0)
	check(v.state in ["down", "getup", "ready"], "the juggled foe comes down")
	for f in p:
		f.body.queue_free()
		f.queue_free()
	# energy wave at range
	p = _pair("katana", 7.0)
	a = p[0]
	v = p[1]
	check(a.special() == "Energy_Wave", "far foe: the special is the energy wave")
	steps([a, v], 1.6)
	check(v.health < v.max_health and a.waves.is_empty(), "the wave crosses the gap and hits")
	for f in p:
		f.body.queue_free()
		f.queue_free()
	# dash slash while moving, ending past the foe
	p = _pair("katana", 4.0)
	a = p[0]
	v = p[1]
	a.walk(Vector3.FORWARD)
	check(a.special() == "Dash_Slash", "moving: the special is the dash slash")
	steps([a, v], 1.0)
	check(v.health < v.max_health and a.pos.z < v.pos.z, "the dash slash cuts through and ends beyond the foe")
	for f in p:
		f.body.queue_free()
		f.queue_free()
	# finisher on a weak foe
	p = _pair("katana", 1.6)
	a = p[0]
	v = p[1]
	v.health = 10.0
	var fin := [false]
	a.event.connect(func(k, _f): if k == "finisher": fin[0] = true)
	check(a.special() == "Sword_Finisher" and fin[0], "weak foe close by: the special is the finisher")
	steps([a, v], 4.5)
	check(v.state == "defeated", "the finisher ends the fight")
	for f in p:
		f.body.queue_free()
		f.queue_free()
