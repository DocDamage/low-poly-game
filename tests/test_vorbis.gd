extends SceneTree
func _initialize():
	var bank=preload("res://scripts/world/audio_library.gd").new()
	bank.initialize()
	var count=0
	var bad=0
	for group in bank.events.values():
		for item in group:
			var clip=bank.stream(item)
			if not clip is AudioStreamOggVorbis or clip.loop!=item.loop or absf(clip.get_length()-float(item.seconds))>.05:
				print("FAIL ",item.path)
				bad+=1
			count+=1
	for folder in ["res://data/locations","res://data/story"]:
		for path in DirAccess.get_files_at(folder):
			if path.ends_with(".ogg"):
				var clip=load(folder+"/"+path)
				if not clip is AudioStreamOggVorbis or clip.get_length()<=0:bad+=1
				count+=1
	print("Vorbis ",count," failures ",bad)
	quit(0 if count==1211 and not bad else 1)
