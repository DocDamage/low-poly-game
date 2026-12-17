extends Node3D
## Collectibles and the two secret laboratories they open.

const SETS := {"geology": ["Minerals and fossils", 60], "records": ["Records of St Alder", 120], "secret": ["Level thirteen files", 200], "keycard": ["Keycards", 20]}
var world: Node3D
var left := []
var tick := 0
var opened := false
var door: StaticBody3D


func _ready() -> void:
	for i in world.lay.collect.size():
		var q: Dictionary = world.lay.collect[i]
		var id := "%s_%d" % [world.site, i]
		if id in world.ledger.d.finds:
			continue
		var at: Vector3 = world.v3(q.at)
		var n: Node3D = world.sys.fleet.add(q.asset, at)
		n.scale = Vector3.ONE * (1.0 if q.group == "geology" else 1.6)
		var l := OmniLight3D.new()
		l.light_color = Color("ffd98a")
		l.omni_range = 4.0
		l.light_energy = .8
		l.position.y = .7
		l.distance_fade_enabled = true
		l.distance_fade_begin = 30.0
		n.add_child(l)
		var f := {"id": id, "q": q, "node": n, "at": at}
		f.use = world.sys.uses.add(at, "Collect: " + q.asset.get_slice("_", 1) + " " + q.asset.get_slice("_", 0), take.bind(f), 3.2)
		left.append(f)
	var u: Node = world.sys.uses
	u.kinds.labdoor = func(_q): return ["Keycard door", _door]
	u.kinds.lab_hatch = func(_q): return null
	u.kinds.chest = func(_q): return ["Open the chest", func():
		world.ledger.pay(90, "Treasure chest")
		world.say("", "Silver spoons, a wedding photograph, and a note: BACK AFTER THE FLOOD.", 6)]
	for k in world.lay.get("links", []):
		for e in [["a", "b"], ["b", "a"]]:
			u.add(world.v3(k[e[0]]), k.label, _link.bind(world.v3(k[e[1]])), 3.2)
	if world.site == "dam":
		door = StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(.4, 5, 6)
		cs.shape = box
		door.add_child(cs)
		door.position = world.v3([257, -335, 17])
		add_child(door)


func _link(to: Vector3) -> void:
	if not has_card():
		world.say("", "A slot for a keycard, still lit.", 4)
		return
	world.synth.play("servo", -10)
	world.player.place(to + Vector3.UP * .3)


func has_card() -> bool:
	for f in world.ledger.d.finds:
		if str(f).begins_with("dam_") and world.site == "dam" and world.lay.collect[int(str(f).get_slice("_", 1))].group == "keycard":
			return true
	return false


func _door() -> void:
	if opened or has_card():
		if not opened:
			opened = true
			door.queue_free()
			world.synth.play("servo", -8)
			world.sys.uses.event("opened", {"asset": "hydraulic_door"})
		world.sys.uses.event("lab_open", {})
	else:
		world.say("", "KEYCARD, says the door. It says it very clearly.", 4)


func take(f: Dictionary) -> void:
	f.node.queue_free()
	world.sys.uses.drop(f.use)
	left.erase(f)
	world.ledger.d.finds.append(f.id)
	world.ledger.pay(SETS[f.q.group][1], f.q.asset.replace("_", " ").capitalize())
	world.synth.play("chime", -12)
	world.sys.uses.event("found", {"group": f.q.group, "asset": f.q.asset})
	if f.q.group == "records":
		world.sys.uses.event("record", {})
	if not left.any(func(o): return o.q.group == f.q.group):
		world.ledger.pay(500, SETS[f.q.group][0] + " complete")
		world.hud.warn(SETS[f.q.group][0] + ": complete", 6)


func assay() -> void:
	var n: int = world.ledger.d.finds.filter(func(f): return str(f).begins_with("quarry")).size()
	world.say("Dr Fennimore", "Catalogued %d specimens so far. The museum pays for each one." % n, 5)


func _process(dt: float) -> void:
	tick += 1
	for f in left:
		f.node.rotation.y += dt
	if tick % 20 == 0:                                      # survey points for divers
		var p: Vector3 = world.player.focus()
		for s in ([["wreck", Vector3(-520, -50, -190), 11.0]] if world.site == "quarry" else [["church", Vector3(-460, 132, -744), 16.0], ["intake", Vector3(-141, 150, 23), 14.0], ["intake", Vector3(-113, 150, 10), 14.0]]):
			if p.distance_to(s[1]) < s[2]:
				world.sys.uses.event("reached", {"spot": s[0]})
