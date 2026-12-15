class_name Grouper
extends RefCounted
## Turns a SceneModel into logical, individually placeable assets ("groups").
##
## Signals used, strongest first:
##   1. user overrides (exclude/include, split, merge, force prefab/asset, mode)
##   2. source rules (prefab_file, asset_file, platforms, spatial, pack defaults)
##   3. collections (diorama collections -> prefab, helper collections -> excluded)
##   4. hierarchy (a mesh with children = assembled object; empties with spread-out
##      children = containers; single-child wrapper chains are collapsed)
##   5. spatial clustering for nondescript names (Sketchfab/Collada exports where
##      parts of one item are separate meshes with offsets baked into vertices)
##
## A group: {key, members:[Obj], skip:{obj_key:true}, kind, hints:[String], name, reason}

var model: SceneModel
var rules: ImportRules
var rule: Dictionary
var overrides: Dictionary
var groups: Array = []
var _coll_paths := {}


static func run(p_model: SceneModel, p_rules: ImportRules, p_rule: Dictionary, p_overrides: Dictionary) -> Array:
	var g := Grouper.new()
	g.model = p_model
	g.rules = p_rules
	g.rule = p_rule
	g.overrides = p_overrides
	return g._run()


func mode() -> String:
	var m := String(overrides.get("mode", ""))
	return m if m != "" and m != "auto" else String(rule.get("mode", "auto"))


func _run() -> Array:
	_coll_paths = model.collection_paths()
	_apply_object_overrides()
	var live_roots: Array = model.roots.filter(func(o): return not o.excluded)
	var m := mode()
	if m == "prefab_file":
		if not live_roots.is_empty():
			_add_group("prefab:file", live_roots, "prefab", [], _prefab_name("", ""), "whole file is one environment (rule)")
	elif m == "asset_file":
		# One model per file (an animal, a vehicle...): its bones, eyes and fins stay one asset.
		if not live_roots.is_empty():
			var stem := WBUtil.humanize(String(rule.get("source_stem", "")))
			_add_group("file", live_roots, "asset", [], String(rule.get("asset_name", "{stem}")).replace("{stem}", stem),
				"whole file is one asset (rule)")
	else:
		var remaining := []
		var prefab_colls := {}
		for r in live_roots:
			var pc := _prefab_collection(r)
			if pc != "":
				if not prefab_colls.has(pc):
					prefab_colls[pc] = []
				prefab_colls[pc].append(r)
			else:
				remaining.append(r)
		for pc in prefab_colls:
			_add_group("prefab:" + pc, prefab_colls[pc], "prefab", [pc], _prefab_name(pc, ""),
				"collection '%s' is a complete scene" % pc)
		var by_coll := {}
		var order := []
		for r in remaining:
			var c: String = r.collections[0] if r.collections.size() > 0 else ""
			if not by_coll.has(c):
				by_coll[c] = []
				order.append(c)
			by_coll[c].append(r)
		for c in order:
			_collect_container(by_coll[c], _coll_hints(c), m)
		if m == "platforms":
			_make_platforms()
	_apply_group_overrides()
	return groups


# --- overrides -------------------------------------------------------------

func _apply_object_overrides() -> void:
	var changed := false
	for k in overrides.get("exclude", []):
		if model.by_key.has(k) and not model.by_key[k].excluded:
			model._exclude(model.by_key[k], "excluded by you")
			changed = true
	for k in overrides.get("include", []):
		if model.by_key.has(k):
			var o: SceneModel.Obj = model.by_key[k]
			if o.excluded and o.collision != "colonly":
				o.excluded = false
				o.reason = ""
				for c in o.children:
					if c.reason.begins_with("child of excluded"):
						c.excluded = false
						c.reason = ""
				changed = true
	if changed:
		for r in model.roots:
			model._compute_sub(r)


func _apply_group_overrides() -> void:
	for key in overrides.get("split", []):
		var idx := _find_group(key)
		if idx < 0:
			continue
		var g: Dictionary = groups[idx]
		groups.remove_at(idx)
		for o in g["members"]:
			var kids: Array = model.live_children(o)
			if o.type == "mesh":
				var skip := {}
				for c in kids:
					skip[c.key] = true
				_add_group(o.key + (":self" if not kids.is_empty() else ""), [o], "asset", g["hints"], o.display_name(), "split by you", skip)
			for c in kids:
				_add_group(c.key, [c], "asset", g["hints"], c.display_name(), "split by you")
	for merge_list in overrides.get("merge", []):
		var merged_members := []
		var first: Dictionary = {}
		var kind := "asset"
		for key in merge_list:
			var idx := _find_group(key)
			if idx < 0:
				continue
			var g: Dictionary = groups[idx]
			if first.is_empty():
				first = g
			else:
				groups.remove_at(idx)
			merged_members.append_array(g["members"])
			if g["kind"] == "prefab":
				kind = "prefab"
		if not first.is_empty():
			first["members"] = merged_members
			first["kind"] = kind
			first["reason"] = "merged by you"
	for key in overrides.get("prefab", []):
		var idx := _find_group(key)
		if idx >= 0:
			groups[idx]["kind"] = "prefab"
	for key in overrides.get("asset", []):
		var idx := _find_group(key)
		if idx >= 0:
			groups[idx]["kind"] = "asset"


func _find_group(key: String) -> int:
	for i in groups.size():
		if groups[i]["key"] == key:
			return i
	return -1


# --- collection helpers ----------------------------------------------------

func _coll_hints(c: String) -> Array:
	if c == "":
		return []
	var out := []
	var paths: Array = []
	for o in model.manifest.get("objects", []):
		if (o.get("collections", []) as Array).has(c):
			for p in o.get("collection_paths", []):
				if (p as Array).size() > 0 and p[-1] == c:
					paths = p
					break
			if not paths.is_empty():
				break
	if paths.is_empty():
		paths = [c]
	for i in range(paths.size() - 1, -1, -1):
		out.append(String(paths[i]))
	return out


func _prefab_collection(o: SceneModel.Obj) -> String:
	for c in o.collections:
		if rules.is_prefab_collection(c):
			return c
	for p in _coll_paths.get(o.key, []):
		for pc in p:
			if rules.is_prefab_collection(String(pc)):
				return String(pc)
	return ""


# --- hierarchy -------------------------------------------------------------

func _collect_container(children: Array, hints: Array, m: String) -> void:
	var live: Array = children.filter(func(o): return not o.excluded)
	if live.is_empty():
		return
	var nondescript := 0
	for o in live:
		if rules.is_nondescript(o.name):
			nondescript += 1
	if live.size() > 1 and (m == "spatial" or (m != "hierarchy" and m != "platforms" and float(nondescript) / live.size() > 0.6)):
		for cl in _spatial_clusters(live):
			var key := _cluster_key(cl)
			_add_group(key, cl, "asset", hints, "", "spatial cluster of %d part(s) (nondescript names)" % _mesh_total(cl))
		return
	for o in live:
		_collect_node(o, hints, m)


func _collect_node(o: SceneModel.Obj, hints: Array, m: String) -> void:
	# Follow single-child wrapper chains (Sketchfab_model > root > GLTF_SceneRootNode > ...)
	var top := o
	var d := o
	var label := "" if rules.is_nondescript(o.name) else o.name
	while d.type != "mesh":
		var kids: Array = model.live_children(d)
		if kids.size() != 1:
			break
		d = kids[0]
		if label == "" and not rules.is_nondescript(d.name):
			label = d.name
	if d.type == "mesh":
		var nm := WBUtil.humanize(label) if label != "" else d.display_name()
		_add_group(top.key, [top], "asset", hints, nm, "object with %d part(s)" % model.count_meshes(top) if model.count_meshes(top) > 1 else "single object")
		return
	var kids2: Array = model.live_children(d)
	if kids2.is_empty():
		return
	if kids2.size() <= 64 and _is_connected(kids2):
		var nm2 := WBUtil.humanize(label) if label != "" else d.display_name()
		_add_group(top.key, [top], "asset", hints, nm2, "assembled object: %d touching parts" % kids2.size())
		return
	var h2 := hints.duplicate()
	if label != "":
		h2.push_front(label)
	_collect_container(kids2, h2, m)


func _is_connected(objs: Array) -> bool:
	var clusters := _spatial_clusters(objs)
	return clusters.size() == 1


func _mesh_total(objs: Array) -> int:
	var n := 0
	for o in objs:
		n += model.count_meshes(o)
	return n


## Union-find over bounding boxes that touch/overlap (sweep on X).
func _spatial_clusters(objs: Array) -> Array:
	var items := []
	for o in objs:
		if o.has_sub:
			items.append(o)
	var n := items.size()
	var parent := PackedInt32Array()
	parent.resize(n)
	for i in n:
		parent[i] = i
	var boxes := []
	for o in items:
		var b: AABB = o.sub_aabb
		var tol := 0.002 + 0.004 * maxf(b.size.x, maxf(b.size.y, b.size.z))
		boxes.append(b.grow(tol))
	var order := range(n)
	order.sort_custom(func(a, b): return boxes[a].position.x < boxes[b].position.x)
	for ii in n:
		var i: int = order[ii]
		var bi: AABB = boxes[i]
		var max_x := bi.position.x + bi.size.x
		for jj in range(ii + 1, n):
			var j: int = order[jj]
			var bj: AABB = boxes[j]
			if bj.position.x > max_x:
				break
			if bi.intersects(bj):
				var ra := _find(parent, i)
				var rb := _find(parent, j)
				if ra != rb:
					parent[rb] = ra
	var by_root := {}
	for i in n:
		var r := _find(parent, i)
		if not by_root.has(r):
			by_root[r] = []
		by_root[r].append(items[i])
	return by_root.values()


static func _find(parent: PackedInt32Array, i: int) -> int:
	while parent[i] != i:
		parent[i] = parent[parent[i]]
		i = parent[i]
	return i


func _cluster_key(cl: Array) -> String:
	if cl.size() == 1:
		return cl[0].key
	var keys := []
	for o in cl:
		keys.append(o.key)
	keys.sort()
	return "cluster:" + String(keys[0])


# --- platforms (hex dioramas) -----------------------------------------------

func _make_platforms() -> void:
	var re := RegEx.create_from_string(String(rule.get("anchor_regex", "^(Platform|Base|Tile)")))
	var candidates := []
	for g in groups:
		if g["kind"] == "asset" and g["members"].size() == 1 and re.search(g["members"][0].name):
			candidates.append(g)
	if candidates.is_empty():
		return
	# A real base sits at the lowest level, is low, and has a footprint comparable
	# to the other bases (sources also name rails/beams "Platform_*").
	var low := INF
	for g in candidates:
		low = minf(low, SceneModel.bounds_of(g["members"]).position.y)
	var areas := []
	for g in candidates:
		var b := SceneModel.bounds_of(g["members"])
		if b.position.y <= low + 0.25 and b.size.y <= 3.0:
			areas.append(b.size.x * b.size.z)
	areas.sort()
	var min_area: float = areas[areas.size() / 2] * 0.4 if not areas.is_empty() else 0.0
	var anchors := []
	var others := []
	for g in groups:
		var is_anchor := false
		if candidates.has(g):
			var b := SceneModel.bounds_of(g["members"])
			is_anchor = b.position.y <= low + 0.25 and b.size.y <= 3.0 and b.size.x * b.size.z >= min_area
		if is_anchor:
			anchors.append(g)
		else:
			others.append(g)
	if anchors.is_empty():
		return
	var assigned := {}
	for g in others:
		if g["kind"] != "asset":
			continue
		var b := SceneModel.bounds_of(g["members"])
		var c := b.get_center()
		var best: Dictionary = {}
		var best_area := INF
		for a in anchors:
			var ab := SceneModel.bounds_of(a["members"])
			if c.x >= ab.position.x and c.x <= ab.end.x and c.z >= ab.position.z and c.z <= ab.end.z and b.position.y >= ab.position.y - 0.5:
				var area := ab.size.x * ab.size.z
				if area < best_area:
					best_area = area
					best = a
		if not best.is_empty():
			best["members"].append_array(g["members"])
			assigned[g["key"]] = true
	groups = groups.filter(func(g): return not assigned.has(g["key"]))
	for a in anchors:
		a["kind"] = "prefab"
		a["key"] = "platform:" + a["key"]
		a["name"] = _prefab_name("", a["name"])
		a["reason"] = "platform with %d object(s) standing on it" % a["members"].size()


# --- naming ----------------------------------------------------------------

func _prefab_name(coll: String, anchor: String) -> String:
	var stem := WBUtil.humanize(String(rule.get("source_stem", "")))
	if rule.has("prefab_name"):
		return String(rule["prefab_name"]).replace("{stem}", stem).replace("{anchor}", anchor).replace("{collection}", WBUtil.humanize(coll))
	if coll != "":
		return "%s – %s (complete scene)" % [stem, WBUtil.humanize(coll)]
	return "%s (complete scene)" % stem


func _add_group(key: String, members: Array, kind: String, hints: Array, nm: String, reason: String, skip: Dictionary = {}) -> void:
	groups.append({"key": key, "members": members, "kind": kind, "hints": hints.duplicate(),
		"name": nm, "reason": reason, "skip": skip})
