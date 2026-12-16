extends SceneTree
## Run with a revision 3 (or original) world JSON as the argument after --.
const Layout=preload("res://scripts/world/avalon_layout.gd")
var failures=0

func check(value,label):
	if value:return
	failures+=1
	printerr("FAIL ",label)

func unchanged(data,label):
	var before=JSON.stringify(data)
	Layout.upgrade(data)
	check(JSON.stringify(data)==before,label)

func _initialize():
	var args=OS.get_cmdline_user_args()
	if args.is_empty() or not FileAccess.file_exists(args[0]):
		printerr("Supply the earlier New Avalon save after --")
		quit(2)
		return
	var data=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var city=data.city
	var third=city.get("layout_revision")==3
	var player=city.get_or_add("player",{"cash":1881,"Homes":"20c22110ce865"}).duplicate(true)
	var story=city.get_or_add("story",{"chapter":6,"index":3}).duplicate(true)
	var original_ids={}
	for obj in data.objects:original_ids[obj.uid]=true
	print("Starting layout ",Layout.fingerprint(data))
	var edited=data.duplicate(true)
	edited.city.paths[0].points[0][0]+=12
	unchanged(edited,"Custom avenue")
	edited=data.duplicate(true)
	edited.city.operations.sites[0].at[0]+=5
	unchanged(edited,"Moved station")
	edited=data.duplicate(true)
	for obj in edited.objects:
		if obj.layer=="structure":
			obj.position[2]+=1
			break
	unchanged(edited,"Moved building")
	edited=data.duplicate(true)
	edited.terrain={"heights":"changed"}
	unchanged(edited,"Sculpted land")
	edited=data.duplicate(true)
	var water=Image.new()
	water.load_png_from_buffer(Marshalls.base64_to_raw(data.water.mask))
	water.set_pixel(0,0,Color.WHITE)
	edited.water.mask=Marshalls.raw_to_base64(water.save_png_to_buffer())
	unchanged(edited,"Painted water")
	if third:
		# Round-trip through the save format and keep the player's municipal
		# development and custom vehicle positions intact.
		var node=Node3D.new()
		for item in data.objects:
			for key in ["position","rotation_deg","scale"]:
				var raw=item[key]
				var property="rotation_degrees" if key=="rotation_deg" else key
				node.set(property,Vector3(raw[0],raw[1],raw[2]))
				var v=node.get(property)
				item[key]=[roundf(v.x*10000)/10000,roundf(v.y*10000)/10000,roundf(v.z*10000)/10000]
		node.free()
		water.load_png_from_buffer(Marshalls.base64_to_raw(data.water.mask))
		data.water.mask=Marshalls.raw_to_base64(water.save_png_to_buffer())
		data.objects.append({"uid":"story_green_0","layer":"structure","position":[-23,0,-559]})
		data.objects.append({"uid":"my_vehicle","layer":"vehicle","position":[123,0,456]})
		data=JSON.parse_string(JSON.stringify(data))
		city=data.city
		player=city.player.duplicate(true)
		story=city.story.duplicate(true)
	Layout.upgrade(data)
	check(city.get("layout_revision")==4 and city.has("expedition_sites"),"Layout upgrade")
	check(city.player==player and city.story==story,"Story and player state")
	check(data.world.size[0]==5680 and data.water.span==5680 and data.water.depth==52,"New span and water")
	var ids={}
	for obj in data.objects:
		check(not ids.has(obj.uid),"Duplicate ID "+obj.uid)
		ids[obj.uid]=obj
	check(ids.has_all(original_ids.keys()),"Stable object IDs")
	if third:
		check(ids.has("story_green_0") and ids.my_vehicle.position[0]==123,"Plot and vehicle")
	unchanged(data,"Repeating upgrade")
	print("Layout failures ",failures)
	quit(failures)
