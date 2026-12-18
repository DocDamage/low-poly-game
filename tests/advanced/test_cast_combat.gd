extends SceneTree
## Townsfolk fighting (CastActor.to_fighter): every kit person can become a
## combat Fighter; those carrying something usable fight with it in the
## "improvised" style (the item in the right fist, more damage and reach),
## the rest fight bare-handed; and an armed townsperson's blows land.

var failed := 0
var checks := 0
const DT := 1.0 / 30.0
## Further apart than a bare-handed jab reaches, even with its step in.
const GAP := 1.9


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		print("FAIL ", what)


func _initialize() -> void:
	run.call_deferred()


func steps(fs: Array, seconds: float) -> void:
	for i in int(seconds / DT):
		for f in fs:
			f.step(DT)


func run() -> void:
	moves()
	everyone()
	fight()
	print(("PASS" if failed == 0 else "FAIL") + " cast combat %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)


func moves() -> void:
	var s := CombatRules.style("improvised")
	check(not s.is_empty(), "the improvised style exists")
	for c in s.light + s.heavy + [s.counter, s.stance]:
		check(ClipLibrary.library().has_animation(String(c)), "improvised: clip " + String(c))
	for c in s.light + s.heavy:
		check(not CombatRules.move(String(c)).is_empty(), "improvised: numbers for " + String(c))


func everyone() -> void:
	var people: Dictionary = CastActor.roles().people
	var armed := 0
	var total := 0
	var kinds := {}
	for kit in people:
		for who in people[kit]:
			var a := CastActor.spawn(kit, who)
			if a == null:
				continue
			root.add_child(a)
			total += 1
			var w := a.weapon_item()
			var f := a.to_fighter()
			check(f != null and f.alive(), "%s/%s becomes a fighter" % [kit, who])
			var holds := Weapon.holding(f.motion.joints.Hand_R)
			if w.is_empty():
				check(not holds and f.damage_scale == 1.0, "%s/%s fights bare-handed" % [kit, who])
			else:
				armed += 1
				kinds[w.kind] = int(kinds.get(w.kind, 0)) + 1
				check(holds and f.style_id == "improvised" and f.damage_scale > 0.0, "%s/%s swings their %s" % [kit, who, w.kind])
			a.free()
	print("  %d of %d townsfolk armed: %s" % [armed, total, kinds])
	check(armed > 0 and armed < total, "some townsfolk are armed and some are not")


func pair(kit_a: String, who_a: String, kit_b: String, who_b: String, gap: float) -> Array:
	var a := CastActor.spawn(kit_a, who_a)
	var b := CastActor.spawn(kit_b, who_b)
	root.add_child(a)
	root.add_child(b)
	var fa := a.to_fighter(Vector3(0, 0, gap * 0.5), 0.0, 3)
	var fb := b.to_fighter(Vector3(0, 0, -gap * 0.5), PI, 5)
	fa.opponents = [fb]
	fb.opponents = [fa]
	steps([fa, fb], 0.3)
	return [fa, fb]


func fight() -> void:
	var knight := CastActor.spawn("castle", "Cast_Knight_Silver")
	root.add_child(knight)
	check(String(knight.weapon_item().get("kind", "")) == "own_tool", "the knight fights with their own sword")
	knight.free()
	# an armed salvager lands blows from further away than fists reach
	var p := pair("reclamation", "Cast_Rec_ScrapSalvager", "avalon1928", "A28_Banker", GAP)
	var a: Fighter = p[0]
	var v: Fighter = p[1]
	check(a.style_id == "improvised" and a.reach_bonus > 0.0, "the salvager fights with their scrap (%s, +%.2f m)" % [a.style_id, a.reach_bonus])
	var hp := v.health
	for i in 3:
		a.press("light")
		steps([a, v], 0.6)
	check(v.health < hp, "improvised blows land at %.2f m (%.0f -> %.0f)" % [GAP, hp, v.health])
	var fists := pair("avalon1928", "A28_Banker", "avalon1928", "A28_Bellhop", GAP)
	var hp2: float = fists[1].health
	for i in 3:
		fists[0].press("light")
		steps(fists, 0.6)
	check(fists[0].style_id != "improvised", "the banker fights bare-handed (%s)" % fists[0].style_id)
	check(is_equal_approx(fists[1].health, hp2), "bare fists do not reach that far")
