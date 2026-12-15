extends RefCounted
## Upgrade only the untouched starter geometry. User lots, custom roads and
## moved facilities opt the map out. Vehicles, ownership and simulation data stay.
const LEGACY="36169d60be72f6fbc8fc713eb64fa1f4701886da6dad4e9fdb8bdd94473dfa95"

static func fingerprint(data):
	var parts=PackedStringArray()
	for r in data.objects:
		if r.get("layer","") not in ["road","structure","nature"]:continue
		if not r.get("asset") is Dictionary or not r.has("uid"):return ""
		var entry=r.uid+"|"+r.asset.get("id","")
		for key in ["position","rotation_deg","scale"]:
			for value in r.get(key,[]):entry+="|"+str(roundi(value*1000))
		parts.append(entry)
	parts.sort()
	for route in data.city.paths:parts.append(JSON.stringify(route))
	for site in data.city.operations.sites:parts.append(site.kind+JSON.stringify(site.at))
	return "\n".join(parts).sha256_text()

static func upgrade(data):
	var city=data.get("city",{})
	if not city is Dictionary or not city.get("avalon",false) or city.has("layout_revision"):return
	if city.get("paths",[]).size()!=144 or not city.get("operations",{}).has("sites"):return
	if fingerprint(data)!=LEGACY:return
	var folder=OS.get_executable_path().get_base_dir() if not OS.has_feature("editor") else ProjectSettings.globalize_path("res://build")
	var source=folder.path_join("Examples/NewAvalon.world.json")
	if not FileAccess.file_exists(source):return
	var revised=JSON.parse_string(FileAccess.get_file_as_string(source))
	if not revised is Dictionary or revised.get("city",{}).get("layout_revision",0)!=3:return
	var lots={}
	for obj in revised.objects:lots[obj.uid]=obj
	for obj in data.objects:
		if obj.layer in ["structure","nature","road"] and not lots.has(obj.uid):return
	for obj in data.objects:
		if obj.layer not in ["structure","nature","road"]:continue
		var fresh=lots[obj.uid]
		for key in ["position","rotation_deg","scale"]:obj[key]=fresh[key]
		if obj.layer=="road":obj.asset=fresh.asset
	var ids={}
	for obj in data.objects:ids[obj.uid]=true
	for obj in revised.objects:
		if not ids.has(obj.uid) and obj.get("district")=="Fairhaven":data.objects.append(obj)
	for site in city.operations.sites:
		for fresh in revised.city.operations.sites:
			if site.id==fresh.id:site.at=fresh.at
	for key in ["paths","district_centers","layout_revision","grid_junctions"]:city[key]=revised.city[key]

