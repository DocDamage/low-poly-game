class_name History
extends RefCounted
## Undo/redo on top of Godot's UndoRedo. Every action stores object records
## before/after, so one user gesture (a whole drag, a paste of many objects)
## is exactly one undo step. Dirty tracking uses the UndoRedo version.

signal changed
signal committed(action:String,before:Array,after:Array)

var world: BuilderWorld
var ur := UndoRedo.new()
var _saved_version := 1


func _init(p_world: BuilderWorld) -> void:
	world = p_world
	ur.max_steps = 500
	# A lambda capturing this History would keep it and its UndoRedo alive.
	ur.version_changed.connect(_on_version_changed)


func _on_version_changed() -> void:
	changed.emit()


func _notification(what: int) -> void:
	# UndoRedo inherits Object and must be released by its owner.
	if what == NOTIFICATION_PREDELETE and is_instance_valid(ur):
		ur.set_block_signals(true)
		ur.free()


## before: records as they were (empty for additions); after: records as they
## should be (empty for deletions). `extra_do` / `extra_undo`: calls that go with
## it in the same step (such as the ground levelled under a road), made first.
func commit(action_name: String, before: Array, after: Array, extra_do: Array = [], extra_undo: Array = []) -> void:
	if before.is_empty() and after.is_empty() and extra_do.is_empty():
		return
	var before_uids := before.map(func(r): return r["uid"])
	var after_uids := after.map(func(r): return r["uid"])
	var removed_on_do := before_uids.filter(func(u): return not after_uids.has(u))
	var removed_on_undo := after_uids.filter(func(u): return not before_uids.has(u))
	ur.create_action(action_name)
	for c in extra_do:
		ur.add_do_method(c)
	for c in extra_undo:
		ur.add_undo_method(c)
	ur.add_do_method(world.apply_records.bind(after.duplicate(true), removed_on_do))
	ur.add_undo_method(world.apply_records.bind(before.duplicate(true), removed_on_undo))
	ur.commit_action(true)
	committed.emit(action_name,before,after)


## Like commit, but the change is already applied to the world (e.g. after a drag).
func record(action_name: String, before: Array, after: Array) -> void:
	if before.is_empty() and after.is_empty():
		return
	var before_uids := before.map(func(r): return r["uid"])
	var after_uids := after.map(func(r): return r["uid"])
	var removed_on_do := before_uids.filter(func(u): return not after_uids.has(u))
	var removed_on_undo := after_uids.filter(func(u): return not before_uids.has(u))
	ur.create_action(action_name)
	ur.add_do_method(world.apply_records.bind(after.duplicate(true), removed_on_do))
	ur.add_undo_method(world.apply_records.bind(before.duplicate(true), removed_on_undo))
	ur.commit_action(false)
	committed.emit(action_name,before,after)


## A world-wide setting (such as the ground) changed: `setter` is called with
## `after`, and with `before` on undo. With `merge`, changes in a row with the
## same name (picking a colour) become one undo step.
func commit_setting(action_name: String, setter: Callable, before: Variant, after: Variant, merge := false) -> void:
	if before == after:
		return
	ur.create_action(action_name, UndoRedo.MERGE_ENDS if merge else UndoRedo.MERGE_DISABLE)
	ur.add_do_method(setter.bind(after.duplicate(true) if after is Dictionary else after))
	ur.add_undo_method(setter.bind(before.duplicate(true) if before is Dictionary else before))
	ur.commit_action(true)
	if action_name=="Edit avenue":committed.emit(action_name,before,after)


## Any other change: the calls that make it and the calls that take it back.
## With `merge`, a change right after one of the same name joins it.
func commit_custom(action_name: String, do_calls: Array, undo_calls: Array, merge := false) -> void:
	ur.create_action(action_name, UndoRedo.MERGE_ENDS if merge else UndoRedo.MERGE_DISABLE)
	for c in do_calls:
		ur.add_do_method(c)
	for c in undo_calls:
		ur.add_undo_method(c)
	ur.commit_action(true)


func undo() -> String:
	if not ur.has_undo():
		return ""
	var n := ur.get_current_action_name()
	ur.undo()
	return n


func redo() -> String:
	if not ur.has_redo():
		return ""
	ur.redo()
	return ur.get_current_action_name()


func can_undo() -> bool:
	return ur.has_undo()


func can_redo() -> bool:
	return ur.has_redo()


func undo_name() -> String:
	return ur.get_current_action_name() if ur.has_undo() else ""


func clear() -> void:
	ur.clear_history()
	_saved_version = ur.get_version()
	changed.emit()


func mark_saved() -> void:
	_saved_version = ur.get_version()
	changed.emit()


func mark_dirty() -> void:
	_saved_version = -1
	changed.emit()


func is_dirty() -> bool:
	return ur.get_version() != _saved_version
