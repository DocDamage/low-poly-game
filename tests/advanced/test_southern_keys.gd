extends SceneTree
## Islands and keys in the southern sea (data/advanced/southern_keys.json,
## tools/terrain/southern_keys.py): each one is dry land above the sea with a
## beach, shoal water round it, open deep sea further out, Overdue Island's
## water untouched, and every palm standing on its island.

var failed := 0
var checks := 0


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
		print("FAIL ", what)


func _init() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://build/Examples/NewAvalon.world.json"))
	var cfg: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/advanced/southern_keys.json"))
	var span := float(data.world.size[0])
	var ground := TerrainMap.new()
	ground.from_dict(data.terrain, span)
	var water := WaterMap.new(span)
	water.terrain = ground
	water.from_dict(data.water, span)
	for isl in cfg.islands:
		var c := Vector2(isl.centre[0], isl.centre[1])
		var a := deg_to_rad(float(isl.angle))
		var major := Vector2(cos(a), sin(a))
		check(not water.is_water(c, 0.05), "%s: dry land at its centre" % isl.name)
		var h := ground.height_at(c)
		check(h > 0.3 and h <= float(isl.peak) + 1.5, "%s: ground %.1f m, peak %s" % [isl.name, h, isl.peak])
		var off := c + Vector2(-major.y, major.x) * (float(isl.radii[1]) * 1.6 + 50.0)   # off the long side, away from the chain
		check(water.is_water(off, 0.2), "%s: sea off its shore" % isl.name)
		check(water.water_depth(off) > 0.3 and water.water_depth(off) < 25.0, "%s: shoal water off its shore (%.1f m)" % [isl.name, water.water_depth(off)])
	check(water.water_depth(Vector2(0, 2600)) > 15.0, "open sea between the chains keeps its charted depth (%.1f m)" % water.water_depth(Vector2(0, 2600)))
	var ov: Dictionary = cfg.keep_clear.overdue_island
	check(water.is_water(Vector2(ov.centre[0], ov.centre[1]) + Vector2(0, 400), 0.2), "Overdue Island's surrounding sea untouched")
	var trees := 0
	var worst := 0.0
	var wet := 0
	for o in data.objects:
		if String(o.get("uid", "")).begins_with("southern_keys_"):
			trees += 1
			var p := Vector2(o.position[0], o.position[2])
			worst = maxf(worst, absf(ground.height_at(p) - float(o.position[1])))
			if water.is_water(p, 0.05):
				wet += 1
	check(trees > 100, "%d trees on the islands" % trees)
	check(wet == 0, "no island tree in the water (%d)" % wet)
	check(worst < 1.5, "trees stand on the ground (worst %.2f m)" % worst)
	print(("PASS" if failed == 0 else "FAIL") + " southern keys %d/%d" % [checks - failed, checks])
	quit(1 if failed else 0)
