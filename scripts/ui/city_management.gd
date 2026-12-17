extends VBoxContainer
## Monthly budget, service catchments and employment. Only the optional
## management mode bills new construction. Existing cities start debt-free.
const Landmarks=preload("res://scripts/world/landmarks.gd")
const ROLES := [
	"Automatic", "Homes", "Business", "School", "Hospital", "Transit", "Power", "Water", "Waste", "Park"
]
const CAPACITY := {
	"Power": 320, "Water": 300, "Waste": 240, "School": 180, "Hospital": 400, "Transit": 250, "Park": 150
}
const COST := {
	"Power": 450, "Water": 380, "Waste": 320, "School": 400, "Hospital": 700, "Transit": 500, "Park": 85
}
var main
var ed: WorldEditor
var w: BuilderWorld
var life
var elapsed := 0.0
var info := Label.new()
var enable := CheckBox.new()
var tax: SpinBox
var funding: SpinBox
var designation := OptionButton.new()
var stats := {}
var selected := []
var sync := false
var last_world: Dictionary = {}
var apply_button := Button.new()
var overlay := Control.new()
var lens := OptionButton.new()
var summary := Label.new()
var advice := Label.new()
var bars := {}
var needs_update := false
var budgets := {}
var speed := 1.0
var problem := Button.new()
var focus_uid := ""
var forecast := Label.new()
const Civic = preload("res://scripts/world/civic.gd")
const Region = preload("res://scripts/world/regional_industry.gd")
var region := CheckBox.new()


func setup(p_main) -> void:
	main = p_main
	ed = main.editor
	w = ed.world
	life = main.life
	custom_minimum_size.x = 300
	enable.text = "Manage city"
	enable.toggled.connect(set_enabled)
	add_child(enable)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = SIZE_EXPAND_FILL
	add_child(scroll)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = SIZE_EXPAND_FILL
	scroll.add_child(v)
	tax = Dialogs._spin(0, 35, 1, 12, "%")
	funding = Dialogs._spin(0, 150, 5, 100, "%")
	Dialogs._row(v, "Income tax", tax)
	Dialogs._row(v, "Service funding", funding)
	region.text = "Supply from Ironridge and Titan"
	region.tooltip_text = "Draw power and water from Titan Dam, build with Ironridge materials and commute to both."
	region.toggled.connect(link_region)
	v.add_child(region)
	tax.value_changed.connect(func(value): policy("tax", value))
	funding.value_changed.connect(func(value): policy("funding", value))
	v.add_child(HSeparator.new())
	for role in ROLES:
		designation.add_item(role)
	Dialogs._row(v, "Land use", designation)
	apply_button.text = "Assign to selection"
	apply_button.pressed.connect(assign)
	v.add_child(apply_button)
	var upgrade := Button.new()
	upgrade.text = "Upgrade selection  •  $4,000 each"
	upgrade.pressed.connect(upgrade_selected)
	v.add_child(upgrade)
	forecast.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	problem.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	problem.custom_minimum_size.y = 56
	problem.pressed.connect(locate_problem)
	v.add_child(problem)
	v.add_child(forecast)
	ed.selection.selection_changed.connect(_selection)
	_selection([])
	info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.add_theme_font_size_override("font_size", 14)
	summary.add_theme_font_size_override("font_size", 19)
	summary.add_theme_color_override("font_color", UITheme.ACCENT)
	v.add_child(summary)
	advice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	advice.add_theme_color_override("font_color", Color("ffce85"))
	v.add_child(advice)
	lens.add_item("Show coverage on map…")
	for key in CAPACITY:
		lens.add_item(key)
	lens.add_item("Land value")
	lens.item_selected.connect(func(_i): overlay.queue_redraw())
	v.add_child(lens)
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	main.viewport_panel.add_child(overlay)
	main.viewport_panel.move_child(overlay, 1)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.draw.connect(_draw_overlay)
	ed.rig.view_changed.connect(overlay.queue_redraw)
	visibility_changed.connect(overlay.queue_redraw)
	ed.history.changed.connect(func(): needs_update = true)
	v.add_child(info)
	var services := VBoxContainer.new()
	v.add_child(services)
	for key in CAPACITY:
		var bar := ProgressBar.new()
		bar.custom_minimum_size = Vector2(110, 18)
		bar.add_theme_font_size_override("font_size", 12)
		bar.add_theme_stylebox_override("background", UITheme.box(Color("101e26"), Color.TRANSPARENT, 4, 0))
		Dialogs._row(services, key, bar)
		bars[key] = bar
		var budget := Dialogs._spin(0, 150, 5, 100, "%")
		budgets[key] = budget
		Dialogs._row(services, key + " budget", budget)
		budget.value_changed.connect(func(value): policy("budget_" + key, value))
	var advance := Button.new()
	advance.text = "Advance a month"
	advance.pressed.connect(month)
	v.add_child(advance)
	var note := Label.new()
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.text = "Play advances one month every 15 seconds. Select buildings to assign jobs or services. Utilities need road access. Negative balances cut service capacity. Creative mode suspends billing."
	note.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	v.add_child(note)
	refresh()


func _selection(ids: Array) -> void:
	selected = ids.filter(func(id): return w.objects[id].layer == "structure")
	apply_button.disabled = selected.is_empty()
	needs_update = true
	if not selected.is_empty():
		designation.select(maxi(0, ROLES.find(w.objects[selected.front()].extra.get("use", "Automatic"))))


func assign() -> void:
	var before := []
	var after := []
	for uid in selected:
		var obj := w.get_object(uid)
		if not obj:
			continue
		var rec := obj.to_record()
		before.append(rec.duplicate(true))
		rec.use = designation.text
		Civic.fit(rec, designation.text)
		after.append(rec)
	ed.history.commit("Assign " + designation.text, before, after)
	refresh()


func upgrade_selected() -> void:
	var ids := selected.filter(func(id): return w.get_object(id) and int(w.get_object(id).extra.get("level",1)) < 3)
	if ids.is_empty():
		ed.message.emit("Select a building below level 3.", "warn")
		return
	var s := state()
	var price := 4000 * ids.size() if s.get("active",false) else 0
	if price > 0 and s.cash < price:
		ed.message.emit("Insufficient funds for upgrades.", "warn")
		return
	var before := []
	var after := []
	for uid in ids:
		var rec := w.get_object(uid).to_record()
		before.append(rec.duplicate(true))
		rec.level = int(rec.get("level",1)) + 1
		after.append(rec)
	var charge := func(delta): s.cash += delta
	ed.history.commit("Upgrade",before,after,[charge.bind(-price)] if price else [],[charge.bind(price)] if price else [])
	refresh()


func state() -> Dictionary:
	return w.city.get("economy", {})


func set_enabled(on: bool) -> void:
	if sync:
		return
	var s := state()
	if s.is_empty():
		s = {
			"cash": 250000,
			"month": 0,
			"people": 0,
			"tax": 12,
			"funding": 100,
			"income": 0,
			"expenses": 0,
			"built": {}
		}
	s.active = on
	life.invalidate()
	s.built = inventory()
	w.city.economy = s
	elapsed = 0
	ed.history.mark_dirty()
	refresh()


func link_region(on: bool) -> void:
	if sync or state().is_empty():
		return
	Region.link(state(), on)
	ed.history.mark_dirty()
	refresh()


func policy(key: String, value: float) -> void:
	if sync or state().is_empty():
		return
	var s := state()
	s[key] = value
	ed.history.mark_dirty()
	refresh()


const Venues=preload("res://scripts/world/venues.gd")

func venue(o:PlacedObject) -> String:
	return Venues.kind(o,role(o))

func title(o:PlacedObject) -> String:
	if not o:return ""
	if o.asset_id.begins_with(Landmarks.PREFIX):return Landmarks.spec(o.asset_id).title
	return Venues.title(o,venue(o),w.city)

func role(o: PlacedObject) -> String:
	if o.asset_id.begins_with(Landmarks.PREFIX):return "Business"
	var use := String(o.extra.get("use", "Automatic"))
	if use != "Automatic":
		return use
	if o.layer != "structure":
		return ""
	var label := o.display_name.to_lower()
	for key in ["School", "Hospital", "Park"]:
		if label.contains(key.to_lower()):
			return key
	if label.contains("power plant"):
		return "Power"
	if label.contains("water tower"):
		return "Water"
	if "recycling" in label or "waste plant" in label:
		return "Waste"
	if "restaurant" in label or "shop" in label or "burger" in label:
		return "Business"
	if "bus stop" in label or "bus station" in label:
		return "Transit"
	if "barn" in label or "warehouse" in label or "fire station" in label:
		return "Business"
	if "bungalow" in label or "cabin" in label or "beach hut" in label:
		return "Homes"
	if "workshop" in label:
		return "Business"
	if label.contains("apartment") or label.contains("house") and not label.contains("warehouse"):
		return "Homes"
	if o.extra.get("district", "") in ["Suburban", "Coastal", "Rural"]:
		return "Homes"
	return "Business"


func inventory() -> Dictionary:
	if ed.avenues.dirty:
		ed.avenues.rebuild()
	var result := {}
	for o in w.objects.values():
		result[o.uid] = {"structure": Landmarks.cost(o.asset_id), "road": 350, "vehicle": 260, "nature": 15}.get(o.layer, 40)
	for route in ed.avenues.routes:
		result["avenue" + str(hash(JSON.stringify(route.options)))] = roundi(route.line.size() * 65)
	return result


func analyze() -> Dictionary:
	if ed.avenues.dirty:
		ed.avenues.rebuild()
	if life.dirty:
		life.rebuild()
	var net: AStar3D = life.graph
	var s := state()
	var homes := []
	var offices := []
	var services := {}
	var costs := 0
	var beds := 0
	var jobs := 0
	var districts := {}
	var supply_limit := {}
	var units := {}
	var grid_load:=0
	var served_homes := {}
	var fish := 0
	var catch_total := 0
	var suppliers := []
	var retailers := []
	var funding_ratio := float(s.get("funding", 100)) / 100.0
	if s.get("cash", 0) < 0:
		funding_ratio *= 0.45
	for key in CAPACITY:
		services[key] = []
		units[key] = 0.0
	for o in w.objects.values():
		var key := role(o)
		if key == "" or not o.visible:
			continue
		var district: String = o.extra.get("district","Old town")
		if not districts.has(district):
			districts[district] = {"beds":0,"jobs":0,"services":0}
		var block: Dictionary = districts[district]
		var boost := 1.0 + 0.5 * (int(o.extra.get("level",1))-1)
		var area: float = o.size.x * o.scale.x * o.size.z * o.scale.z * boost
		var floors := maxi(1, roundi(o.size.y * o.scale.y / 3.2))
		var landmark:bool=o.asset_id.begins_with(Landmarks.PREFIX)
		var access_point:Vector3=Landmarks.entrance(o) if landmark else o.position
		if landmark:
			area=260+float(Landmarks.cost(o.asset_id))*.002
			floors=1
		var id := net.get_closest_point(access_point)
		if id >= 0 and net.get_point_position(id).distance_to(access_point) > maxf(65 if o.extra.get("fishery",false) else (40 if key == "Park" else 35), sqrt(area)):
			id = -1
		if landmark and id>=0:
			var service:=Landmarks.service(o.asset_id)
			var spec:=Landmarks.spec(o.asset_id)
			grid_load+=int(spec.get("demand",0))
			if not service.is_empty():
				services[service].append(id)
				var supplied:=float(spec.get("output",0))+float(spec.get("care",0))
				var weight:=supplied/float(CAPACITY[service]) if supplied>0 else 2.0
				units[service]+=weight
				block.services+=1
				costs+=roundi(COST[service]*float(s.get("budget_"+service,100))*.01*weight)
		if key == "Homes":
			var capacity := clampi(roundi(area * floors / 45), 2, 500)
			beds += capacity
			block.beds += capacity
			homes.append([id, capacity, o.uid])
		elif key == "Business":
			if w.city.get("neighborhood",{}).get("books",{}).get(o.uid,{}).get("closed",false):continue
			var capacity:int = clampi(roundi(area * floors / 26), 2, 700) + life.trade.hires(o.uid)
			jobs += capacity
			block.jobs += capacity
			if id >= 0:
				offices.append([id, capacity])
				if o.extra.get("fishery", false) and w.water.is_water(Vector2(o.position.x,o.position.z),0.2):
					fish += 1
					suppliers.append([id,capacity*5,true])
				elif o.extra.get("district") == "Industrial" or "warehouse" in o.display_name.to_lower():
					suppliers.append([id, capacity * 4])
				elif o.extra.get("district") == "Commercial" or life.is_food(o):
					retailers.append([id, capacity])
		elif services.has(key):
			if id >= 0:
				services[key].append(id)
				units[key] += boost
			block.services += 1
			block.jobs += 4
			costs += roundi(COST[key] * float(s.get("budget_"+key,100)) * 0.01 * boost)
			jobs += 4
			if id >= 0:
				offices.append([id, 4])
	var residents := mini(beds, int(s.get("people", 0)))
	var coverage := {}
	var utility := 1.0
	var trips := 0
	var workers := 0
	var connected := 0
	var distance := 0.0
	var components := {}
	var component_id := 0
	for node in net.get_point_ids():
		if components.has(node):
			continue
		component_id += 1
		var todo := [node]
		components[node] = component_id
		while not todo.is_empty():
			var source: int = todo.pop_back()
			for dest in net.get_point_connections(source):
				if not components.has(dest):
					components[dest] = component_id
					todo.append(dest)
	var access := {}
	for home in homes:
		access[home[2]] = {}
	for key in services:
		var served := 0
		for home in homes:
			if home[0] < 0:
				continue
			for facility in services[key]:
				if components[home[0]] != components[facility]:
					continue
				var reach := 260.0 if key in ["Park", "Transit", "School"] else 2000.0
				if net.get_point_position(home[0]).distance_to(net.get_point_position(facility)) <= reach:
					access[home[2]][key] = 1.0
					served += home[1]
					break
		var capacity: float = main.ops.utility(key) * units[key] * CAPACITY[key] * funding_ratio * float(s.get("budget_"+key,100)) * 0.01
		capacity+=Region.extra(s,key)
		if key=="Power":capacity=maxf(0,capacity-grid_load)
		supply_limit[key] = roundi(capacity)
		served_homes[key]=served
		var reach_ratio := float(served) / maxi(1, beds)
		var supply := minf(1, capacity / maxf(1, residents * reach_ratio))
		coverage[key] = reach_ratio * supply
		for home in homes:
			var local: Dictionary = access[home[2]]
			local[key] = supply if local.has(key) else 0.0
		if key in ["Power", "Water", "Waste"]:
			utility = minf(utility, coverage[key])
	for home in homes:
		if home[0] < 0:
			continue
		connected += home[1]
		var need := roundi(float(home[1]) * residents / maxi(1, beds) * 0.6)
		for office in offices:
			if need <= 0:
				break
			if office[1] <= 0 or components[home[0]] != components[office[0]]:
				continue
			var path := net.get_point_path(home[0], office[0])
			var length := 0.0
			for i in range(1, path.size()):
				length += path[i - 1].distance_to(path[i])
			var hires := mini(need, office[1])
			office[1] -= hires
			need -= hires
			workers += hires
			distance += length * hires
			trips += hires
	var commuters := Region.staff(s)
	jobs += commuters
	workers += mini(commuters, maxi(0, roundi(residents * 0.6) - workers))
	var traffic := clampf(
		(
			(float(life.average_queue) if residents>0 else 0.0)
			+ float(trips) / maxi(1, net.get_point_count() * 6) * (1.0 - coverage.Transit * 0.65)
		),
		0,
		1
	)
	var quality: float = coverage.School + coverage.Hospital + coverage.Park + coverage.Transit
	var happy := clampf(
		(
			42
			+ utility * 26
			+ quality * 7
			+ float(connected) / maxi(beds, 1) * 10
			+ minf(1, float(workers) / maxf(residents * 0.6, 1)) * 14
			- float(s.get("tax", 12))
			- traffic * 22
			- distance / maxi(1, trips) * 0.018
		),
		0,
		100
	)
	var livable := 0.0
	var value := 0.0
	for home in homes:
		var local: Dictionary = access[home[2]]
		var basic := minf(local.Power, minf(local.Water, local.Waste))
		livable += home[1] * basic
		local["Land value"] = basic * clampf(0.4 + (local.Park + local.School + local.Transit + local.Hospital) * 0.15 - traffic * 0.24, 0, 1)
		value += local["Land value"] * home[1]
	value /= maxi(1, beds)
	var employment := clampf(float(jobs) / maxf(1, beds * 0.6), 0, 1)
	var target := roundi(livable * (0.38 + 0.62 * employment) * clampf((happy - 12) / 58, 0, 1))
	target = mini(target, mini(supply_limit.Power, mini(supply_limit.Water,supply_limit.Waste)))
	# Shortages are imported. Local production saves freight costs.
	var goods := 0
	var imports := 0
	var by_network := {}
	for source in suppliers:
		var key = components[source[0]]
		var produced := roundi(source[1] * utility * minf(1, float(workers) / maxi(jobs, 1)))
		goods += produced
		if source.size()>2:
			catch_total+=produced
		by_network[key] = by_network.get(key, 0) + produced
	var shoppers := residents
	for shop in retailers:
		var key = components[shop[0]]
		var demand := mini(shop[1], shoppers)
		shoppers -= demand
		var local := mini(demand, by_network.get(key, 0))
		by_network[key] = by_network.get(key, 0) - local
		imports += demand - local
	var upkeep := imports * 5 + roundi(costs * funding_ratio + net.get_point_count() * 2 + beds * 1.5 + jobs - commuters)
	for key in ["Power", "Water"]:
		upkeep += Region.tariff(s, key, residents, supply_limit[key])
	var income := roundi((workers * 420 + residents * 70) * float(s.get("tax", 12)) / 100.0 * utility * (0.75 + value * 0.5))
	return {
		"imports": imports, "goods": goods, "fish": fish,"catch_total":catch_total, "districts":districts, "grid_load":grid_load, "limits":supply_limit,
		"served":served_homes,"rci":[maxi(0,roundi(jobs/0.6)-beds),maxi(0,roundi(residents*0.6)-jobs),imports],
		"access": access, "value": value, "utility": utility,
		"demand": target - residents,
		"beds": beds,
		"jobs": jobs,
		"workers": workers,
		"coverage": coverage,
		"traffic": traffic,
		"happy": happy,
		"target": target,
		"commute": distance / maxi(1, trips),
		"costs": upkeep,
		"income": income
	}


func month() -> void:
	var s := state()
	if not s.get("active", false):
		return
	stats = analyze()
	var construction := 0
	var built := inventory()
	for key in built:
		if not s.built.has(key):
			construction += built[key]
			var opening := w.get_object(key)
			if opening and role(opening)=="Business":
				life.trade.log_event(title(opening)+" opened",key)
				main.soundscape.play("Interiors_Shop_Shutter",opening.position)
	Region.collect(s)
	construction -= Region.cover(s, construction)
	s.built = built
	var old_people := int(s.people)
	var gap := int(stats.target) - old_people
	var step := clampi(ceili(absf(gap)*0.16),1,maxi(3,ceili(stats.beds*0.035)))
	if gap != 0:
		s.people = int(move_toward(old_people,stats.target,step))
	s.people = mini(stats.beds,s.people)
	if old_people != s.people:
		life.population_changed = true
	s.month += 1
	s.income = stats.income + int(s.get("sales_tax",0))
	s.sales_tax = 0
	s.expenses = stats.costs + construction + int(s.get("freight_due",0))
	s.freight_due = 0
	var solvent:bool=s.cash>=0
	s.cash += s.income - s.expenses
	if solvent and s.cash<0:main.soundscape.play("Interface_Budget_Alert")
	s.construction = construction
	life.trade.month(s,stats)
	if s.get("scenario","") != "" and not s.get("won",false) and objectives(s,stats).values().all(func(done):return done):
		s.won = true
		s.cash += 50000
		ed.message.emit("Challenge complete!  $50,000 awarded.","info")
	ed.history.mark_dirty()
	refresh()


func objectives(s: Dictionary, data: Dictionary) -> Dictionary:
	if s.get("scenario","") == "Market Square":
		return {"500 residents":s.people >= 500,"80% happy":data.happy >= 80,"Positive balance":s.income > s.expenses}
	return {"Utilities":data.utility >= 0.99,"100 residents":s.people >= 100,"Fishing trade":data.catch_total > 0,"Waterfront meals":s.get("meals",0) >= 5}


func _draw_overlay() -> void:
	if not is_visible_in_tree() or not enable.button_pressed or lens.selected <= 0:
		return
	var cam := ed.rig.camera
	for id in stats.get("access", {}):
		var o := w.get_object(id)
		if not o or not o.visible:
			continue
		var pos := o.position + Vector3.UP * o.size.y * o.scale.y
		if cam.is_position_behind(pos):
			continue
		var pt: Vector2 = cam.unproject_position(pos) * main.viewport_panel.container.stretch_shrink
		var level: float = stats.access[id][lens.text]
		overlay.draw_circle(pt, 7, UITheme.BG)
		overlay.draw_circle(pt, 5, UITheme.BAD.lerp(UITheme.OK, level))
		if level < 0.01:
			overlay.draw_line(pt - Vector2(3, 0), pt + Vector2(3, 0), Color.WHITE, 2)


var constraint := ""

func locate_problem() -> void:
	main.inspector.visible = true
	main.inspector.current_tab = 2
	if constraint in budgets:
		lens.select(CAPACITY.keys().find(constraint)+1)
		budgets[constraint].get_line_edit().grab_focus()
		overlay.queue_redraw()
	var obj := w.get_object(focus_uid)
	if obj:
		ed.selection.set_selection([obj.uid])
		ed.rig.target = obj.position
		ed.rig.distance = 50
		ed.rig.snap_to_target()

func outlook(s: Dictionary) -> String:
	var goal := 500 if s.get("scenario")=="Market Square" and s.people<500 else mini(stats.beds,(int(s.people)/25+1)*25)
	constraint = ""
	focus_uid = ""
	if stats.beds==0:
		return "Add homes along a street."
	for key in ["Power","Water","Waste"]:
		if stats.served[key]<stats.beds:
			constraint=key
			for uid in stats.access:
				if stats.access[uid][key]==0:
					focus_uid=uid
					break
			return "%s out of reach • Connect homes and facilities by road." % key
	for key in ["Power","Water","Waste"]:
		if stats.limits[key]<goal and (constraint=="" or stats.limits[key]<stats.limits[constraint]):
			constraint=key
	if constraint!="":
		for obj in w.objects.values():
			if role(obj)==constraint:
				focus_uid=obj.uid
				break
		var cap:int=stats.limits[constraint]
		var budget:int=s.get("budget_"+constraint,100)
		var need:=ceili(goal*budget/maxf(1,cap)/5.0)*5
		var fix:="Raise %s budget to %d%%" % [constraint,need] if need<=150 and budget>0 and cap>0 else "Fund or expand "+constraint
		return "%s capacity %d • %s for %d residents." % [constraint,cap,fix,goal]
	if stats.beds<=s.people or stats.beds<goal:
		return "Housing limit %d • Add or upgrade homes." % stats.beds
	if stats.target<goal:
		return "Add jobs near homes." if stats.jobs<stats.beds*0.6 else "Improve happiness with nearby services or lower taxes."
	return "Utilities can support %d residents." % goal

func refresh() -> void:
	needs_update = false
	sync = true
	last_world = w.city
	var s := state()
	region.button_pressed = Region.linked(s)
	region.visible = s.get("active", false) and Region.present()
	if s.get("active",false) and not s.has("built"):
		s.built=inventory()
	enable.button_pressed = s.get("active", false)
	tax.set_value_no_signal(s.get("tax", 12))
	funding.set_value_no_signal(s.get("funding", 100))
	tax.editable = enable.button_pressed
	funding.editable = enable.button_pressed
	summary.visible = enable.button_pressed
	forecast.visible = enable.button_pressed
	problem.visible = enable.button_pressed
	advice.visible = enable.button_pressed
	lens.visible = enable.button_pressed
	bars.Power.get_parent().get_parent().visible = enable.button_pressed
	overlay.queue_redraw()
	if not enable.button_pressed:
		info.text = "Creative mode\nBuild freely. Enable management to simulate residents and a monthly budget."
	else:
		stats = analyze()
		var report := "Demand   Homes %d   Shops %d   Industry %d\n" % stats.rci + Region.report(s)
		for key in budgets:
			budgets[key].set_value_no_signal(s.get("budget_"+key,100))
			if key=="Power" and stats.grid_load:report+="Tech campus draw   %d power units\n"%stats.grid_load
			report += "%s   %d capacity  (%+d)  •  %d%% reach\n" % [key,stats.limits[key],stats.limits[key]-s.people,100.0*stats.served[key]/maxi(1,stats.beds)]
		for key in stats.districts:
			var d: Dictionary = stats.districts[key]
			var area:Dictionary=life.trade.ledger.get("streets",{}).get(key,{})
			if not area.is_empty():report+="%s • rent $%d • safety %d%%\n"%[area.status,area.rent,area.safety]
			report += "%s   %d beds • %d jobs • %d services\n" % [key,d.beds,d.jobs,d.services]
		advice.text = outlook(s)
		problem.text = "Forecast %d residents   (%+d)\n%s" % [stats.target,stats.demand,advice.text]
		for uid in selected.slice(0,1):
			var obj := w.get_object(uid)
			if obj:
				var kind := role(obj)
				var detail:String = life.trade.describe(uid) if kind=="Business" else ("%d beds" % life.capacity(obj,45) if kind=="Homes" else "%s base capacity" % CAPACITY.get(kind,0))
				report = "%s • %s • Lv %d\n%s\n" % [title(obj),kind,obj.extra.get("level",1),detail]+report
		forecast.text = report
		summary.text = "Month %d    $%d" % [s.month, s.cash]
		advice.hide()
		var lines := PackedStringArray(
			[
				"Monthly outlook   $%+d" % [stats.income - stats.costs],
				"Housing demand   %+d   •   Land value   %d%%" % [stats.demand, stats.value * 100],
				"Revenue $%d   Expenses $%d" % [s.income, s.expenses],
				"Construction $%d" % s.get("construction", 0),
				"Local goods %d   Fish %d   Imports %d" % [stats.goods, stats.catch_total, stats.imports],
				"Buses %d   Drops %d   Pickups %d" % [life.bus_routes,life.service_rounds.delivered,life.service_rounds.collected],
				"",
				"Residents  %d / %d" % [s.people, stats.beds],
				"Jobs filled  %d / %d" % [stats.workers, stats.jobs],
				"Happiness  %d%%" % stats.happy,
				"Traffic  %d%%    Commute  %d m" % [stats.traffic * 100, stats.commute],
				""
			]
		)
		for service in stats.coverage:
			var bar: ProgressBar = bars[service]
			bar.value = stats.coverage[service] * 100
			bar.add_theme_stylebox_override("fill", UITheme.box(Color("176c62") if bar.value >= 99 else Color("944e32"), Color.TRANSPARENT, 4, 0))
		info.text = "\n".join(lines)
	sync = false


func _process(dt: float) -> void:
	if needs_update and is_visible_in_tree() and enable.button_pressed:
		refresh()
	if not is_same(last_world, w.city):
		refresh()
		elapsed = 0
	if life.running and state().get("active", false) and not w.city.has("life_version"):
		elapsed += dt * speed
		if elapsed >= 15:
			elapsed -= 15
			month()
