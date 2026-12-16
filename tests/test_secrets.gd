extends SceneTree
## Run against the shipped world, with no pack, story singleton or renderer.
const Secrets = preload("res://scripts/expedition/secrets.gd")
const WORLD := "res://build/Examples/NewAvalon.world.json"
var cases := Secrets.new()
var saves := {}
var sites := {}
var stage := Node3D.new()
var checks := 0
var errors := 0
var money := 0

func check(ok: bool, message: String):
	checks += 1
	if not ok:
		printerr("FAIL ", message, "  •  ", cases.nearby)
		errors += 1

func at(key: String, dt := .01, hour := 12., past := false):
	var spot: Array = Secrets.STOPS[key]
	var marker: String = spot[1]
	var place: Vector3 = cases.points[key]
	var room := marker.substr(1) if marker.begins_with("@") else ""
	cases.tick(dt, place, room, hour, past, spot[4] if marker == "D" else 0.)

func take(key: String, dt := .01, hour := 12., past := false) -> Dictionary:
	at(key, dt, hour, past)
	check(cases.nearby == key and not cases.prompt().is_empty(), "expected interaction " + key)
	var row := cases.interact()
	check(row.get("message","") != "", "missing message " + key)
	money += int(row.get("cash", 0))
	check(not cases.journal().is_empty(), "missing journal " + key)
	return row

func reload_book():
	saves = JSON.parse_string(JSON.stringify(saves))
	cases = Secrets.new()
	cases.setup(saves, sites)
	stage.free()
	stage = Node3D.new()
	root.add_child(stage)
	cases.visuals(stage)

func _initialize():
	_run.call_deferred()

func _run():
	var world: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(WORLD))
	sites = world.city.expedition_sites
	root.add_child(stage)
	cases.setup(saves, sites)
	cases.visuals(stage)
	check(cases.points.size() == Secrets.STOPS.size(), "resolve every stop on actual map")
	check(cases.targets.size() == 25 and not cases.targets.has("finale"), "initial availability")
	check(cases.interact().is_empty(), "initialization cannot award")
	at("pie")
	check(cases.scene.items.has("pie") and cases.scene.items.size() < 5, "local exhibits only")
	at("door")
	check(cases.prompt().is_empty(), "no delivery before taking order")
	take("pie")
	var tracking := cases.lead()
	check(tracking.pos == cases.points.door, "point to customer")
	at("door", 24.)
	check(cases.prompt().is_empty() and cases.live_lead(tracking).pos == cases.points.pie, "cold pie needs restarting")
	take("pie")
	at("door", 4.)
	reload_book()
	check(take("door", 3.).cash == 45, "delivery clock and tip survive save")
	check(cases.interact().is_empty(), "delivery pays only once")
	take("tv")
	take("bars")
	check(cases.lead().pos == cases.points.snow, "wrong station resets puzzle")
	take("snow")
	take("bars")
	reload_book()
	check(cases.lead().pos == cases.points.bars, "TV sequence survives save")
	take("bars")
	check(take("snow").cash > 0, "TV puzzle complete")
	take("film")
	at("film", 2.1)
	cases.tick(.1, cases.points.film + Vector3.RIGHT, "", 12., false, 0.)
	check(take("film", 1.1).cash == 0 and not cases.targets.has("print"), "movement interrupts exposure")
	take("film", 3.1)
	check(take("print").cash == 0, "darkroom rejects daylight")
	check(take("print", .1, 20.).cash > 0, "night print")
	take("block")
	take("paint")
	check(cases.interact().is_empty(), "no duplicate autograph")
	reload_book()
	take("floor")
	check(take("mic").cash == 50, "all three signatures in any order")
	take("tape")
	check("archive" in take("benefit").news and not cases.targets.has("screen"), "archive fork")
	take("pet")
	at("coin")
	at("pet")
	check(take("pet").cash == 0 and cases.book.walked < .1, "teleport does not count")
	for i in 100:
		cases.tick(.1, cases.points.pet + Vector3.LEFT * .5 * mini(i,100-i), "", 13., false, 0.)
	check(take("pet").cash > 0, "walked pet")
	take("dial")
	check(take("line").cash == 0, "busy line")
	check(take("line", 3.2).cash > 0, "open line")
	take("dress")
	check("Blue" in take("shadow").message, "day route")
	take("clock")
	cases.tick(.1, cases.points.hand, "__underground", 12., false, 0.)
	check(cases.prompt() == "" and cases.scene.items.is_empty(), "only exact cave landmark is eligible")
	check(cases.lead().cave == "iron_chute", "routing underground")
	take("hand")
	check(take("clock").cash > 0, "clock callback")
	take("footage")
	check(cases.lead().site == "East Shore" and cases.lead().depth == 8., "route via shore")
	var underwater: Vector3 = cases.points.lens
	cases.tick(.1, Vector3(underwater.x, -.35, underwater.z), "", 10., false, 0.)
	check(cases.prompt().is_empty(), "cannot salvage at surface")
	take("lens")
	take("edit")
	take("amber")
	take("fossil")
	take("moth")
	take("code")
	take("glass")
	check("frame" in take("mirror").message and not cases.targets.has("eye"), "mirror fork")
	take("jump")
	check(not take("landing").cash, "no jump yet")
	cases.tick(.1, cases.points.landing + Vector3.UP * .7, "", 12., false, 0.)
	check(cases.interact().cash == 0, "clip needs landing")
	cases.tick(.1, cases.points.landing + Vector3(5., .4, 0.), "", 12., false, 0.)
	check(take("landing").cash == 0, "landing out of frame needs a retake")
	cases.tick(.1, cases.points.landing + Vector3.UP * .7, "", 12., false, 0.)
	check(take("landing").cash > 0, "landed")
	for key in Secrets.FINDS:
		check(take(key).cash == 5, "find " + key)
		check(cases.interact().is_empty(), "find pays only once " + key)
	check(cases.targets.size() == 1 and cases.lead().pos == cases.points.finale, "mural unlocked")
	check(take("finale").cash == 150, "final award")
	reload_book()
	at("finale")
	check(cases.targets.is_empty() and cases.lead().is_empty() and cases.interact().is_empty(), "all done")
	check(cases.scene.items.finale.has_node("Showmural") and cases.scene.items.finale.get_node("Showmural").mesh.get_aabb().size.x >= 6.3, "permanent mural after reload")
	check(cases.book.done.size() == 26 and money == 795, "economy total %d" % money)
	cases.setup({}, sites)
	take("tape")
	check("screenings" in take("screen").news, "alternate screening")
	take("code")
	take("glass")
	check("projector" in take("eye").message, "alternate cave")
	take("film")
	take("film", 4.)
	check(take("print", .1, 7., true).cash > 0, "overlap allows daytime print")
	take("dress", .1, 22.)
	check("White" in take("sun").message, "night route")
	stage.free()
	print("B-Sides  •  %d checks, %d failures" % [checks, errors])
	quit(int(errors != 0))
