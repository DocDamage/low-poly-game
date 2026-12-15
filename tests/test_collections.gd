extends SceneTree
func _initialize():
	var shelf=preload("res://scripts/world/reading_room.gd").new()
	shelf.setup(false)
	var images:=0
	var total:=0
	var errors:=0
	for j in shelf.data.books.size():
		shelf.index=j
		shelf.read("--bake" in OS.get_cmdline_user_args() and not FileAccess.file_exists(shelf.page_root.path_join(shelf.data.books[j].key+".pages")))
		total+=shelf.pages.size()
		if shelf.pages.is_empty():errors+=1
		for p in shelf.pages:
			if p is String:
				images+=1
				if not shelf.zip.file_exists(shelf.key+"/"+p):errors+=1
			elif p.size()>16:errors+=1
		print("Title ",shelf.key," pages ",shelf.pages.size())
	print("Reading pages ",total," illustrated ",images)
	for j in shelf.data.sky.size():
		shelf.field(j)
		if shelf.photo==null:errors+=1
	for j in 20:
		shelf.aim(1)
		if shelf.point!=j:errors+=1
	for item in preload("res://scripts/world/collection.gd").ART:
		var picture:Texture2D=load("res://scenes/collection/%d.jpg"%item.id)
		if not picture:errors+=1
	print("FAILURES ",errors)
	quit(errors)
