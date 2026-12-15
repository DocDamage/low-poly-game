class_name ReviewDialog
extends AcceptDialog
## Import review: shows how one source file was turned into assets (groups and
## their member objects, plus excluded objects with the reason), and lets the
## user correct ambiguous grouping. Corrections are saved in overrides.json and
## reused on every rescan.

signal reindex_requested(source_id: String)

const MODES := ["auto", "hierarchy", "spatial", "platforms", "prefab_file", "asset_file"]
const MODE_LABELS := ["Automatic", "By hierarchy (names/parents)", "By position (touching parts)", "Platforms (dioramas on bases)", "Whole file is one prefab", "Whole file is one asset"]

var _source: OptionButton
var _mode: OptionButton
var _islands: CheckBox
var _tree: Tree
var _info: Label
var _sources: Array = []
var _sid := ""
var _ov: Dictionary = {}


func _ready() -> void:
	title = "Review asset grouping"
	ok_button_text = "Close"
	min_size = Vector2i(900, 640)
	var v := VBoxContainer.new()
	add_child(v)
	var r1 := HBoxContainer.new()
	v.add_child(r1)
	var l := Label.new()
	l.text = "Source file"
	r1.add_child(l)
	_source = OptionButton.new()
	_source.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_source.item_selected.connect(func(i): _load(_sources[i]))
	r1.add_child(_source)
	var r2 := HBoxContainer.new()
	v.add_child(r2)
	var ml := Label.new()
	ml.text = "Grouping"
	r2.add_child(ml)
	_mode = OptionButton.new()
	for t in MODE_LABELS:
		_mode.add_item(t)
	_mode.item_selected.connect(func(i):
		_ov["mode"] = MODES[i]
		_save())
	r2.add_child(_mode)
	_islands = CheckBox.new()
	_islands.text = "Split merged meshes into separate pieces"
	_islands.tooltip_text = "For Sketchfab/Collada-style files where one mesh holds many objects"
	_islands.toggled.connect(func(on):
		_ov["split_islands"] = on
		_save())
	r2.add_child(_islands)
	_info = Label.new()
	_info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_info.add_theme_color_override("font_color", UITheme.TEXT_DIM)
	v.add_child(_info)
	_tree = Tree.new()
	_tree.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_tree.columns = 3
	_tree.column_titles_visible = true
	_tree.set_column_title(0, "Asset / object")
	_tree.set_column_title(1, "Kind")
	_tree.set_column_title(2, "Why")
	_tree.set_column_expand_ratio(0, 3)
	_tree.set_column_expand_ratio(2, 3)
	_tree.select_mode = Tree.SELECT_MULTI
	_tree.hide_root = true
	v.add_child(_tree)
	var r3 := HBoxContainer.new()
	v.add_child(r3)
	_btn(r3, "Merge selected assets", "Combine the selected assets into one", _merge)
	_btn(r3, "Split selected asset", "Make each part of the selected asset its own asset", _split)
	_btn(r3, "Exclude object", "Leave the selected objects out (helpers, labels, display stands)", func(): _objects("exclude"))
	_btn(r3, "Include object", "Bring back excluded objects", func(): _objects("include"))
	_btn(r3, "Mark prefab", "Treat as a complete scene (Prefabs category)", func(): _kind("prefab"))
	_btn(r3, "Mark single asset", "Treat as an ordinary asset", func(): _kind("asset"))
	var r4 := HBoxContainer.new()
	v.add_child(r4)
	_btn(r4, "Reset corrections for this file", "Forget all corrections for this file", func():
		_ov = {}
		_save())
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r4.add_child(sp)
	var apply := _btn(r4, "Apply and re-index this file", "Rebuild this file's assets with the corrections", func():
		reindex_requested.emit(_sid))
	apply.add_theme_color_override("font_color", UITheme.ACCENT)


func _btn(parent: Control, text: String, tip: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.tooltip_text = tip
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func open_for(source_id: String) -> void:
	_sources = []
	_source.clear()
	var ids: Array = Catalog.sources.keys()
	ids.sort_custom(func(a, b): return String(a).naturalnocasecmp_to(String(b)) < 0)
	for sid in ids:
		var s: Dictionary = Catalog.sources[sid]
		if s.get("review", "") == "":
			continue
		_sources.append(sid)
		_source.add_item("%s  (%d assets, %d prefabs)" % [sid, int(s.get("assets", 0)), int(s.get("prefabs", 0))])
	if _sources.is_empty():
		_info.text = "Nothing indexed yet."
		UITheme.popup_fit(self)
		return
	var i := maxi(0, _sources.find(source_id))
	_source.select(i)
	_load(_sources[i])
	UITheme.popup_fit(self)


func _load(sid: String) -> void:
	_sid = sid
	_ov = Catalog.source_overrides(sid).duplicate(true)
	var s: Dictionary = Catalog.sources.get(sid, {})
	var review: Dictionary = WBUtil.read_json(Catalog.library_dir.path_join(String(s.get("review", ""))), {})
	_mode.select(maxi(0, MODES.find(String(_ov.get("mode", "auto")))))
	_islands.set_pressed_no_signal(bool(_ov.get("split_islands", ImportRules.load_rules(Catalog.library_dir).source_rule(String(s.get("file", ""))).get("split_islands", false))))
	_info.text = "%s · grouping used: %s · %d objects in file · %d corrections saved. Changes take effect after 'Apply and re-index'." % [
		s.get("file", sid), s.get("mode", "auto"), int(s.get("objects", 0)), _count_ov()]
	_tree.clear()
	var root := _tree.create_item()
	var names := {}
	for o in review.get("objects", []):
		names[o["key"]] = o
	var assigned := {}
	for g in review.get("groups", []):
		var it := _tree.create_item(root)
		it.set_text(0, "%s  (%d)" % [g["name"], (g["members"] as Array).size()])
		it.set_text(1, g["kind"])
		it.set_text(2, g["reason"])
		it.set_metadata(0, {"group": g["key"]})
		it.collapsed = true
		if g["kind"] == "prefab":
			it.set_custom_color(1, UITheme.ACCENT_2)
		for m in g["members"]:
			assigned[m] = true
			var c := _tree.create_item(it)
			c.set_text(0, String(names.get(m, {}).get("name", m)))
			c.set_text(1, String(names.get(m, {}).get("type", "")))
			c.set_tooltip_text(0, m)
			c.set_metadata(0, {"object": m})
	var ex := _tree.create_item(root)
	ex.set_text(0, "Excluded objects")
	ex.set_custom_color(0, UITheme.TEXT_DIM)
	ex.collapsed = true
	var n_ex := 0
	for o in review.get("objects", []):
		if o["excluded"] and not String(o["reason"]).begins_with("child of"):
			var c := _tree.create_item(ex)
			c.set_text(0, String(o["name"]))
			c.set_text(1, String(o["type"]))
			c.set_text(2, String(o["reason"]))
			c.set_metadata(0, {"object": o["key"]})
			n_ex += 1
	ex.set_text(0, "Excluded objects (%d)" % n_ex)


func _count_ov() -> int:
	var n := 0
	for k in ["exclude", "include", "split", "merge", "prefab", "asset"]:
		n += (_ov.get(k, []) as Array).size()
	return n + (1 if _ov.has("mode") else 0)


func _selected(kind: String) -> Array:
	var out := []
	var it := _tree.get_next_selected(null)
	while it:
		var md: Variant = it.get_metadata(0)
		if md is Dictionary and md.has(kind):
			out.append(md[kind])
		it = _tree.get_next_selected(it)
	return out


func _add(key: String, values: Array) -> void:
	var arr: Array = _ov.get(key, [])
	for v in values:
		if not arr.has(v):
			arr.append(v)
	_ov[key] = arr


func _merge() -> void:
	var g := _selected("group")
	if g.size() < 2:
		_info.text = "Select two or more assets (top-level rows) to merge."
		return
	var arr: Array = _ov.get("merge", [])
	arr.append(g)
	_ov["merge"] = arr
	_save()


func _split() -> void:
	var g := _selected("group")
	if g.is_empty():
		_info.text = "Select an asset (top-level row) to split."
		return
	_add("split", g)
	_save()


func _objects(what: String) -> void:
	var o := _selected("object")
	if o.is_empty():
		_info.text = "Select object rows (expand an asset with ▸)."
		return
	_add(what, o)
	var other := "include" if what == "exclude" else "exclude"
	_ov[other] = (_ov.get(other, []) as Array).filter(func(k): return not o.has(k))
	_save()


func _kind(kind: String) -> void:
	var g := _selected("group")
	if g.is_empty():
		_info.text = "Select assets (top-level rows)."
		return
	_add(kind, g)
	var other := "asset" if kind == "prefab" else "prefab"
	_ov[other] = (_ov.get(other, []) as Array).filter(func(k): return not g.has(k))
	_save()


func _save() -> void:
	Catalog.set_source_overrides(_sid, _ov)
	_info.text = "Saved %d correction(s) for %s. Click 'Apply and re-index this file' to rebuild its assets." % [_count_ov(), _sid]
