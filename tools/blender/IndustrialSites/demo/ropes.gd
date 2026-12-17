extends Node3D
## Climbing lines, abseils and diving gear.

var world: Node3D
var climbs := []
var drops := []


func _ready() -> void:
	var u: Node = world.sys.uses
	u.kinds.dive = func(q): return ["Hire diving gear and jump", func():
		world.player.tank = true
		world.player.place(world.v3(q.to) + Vector3.UP * 1.0)
		u.event("diving", {})]
	u.kinds.rappel = func(q):
		drops.append(q)
		return ["Rope down", down.bind(q)]
	for c in world.lay.get("climbs", []):
		var l := line(c)
		climbs.append(l)
		u.add(l.foot + l.out * .8, "Climb", world.player.grab.bind(l), 3.5)
	if world.site == "dam":
		u.add(world.v3([-409, 276, 172]), "Hire a diving tank ($20)", func():
			if world.ledger.spend(20, "Diving gear"):
				world.player.tank = true
				world.say("Kaia", "Tank, fins, torch. Come up slower than your bubbles.", 5), 4.0)


## Foot, top and outward direction of a climb, from its layout entry.
func line(c: Dictionary) -> Dictionary:
	var foot: Vector3 = world.v3(c.at)
	var top := Vector3(foot.x, c.top, foot.z)
	var out := Vector3(cos(c.rz), 0, -sin(c.rz))
	if c.has("lean"):
		top = Vector3(c.lean[0], c.top, -c.lean[1])
		out = Vector3(foot.x - top.x, 0, foot.z - top.z).normalized()
	elif world.site == "quarry":                            # pit and lake faces look inward
		out = -out
		top -= out * 8.0
	return {"foot": foot, "top": top, "out": out}


func down(q: Dictionary) -> void:
	var at: Vector3 = world.v3(q.at)
	var out := Vector3(-cos(q.get("rz", 0.0)), 0, sin(q.get("rz", 0.0)))
	var reach := 6.0
	if world.site == "dam":                                 # the face leans away below the crest road
		out = Vector3(-at.x, 0, 260.0 - at.z).normalized()
		reach = 14.0
	var edge := at + out * 2.0
	var low: Vector3 = edge + out * reach + Vector3.DOWN * float(q.get("drop", 60.0))
	var hit: Vector3 = world.ground(edge + out * reach, 0, float(q.get("drop", 60.0)))
	if hit.y < edge.y - 3.0:
		low = hit + Vector3.UP * .4
	world.player.grab({"foot": low, "top": edge + Vector3.UP * .3, "out": out, "rope": true}, true)
