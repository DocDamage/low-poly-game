extends RefCounted
## Estimate common scale errors while preserving naturally large structures.
const STYLES := {
	"Modern": "modern|skyscraper|office|tower|glass|apartment",
	"Traditional": "victorian|cottage|timber|townhouse|suburban|villa|roof house",
	"Industrial": "warehouse|factory|hangar|industrial",
	"Rural": "barn|farm|ranch|windmill|cabin",
	"Historic": "medieval|castle|church|temple|shrine|pagoda|western|saloon",
	"Commercial": "shop|market|store(?!y)|restaurant|diner|cafe"
}
const HUES := ["Red", "Orange", "Yellow", "Green", "Teal", "Blue", "Purple", "Pink"]
const REFERENCE := {
	"sedan|compact car|hatchback": 4.4,
	"pickup truck|delivery van": 5.4,
	"street lamp|streetlight": 5.0,
	"bench": 1.8,
	"mailbox": 1.15,
	"counter": 2.0,
	"chair": 1.0,
	"palm tree": 6.0,
	"suburban house|bungalow|roof house": 12.0,
	"shop building|store building": 10.0,
	"fire hydrant": 0.85,
	"mail box": 1.1,
	"bicycle": 1.75,
	"traffic light": 3.6,
	"parking meter": 1.4,
	"street sign": 2.2,
	"school bus": 10.5,
	"motorcycle": 2.2,
	"tractor": 3.4,
	"picket fence": 2.5,
	"dining table": 1.8,
	"picnic table": 2.1,
	"office desk": 1.5,
	"dumpster": 2.2,
	"bench seat": 1.7,
	"suv|sports car|station wagon|coupe": 4.6,
	"oak tree|birch tree|pine tree": 7.0,
	"house|farmhouse|barn|villa": 12.5,
	"warehouse|factory": 22.0,
	"restaurant|bakery|supermarket": 13.0
}
static var rules := {}
static var styles := {}


static func normalized(e: Dictionary) -> float:
	if rules.is_empty():
		for pattern in REFERENCE:
			rules[pattern] = RegEx.create_from_string(pattern)
	var label := String(e.get("name", "")).to_lower()
	var size := WBUtil.arr_to_vec3(e.get("size", [1, 1, 1]))
	var longest := maxf(0.001, size[size.max_axis_index()])
	if e.get("layer") == "road" or e.get("kind") == "prefab":
		return 1.0
	for pattern in rules:
		if rules[pattern].search(label):
			var ratio := float(REFERENCE[pattern]) / longest
			return ratio if ratio < 0.7 or ratio > 1.4 else 1.0
	return 1.0


static func style(e: Dictionary) -> String:
	if styles.is_empty():
		for key in STYLES:
			styles[key] = RegEx.create_from_string(STYLES[key])
	var desc := (String(e.name) + " " + " ".join(e.get("tags", []))).to_lower()
	for key in styles:
		if styles[key].search(desc):
			return key
	return "Other"


static func thumbnail(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var img := Image.load_from_file(path)
	if not img or img.is_empty():
		return {}
	img.resize(8, 8, Image.INTERPOLATE_BILINEAR)
	var signature := PackedFloat32Array()
	var weights := {}
	for y in 8:
		for x in 8:
			var c := img.get_pixel(x, y)
			signature.append_array(PackedFloat32Array([c.r * c.a, c.g * c.a, c.b * c.a, c.a]))
			if c.a < 0.5:
				continue
			var label: String = HUES[roundi(c.h * 8) % 8]
			if c.v < 0.21:
				label = "Black"
			elif c.s < 0.17:
				label = "White" if c.v > 0.8 else "Gray"
			weights[label] = float(weights.get(label, 0)) + 0.3 + c.s
	var dominant: String = ""
	for key in weights:
		if dominant == "" or weights[key] > weights[dominant]:
			dominant = key
	return {"color": dominant, "vector": signature}


static func distance(a: PackedFloat32Array, b: PackedFloat32Array) -> float:
	var d := 0.0
	for i in a.size():
		d += (a[i] - b[i]) * (a[i] - b[i])
	return d
