extends RefCounted
## Money, stock and supply shared by both sites. The city builder reads the same file, so work here reaches New Avalon.

signal changed
const GOODS := {"aggregate": 18, "concrete": 64, "iron": 95, "lime": 40, "sand": 22}
const UPGRADES := {
	"fleet": ["Second ore fleet", 4200, "quarry", "Automatic trucks bring twice as much ore."], "crusher": ["Cone crusher liners", 3600, "quarry", "The plant works half as fast again."],
	"sorting": ["Optical sorter", 5200, "quarry", "A tenth more of every product."], "track": ["Passing loop", 6100, "quarry", "Scheduled trains leave twice as often."],
	"runner": ["New turbine runners", 7400, "dam", "Six percent more power from the same water."], "breaker": ["Digital breakers", 3900, "dam", "Outages happen half as often."],
	"filter": ["Treatment works", 5600, "dam", "Water sells for a third more."], "lookout": ["Glass lookout", 2800, "dam", "Visitors bring more money."]}
var path := "user://ledger.json"
var d := {"money": 2500.0, "stock": {"aggregate": 40.0, "concrete": 12.0, "iron": 8.0, "lime": 10.0, "sand": 20.0}, "sent": {}, "mwh": 0.0, "water_ml": 0.0, "mw": 0.0, "flow": 0.0, "served": 1.0, "jobs": 0, "staff": {"quarry": 24, "dam": 18}, "wages": 0.0, "owned": [], "finds": [], "done": [], "best": {}, "log": [], "serial": 0}
var dirty := 0.0


func _init(file := "user://ledger.json") -> void:
	path = file
	if FileAccess.file_exists(path):
		var got = JSON.parse_string(FileAccess.get_file_as_string(path))
		if got is Dictionary:
			for k in got:
				d[k] = got[k]


func save() -> void:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(d))


func pay(amount: float, why: String) -> void:
	d.money += amount
	d.log.push_front("%s  %+d" % [why, roundi(amount)])
	d.log = d.log.slice(0, 12)
	changed.emit()


func spend(amount: float, why: String) -> bool:
	if d.money < amount:
		return false
	pay(-amount, why)
	return true


func add(good: String, tonnes: float) -> void:
	d.stock[good] = d.stock.get(good, 0.0) + tonnes


func take(good: String, tonnes: float) -> float:
	var t := minf(tonnes, d.stock.get(good, 0.0))
	d.stock[good] -= t
	return t


## Goods leave for New Avalon. The city builder counts what is new in `sent`.
func ship(load: Dictionary, why: String) -> float:
	var worth := 0.0
	for g in load:
		d.sent[g] = d.sent.get(g, 0.0) + load[g]
		worth += load[g] * GOODS[g]
	d.serial += 1
	pay(worth, why)
	save()
	return worth


func supply(mw: float, flow: float, demand: float, hours: float) -> void:
	d.mw = mw
	d.flow = flow
	d.served = clampf(mw / maxf(demand, 1.0), 0.0, 1.0)
	d.mwh += minf(mw, demand) * hours
	d.water_ml += flow * hours * 3.6


func own(k: String) -> bool:
	return k in d.owned


func buy(k: String) -> bool:
	if own(k) or not spend(UPGRADES[k][1], UPGRADES[k][0]):
		return false
	d.owned.append(k)
	save()
	return true


func finish(id: String, reward: float, why: String) -> void:
	d.jobs += 1
	if id not in d.done:
		d.done.append(id)
	pay(reward, why)
	save()


## How far the city has grown on what both sites send it: 0 to 100.
func growth() -> float:
	var t := 0.0
	for g in d.sent:
		t += d.sent[g] * GOODS[g]
	return minf(100.0, sqrt(t) * .28 + sqrt(d.mwh) * .35 + sqrt(d.water_ml) * .05)
