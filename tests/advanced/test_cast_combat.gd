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
	knights()
	ninjas_and_holiday()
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
				check(holds and (f.style_id == "improvised" or w.kind == "own_blade") and f.damage_scale > 0.0, "%s/%s swings their %s" % [kit, who, w.kind])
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
	var dock := CastActor.spawn("avalon1928", "A28_Dockhand")
	root.add_child(dock)
	check(String(dock.weapon_item().get("kind", "")) == "own_tool", "the dockhand fights with their cargo hook")
	var df := dock.to_fighter()
	check(Weapon.holding(df.motion.joints.Hand_R) and not (dock.body.find_child("Hand_R", true, false).get_node("Prop") as Node3D).visible, "the hook moves to the fist (the outfit's copy hides)")
	dock.free()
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


## The KnightRig knights: skinned models on the jointed rig (SkinDriver), with
## their own sword in the right fist and shield on the left forearm, fighting
## sword and shield.
func knights() -> void:
	var s := CombatRules.style("sword_shield")
	for c in s.light + s.heavy + [s.counter, s.stance, s.block]:
		check(ClipLibrary.library().has_animation(String(c)), "sword_shield: clip " + String(c))
	var names: Array = CastActor.roles().people.get("knights", {}).keys()
	check(names.size() >= 4, "the knights are in the cast (%d)" % names.size())
	for who in names:
		var a := CastActor.spawn("knights", who)
		root.add_child(a)
		var skel := a.body.find_child("Skeleton3D", true, false) as Skeleton3D
		var drv := a.body.get_node("SkinDriver") as SkinDriver
		check(skel != null and drv != null, "%s has a skin and its driver" % who)
		var hand_r: Node3D = a.elbows[0]
		check(Weapon.holding(hand_r) and a.elbows[1].get_node_or_null("Shield") != null, "%s holds a sword and a shield" % who)
		# the bones follow the joints: bend the right arm and the right forearm bone moves
		var bone := skel.find_bone("Hand_R")
		drv.sync()
		var before := skel.get_bone_global_pose(bone).origin
		(a.arms[0] as Node3D).quaternion = Quaternion(Vector3.RIGHT, -1.2)
		drv.sync()
		var after := skel.get_bone_global_pose(bone).origin
		check(before.distance_to(after) > 0.1, "%s: the skeleton follows the rig (%.2f m)" % [who, before.distance_to(after)])
		# and the forearm bone sits where the joint is
		var joint_at := (a.body.global_transform.affine_inverse() * hand_r.global_position)
		check(after.distance_to(joint_at) < 0.03, "%s: bone and joint agree (%.3f m)" % [who, after.distance_to(joint_at)])
		a.free()
	var p := pair("knights", String(names[0]), "avalon1928", "A28_Banker", 1.7)
	var k: Fighter = p[0]
	var v: Fighter = p[1]
	check(k.style_id == "sword_shield" and Weapon.holding(k.motion.joints.Hand_R), "a knight fights sword and shield with their own blade")
	var hp := v.health
	for i in 3:
		k.press("light")
		steps(p, 0.7)
	check(v.health < hp, "the knight's blows land (%.0f -> %.0f)" % [hp, v.health])
	# sword and shield come off and go back on
	var ka := k.body as CastActor
	steps(p, 1.5)
	var gear := ka.remove_gear()
	check(gear.has("Blade") and gear.has("Shield"), "a knight's sword and shield come off")
	check(not Weapon.holding(ka.elbows[0]) and ka.elbows[1].get_node_or_null("Shield") == null, "their hands are empty")
	check(k.style_id == "street" and ka.fight_style() == "street", "a disarmed knight fights bare-handed (%s)" % k.style_id)
	steps(p, 0.5)
	ka.give_gear(gear)
	steps(p, 0.5)
	check(Weapon.holding(ka.elbows[0]) and ka.elbows[1].get_node_or_null("Shield") != null and k.style_id == "sword_shield", "given back, they fight sword and shield again (%s)" % k.style_id)


## The NinjaRig ninjas fight with their own blades (two for the dual-wielders),
## and the HolidayCast characters keep the props their models hold.
func ninjas_and_holiday() -> void:
	for who in CastActor.roles().people.ninjas:
		var a := CastActor.spawn("ninjas", who)
		root.add_child(a)
		var dual: bool = CastActor.roles().people.ninjas[who] == "ninja_dual"
		check(Weapon.holding(a.elbows[0]) and (a.elbows[1].get_node_or_null("Blade") != null) == dual, "%s holds their blade%s" % [who, "s" if dual else ""])
		check(a.fight_style() == ("ninja_dual" if dual else "ninja_katana"), "%s fights %s" % [who, a.fight_style()])
		var gear := a.remove_gear()
		check(gear.has("Blade") and gear.has("Blade_L") == dual and not Weapon.holding(a.elbows[0]), "%s can be disarmed" % who)
		a.give_gear(gear)
		check(Weapon.holding(a.elbows[0]), "%s takes their blade back" % who)
		a.free()
	for who in CastActor.roles().people.holiday:
		var a := CastActor.spawn("holiday", who)
		root.add_child(a)
		var held := 0
		for e in a.elbows:
			if (e as Node3D).has_node("Prop"):
				held += 1
		check(held >= 1, "%s holds their props (%d)" % [who, held])
		a.free()
