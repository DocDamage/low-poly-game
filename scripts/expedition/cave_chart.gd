extends RefCounted
## Survey coordinates are local metres. The drawn cross sections, signed
## route distances, floor contact and save positions all use the same chain.
const ROOMS := {
	"west_gate": ["West Rock", Vector3(-1010, 0, -460), 11., "da985a"],
	"fossil_hall": ["Fossil Hall", Vector3(-804, -15, -340), 18., "f2ba68"],
	"bell_pit": ["Bell Pit", Vector3(-540, -68, -385), 14., "5cdad4"],
	"lantern_bridge": ["Lantern Bridge", Vector3(-338, -47, -192), 17., "f39851"],
	"east_gate": ["East Rock", Vector3(966, -4, -560), 11., "6acfef"],
	"glass_grotto": ["Glass Grotto", Vector3(750, -26, -436), 17., "5ddce3"],
	"salt_steps": ["Salt Steps", Vector3(540, -6, -244), 14., "bfb9f8"],
	"mirror_pool": ["Mirror Pool", Vector3(270, -67, -194), 18., "629bf8"],
	"quarry_gate": ["Old Quarry", Vector3(910, 0, 650), 11., "e19768"],
	"pump_room": ["Pump Room", Vector3(650, -55, 640), 15., "ff9969"],
	"iron_chute": ["Iron Chute", Vector3(440, -75, 420), 15., "d4714f"],
	"deep_station": ["Deep Station", Vector3(260, -41, 220), 19., "fdbf70"],
	"echo_vault": ["Echo Vault", Vector3(0, -94, 0), 23., "7defc6"],
	"black_siphon": ["Black Siphon", Vector3(-155, -93, -520), 13., "47b1b9"],
	"gypsum_eye": ["Gypsum Eye", Vector3(298, -45, -496), 20., "eec0ff"],
	"chalk_falls": ["Chalk Falls", Vector3(-250, -109, 195), 18., "9ac9ff"],
	"signal_cairn": ["Signal Cairn", Vector3(43, -92, 456), 13., "ffcc77"],
	"moth_chamber": ["Moth Chamber", Vector3(-690, -32, 46), 15., "feb885"],
	"brine_lake": ["Brine Lake", Vector3(804, -76, 15), 19., "78dfb0"],
}
const GATES := ["west_gate", "east_gate", "quarry_gate"]
const LINKS := [
	["west_gate", "fossil_hall", "walk"],
	["fossil_hall", "bell_pit", "rope"],
	["bell_pit", "lantern_bridge", "climb"],
	["lantern_bridge", "echo_vault", "rope"],
	["east_gate", "glass_grotto", "walk"],
	["glass_grotto", "salt_steps", "climb"],
	["salt_steps", "mirror_pool", "rope"],
	["mirror_pool", "echo_vault", "walk"],
	["quarry_gate", "pump_room", "rope"],
	["pump_room", "iron_chute", "walk"],
	["iron_chute", "deep_station", "climb"],
	["deep_station", "echo_vault", "rope"],
	["mirror_pool", "deep_station", "gallery"],
	["bell_pit", "black_siphon", "walk"],
	["black_siphon", "gypsum_eye", "rope"],
	["gypsum_eye", "salt_steps", "climb"],
	["lantern_bridge", "chalk_falls", "rope"],
	["chalk_falls", "signal_cairn", "walk"],
	["signal_cairn", "iron_chute", "gallery"],
	["fossil_hall", "moth_chamber", "walk"],
	["moth_chamber", "chalk_falls", "rope"],
	["glass_grotto", "brine_lake", "climb"],
	["brine_lake", "pump_room", "walk"],
]
const MOUTH := 3.35
const SHAFT := 7.
var exits := {}
var paths: Array = []
var distances := {}
var first := {}

static func flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0., v.z)

static func center(id: String) -> Vector3:
	return ROOMS[id][1]

static func radius(id: String) -> float:
	return ROOMS[id][2]

static func tint(id: String) -> Color:
	return Color(ROOMS[id][3])

static func title(id: String) -> String:
	return ROOMS[id][0]

static func direction(id: String, other: String) -> Vector3:
	return flat(center(other) - center(id)).normalized()

func _init():
	for id in ROOMS:
		exits[id] = {}
		distances[id] = {}
		first[id] = {}
		for to in ROOMS:
			distances[id][to] = 0. if to == id else INF
	for row in LINKS:
		var a: String = row[0]
		var b: String = row[1]
		var path := _make(a, b, row[2], paths.size())
		exits[a][b] = paths.size()
		exits[b][a] = paths.size()
		paths.append(path)
		first[a][b] = b
		first[b][a] = a
		distances[a][b] = path.length + radius(a) + radius(b)
		distances[b][a] = distances[a][b]
	for via in ROOMS:
		for a in ROOMS:
			for b in ROOMS:
				var cost: float = distances[a][via] + distances[via][b]
				if cost < distances[a][b]:
					distances[a][b] = cost
					first[a][b] = first[a][via]

func _make(a: String, b: String, kind: String, key: int) -> Dictionary:
	var forward := direction(a, b)
	var start := center(a) + forward * radius(a)
	var finish := center(b) - forward * radius(b)
	var across := forward.cross(Vector3.UP)
	var span := flat(finish - start).length()
	var wall := kind in ["rope", "climb"]
	var mid := span * (.45 + .065 * sin(key * 4.))
	var xs := PackedFloat32Array()
	var lip := -1
	if wall:
		for k in ceili(mid / 4.): xs.append(k * mid / ceili(mid / 4.))
		lip = xs.size()
		xs.append(mid)
		var other := mid + SHAFT
		var count := ceili((span - other) / 4.)
		for k in count + 1: xs.append(lerpf(other, span, float(k) / count))
	else:
		var count := ceili(span / 4.)
		for k in count + 1: xs.append(k * span / count)
	var points := PackedVector3Array()
	var sides := PackedVector3Array()
	var widths := PackedFloat32Array()
	var metres := PackedFloat32Array([0.])
	var bridge := kind == "gallery" or a == "lantern_bridge"
	var bridge_span := Vector2(mid * .34, mid * .77) if bridge else Vector2(-2., -1.)
	for k in xs.size():
		var x := xs[k]
		var t := x / span
		var clear := minf(x, span - x)
		if wall: clear = minf(clear, absf(x - mid - SHAFT * .5) - 5.)
		var blend := smoothstep(2., 43., clear)
		var bend := (sin(x * .039 + key) * 9. + 3. * sin(x * .071 - key)) * blend
		var p := start.lerp(finish, t) + across * bend
		if wall: p.y = start.y if k <= lip else finish.y
		p.y += (1.8 * sin(x * .044 + key) + .65 * sin(x * .09)) * blend
		var width := MOUTH + (1. + 1.6 * sin(x * .042 + key) + .48 * cos(x * .14)) * blend
		if x >= bridge_span.x and x <= bridge_span.y: width = 1.38
		points.append(p)
		widths.append(width)
		if k > 0: metres.append(metres[k - 1] + p.distance_to(points[k - 1]))
	for k in points.size():
		var tang := flat(points[mini(k+1, points.size()-1)] - points[maxi(k-1, 0)]).normalized()
		sides.append(tang.cross(Vector3.UP))
	return {"a":a, "b":b, "kind":kind, "points":points, "sides":sides, "widths":widths,
		"metres":metres, "length":float(metres[-1]), "lip":lip,
		"top_a":start.y > finish.y, "bridge":bridge, "key":key}

static func section(path: Dictionary, along: float) -> int:
	return clampi(path.metres.bsearch(along) - 1, 0, path.points.size()-2)

static func fraction(path: Dictionary, i: int, along: float) -> float:
	return inverse_lerp(path.metres[i], path.metres[i+1], along)

static func width(path: Dictionary, along: float) -> float:
	var i := section(path, along)
	return lerpf(path.widths[i], path.widths[i+1], fraction(path, i, along))

static func at(path: Dictionary, along: float, side: float = 0.) -> Vector3:
	var i := section(path, along)
	var t := fraction(path, i, along)
	var p: Vector3 = path.points[i]
	var q: Vector3 = path.points[i+1]
	if i == path.lip:
		var high := p if path.top_a else q
		var low := q if path.top_a else p
		var s := t if path.top_a else 1. - t
		# Step out over the lip, descend against the wall, walk off the line.
		var x := minf(s * 1.9, .16) + .84 * smoothstep(.89, 1., s)
		var r := high.lerp(low, x)
		r.y = lerpf(high.y, low.y, clampf((s - .085) / .805, 0., 1.))
		return r + path.sides[i] * side
	return (p + path.sides[i] * side).lerp(q + path.sides[i+1] * side, t)
