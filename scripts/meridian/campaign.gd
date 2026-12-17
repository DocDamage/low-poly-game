extends RefCounted
## Persistent pilot state. Only this module advances the objective cursor.
## The original story state/legacy chapter index and player cash remain untouched.
const PATHS = ["res://data/meridian/chapter_one.json", "res://data/meridian/chapter_two.json", "res://data/meridian/chapter_three.json", "res://data/meridian/chapter_four.json", "res://data/meridian/chapter_five.json", "res://data/meridian/chapter_six.json", "res://data/meridian/chapter_seven.json", "res://data/meridian/chapter_eight.json"]
const VERSION = 3
const Endings=preload("res://scripts/meridian/endings.gd")
static var catalog: Array = []
static var flat: Array = []

static func missions() -> Array:
	if catalog.is_empty():
		for path in PATHS:
			var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
			if parsed is Array: catalog.append_array(parsed)
	return catalog

static func objectives() -> Array:
	if not flat.is_empty():return flat
	var result: Array = []
	for mission in missions():
		for objective in mission.objectives:
			var entry: Dictionary = objective.duplicate(true)
			entry.mission = mission.id
			entry.chapter = int(mission.chapter)
			entry.title = mission.title
			entry.recovery = mission.recovery
			result.append(entry)
	flat=result
	return flat

static func state(story: Dictionary) -> Dictionary:
	var pilot: Dictionary = story.get_or_add("meridian", {})
	pilot["version"] = maxi(int(pilot.get("version", 1)), VERSION)
	pilot.get_or_add("routes", {})
	pilot.get_or_add("privacy", {})
	pilot.get_or_add("provenance", {})
	pilot.get_or_add("enabled", false)
	pilot.get_or_add("cursor", 0)
	pilot.get_or_add("completed", [])
	pilot.get_or_add("choices", {})
	pilot.get_or_add("evidence", {})
	pilot.get_or_add("bonds", {})
	pilot.get_or_add("visits", {})
	pilot.get_or_add("inspection", 0)
	pilot.get_or_add("work", {})
	pilot.get_or_add("affiliation", "")
	pilot.get_or_add("journal", [])
	pilot.get_or_add("era",0)
	Endings.state(pilot)
	if "M05_O03" in pilot.completed and not pilot.routes.has("R1") and pilot.affiliation!="":pilot.routes.R1=pilot.affiliation
	return pilot

static func adopt(story: Dictionary) -> bool:
	if story.get("story_revision","")=="meridian":
		state(story).enabled=true
		return true
	var existing: Dictionary=story.get("meridian",{})
	var active_progress: bool=existing.get("enabled",false) or int(existing.get("cursor",0))>0
	var unstarted: bool=int(story.get("chapter",0))==0 and int(story.get("index",0))==0 and int(story.get("era",0))==0 and not story.get("end",false)
	if not active_progress and not unstarted:return false
	story.story_revision="meridian"
	state(story).enabled=true
	for anchor in story.get("mysteries",[]):
		if anchor in Endings.ANCHORS and anchor not in state(story).finale.anchors:state(story).finale.anchors.append(anchor)
	return true

static func current(pilot: Dictionary) -> Dictionary:
	var list := objectives()
	var cursor := int(pilot.get("cursor", 0))
	if cursor < 0 or cursor >= list.size(): return {}
	return list[cursor]

static func complete(pilot: Dictionary, expected: String, choice: String, proofs: Array, who: String, bond_delta: int, minute: int) -> bool:
	var objective := current(pilot)
	if not pilot.get("enabled", false) or objective.is_empty() or objective.id != expected:
		return false
	if expected in pilot.completed: return false
	pilot.completed.append(expected)
	pilot.choices[expected] = choice
	for proof in proofs:
		if not pilot.evidence.has(proof):
			pilot.evidence[proof] = {"objective": expected, "minute": minute}
	if not who.is_empty():
		pilot.bonds[who] = clampi(int(pilot.bonds.get(who, 0)) + bond_delta, -4, 10)
	pilot.journal.append({"objective": expected, "title": objective.title, "choice": choice, "minute": minute, "evidence": proofs.duplicate()})
	pilot.cursor = int(pilot.cursor) + 1
	return true

static func rank(player: Dictionary, job: String) -> int:
	return int(player.get("rank_by_job", {}).get(job, 0))

static func start_work(pilot: Dictionary, player: Dictionary, job: String) -> void:
	pilot.work = {"job": job, "baseline": rank(player, job), "orders": 0, "fish": 0, "freight": false, "ride": false}

static func paid(pilot: Dictionary, player: Dictionary) -> bool:
	var job = pilot.work.get("job", "")
	return not job.is_empty() and rank(player, job) > int(pilot.work.get("baseline", 0))

static func record_activity(pilot: Dictionary, kind: String) -> bool:
	if not pilot.get("enabled", false):
		return false
	var id: String = current(pilot).get("id", "")
	if kind == "freight" and id in ["M06_O01","M07_O01"]:
		pilot.work.freight = not pilot.work.is_empty()
		return true
	if kind == "ride" and id == "M13_O01":
		pilot.work.ride = not pilot.work.is_empty()
		return true
	if id != "M05_O01" or kind not in ["order", "fish"]: return false
	var key := "orders" if kind == "order" else "fish"
	pilot.work[key] = int(pilot.work.get(key, 0)) + 1
	return true

static func served(pilot: Dictionary, player: Dictionary) -> bool:
	return int(pilot.work.get("orders", 0)) >= 3 or int(pilot.work.get("fish", 0)) >= 2 or (pilot.work.get("job", "") == "Restaurant" and paid(pilot, player))
