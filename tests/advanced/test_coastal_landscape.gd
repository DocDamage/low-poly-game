extends SceneTree
## The shipped New Avalon landscape: hills only on empty land. Every placed
## object, street point, operations site and expedition gate stays on 0 m
## ground, the water stays flat, and the land is not steeper than the
## generator's limit (tools/terrain/coastal_landscape.py).

const MAX_GRADE := 0.2   # generator limits to 0.18; bilinear sampling adds a little

var failed := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		print("FAIL ", what)


func _init() -> void:
	var path := ProjectSettings.globalize_path("res://build/Examples/NewAvalon.world.json")
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var map := TerrainMap.new()
	map.from_dict(data.terrain, float(data.world.size[0]))
	check(not map.flat, "landscape is present")
	check(map.hi > 25.0 and map.hi < 60.0, "highest ground %.1f m is a low coastal ridge" % map.hi)
	check(map.lo >= 0.0, "no ground below sea level (%.2f)" % map.lo)
	var worst := 0.0
	for obj in data.objects:
		if String(obj.get("uid", "")).begins_with("southern_keys_"):
			continue   # island palms stand on their island (tests/advanced/test_southern_keys.gd)
		worst = maxf(worst, absf(map.height_at(Vector2(obj.position[0], obj.position[2]))))
	check(worst < 0.01, "placed objects stay on flat ground (worst %.3f m)" % worst)
	worst = 0.0
	for p in data.city.paths:
		for q in p.points:
			worst = maxf(worst, absf(map.height_at(Vector2(q[0], q[1]))))
	check(worst < 0.01, "street paths stay on flat ground (worst %.3f m)" % worst)
	worst = 0.0
	for at in data.city.expedition_sites.values():
		worst = maxf(worst, absf(map.height_at(Vector2(at[0], at[-1]))))
	for site in data.city.operations.sites:
		if site.get("at") is Array:
			worst = maxf(worst, absf(map.height_at(Vector2(site.at[0], site.at[-1]))))
	check(worst < 0.01, "sites and cave gates stay on flat ground (worst %.3f m)" % worst)
	var steep := 0.0
	var e := map.cell_size()
	var half := map.span * 0.5 - e
	for i in range(0, 400):
		for j in range(0, 400):
			var p := Vector2(-half + 2.0 * half * i / 399.0, -half + 2.0 * half * j / 399.0)
			var h := map.height_at(p)
			steep = maxf(steep, maxf(absf(map.height_at(p + Vector2(e, 0)) - h), absf(map.height_at(p + Vector2(0, e)) - h)) / e)
	check(steep <= MAX_GRADE, "steepest slope %.3f" % steep)
	print(("PASS" if failed == 0 else "FAIL") + " coastal landscape %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)
