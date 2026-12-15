extends VBoxContainer
var editor: WorldEditor
var tree := Tree.new()
var search := LineEdit.new()
var dirty := true
var collapsed := {}


func setup(ed: WorldEditor) -> void:
	editor = ed
	search.placeholder_text = "Filter objects or districts"
	search.clear_button_enabled = true
	search.text_changed.connect(func(_text): dirty = true)
	add_child(search)
	tree.size_flags_vertical = SIZE_EXPAND_FILL
	tree.columns = 3
	tree.set_column_titles_visible(true)
	tree.set_column_title(0, "Objects")
	tree.hide_root = true
	for col in [1, 2]:
		tree.set_column_expand(col, false)
		tree.set_column_custom_minimum_width(col, 54)
		tree.set_column_title(col, "Show" if col == 1 else "Lock")
	add_child(tree)
	tree.item_edited.connect(_change)
	tree.item_collapsed.connect(func(item): collapsed[item.get_text(0)] = item.collapsed)
	tree.cell_selected.connect(
		func():
			if tree.get_selected_column() == 0:
				editor.selection.set_selection(tree.get_selected().get_metadata(0))
	)
	tree.item_activated.connect(editor.focus_selection)
	ed.world.objects_changed.connect(func(): dirty = true)


func _process(_dt: float) -> void:
	if dirty and is_visible_in_tree():
		refresh()


func refresh() -> void:
	dirty = false
	tree.clear()
	var root := tree.create_item()
	var groups := {}
	for o in editor.world.objects.values():
		var group: String = String(o.extra.get("district", "World")) + " / " + o.layer.capitalize()
		if (
			not search.text.is_empty()
			and not (group + " " + o.display_name).to_lower().contains(search.text.to_lower())
		):
			continue
		if not groups.has(group):
			groups[group] = []
		groups[group].append(o.uid)
	for group in groups:
		var ids: Array = groups[group]
		var section := _row(root, group, ids)
		section.collapsed = collapsed.get(group, true)
		for id in ids:
			_row(section, editor.world.get_object(id).display_name, [id])


func _row(parent: TreeItem, label: String, ids: Array) -> TreeItem:
	var item := tree.create_item(parent)
	item.set_text(0, label)
	item.set_metadata(0, ids)
	for col in [1, 2]:
		item.set_cell_mode(col, TreeItem.CELL_MODE_CHECK)
		item.set_editable(col, true)
		var on := 0
		for id in ids:
			var o := editor.world.get_object(id)
			if o.visible if col == 1 else o.extra.get("locked", false):
				on += 1
		item.set_checked(col, on == ids.size())
		item.set_indeterminate(col, on > 0 and on < ids.size())
	return item


func _change() -> void:
	var item := tree.get_edited()
	var col := tree.get_edited_column()
	var ids: Array = item.get_metadata(0)
	var changes := {"hidden": not item.is_checked(col)} if col == 1 else {"locked": item.is_checked(col)}
	editor.edit_records(ids, changes, "Object visibility" if col == 1 else "Lock objects")
	dirty = true
