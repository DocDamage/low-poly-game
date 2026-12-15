class_name RoadKits
extends RefCounted
## Road kits (data/road_kits.json, or a copy in the library folder) and the
## autotiling rules the Road tool uses: a road cell's piece and rotation follow from
## which of its four neighbours are road cells of the same kit, and a bend whose arms
## are long enough can instead become one wide curve piece covering a block of cells.
##
## Sides are bits: N = -Z, E = +X, S = +Z, W = -X. A piece's "open" sides are the
## ones it connects to unrotated; turning it +90° about Y (the rotation_deg the
## world stores) carries N to W, E to N, S to E and W to S.
##
## A piece is one asset, or several "parts" (a highway tile made of lane strips),
## each with an offset from the cell centre in metres ("at": [x, z]) and a turn.
##
## A curve of size n covers an n × n block: an L of road cells (the corner cell and
## n - 1 cells along each arm) plus the cells inside the bend, which must stay free
## of road. Its "open" sides are the directions its arms run from the corner cell.

const DEFAULT_PATH := "res://data/road_kits.json"
const N := 1
const E := 2
const S := 4
const W := 8
const SIDES := [N, E, S, W]
const STEP := {N: Vector2i(0, -1), E: Vector2i(1, 0), S: Vector2i(0, 1), W: Vector2i(-1, 0)}
const KINDS := ["straight", "corner", "t", "cross", "end", "single", "approach"]
## Cells whose piece may change when one cell changes: the approach piece looks two
## cells away (is my neighbour a junction?).
const REACH := 2


static func load_kits(library_dir: String) -> Array:
	var d: Variant = null
	var user_path := library_dir.path_join("road_kits.json") if library_dir != "" else ""
	if user_path != "" and FileAccess.file_exists(user_path):
		d = WBUtil.read_json(user_path)
	if not (d is Dictionary):
		d = JSON.parse_string(FileAccess.get_file_as_string(DEFAULT_PATH))
	var out := []
	if d is Dictionary:
		for k in d.get("kits", []):
			if k is Dictionary and String(k.get("id", "")) != "":
				out.append(_prepare(k))
	return out


## Normalises a kit and notes what is wrong with its definition ("problem").
## Whether its assets are in the catalog is the Road tool's check (RoadTool.problem).
static func _prepare(k: Dictionary) -> Dictionary:
	var kit := k.duplicate(true)
	kit["tile"] = float(kit.get("tile", 0.0))
	kit["name"] = String(kit.get("name", kit["id"]))
	var problems := []
	if kit["tile"] <= 0.0:
		problems.append("no tile size")
	var pieces: Dictionary = kit.get("pieces", {})
	kit["pieces"] = pieces
	if not pieces.has("straight"):
		problems.append("no straight piece")
	for kind in pieces:
		var p: Dictionary = pieces[kind]
		if not _prepare_parts(p):
			problems.append("%s piece: no asset" % kind)
		p["mask"] = mask_of(String(p.get("open", "")))
		if p.has("zebra"):
			p["zebra_mask"] = mask_of(String(p["zebra"]))
		var expect := "straight" if kind in ["single", "approach"] else String(kind)
		if not KINDS.has(kind):
			problems.append("unknown piece \"%s\"" % kind)
		elif kind_of(p["mask"]) != expect:
			problems.append("%s piece: open sides \"%s\" are not a %s" % [kind, p.get("open", ""), expect])
		if kind == "approach" and (not p.has("zebra_mask") or not (p["mask"] & int(p["zebra_mask"])) or bit_count(p["zebra_mask"]) != 1):
			problems.append("approach piece: \"zebra\" must be one of its open sides")
	var curves := []
	for c in kit.get("curves", []):
		if not (c is Dictionary):
			continue
		var cv: Dictionary = c.duplicate(true)
		cv["size"] = int(cv.get("size", 0))
		cv["mask"] = mask_of(String(cv.get("open", "")))
		cv["name"] = String(cv.get("name", "%d-tile curves" % cv["size"]))
		if not _prepare_parts(cv):
			problems.append("curve: no asset")
		elif cv["size"] < 2:
			problems.append("curve size must be 2 or more")
		elif kind_of(cv["mask"]) != "corner":
			problems.append("curve: open sides \"%s\" are not a corner" % cv.get("open", ""))
		else:
			curves.append(cv)
	kit["curves"] = curves
	var decor: Dictionary = kit["decor"] if kit.get("decor") is Dictionary else {}
	var items := []
	for it in decor.get("items", []):
		if it is Dictionary and String(it.get("asset", "")) != "":
			var at: Array = it.get("at", [0, 0])
			items.append({"asset": String(it["asset"]), "every": maxi(1, int(it.get("every", 1))),
				"phase": int(it.get("phase", 0)), "side": String(it.get("side", "both")),
				"at": Vector2(float(at[0]), float(at[1])) if at.size() >= 2 else Vector2.ZERO,
				"rot": float(it.get("rot", 0.0)), "y": float(it.get("y", 0.0))})
	kit["decor"] = {"name": String(decor.get("name", "Decoration")), "items": items}
	var bend := int(kit.get("default_bend", 1))
	kit["default_bend"] = bend if bend == 1 or not curve_shape(kit, bend).is_empty() else 1
	kit["problem"] = ", ".join(problems)
	return kit


## Gives a piece or curve its "parts" list (one part when it names a single asset).
static func _prepare_parts(p: Dictionary) -> bool:
	var parts := []
	if p.get("parts") is Array:
		for q in p["parts"]:
			if q is Dictionary and String(q.get("asset", "")) != "":
				var at: Array = q.get("at", [0, 0])
				parts.append({"asset": String(q["asset"]), "rot": float(q.get("rot", 0.0)),
					"at": Vector2(float(at[0]), float(at[1])) if at.size() >= 2 else Vector2.ZERO})
	elif String(p.get("asset", "")) != "":
		parts.append({"asset": String(p["asset"]), "at": Vector2.ZERO, "rot": 0.0})
	p["parts"] = parts
	p["asset"] = parts[0]["asset"] if not parts.is_empty() else ""
	return not parts.is_empty()


## Every asset id a kit uses: {"pieces": [...], "curves": {size: [...]}, "decor": [...]}.
static func asset_ids(kit: Dictionary) -> Dictionary:
	var pieces := []
	for kind in kit["pieces"]:
		for p in kit["pieces"][kind]["parts"]:
			if not pieces.has(p["asset"]):
				pieces.append(p["asset"])
	var curves := {}
	for cv in kit["curves"]:
		curves[cv["size"]] = cv["parts"].map(func(p): return p["asset"])
	var decor := []
	for it in kit["decor"]["items"]:
		if not decor.has(it["asset"]):
			decor.append(it["asset"])
	return {"pieces": pieces, "curves": curves, "decor": decor}


# --- sides and pieces -------------------------------------------------------------

static func mask_of(sides: String) -> int:
	var m := 0
	for ch in sides.to_upper():
		match ch:
			"N": m |= N
			"E": m |= E
			"S": m |= S
			"W": m |= W
	return m


static func bit_count(m: int) -> int:
	return (m & 1) + (m >> 1 & 1) + (m >> 2 & 1) + (m >> 3 & 1)


## The sides a piece connects to after `quarter_turns` turns of +90° about Y.
static func rotate_mask(m: int, quarter_turns: int) -> int:
	for _i in posmod(quarter_turns, 4):
		m = ((m >> 1) | ((m & N) << 3)) & 15
	return m


## Quarter turns that carry `native` onto `want` (-1 when none does).
static func turns_to(native: int, want: int) -> int:
	for q in 4:
		if rotate_mask(native, q) == want:
			return q
	return -1


## The sides in a mask, in N, E, S, W order.
static func sides_of(m: int) -> Array:
	return SIDES.filter(func(s): return m & s)


## A vector in the XZ plane (x, z) after `q` turns of +90° about Y.
static func turn(v: Vector2, q: int) -> Vector2:
	for _i in posmod(q, 4):
		v = Vector2(v.y, -v.x)
	return v


static func kind_of(m: int) -> String:
	match bit_count(m):
		0: return "single"
		1: return "end"
		2: return "straight" if m == (N | S) or m == (E | W) else "corner"
		3: return "t"
	return "cross"


static func neighbour_mask(cell: Vector2i, roads: Dictionary) -> int:
	var m := 0
	for side in SIDES:
		if roads.has(cell + STEP[side]):
			m |= side
	return m


## Piece for a road cell: {"kind", "asset", "parts", "rot"} (rot in degrees), or
## {"kind", "missing": true} when the kit has no piece of that kind (a junction in a
## kit without junction pieces). An end or a lone cell without its own piece uses
## the straight. `roads` holds every road cell of this kit (keys; values ignored).
static func choose(kit: Dictionary, cell: Vector2i, roads: Dictionary) -> Dictionary:
	var pieces: Dictionary = kit["pieces"]
	var m := neighbour_mask(cell, roads)
	var kind := kind_of(m)
	# A straight next to a junction gets the crosswalk piece, crosswalk toward it.
	if kind == "straight" and pieces.has("approach"):
		var a: Dictionary = pieces["approach"]
		for side in SIDES:
			if m & side and kind_of(neighbour_mask(cell + STEP[side], roads)) in ["t", "cross"]:
				for q in 4:
					if rotate_mask(a["mask"], q) == m and rotate_mask(int(a["zebra_mask"]), q) == side:
						return _piece("approach", a, q)
	if kind == "single":
		return _piece("single", pieces.get("single", pieces["straight"]), 0)
	if not pieces.has(kind):
		if kind == "end":
			var st: Dictionary = pieces["straight"]
			for q in 4:
				if rotate_mask(st["mask"], q) & m == m:
					return _piece("end", st, q)
		return {"kind": kind, "missing": true, "asset": "", "parts": [], "rot": 0.0}
	var piece: Dictionary = pieces[kind]
	return _piece(kind, piece, maxi(0, turns_to(piece["mask"], m)))


static func _piece(kind: String, p: Dictionary, q: int) -> Dictionary:
	return {"kind": kind, "asset": p["asset"], "parts": p["parts"], "rot": q * 90.0}


# --- curves ---------------------------------------------------------------------------

## The kit's curve of this size ({} when it has none).
static func curve_shape(kit: Dictionary, size: int) -> Dictionary:
	for cv in kit.get("curves", []):
		if int(cv["size"]) == size:
			return cv
	return {}


## Cells of a curve of size n whose corner cell is `corner`, arms toward the sides
## in `m`: {"l": [corner, arm cells...], "inner": [cells inside the bend], "block": Rect2i}.
static func curve_cells(corner: Vector2i, m: int, n: int) -> Dictionary:
	var d := sides_of(m)
	var a: Vector2i = STEP[d[0]]
	var b: Vector2i = STEP[d[1]]
	var l := [corner]
	for k in range(1, n):
		l.append(corner + a * k)
	for k in range(1, n):
		l.append(corner + b * k)
	var inner := []
	for i in range(1, n):
		for j in range(1, n):
			inner.append(corner + a * i + b * j)
	var far := corner + (a + b) * (n - 1)
	return {"l": l, "inner": inner, "block": Rect2i(Vector2i(mini(corner.x, far.x), mini(corner.y, far.y)), Vector2i(n, n))}


## Whether the road around a corner cell leaves room for a curve of size n: the
## corner turns exactly that way, each arm runs straight for n - 1 cells with no
## side road (its last cell may carry on or end), and nothing is inside the bend.
static func curve_fits(corner: Vector2i, m: int, n: int, roads: Dictionary) -> bool:
	if kind_of(m) != "corner" or neighbour_mask(corner, roads) != m:
		return false
	for side in sides_of(m):
		var axis: int = side | rotate_mask(side, 2)
		for k in range(1, n):
			var c: Vector2i = corner + STEP[side] * k
			if not roads.has(c):
				return false
			var cm := neighbour_mask(c, roads)
			if (k < n - 1 and cm != axis) or (cm & ~axis) != 0:
				return false
	for c in curve_cells(corner, m, n)["inner"]:
		if roads.has(c):
			return false
	return true


## Which bends are curve pieces. `keep`: curves already in the world
## ([{corner, mask, n, ...}]), kept while they still fit. `size`: the curve size for
## new bends (1 = none). A new curve is only made at a bend that a cell of `fresh`
## (cells this drag adds) belongs to, so far-off tight corners stay as they are, and
## two new curves that would overlap are both left as tight corners. Returns the kept
## curves (with their extra keys) and then the new ones ({corner, mask, n}).
static func plan_curves(kit: Dictionary, roads: Dictionary, keep: Array, size: int, fresh: Dictionary) -> Array:
	var out := []
	var taken: Array = []
	for cv in keep:
		if roads.has(cv["corner"]) and curve_fits(cv["corner"], cv["mask"], cv["n"], roads):
			out.append(cv)
			taken.append(curve_cells(cv["corner"], cv["mask"], cv["n"])["block"])
	if size < 2 or curve_shape(kit, size).is_empty():
		return out
	var seen := {}
	var cands := []
	for f in fresh:
		for side in SIDES:
			for k in size:
				var c: Vector2i = f + STEP[side] * k
				if seen.has(c) or not roads.has(c):
					continue
				seen[c] = true
				var m := neighbour_mask(c, roads)
				if kind_of(m) != "corner" or not curve_fits(c, m, size, roads):
					continue
				var cc := curve_cells(c, m, size)
				if not cc["l"].any(func(x): return fresh.has(x)):
					continue
				var block: Rect2i = cc["block"]
				if not taken.any(func(t): return (t as Rect2i).intersects(block)):
					cands.append({"corner": c, "mask": m, "n": size, "block": block})
	for i in cands.size():
		var clash := false
		for j in cands.size():
			if i != j and (cands[i]["block"] as Rect2i).intersects(cands[j]["block"]):
				clash = true
				break
		if not clash:
			out.append({"corner": cands[i]["corner"], "mask": cands[i]["mask"], "n": size})
	return out


## Rotation (degrees) of a kit curve piece for a bend with arms toward `m`.
static func curve_rot(shape: Dictionary, m: int) -> float:
	return maxi(0, turns_to(shape["mask"], m)) * 90.0


## Centre (world XZ) of a curve's block.
static func curve_center(corner: Vector2i, m: int, n: int, tile: float, origin: Vector2) -> Vector2:
	var b: Rect2i = curve_cells(corner, m, n)["block"]
	return origin + (Vector2(b.position) + Vector2(n, n) * 0.5) * tile


## The bend a curve piece placed with this centre and turn covers ({} when it does
## not sit on the kit's cells): {corner, mask, n}.
static func curve_at(shape: Dictionary, center: Vector2, rot_deg: float, tile: float, origin: Vector2) -> Dictionary:
	var n := int(shape["size"])
	var m := rotate_mask(int(shape["mask"]), roundi(rot_deg / 90.0))
	var f := (center - origin) / tile - Vector2(n, n) * 0.5
	var bmin := Vector2i(roundi(f.x), roundi(f.y))
	if (Vector2(bmin) - f).length() * tile > 0.25:
		return {}
	var corner := Vector2i(bmin.x if m & E else bmin.x + n - 1, bmin.y if m & S else bmin.y + n - 1)
	return {"corner": corner, "mask": m, "n": n}


# --- street decoration ------------------------------------------------------------------

## Decoration for a straight cell whose piece is turned `rot_deg`: [{asset, at
## (metres from the cell centre, world XZ), rot, y}]. Items are given for a road
## running north-south, on the east side ("a"); side "b" is the same turned 180°
## about the cell centre. "every" and "phase" count cells along the road.
static func decor_for(kit: Dictionary, cell: Vector2i, rot_deg: float) -> Array:
	var out := []
	var q := posmod(roundi(rot_deg / 90.0), 4)
	var along := cell.y if q % 2 == 0 else cell.x
	for it in kit.get("decor", {}).get("items", []):
		if posmod(along - int(it["phase"]), int(it["every"])) != 0:
			continue
		for side in (["a", "b"] if it["side"] == "both" else [it["side"]]):
			var extra := 2 if side == "b" else 0
			out.append({"asset": it["asset"], "at": turn(it["at"], q + extra),
				"rot": fposmod(float(it["rot"]) + (q + extra) * 90.0, 360.0), "y": float(it["y"])})
	return out


# --- the cell lattice -----------------------------------------------------------------
# A kit's cells are tile-sized squares counted from the world's grid origin, so tiles
# line up with the grid lines whenever the grid spacing divides the tile size.

static func cell_of(p: Vector3, tile: float, origin: Vector2) -> Vector2i:
	return Vector2i(floori((p.x - origin.x) / tile), floori((p.z - origin.y) / tile))


static func cell_center(c: Vector2i, tile: float, origin: Vector2) -> Vector2:
	return origin + (Vector2(c) + Vector2(0.5, 0.5)) * tile


## Cells from a to b: an L (along the longer axis first, then the other), or the
## whole rectangle when `area` is set (the Road tool's Shift+drag).
static func stroke_cells(a: Vector2i, b: Vector2i, area: bool) -> Array:
	var out := []
	if area:
		for z in range(mini(a.y, b.y), maxi(a.y, b.y) + 1):
			for x in range(mini(a.x, b.x), maxi(a.x, b.x) + 1):
				out.append(Vector2i(x, z))
		return out
	var corner := Vector2i(b.x, a.y) if absi(b.x - a.x) >= absi(b.y - a.y) else Vector2i(a.x, b.y)
	for c in _line(a, corner) + _line(corner, b):
		if not out.has(c):
			out.append(c)
	return out


static func _line(a: Vector2i, b: Vector2i) -> Array:
	var out := [a]
	var d := Vector2i(signi(b.x - a.x), signi(b.y - a.y))
	var c := a
	while c != b:
		c += d
		out.append(c)
	return out


## Extends a traced drag path (cells in order) to the cell under the cursor. A gap
## left by a fast mouse move is filled with an L: the longer axis first, or on a tie
## the axis the path was already heading along. Stepping back onto the previous cell
## takes the last cell off, so retracing a drag shortens the road. Crossing an earlier
## part of the path is kept: that is a junction.
static func extend_path(path: Array, to: Vector2i) -> void:
	if path.is_empty():
		path.append(to)
		return
	var from: Vector2i = path.back()
	if from == to:
		return
	var d := to - from
	var x_first := absi(d.x) > absi(d.y)
	if absi(d.x) == absi(d.y):
		x_first = path.size() < 2 or (path[-1] as Vector2i).x != (path[-2] as Vector2i).x
	var corner := Vector2i(to.x, from.y) if x_first else Vector2i(from.x, to.y)
	for c in _line(from, corner).slice(1) + _line(corner, to).slice(1):
		if path.size() >= 2 and c == path[-2]:
			path.pop_back()
		else:
			path.append(c)
