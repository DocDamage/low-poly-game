extends RefCounted
## Persistent pilot state. Only this module advances the objective cursor.
## The original story state/legacy chapter index and player cash remain untouched.
const PATH = "res://data/meridian/chapter_one.json"
const VERSION = 1
static var catalog: Array = []
static var flat: Array = []

static func missions() -> Array:
	if catalog.is_empty():
		var parsed = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if parsed is Array: catalog = parsed
	return catalog

static func objectives() -> Array:
	if not flat.is_empty():return flat
	var result: Array = []
	for mission in missions():
		for objective in mission.objectives:
			var entry: Dictionary = objective.duplicate(true)
			entry.mission = mission.id
			entry.title = mission.title
			entry.recovery = mission.recovery
			result.append(entry)
	flat=result
	return flat

static func state(story: Dictionary) -> Dictionary:
	var pilot: Dictionary = story.get_or_add("meridian", {})
	pilot.get_or_add("version", VERSION)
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
	return pilot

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
	pilot.work = {"job": job, "baseline": rank(player, job), "orders": 0, "fish": 0}

static func paid(pilot: Dictionary, player: Dictionary) -> bool:
	var job = pilot.work.get("job", "")
	return not job.is_empty() and rank(player, job) > int(pilot.work.get("baseline", 0))

static func record_activity(pilot: Dictionary, kind: String) -> bool:
	if current(pilot).get("id", "") != "M05_O01" or not pilot.get("enabled", false):
		return false
	if kind not in ["order", "fish"]: return false
	var key := "orders" if kind == "order" else "fish"
	pilot.work[key] = int(pilot.work.get(key, 0)) + 1
	return true

static func served(pilot: Dictionary, player: Dictionary) -> bool:
	return int(pilot.work.get("orders", 0)) >= 3 or int(pilot.work.get("fish", 0)) >= 2 or (pilot.work.get("job", "") == "Restaurant" and paid(pilot, player))
