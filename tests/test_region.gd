extends SceneTree
## City link to Ironridge Quarry and Titan Dam. Run on a test profile: set APPDATA to <out>/user, then
## godot --path . -s tests/test_region.gd -- --out <out>
const Region := preload("res://scripts/world/regional_industry.gd")
var fails := 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out := args[args.find("--out") + 1].replace("\\", "/")
	if not OS.get_user_data_dir().replace("\\", "/").begins_with(out + "/user/"):
		print("FAIL needs a test profile")
		quit(2)
		return
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
	create_timer(120).timeout.connect(func(): quit(2))


func check(ok: bool, label: String) -> void:
	if not ok:
		fails += 1
	print("PASS " if ok else "FAIL ", label)


func write(d: Dictionary) -> void:
	DirAccess.make_dir_recursive_absolute(Region.file().get_base_dir())
	var f := FileAccess.open(Region.file(), FileAccess.WRITE)
	f.store_string(JSON.stringify(d))
	f.close()
	Region._at = 0


func screen(ed, x: float, z: float) -> Vector2:
	return ed.rig.camera.unproject_position(Vector3(x, 0, z))


func run() -> void:
	for i in 12:
		await process_frame
	var m = current_scene
	var ed = m.editor
	m.help.hide()
	DirAccess.remove_absolute(Region.file())
	ed.rig.distance = 125
	ed.rig.snap_to_target()
	for i in 5:
		await process_frame
	ed.set_tool("road")
	ed.roads.begin(screen(ed, -65, 6), false, false)
	ed.roads.update(screen(ed, 66, 6), false)
	ed.roads.finish()
	ed.set_tool("district")
	ed.district.density = 100
	ed.district.build_pools()
	ed.district.style = 0
	ed.district.begin(screen(ed, -68, 5))
	ed.district.update(screen(ed, 68, 40))
	ed.district.finish()
	for i in 5:
		await process_frame
	var c = m.management
	c.set_enabled(true)
	var s: Dictionary = c.state()
	var plain: Dictionary = c.analyze()
	check(not c.region.visible, "no link is offered before the sites have been played")
	write({"mw": 600.0, "flow": 500.0, "staff": {"quarry": 24, "dam": 18}, "sent": {"iron": 100.0}})
	c.refresh()
	check(c.region.visible, "link is offered once there is a ledger")
	check(c.analyze().limits == plain.limits and c.analyze().jobs == plain.jobs, "an unlinked city is unchanged")
	c.link_region(true)
	var fed: Dictionary = c.analyze()
	check(fed.limits.Power - plain.limits.Power == 1200, "Titan adds power • %d to %d" % [plain.limits.Power, fed.limits.Power])
	check(fed.limits.Water - plain.limits.Water == 600, "Titan adds water")
	check(fed.jobs - plain.jobs == 42, "both sites employ residents")
	check(Region.collect(s) == 0, "old freight is not delivered again")
	write({"mw": 600.0, "flow": 500.0, "staff": {"quarry": 24, "dam": 18}, "sent": {"iron": 300.0, "concrete": 50.0}})
	check(Region.collect(s) == 200 * 95 + 50 * 64, "new freight arrives")
	check(Region.cover(s, 10000) == 5000, "materials pay half of a bill")
	check(absi(roundi(Region.value(s)) - 17200) <= 1, "and are used up")
	check(Region.tariff(s, "Power", 500, 1200) == 600 and Region.tariff(s, "Power", 100, 1520) == 0, "only power drawn is billed")
	var homes: Array = ed.world.objects.values().filter(func(o): return o.layer == "structure")
	check(homes.size() > 0, "buildings to pay for • %d" % homes.size())
	for o in homes:
		s.built.erase(o.uid)
	var bill: int = homes.reduce(func(a, o): return a + c.Landmarks.cost(o.asset_id), 0)
	c.month()
	check(s.construction < bill and s.construction >= bill / 2, "a month of building costs less • %d of %d" % [s.construction, bill])
	check("Titan Dam" in c.forecast.text, "report names the sites")
	write({"mw": 0.0, "flow": 0.0, "sent": {}})
	check(c.analyze().limits.Power == plain.limits.Power, "an outage at Titan is felt in the city")
	c.link_region(false)
	check(c.analyze().limits == plain.limits, "the link can be switched off")
	print("REGION ", "OK" if fails == 0 else "%d failed" % fails)
	quit(1 if fails else 0)
