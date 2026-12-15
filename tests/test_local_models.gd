extends SceneTree

func _initialize():
	verify.call_deferred()

func verify():
	var catalog=root.get_node("Catalog")
	var thumbs=root.get_node("Thumbnails")
	var cache=root.get_node("AssetCache")
	var count:=0
	var failed:=0
	for id in catalog.local_models:
		var e:Dictionary=catalog.get_asset(id)
		if not cache.load_now(id):
			print("FAIL ",id)
			failed+=1
			continue
		var model:Node3D=cache.instantiate(id)
		if model==null or model.get_child_count()==0 or e.tris<=0:
			failed+=1
		if model:model.free()
		if thumbs.enabled:
			thumbs.get_thumbnail(id,false)
		count+=1
		if count%24==0:
			while thumbs.pending_count()>0:await process_frame
			await process_frame
	while thumbs.pending_count()>0:await process_frame
	print("Models ",count," failures ",failed," thumbnail errors ",thumbs._failed.size())
	quit(int(count==0 or failed>0 or not thumbs._failed.is_empty()))
