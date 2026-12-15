class_name ImportRules
extends RefCounted
## Loads data/import_rules.json (or a user copy in the library) and answers:
## which pack/mode applies to a source file, what to exclude, and which category fits.

const DEFAULT_PATH := "res://data/import_rules.json"

var data: Dictionary = {}
var exclude_name_re: Array[RegEx] = []
var exclude_coll_re: Array[RegEx] = []
var prefab_coll_re: Array[RegEx] = []
var nondescript_re: RegEx
var keyword_map: Dictionary = {}   # token -> category
var weak_tokens: Dictionary = {}
var priority: Array = []
var category_order: Array = []


static func load_rules(library_dir: String) -> ImportRules:
	var r := ImportRules.new()
	var user_path := library_dir.path_join("import_rules.json")
	var d: Variant = null
	if library_dir != "" and FileAccess.file_exists(user_path):
		d = WBUtil.read_json(user_path)
	if not (d is Dictionary):
		d = JSON.parse_string(FileAccess.get_file_as_string(DEFAULT_PATH))
	r._setup(d if d is Dictionary else {})
	return r


func _setup(d: Dictionary) -> void:
	data = d
	exclude_name_re = _compile(d.get("exclude_name_regex", []))
	exclude_coll_re = _compile(d.get("exclude_collection_regex", []))
	prefab_coll_re = _compile(d.get("prefab_collection_regex", []))
	nondescript_re = RegEx.create_from_string(String(d.get("nondescript_name_regex", "^$")))
	priority = d.get("category_priority", [])
	category_order = d.get("category_order", [])
	for t in d.get("weak_tokens", []):
		weak_tokens[String(t)] = true
	var kw: Dictionary = d.get("keywords", {})
	# Lower-priority categories are written first so higher priority wins on clashes.
	var cats: Array = kw.keys()
	cats.sort_custom(func(a, b): return priority.find(a) > priority.find(b))
	for cat in cats:
		for word in kw[cat]:
			keyword_map[String(word)] = cat


func _compile(list: Array) -> Array[RegEx]:
	var out: Array[RegEx] = []
	for p in list:
		var re := RegEx.create_from_string(String(p))
		if re.is_valid():
			out.append(re)
	return out


static func glob_match(rel_path: String, pattern: String) -> bool:
	var p := rel_path.to_lower()
	for alt in pattern.split("|"):
		if p.match(alt.strip_edges().to_lower()):
			return true
	return false


## Top-level keys that do not change what extraction produces: notes, the drawer's
## starter set and category order, and the per-source list (each source's merged
## rule is hashed on its own instead).
const NON_EXTRACTION_KEYS := ["comment", "starter", "category_order", "sources"]

## Fingerprint of the rules that shape one source's extraction: the shared rules plus
## that source's merged rule. The indexer re-extracts a source when this changes, so a
## rule for one pack, or a drawer setting, leaves every other source as it is.
func extraction_md5(rel_path: String) -> String:
	var shared := {}
	for k in data:
		if not NON_EXTRACTION_KEYS.has(k):
			shared[k] = data[k]
	return JSON.stringify([shared, source_rule(rel_path)], "", true).md5_text()


## Merged rule for a source path (first match wins for each key).
func source_rule(rel_path: String) -> Dictionary:
	var rule := {"mode": "auto"}
	for s in data.get("sources", []):
		if glob_match(rel_path, String(s.get("match", ""))):
			for k in s:
				if k != "match" and not rule.has(k):
					rule[k] = s[k]
			if rule["mode"] == "auto" and s.has("mode"):
				rule["mode"] = s["mode"]
	if not rule.has("pack"):
		rule["pack"] = default_pack_name(rel_path)
	return rule


static func default_pack_name(rel_path: String) -> String:
	var parts := rel_path.split("/")
	if parts.size() > 1:
		return WBUtil.humanize(parts[0])
	return WBUtil.humanize(rel_path.get_file().get_basename())


func is_excluded_name(n: String) -> bool:
	for re in exclude_name_re:
		if re.search(n):
			return true
	return false


func is_excluded_collection(n: String) -> bool:
	for re in exclude_coll_re:
		if re.search(n):
			return true
	return false


func is_prefab_collection(n: String) -> bool:
	for re in prefab_coll_re:
		if re.search(n):
			return true
	return false


func is_nondescript(n: String) -> bool:
	return nondescript_re.search(n) != null


static func tokens(text: String) -> PackedStringArray:
	var out := PackedStringArray()
	var cur := ""
	var prev_lower := false
	for ch in text:
		var is_alpha := ch.to_lower() != ch.to_upper()
		var is_digit := ch >= "0" and ch <= "9"
		if is_alpha:
			var upper := ch == ch.to_upper()
			if upper and prev_lower and cur != "":
				out.append(cur.to_lower())
				cur = ""
			cur += ch
			prev_lower = not upper
		else:
			if cur != "":
				out.append(cur.to_lower())
			cur = ""
			prev_lower = false
			if is_digit:
				continue
	if cur != "":
		out.append(cur.to_lower())
	# Also keep the whole lowercase word runs ("TireStack" -> "tirestack")
	for w in text.to_lower().split("_", false):
		var clean := ""
		for ch in w:
			if ch.to_lower() != ch.to_upper():
				clean += ch
		if clean.length() > 2 and not out.has(clean):
			out.append(clean)
	return out


## Returns {category, confidence, tags}. evidence: ordered list of strings, strongest first
## (object name, container names, collection names).
func categorize(evidence: Array, rule: Dictionary, size: Vector3, kind: String) -> Dictionary:
	var tags := PackedStringArray()
	if kind == "prefab":
		return {"category": "Prefabs", "confidence": "high", "tags": ["prefab"]}
	var found := ""
	var weak := false
	for text in evidence:
		var best := ""
		for t in tokens(String(text)):
			if keyword_map.has(t):
				var c: String = keyword_map[t]
				if best == "" or priority.find(c) < priority.find(best):
					best = c
			elif weak_tokens.has(t):
				weak = true
		if best != "":
			found = best
			break
	var flat := size.y < 0.35 and minf(size.x, size.z) >= 1.5
	if flat:
		tags.append("flat-tile")
	var maxd := maxf(size.x, maxf(size.y, size.z))
	if maxd < 0.5:
		tags.append("small")
	elif maxd > 8.0:
		tags.append("large")
	# A pack's own category (rule "category") wins over words in the names: the fish of
	# an animal pack are animals, though "fish" alone reads as food.
	if rule.has("category"):
		return {"category": String(rule["category"]), "confidence": "high", "tags": tags}
	if found != "":
		return {"category": found, "confidence": "high", "tags": tags}
	# Nothing in the name: a flat piece at least 1.5 m wide is almost always a
	# ground/road tile, floor plate or marking (checked against the real packs).
	var flat_cat := String(rule.get("flat_tile_category", data.get("flat_tile_category", "")))
	if flat and flat_cat != "":
		return {"category": flat_cat, "confidence": "medium", "tags": tags}
	if rule.has("default_category"):
		return {"category": rule["default_category"], "confidence": "medium", "tags": tags}
	if weak and not flat:
		return {"category": "Props", "confidence": "medium", "tags": tags}
	return {"category": "Uncategorized", "confidence": "low", "tags": tags}


## The rule's "rename" list, [[regex, replacement], ...] in order, applied to an asset's
## name ("Fish Trout" -> "Trout"); the result starts with a capital letter.
static func rename(name: String, rule: Dictionary) -> String:
	if not rule.has("rename"):
		return name
	var out := name
	for pair in rule.get("rename", []):
		if pair is Array and pair.size() == 2:
			var re := RegEx.create_from_string(String(pair[0]))
			if re.is_valid():
				out = re.sub(out, String(pair[1]), true)
	out = out.strip_edges()
	if out == "":
		return name
	return out.left(1).to_upper() + out.substr(1)


static func default_layer(category: String) -> String:
	match category:
		"Terrain": return "terrain"
		"Roads": return "road"
		"Buildings": return "structure"
		"Vehicles": return "vehicle"
		"Nature": return "nature"
		"Furniture": return "furniture"
		"Prefabs": return "prefab"
		_: return "prop"


const LAYERS := ["terrain", "road", "structure", "vehicle", "nature", "furniture", "prop", "prefab"]
