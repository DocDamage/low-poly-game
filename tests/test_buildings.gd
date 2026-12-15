extends SceneTree

func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var catalog = root.get_node("Catalog")
	var thumbs = root.get_node("Thumbnails")
	var count := 0
	var failures := 0
	for id in catalog.assets:
		var e = catalog.get_asset(id)
		if e.category != "Buildings":
			continue
		count += 1
		if e.name.begins_with("Building ") and e.name.substr(9).is_valid_int():
			failures += 1
		thumbs.get_thumbnail(id, false)
	for i in 3000:
		if thumbs.pending_count() == 0:
			break
		await process_frame
	print("Buildings ", count, " unnamed ", failures, " thumbnails failed ", thumbs._failed.size())
	quit(int(count == 0 or failures > 0 or thumbs.pending_count() > 0 or not thumbs._failed.is_empty()))
