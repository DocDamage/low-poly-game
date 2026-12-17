extends RefCounted
## Links a managed city to Ironridge Quarry and Titan Dam. Reads the ledger those sites save and never writes to it.
## Power and water raise utility limits, freight pays for part of new construction, and both sites hire residents.

const SITE := "Ironridge and Titan/ledger.json"
const GOODS := {"aggregate": 18, "concrete": 64, "iron": 95, "lime": 40, "sand": 22}
const PER_MW := 2.0                                         # residents supplied by each megawatt
const PER_FLOW := 1.2                                       # residents supplied by each cubic metre a second
const TARIFF := 1.2                                         # monthly price of each regional unit drawn
const SHARE := .5                                           # most of a building bill that materials can cover

static var _at := 0
static var _book := {}


static func file() -> String:
	return OS.get_user_data_dir().get_base_dir().path_join(SITE)


static func present() -> bool:
	return FileAccess.file_exists(file())


## The latest ledger, read again only when the file changes.
static func book() -> Dictionary:
	if not present():
		_at = 0
		_book = {}
		return _book
	var t := FileAccess.get_modified_time(file())
	if t != _at:
		var got = JSON.parse_string(FileAccess.get_file_as_string(file()))
		if got is Dictionary:                               # a half-written file keeps the last good copy
			_book = got
			_at = t
	return _book


static func linked(s: Dictionary) -> bool:
	return s.has("region") and s.region.get("on", false) and not book().is_empty()


## Turning the link on starts counting from today, so old freight is not delivered twice.
static func link(s: Dictionary, on: bool) -> void:
	if not s.has("region"):
		s.region = {"seen": book().get("sent", {}).duplicate(), "stock": {}, "saved": 0}
	s.region.on = on


static func extra(s: Dictionary, service: String) -> float:
	if not linked(s):
		return 0.0
	match service:
		"Power":
			return float(book().get("mw", 0)) * PER_MW
		"Water":
			return minf(float(book().get("flow", 0)), 1000.0) * PER_FLOW
	return 0.0


static func staff(s: Dictionary) -> int:
	return int(book().get("staff", {}).values().reduce(func(a, n): return a + n, 0)) if linked(s) else 0


## What the city pays for units its own stations could not supply.
static func tariff(s: Dictionary, service: String, residents: int, limit: int) -> int:
	var more := extra(s, service)
	return roundi(clampf(residents - (limit - more), 0.0, more) * TARIFF)


## Freight sent since the last month joins the city's building stock. Returns its value.
static func collect(s: Dictionary) -> int:
	if not linked(s):
		return 0
	var sent: Dictionary = book().get("sent", {})
	var worth := 0.0
	for g in sent:
		var before := float(s.region.seen.get(g, 0))
		var tonnes := float(sent[g]) - before if sent[g] >= before else float(sent[g])
		s.region.stock[g] = float(s.region.stock.get(g, 0)) + tonnes
		worth += tonnes * GOODS.get(g, 0)
	s.region.seen = sent.duplicate()
	return roundi(worth)


static func value(s: Dictionary) -> float:
	var v := 0.0
	for g in s.get("region", {}).get("stock", {}):
		v += float(s.region.stock[g]) * GOODS.get(g, 0)
	return v


## Spends materials on this month's building and returns how much of the bill they cover.
static func cover(s: Dictionary, bill: int) -> int:
	var have := value(s)
	if not linked(s) or bill <= 0 or have <= 0:
		return 0
	var used := minf(have, bill * SHARE)
	for g in s.region.stock:
		s.region.stock[g] = float(s.region.stock[g]) * (1.0 - used / have)
	s.region.saved = int(s.region.get("saved", 0)) + roundi(used)
	return roundi(used)


static func report(s: Dictionary) -> String:
	if not linked(s):
		return ""
	return "Titan Dam   %d MW   •   %d units\nIronridge   $%d of materials   •   $%d saved\n" % [roundi(book().get("mw", 0)), roundi(extra(s, "Power")), roundi(value(s)), int(s.region.get("saved", 0))]
