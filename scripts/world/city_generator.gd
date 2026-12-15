extends RefCounted
## Seeded mixed-use grids. The same avenue and parcel records support later editing.
const THEMES := ["Metropolitan", "Garden town", "Coastal", "Farm country"]


func open(parent: Node, ed: WorldEditor) -> void:
	var dialog := ConfirmationDialog.new()
	dialog.title = "Generate city"
	dialog.ok_button_text = "Build city"
	var rows := VBoxContainer.new()
	dialog.add_child(rows)
	var theme := OptionButton.new()
	for option in THEMES:
		theme.add_item(option)
	Dialogs._row(rows, "Town style", theme)
	var target := Dialogs._spin(60, 3000, 20, 400, " people")
	Dialogs._row(rows, "Population target", target)
	var seed_input := Dialogs._spin(0, 999999, 1, ed.district.seed_value)
	Dialogs._row(rows, "Seed", seed_input)
	var info := Label.new()
	info.text = "Build around the camera center on clear land. Existing terrain stays.\nActual capacity depends on land and buildings. Undo in one step."
	rows.add_child(info)
	dialog.confirmed.connect(func():
		var result := generate(ed, int(target.value), theme.selected, int(seed_input.value))
		ed.message.emit(result, "info")
		dialog.queue_free())
	dialog.canceled.connect(dialog.queue_free)
	parent.add_child(dialog)
	dialog.popup_centered(Vector2i(520, 0))


func generate(ed: WorldEditor, population: int, theme: int, city_seed: int) -> String:
	var w := ed.world
	var a = ed.avenues
	var d = ed.district
	var rng := RandomNumberGenerator.new()
	rng.seed = city_seed
	var center := Vector2(ed.rig.target.x, ed.rig.target.z).snapped(Vector2.ONE)
	var n := clampi(ceili(sqrt(population / (30.0 if theme == 0 else 21.0))), 2, 8)
	var pitch := 72.0
	var half := n * pitch * 0.5
	var area := Rect2(center - Vector2.ONE * half, Vector2.ONE * half * 2)
	if not w.world_rect().encloses(area.grow(10)):
		return "City outside world. Move the camera toward the center or expand the world."
	if not d._near(area.grow(10)).is_empty():
		return "Move to clear land or start a new world. Existing objects kept."
	if a.dirty:
		a.rebuild()
	for route in a.routes:
		for v in route.line:
			if area.grow(24).has_point(Vector2(v.x, v.z)):
				return "Move beyond existing avenues to build a new town."
	var old: Array = a.paths().duplicate(true)
	var layout := old.duplicate(true)
	var middle := n >> 1
	for axis in 2:
		for i in n + 1:
			var p := area.position
			p[axis] += i * pitch
			var q := p
			q[1 - axis] += n * pitch
			var points := [[p.x,p.y],[q.x,q.y]]
			if theme!=0 and i!=middle:
				points.clear()
				# Keep every intersection fixed. Curve the intervening frontages.
				for block in n:
					var start_node:=p.lerp(q,float(block)/n)
					var bend:=p.lerp(q,(block+0.5)/n)
					var magnitude:=7.0 if i in [0,n] else 3.8
					bend[axis]+=magnitude*(-1 if i==0 or (i<n and (block+i+axis+city_seed)%2==0) else 1)
					points.append([start_node.x,start_node.y])
					points.append([bend.x,bend.y])
				points.append([q.x,q.y])
			layout.append({"points": points, "kind": 0, "walks": true,
				"bike": i == middle, "median": i == middle, "parking": false, "grade": 0.12})
	if theme!=0 and n>=3:
		var entry:=area.position+Vector2(pitch,36)
		var end:=entry+Vector2(30,-5)
		layout.append({"points":[[entry.x,entry.y],[entry.x+15,entry.y],[end.x,end.y]],"kind":0,"walks":true,"median":false,"parking":false,"bike":false,"grade":0.12,"bulb":true})
	a.set_paths(layout)
	d.cancel()
	d.build_pools()
	var previous := [d.style, d.setback, d.seed_value, d.main_street, d.greenery]
	d.seed_value = city_seed
	d.main_street = true
	d.greenery = 95 if theme == 1 else 67
	d.setback = 1.5
	var facilities := ["Power", "Water", "Waste", "School", "Hospital", "Transit"]
	var civic := facilities.size()
	for key in ["Power", "Water", "Waste"]:
		var capacity: int = ed.get_tree().current_scene.management.CAPACITY[key]
		for extra in range(1, ceili(float(population) / capacity)):
			facilities.append(key)
	var capacities := {"Homes": 0, "Business": 0}
	for y in n:
		for x in n:
			var base := area.position + Vector2(x, y) * pitch
			var core := (base + Vector2.ONE * pitch * 0.5).distance_to(center) < pitch * maxf(0.85, n * 0.24)
			var zone := 0
			if core:
				zone = 1 if theme == 0 or x == middle else 2
			elif y == 0 and x == n - 1:
				zone = 3
			elif theme == 3:
				zone = 5
			elif theme == 2 or w.water.is_water(base + Vector2(36, 88), 0.1):
				zone = 4
			elif rng.randf() < 0.18:
				zone = 2
			# Vary frontage direction by block while keeping the central boulevard lined.
			var vertical := (x + y + city_seed) % 3 == 0 and not core
			for face in 2:
				d.style = zone
				if face == 1 and core and theme != 0 and zone == 2:
					d.style = 0
				var count: int = [3, 5, 5, 1, 3, 2][int(d.style)]
				var spacing := 50.0 / count
				d.outward = (Vector2.RIGHT if vertical else Vector2.DOWN) * (1 if face == 0 else -1)
				d.along = Vector2(d.outward.y, -d.outward.x)
				d.rotation_y = rad_to_deg(atan2(-d.outward.x, -d.outward.y))
				for i in count:
					var local := Vector2(11 + spacing * (i + 0.5), face * pitch)
					var road := base + (Vector2(local.y, local.x) if vertical else local)
					var street_index: int=(x if vertical else y)+face
					if theme!=0 and street_index!=middle:
						var route_index:int=old.size()+street_index+(0 if vertical else n+1)
						var line:PackedVector3Array=a.routes[route_index].line
						var nearest:=Vector2.ZERO
						var best:=INF
						for j in range(1,line.size()):
							var u:=Vector2(line[j-1].x,line[j-1].z)
							var v:=Vector2(line[j].x,line[j].z)
							var point:=Geometry2D.get_closest_point_to_segment(road,u,v)
							var dist:=point.distance_squared_to(road)
							if dist<best:
								best=dist
								nearest=point
								var normal:=(v-u).normalized().orthogonal()
								d.outward=normal*(1 if vertical else -1)*(1 if face==0 else -1)
						road=nearest
						d.along=Vector2(d.outward.y,-d.outward.x)
						d.rotation_y=rad_to_deg(atan2(-d.outward.x,-d.outward.y))
					if w.water.is_water(road, 0.1):
						continue
					d.origin = road + d.outward * (6.9 if (x if vertical else y) + face == middle else 5.4)
					d.rng.seed = rng.randi()
					var start: int = d.pending.size()
					d._plan_lot(spacing)
					if start == d.pending.size():
						continue
					var r: Dictionary = d.pending[start]
					var role := "Business" if d.style in [2, 3] else "Homes"
					if d.style == 1 and i == 0 and capacities.Business < population * 0.65:
						role = "Business"
					if not facilities.is_empty() and i == 0 and d.style != 3 and (d.style != 1 or facilities.size() >= civic or n == 2):
						role = facilities.pop_front()
					r.use = role
					preload("res://scripts/world/civic.gd").fit(r, role)
					if capacities.has(role):
						var box := WBUtil.arr_to_vec3(Catalog.get_asset(r.asset.id).size) * WBUtil.arr_to_vec3(r.scale)
						capacities[role] += clampi(roundi(box.x * box.z * maxi(1, roundi(box.y / 3.2)) / (45 if role == "Homes" else 26)), 2, 500 if role == "Homes" else 700)
			# Reserve the middle of a block for a small public green or plaza.
			if zone == 5:
				continue
			var park := base + Vector2(36, 36)
			var extent := Vector2(5, 9) if vertical else Vector2(9, 5)
			if d._free(Rect2(park - extent, extent * 2)):
				d.origin = park
				d.outward = Vector2.RIGHT if vertical else Vector2.UP
				d.along = Vector2.UP if vertical else Vector2.LEFT
				d.rotation_y = -90 if vertical else 0
				d.lot_id = "green/%s" % park
				d._slab("Lawn" if not core else "Sidewalk", 0, 0, 18, 10, 0.045)
				d.pending.back().use = "Park"
				for side in [-1, 1]:
					d._detail("tree", 6 * side, 1, 6, 0.045)
					d._detail("bench", 3 * side, 2, 2, 0.045)
				d._slab("Sidewalk", 0, -1.6, 17.98, 1.6, 0.035, 0.045)
				for side in [-1, 1]:
					var trail: Vector2 = park - d.along * 19.65 * side - d.outward * 1.6
					var bounds := Vector2(0.8, 10.65) if vertical else Vector2(10.65, 0.8)
					if d._free(Rect2(trail - bounds, bounds * 2)):
						d._slab("Sidewalk", -19.65 * side, -1.6, 21.3, 1.6, 0.08)
						d._detail("lamp", -24 * side, -0.35, 4.3)
						d._detail("tree", -15 * side, 1, 5.5)
	d.style = previous[0]
	d.setback = previous[1]
	d.seed_value = previous[2]
	d.main_street = previous[3]
	d.greenery = previous[4]
	if d.pending.is_empty():
		a.set_paths(old)
		return "No usable land or buildings. Choose a different location or check the library."
	d.assign_ids()
	var total: int = d.lots.size()
	ed.history.commit("Generate city", [], d.pending, [a.set_paths.bind(layout)], [a.set_paths.bind(old)])
	d.cancel()
	ed.rig.distance = n * pitch * 1.1
	return "%d lots • housing for %d • %d business jobs • seed %d" % [total, capacities.Homes, capacities.Business, city_seed]
