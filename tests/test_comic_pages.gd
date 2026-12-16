extends SceneTree

func _initialize():
	var z=ZIPReader.new()
	if z.open("res://build/Collections/Comics.zip")!=OK:
		quit(1)
		return
	var index=JSON.parse_string(z.read_file("index.json").get_string_from_utf8())
	var pages=0
	var seen={}
	var errors=0
	for book in index:
		for p in book.pages:
			pages+=1
			if seen.has(p.sha256):
				print("Duplicate ",p.file)
				errors+=1
			seen[p.sha256]=true
			for f in p.get("frames",[p]):
				var data=z.read_file(f.file)
				var im=Image.new()
				var err=im.load_webp_from_buffer(data) if f.file.ends_with(".webp") else im.load_png_from_buffer(data) if f.file.ends_with(".png") else im.load_jpg_from_buffer(data)
				if err!=OK or im.is_empty():
					print("Unreadable ",f.file)
					errors+=1
	print("Comic pages ",pages,"  failures ",errors)
	quit(0 if errors==0 and pages==1667 else 1)
