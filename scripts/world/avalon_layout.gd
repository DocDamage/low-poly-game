extends RefCounted
## Upgrade only untouched starter geometry. Ignore vehicles, simulation state
## and the municipal plots purchased in the story. Keep custom maps intact.
const LEGACY="36169d60be72f6fbc8fc713eb64fa1f4701886da6dad4e9fdb8bdd94473dfa95"
# Scene transforms can be serialized directly or after a Basis decomposition.
const REVISION_3=[
	"f67eaed9d4379e1f42d88fb95211114d534de97645eaf0118e4a644cb27d3fe1",
	"6477535f2d28ddeb6003c0c62bbcce1815d082b385f740ee12f65bf5921b571d"
]
const ORIGINAL_MASK="06f5d8d2927c90a49e216b5c7ded08b6e44ca078db70b1bcea89744f90bddeae"

static func _story_lot(r):
	if r.get("layer")!="structure" or not r.get("uid","").begins_with("story_"):return false
	var index=r.uid.get_slice("_",2)
	if not index.is_valid_int():return false
	var i=int(index)
	var at=r.get("position",[])
	if at.size()!=3:return false
	var point=Vector3(at[0],at[1],at[2])
	return (r.uid=="story_arcade_"+index and point==Vector3(-1517+i*13,0,-495)) or (r.uid=="story_green_"+index and point==Vector3(-23,0,-559-i*13))

static func fingerprint(data):
	var parts=PackedStringArray()
	var third=data.city.get("layout_revision")==3
	for r in data.objects:
		if r.get("layer","")=="vehicle" or _story_lot(r):continue
		if not third and r.get("layer","") not in ["road","structure","nature"]:continue
		if not r.get("asset") is Dictionary or not r.has("uid"):return ""
		var entry=r.uid+"|"+r.asset.get("id","")
		for key in ["position","rotation_deg","scale"]:
			for value in r.get(key,[]):
				if third:
					# Node transforms and the editor save format round to four
					# decimal places and can wrap a rotation through 360 degrees.
					value=Vector3(value,0,0).x
					value=posmod(roundi(roundi(value*10000)/10.0),360000) if key=="rotation_deg" else roundi(value*10000)
					entry+="|"+str(value)
				else:entry+="|"+str(roundi(value*1000))
		parts.append(entry)
	parts.sort()
	for route in data.city.paths:parts.append(JSON.stringify(route))
	for site in data.city.operations.sites:parts.append(site.kind+JSON.stringify(site.at))
	if third:parts.append(JSON.stringify(data.city.get("district_centers",{})))
	return "\n".join(parts).sha256_text()

static func _original_land(data):
	var size=data.get("world",{}).get("size",[])
	if size.size()!=2 or size[0]!=4000 or size[1]!=4000 or data.get("terrain",{}).has("heights"):return false
	var water=data.get("water",{})
	if water.get("span")!=4000 or water.has("base") or water.get("depth",6)!=6:return false
	# Godot re-encodes PNG on save. Hash the decoded cells, not the file.
	var image=Image.new()
	if image.load_png_from_buffer(Marshalls.base64_to_raw(water.get("mask","")))!=OK:return false
	image.convert(Image.FORMAT_L8)
	var hash_ctx=HashingContext.new()
	hash_ctx.start(HashingContext.HASH_SHA256)
	hash_ctx.update(image.get_data())
	return hash_ctx.finish().hex_encode()==ORIGINAL_MASK

static func upgrade(data):
	var city=data.get("city",{})
	if not city is Dictionary or not city.get("avalon",false):return
	chart(data)
	var revision=int(city.get("layout_revision",0))
	if revision not in [0,3] or not city.get("operations",{}).has("sites"):return
	if city.get("paths",[]).size()!=(169 if revision==3 else 144):return
	if not city.get("grid_junctions",true) or not _original_land(data):return
	if fingerprint(data) not in (REVISION_3 if revision==3 else [LEGACY]):return
	var folder=OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://build")
	var source=folder.path_join("Examples/NewAvalon.world.json")
	if not FileAccess.file_exists(source):return
	var revised=JSON.parse_string(FileAccess.get_file_as_string(source))
	if not revised is Dictionary or revised.get("city",{}).get("layout_revision",0)!=4:return
	var lots={}
	for obj in revised.objects:lots[obj.uid]=obj
	var ids={}
	for obj in data.objects:
		if obj.uid in ids or obj.uid.begins_with("avalon_ext_"):return
		if obj.layer in ["structure","nature","road"] and not lots.has(obj.uid) and not _story_lot(obj):return
		ids[obj.uid]=true
	for obj in data.objects:
		if obj.layer not in ["structure","nature","road"] or not lots.has(obj.uid):continue
		var fresh=lots[obj.uid]
		if revision==3:
			if obj.get("district")=="Woodland":obj.position=fresh.position
			continue
		for key in ["position","rotation_deg","scale"]:obj[key]=fresh[key]
		if obj.layer=="road":obj.asset=fresh.asset
	for obj in revised.objects:
		if not ids.has(obj.uid) and (obj.uid.begins_with("avalon_ext_") or obj.get("district")=="Fairhaven"):
			data.objects.append(obj)
	for site in city.operations.sites:
		for fresh in revised.city.operations.sites:
			if site.id==fresh.id:site.at=fresh.at
	data.world.size=revised.world.size
	data.terrain=revised.terrain
	data.water.merge(revised.water,true)
	city.get_or_add("business_names",{}).merge(revised.city.business_names)
	for key in ["paths","district_centers","layout_revision","grid_junctions","expedition_sites"]:
		city[key]=revised.city[key]


## Saves made before New Avalon had a charted seabed (tools/bathymetry), or with an older
## revision of it, get the shipped one, as long as their water is still the shipped water.
static func chart(data):
	var water=data.get("water",{})
	if not water is Dictionary or not water.has("mask"):return
	var folder=OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://build")
	var source=folder.path_join("Examples/NewAvalon.world.json")
	if not FileAccess.file_exists(source):return
	var shipped=JSON.parse_string(FileAccess.get_file_as_string(source))
	if not shipped is Dictionary:return
	var fresh=shipped.get("water",{})
	if not fresh.has("bathymetry") or int(fresh.get("bathy_rev",1))<=int(water.get("bathy_rev",1 if water.has("bathymetry") else 0)):return
	if fresh.get("mask","")!=water.mask or float(fresh.get("span",0))!=float(water.get("span",0)):return
	water.bathymetry=fresh.bathymetry
	water.bed_max=fresh.bed_max
	water.bathy_rev=fresh.get("bathy_rev",1)
