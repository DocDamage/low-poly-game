class_name RoadTool
extends Node3D
## The Road tool. Drag across the ground to lay a road of the chosen kit: the road
## follows the tile-sized cells the cursor passes through, with as many bends as the
## drag has (dragging back over it shortens it; Shift: the whole rectangle from the
## start instead). Every cell gets the straight, corner, T, crossing or end piece its
## neighbours call for, and tiles already there are re-pieced to join the new ones.
## Ctrl+drag erases. One drag is one undo step.
##
## Bends: with a curve size chosen (the kit's wide curves), a bend the drag makes
## becomes one curve piece when both arms are long enough; otherwise it stays a tight
## corner. Decorate: new straight tiles get the kit's lamps and benches.
## Trees and other nature standing where new road goes are cleared, in the same step.
##
## Road tiles are ordinary placed objects (layer "road") whose record carries
## "road_kit" and "road_tile" (its cell); decoration carries "road_decor" (its cell).
## Tiles and curves of a kit's assets placed by hand count as that kit's road too.

signal info_changed(text: String, ok: bool)
signal cell_entered
signal options_changed             # kit, bend or decorate changed

const LAYER := "road"
const MAX_CELLS := 2500

var world: BuilderWorld
var rig: CameraRig
var history: History
var editor: Node                   # WorldEditor (settling what stands on levelled ground)

var kits: Array = []
var kit: Dictionary = {}
var active := false
var stroking := false
var bend := 1                     # curve size for new bends; 1 = tight corners
var decorate := false

var _erase := false
var _area := false
var _start := Vector2i.ZERO
var _end := Vector2i.ZERO
var _path: Array = []             # cells the drag has traced, in order
var _stroke_y := 0.0               # height of the road being drawn: the ground where the drag began
# What this kit has in the world, taken when a drag starts:
var _cells: Dictionary = {}       # road cell -> true
var _tiles: Dictionary = {}       # cell -> [uid] (a tile, or the parts of one)
var _curves: Array = []           # [{corner, mask, n, uid}]
var _decor: Dictionary = {}       # cell -> [uid]
var _plan: Dictionary = {}
var _ghosts: Dictionary = {}      # key -> {node, asset}
var _hidden: Dictionary = {}      # uid -> true: objects hidden while the preview replaces them
var _pinned: Array = []
var _cursor: MeshInstance3D
var _cursor_mat: ShaderMaterial
var _marks: MultiMeshInstance3D
var _ok_overlay: Material


func _ready() -> void:
	_cursor = MeshInstance3D.new()
	_cursor.name = "RoadCursor"
	var pm := PlaneMesh.new()
	_cursor_mat = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = PlacementTool.FOOTPRINT_SHADER
	_cursor_mat.shader = sh
	_cursor_mat.set_shader_parameter("show_cells", 0.0)
	pm.material = _cursor_mat
	_cursor.mesh = pm
	_cursor.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_cursor.visible = false
	add_child(_cursor)
	_marks = MultiMeshInstance3D.new()
	_marks.name = "RoadMarks"
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = BoxMesh.new()
	var red := StandardMaterial3D.new()
	red.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	red.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	red.albedo_color = Color(1.0, 0.2, 0.15, 0.4)
	(mm.mesh as BoxMesh).material = red
	_marks.multimesh = mm
	_marks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_marks)
	_ok_overlay = PlacementTool._tint(Color(0.35, 0.85, 1.0, 0.12))


# --- kits -------------------------------------------------------------------------

func reload_kits() -> void:
	kits = RoadKits.load_kits(Settings.library_dir())
	var want := String(Settings.get_value("road_kit", ""))
	kit = {}
	for k in kits:
		if k["id"] == want and problem(k) == "":
			kit = k
	if kit.is_empty():
		for k in kits:
			if problem(k) == "":
				kit = k
				break
	_load_options()


static func _has_asset(id: String) -> bool:
	var e := Catalog.get_asset(id)
	return not e.is_empty() and not e.get("unavailable", false)


## Why a kit cannot be used ("" when it can).
func problem(k: Dictionary) -> String:
	if String(k.get("problem", "")) != "":
		return String(k["problem"])
	var missing: Array = RoadKits.asset_ids(k)["pieces"].filter(func(id): return not _has_asset(id))
	if not missing.is_empty():
		return "%d of its tiles are not in the library (%s)" % [missing.size(), String(missing[0]).get_slice("::", 1)]
	return ""


## The curve sizes this kit can use now (their assets are in the library).
func bend_choices(k: Dictionary = kit) -> Array:
	var out := []
	if k.is_empty():
		return out
	if k["pieces"].has("corner"):
		out.append({"size": 1, "name": "Tight corners"})
	for cv in k["curves"]:
		if cv["parts"].all(func(p): return _has_asset(p["asset"])):
			out.append({"size": cv["size"], "name": cv["name"]})
	return out


## Whether the kit has decoration whose assets are all in the library.
func can_decorate(k: Dictionary = kit) -> bool:
	var ids: Array = RoadKits.asset_ids(k)["decor"] if not k.is_empty() else []
	return not ids.is_empty() and ids.all(func(id): return _has_asset(id))


func _load_options() -> void:
	if kit.is_empty():
		return
	var choices := bend_choices().map(func(b): return b["size"])
	bend = int(Settings.get_value("road_bend:" + kit["id"], kit["default_bend"]))
	if not choices.has(bend):
		bend = kit["default_bend"] if choices.has(kit["default_bend"]) else (choices[0] if not choices.is_empty() else 1)
	decorate = bool(Settings.get_value("road_decor:" + kit["id"], false)) and can_decorate()


func set_kit(id: String) -> bool:
	for k in kits:
		if k["id"] == id:
			var why := problem(k)
			if why != "":
				info_changed.emit("%s cannot be used: %s" % [k["name"], why], false)
				return false
			cancel()
			kit = k
			Settings.set_value("road_kit", id)
			_load_options()
			options_changed.emit()
			if active:
				_pin_assets()
			return true
	return false


func set_bend(size: int) -> void:
	if kit.is_empty() or not bend_choices().any(func(b): return b["size"] == size):
		return
	bend = size
	Settings.set_value("road_bend:" + kit["id"], size)
	options_changed.emit()
	if stroking:
		_refresh()


func set_decorate(on: bool) -> void:
	if kit.is_empty():
		return
	decorate = on and can_decorate()
	Settings.set_value("road_decor:" + kit["id"], decorate)
	options_changed.emit()
	if stroking:
		_refresh()


func activate() -> bool:
	if kits.is_empty():
		reload_kits()
	if kit.is_empty():
		return false
	active = true
	_pin_assets()
	return true


func deactivate() -> void:
	cancel()
	active = false
	_cursor.visible = false
	for id in _pinned:
		AssetCache.unpin(id)
	_pinned.clear()
	info_changed.emit("", true)


## Keeps the kit's assets loaded while the tool is on, so the preview is instant.
func _pin_assets() -> void:
	for id in _pinned:
		AssetCache.unpin(id)
	_pinned.clear()
	var ids := RoadKits.asset_ids(kit)
	var all: Array = ids["pieces"] + ids["decor"]
	for size in ids["curves"]:
		all += ids["curves"][size]
	for id in all:
		if not _pinned.has(id) and _has_asset(id):
			_pinned.append(id)
			AssetCache.pin(id)
			AssetCache.request(id)


func tile() -> float:
	return float(kit.get("tile", 1.0))


## The curve size new bends use: a kit without a tight corner always bends wide.
func _bend_size() -> int:
	if bend == 1 and not kit["pieces"].has("corner") and not kit["curves"].is_empty():
		return int(kit["curves"][0]["size"])
	return bend


# --- input --------------------------------------------------------------------------

func _cell_at(screen_pos: Vector2) -> Variant:
	var cp := PlacementTool.cursor_point(world, rig, screen_pos, "ground")
	if cp.is_empty():
		return null
	return RoadKits.cell_of(cp["point"], tile(), world.grid_origin)


## Mouse over the ground with no button held: outline the cell under the cursor.
func hover(screen_pos: Vector2) -> void:
	if not active or stroking:
		return
	var c: Variant = _cell_at(screen_pos)
	if c == null:
		_cursor.visible = false
		info_changed.emit("%s · point at the ground" % kit["name"], true)
		return
	var erase := Input.is_key_pressed(KEY_CTRL)
	_show_cursor(c, erase)
	info_changed.emit("%s · drag to draw road (drag back to shorten) · Shift+drag: area · Ctrl+drag: erase · right-click: done" % kit["name"], true)


func _show_cursor(c: Vector2i, erase: bool) -> void:
	var t := tile()
	var center := RoadKits.cell_center(c, t, world.grid_origin)
	(_cursor.mesh as PlaneMesh).size = Vector2(t, t)
	_cursor.position = Vector3(center.x, world.ground_y(center) + 0.6, center.y)
	_cursor_mat.set_shader_parameter("color", Color(1.0, 0.3, 0.2, 0.25) if erase else Color(0.3, 0.9, 0.5, 0.18))
	_cursor.visible = true


func hide_hover() -> void:
	if not stroking:
		_cursor.visible = false


func begin(screen_pos: Vector2, erase: bool, area: bool) -> bool:
	if not active:
		return false
	var c: Variant = _cell_at(screen_pos)
	if c == null:
		return false
	stroking = true
	_erase = erase
	_area = area
	_start = c
	_end = c
	_path = [c]
	cell_entered.emit()
	_stroke_y = world.ground_y(RoadKits.cell_center(c, tile(), world.grid_origin))
	for uid in _tiles.get(c, []):
		var o := world.get_object(uid)
		if o:
			_stroke_y = o.position.y          # carrying on from a road: at its height
	_scan()
	_cursor.visible = false
	_refresh()
	return true


func update(screen_pos: Vector2, area: bool) -> void:
	if not stroking:
		return
	var c: Variant = _cell_at(screen_pos)
	if c == null or (c == _end and area == _area):
		return
	_end = c
	_area = area
	if _path.size() < MAX_CELLS:
		RoadKits.extend_path(_path, c)
		cell_entered.emit()
	_refresh()


func cancel() -> void:
	if not stroking:
		return
	stroking = false
	_plan = {}
	_clear_preview()


## Applies the drag as one undo step. Returns a message for the status bar.
func finish() -> String:
	if not stroking:
		return ""
	var plan := _plan
	stroking = false
	_plan = {}
	_clear_preview()
	var tiles: Dictionary = plan.get("tiles", {})
	var curves: Array = plan.get("curves", [])
	var decor: Dictionary = plan.get("decor", {})
	var gone := {}
	for uid in plan.get("removed", []):
		gone[uid] = true
	var cleared: Array = plan.get("cleared", [])
	for uid in cleared:
		gone[uid] = true
	if tiles.is_empty() and curves.is_empty() and decor.is_empty() and gone.is_empty():
		var refused: Dictionary = plan.get("refused", {})
		if not refused.is_empty():
			return "No road laid: %s." % refused.values()[0]
		return ""
	var before := []
	var after := []
	var rejoined := 0
	for c in tiles:
		var t: Dictionary = tiles[c]
		var have: Array = t["uids"]
		if not have.is_empty():
			rejoined += 1
		var y := _cell_y(c)
		var parts: Array = t["parts"]
		for i in parts.size():
			var o := world.get_object(String(have[i])) if i < have.size() else null
			if o:
				before.append(o.to_record())
			after.append(_record(_part_xf(c, t, parts[i], y), fposmod(float(t["rot"]) + float(parts[i]["rot"]), 360.0),
				parts[i]["asset"], o, {"road_tile": [c.x, c.y]}))
		for i in range(parts.size(), have.size()):
			gone[have[i]] = true
	for cv in curves:
		after.append(_record(_curve_xf(cv), cv["rot"], cv["asset"], null, {}))
	var n_decor := 0
	for c in decor:
		for item in decor[c]:
			var center: Vector2 = RoadKits.cell_center(c, tile(), world.grid_origin) + item["at"]
			after.append(_record(_place(item["asset"], center, item["rot"], _decor_y(c, center, item, tiles.has(c))), item["rot"], item["asset"],
				null, {"road_decor": [c.x, c.y]}, true))
			n_decor += 1
	for uid in gone:
		var o := world.get_object(uid)
		if o:
			before.append(o.to_record())
	if before.any(func(record):return record.get("locked",false)):
		return "A locked object blocks this road change. Unlock it in Hierarchy first."
	var laid: int = plan.get("laid", 0)
	var erased: int = (plan.get("erased", []) as Array).size()
	var what := ("Erase road (%d tiles)" % erased) if _erase else ("Lay road (%d tiles)" % laid)
	var extra := [[], []]
	if not _erase:
		extra = _level_ground(tiles, curves, before, after)
	history.commit(what, before, after, extra[0], extra[1])
	var msg := ("%s: %d removed" % [kit["name"], erased]) if _erase else ("%s: %d tiles laid" % [kit["name"], laid])
	if not curves.is_empty():
		msg += ", %d curve%s" % [curves.size(), "" if curves.size() == 1 else "s"]
	if rejoined > 0:
		msg += ", %d joined up" % rejoined
	if n_decor > 0:
		msg += ", %d street decorations" % n_decor
	if not cleared.is_empty():
		msg += ", %d trees and plants cleared" % cleared.size()
	var refused_n := (plan.get("refused", {}) as Dictionary).size()
	if refused_n > 0:
		msg += ", %d cells skipped (%s)" % [refused_n, plan["refused"].values()[0]]
	return msg + "."


# --- what is in the world -------------------------------------------------------------

static func _rid(id: String) -> String:
	return String(Catalog.get_asset(id).get("id", id))


static func _add(d: Dictionary, c: Vector2i, uid: String) -> void:
	if not d.has(c):
		d[c] = []
	d[c].append(uid)


## This kit's road in the world. A tile belongs to the kit when its record says so,
## or (placed by hand) when it is one of the kit's one-asset pieces sitting on a cell
## centre; a curve, when it is one of the kit's curve pieces sitting on a block.
func _scan() -> void:
	_cells = {}
	_tiles = {}
	_curves = []
	_decor = {}
	var piece_ids := {}
	for kind in kit["pieces"]:
		var parts: Array = kit["pieces"][kind]["parts"]
		if parts.size() == 1:
			piece_ids[_rid(parts[0]["asset"])] = true
	var curve_ids := {}
	for cv in kit["curves"]:
		if cv["parts"].size() == 1:
			curve_ids[_rid(cv["parts"][0]["asset"])] = cv
	var t := tile()
	for uid in world.objects:
		var o: PlacedObject = world.objects[uid]
		var k := String(o.extra.get("road_kit", ""))
		if k != "" and k != kit["id"]:
			continue
		var dc: Variant = o.extra.get("road_decor")
		if k != "" and dc is Array and dc.size() == 2:
			_add(_decor, Vector2i(int(dc[0]), int(dc[1])), uid)
			continue
		var rid := _rid(o.asset_id)
		var fc := o.footprint_center()
		var c2 := Vector2(fc.x, fc.z)
		if curve_ids.has(rid):
			var cv := RoadKits.curve_at(curve_ids[rid], c2, o.rotation_degrees.y, t, world.grid_origin)
			if not cv.is_empty():
				cv["uid"] = uid
				_curves.append(cv)
				for c in RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["l"]:
					_cells[c] = true
				continue
		var tc: Variant = o.extra.get("road_tile")
		if k != "" and tc is Array and tc.size() == 2:
			var cell := Vector2i(int(tc[0]), int(tc[1]))
			_add(_tiles, cell, uid)
			_cells[cell] = true
			continue
		if k == "" and not piece_ids.has(rid):
			continue
		var c := RoadKits.cell_of(fc, t, world.grid_origin)
		if RoadKits.cell_center(c, t, world.grid_origin).distance_to(c2) < 0.25:
			_add(_tiles, c, uid)
			_cells[c] = true


# --- planning ---------------------------------------------------------------------

## What the current drag would do: {tiles: cell -> {kind, parts, rot, uids},
## curves: [{corner, mask, n, asset, rot}], decor: cell -> [items], removed: [uid],
## refused: cell -> reason, erased: [cell], laid: new cells}.
func _compute() -> Dictionary:
	var cells: Array
	if _area:
		cells = RoadKits.stroke_cells(_start, _end, true)
	else:
		cells = []
		var seen := {}
		for c in _path:          # a path that crosses itself visits a cell twice
			if not seen.has(c):
				seen[c] = true
				cells.append(c)
	if cells.size() > MAX_CELLS:
		cells.resize(MAX_CELLS)
	var after := _cells.duplicate()
	var fresh := {}
	var changed := []
	var refused := {}
	var exclude := {}
	for d in [_tiles, _decor]:
		for c in d:
			for u in d[c]:
				exclude[u] = true
	var inside := {}            # the ground inside existing curves' bends
	for cv in _curves:
		exclude[cv["uid"]] = true
		for c in RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["inner"]:
			inside[c] = true
	for c in cells:
		if _erase:
			if after.has(c):
				after.erase(c)
				changed.append(c)
		elif inside.has(c):
			refused[c] = "inside a curve"
		elif not after.has(c):
			var why := _refusal(c, exclude)
			if why != "":
				refused[c] = why
			else:
				after[c] = true
				fresh[c] = true
				changed.append(c)
	# Wide bends first; then cells that would need a piece the kit lacks (a junction
	# in a kit without junction pieces, a bend too tight for a kit without corners)
	# are left out again, and the bends planned anew.
	var curves: Array = []
	var cover := {}
	for _round in 6:
		curves = RoadKits.plan_curves(kit, after, _curves, _bend_size(), fresh)
		cover = {}
		for cv in curves:
			for c in RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["l"]:
				cover[c] = cv
		var drop := {}
		# A curve already there stays: new cells that would branch off it are left out
		# (erasing part of it is what takes it away).
		var still := {}
		for cv in curves:
			if cv.has("uid"):
				still[cv["uid"]] = true
		for cv in _curves:
			var l: Array = RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["l"]
			if still.has(cv["uid"]) or not l.all(func(c): return after.has(c)):
				continue
			for c in l:
				for side in RoadKits.SIDES:
					var nb: Vector2i = c + RoadKits.STEP[side]
					if fresh.has(nb):
						drop[nb] = "would cut into a %s curve" % WBUtil.fmt_m(cv["n"] * tile())
		var near := {}
		for c in changed:
			_around(near, c, 1)
		for c in near:
			if not after.has(c) or cover.has(c):
				continue
			var p := RoadKits.choose(kit, c, after)
			if not p.get("missing", false):
				continue
			var why := _missing_reason(p["kind"])
			if fresh.has(c):
				drop[c] = why
			else:
				for side in RoadKits.SIDES:
					var nb: Vector2i = c + RoadKits.STEP[side]
					if fresh.has(nb):
						drop[nb] = why
		if drop.is_empty():
			break
		for c in drop:
			after.erase(c)
			fresh.erase(c)
			changed.erase(c)
			refused[c] = drop[c]
	var touch := {}
	for c in changed:
		_around(touch, c, RoadKits.REACH)
	var removed := []
	var new_curves := []
	var kept := {}
	for cv in curves:
		if cv.has("uid"):
			kept[cv["uid"]] = true
			continue
		var shape := RoadKits.curve_shape(kit, cv["n"])
		var nc: Dictionary = cv.duplicate()
		nc["rot"] = RoadKits.curve_rot(shape, cv["mask"])
		nc["parts"] = shape["parts"]
		nc["asset"] = shape["asset"]
		new_curves.append(nc)
		for c in RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["l"]:
			touch[c] = true
	for cv in _curves:
		if not kept.has(cv["uid"]):
			removed.append(cv["uid"])
			for c in RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["l"]:
				_around(touch, c, RoadKits.REACH)
	var tiles := {}
	var pieces := {}
	for c in touch:
		if not after.has(c):
			continue
		var have: Array = _tiles.get(c, [])
		if cover.has(c):
			removed.append_array(have)
			continue
		var want := RoadKits.choose(kit, c, after)
		pieces[c] = want
		if want.get("missing", false) or _matches(have, want):
			continue
		want["uids"] = have
		tiles[c] = want
	var erased := []
	for c in changed:
		if not after.has(c):
			removed.append_array(_tiles.get(c, []))
			erased.append(c)
	# Decoration follows straight tiles: new ones get it when Decorate is on, tiles
	# that had it keep it, and it goes when a tile stops being a straight.
	var decor := {}
	var can := can_decorate()
	for c in touch:
		var have: Array = _decor.get(c, [])
		var want := []
		if can and after.has(c) and not cover.has(c) and (not have.is_empty() or (decorate and fresh.has(c))):
			var p: Dictionary = pieces.get(c, {})
			if p.get("kind", "") == "straight":
				want = RoadKits.decor_for(kit, c, p["rot"])
		elif not can and after.has(c) and not cover.has(c) and pieces.get(c, {}).get("kind", "") == "straight":
			continue            # decoration assets gone: leave what is there alone
		if _decor_matches(c, have, want):
			continue
		removed.append_array(have)
		if not want.is_empty():
			decor[c] = want
	var cleared := [] if _erase else _nature_under(fresh, cover, new_curves)
	return {"tiles": tiles, "curves": new_curves, "decor": decor, "removed": removed, "refused": refused,
		"erased": erased, "laid": fresh.size(), "cleared": cleared}


## Trees, bushes and other nature standing on road this stroke lays: on a new
## tile's cell, or on a new curve's arc (not the grass outside or inside the bend).
func _nature_under(fresh: Dictionary, cover: Dictionary, new_curves: Array) -> Array:
	var t := tile()
	var out := {}
	for c in fresh:
		if cover.has(c):
			continue
		var cc := RoadKits.cell_center(c, t, world.grid_origin)
		var r := Rect2(cc - Vector2(t, t) * 0.5, Vector2(t, t))
		for o in _nature_in(r):
			if r.has_point(_base(o)):
				out[o.uid] = true
	for cv in new_curves:
		var b: Rect2i = RoadKits.curve_cells(cv["corner"], cv["mask"], cv["n"])["block"]
		var r := Rect2(world.grid_origin + Vector2(b.position) * t, Vector2(b.size) * t)
		# The arc is centred on the block corner farthest from the corner cell.
		var cc := RoadKits.cell_center(cv["corner"], t, world.grid_origin)
		var hub := r.position
		for p in [Vector2(r.end.x, r.position.y), Vector2(r.position.x, r.end.y), r.end]:
			if p.distance_to(cc) > hub.distance_to(cc):
				hub = p
		var lo: float = (cv["n"] - 1) * t
		var hi: float = cv["n"] * t
		for o in _nature_in(r):
			var d := _base(o).distance_to(hub)
			if d >= lo and d <= hi:
				out[o.uid] = true
	return out.keys()


func _nature_in(r: Rect2) -> Array:
	var box := AABB(Vector3(r.position.x, -100000.0, r.position.y), Vector3(r.size.x, 200000.0, r.size.y))
	return world.query_aabb(box).filter(func(o): return o.layer == "nature")


static func _base(o: PlacedObject) -> Vector2:
	var c := o.footprint_center()
	return Vector2(c.x, c.z)


static func _around(d: Dictionary, c: Vector2i, reach: int) -> void:
	for dz in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			if absi(dx) + absi(dz) <= reach:
				d[c + Vector2i(dx, dz)] = true


func _missing_reason(kind: String) -> String:
	if kind == "corner" and not kit["curves"].is_empty():
		var n := _bend_size()
		return "bends need %d straight tiles on each side for a %s curve" % [n - 1, WBUtil.fmt_m(n * tile())]
	return "%s has no %s piece" % [kit["name"], {"t": "T-junction", "cross": "crossing"}.get(kind, kind)]


## Why a new tile cannot go in this cell ("" if it can).
func _refusal(c: Vector2i, exclude: Dictionary) -> String:
	var t := tile()
	var center := RoadKits.cell_center(c, t, world.grid_origin)
	var rect := Rect2(center - Vector2(t, t) * 0.5, Vector2(t, t))
	if not world.world_rect().grow(0.001).encloses(rect):
		return "outside the world area"
	var h := maxf(0.1, _piece_size(String(kit["pieces"]["straight"]["asset"])).y)
	var box := AABB(Vector3(rect.position.x, _stroke_y, rect.position.y), Vector3(t, h, t))
	var hit := world.conflicts(box, LAYER, exclude).filter(func(o): return o.layer != "nature")
	if not hit.is_empty():
		return "%s is in the way" % hit[0].display_name
	return ""


## Whether the objects in a cell already are this piece (same assets, same turns).
func _matches(have: Array, want: Dictionary) -> bool:
	var parts: Array = want["parts"]
	if have.size() != parts.size():
		return false
	var a := []
	for uid in have:
		var o := world.get_object(uid)
		if o == null:
			return false
		a.append("%s@%d" % [_rid(o.asset_id), posmod(roundi(o.rotation_degrees.y), 360)])
	var b := []
	for p in parts:
		b.append("%s@%d" % [_rid(p["asset"]), posmod(roundi(float(want["rot"]) + float(p["rot"])), 360)])
	a.sort()
	b.sort()
	return a == b


func _decor_matches(c: Vector2i, have: Array, want: Array) -> bool:
	if have.size() != want.size():
		return false
	var center := RoadKits.cell_center(c, tile(), world.grid_origin)
	var a := []
	for uid in have:
		var o := world.get_object(uid)
		if o == null:
			return false
		var fc := o.footprint_center()
		a.append("%s@%d/%.1f,%.1f" % [_rid(o.asset_id), posmod(roundi(o.rotation_degrees.y), 360), fc.x - center.x, fc.z - center.y])
	var b := []
	for it in want:
		b.append("%s@%d/%.1f,%.1f" % [_rid(it["asset"]), posmod(roundi(it["rot"]), 360), it["at"].x, it["at"].y])
	a.sort()
	b.sort()
	return a == b


func _piece_size(asset_id: String) -> Vector3:
	return WBUtil.arr_to_vec3(Catalog.get_asset(asset_id).get("size", [1, 1, 1]), Vector3.ONE)


## The ground under new road levelled to the road, blending back into the hills
## around it, and what stands nearby settling onto it. Adds the moved objects to
## `before` / `after`; returns [do calls, undo calls] for the ground.
func _level_ground(tiles: Dictionary, curves: Array, before: Array, after: Array) -> Array:
	var t := tile()
	var rects := []
	for c in tiles:
		var center := RoadKits.cell_center(c, t, world.grid_origin)
		rects.append([Rect2(center - Vector2(t, t) * 0.5, Vector2(t, t)), _cell_y(c)])
	for cv in curves:
		var cc := RoadKits.curve_center(cv["corner"], cv["mask"], cv["n"], t, world.grid_origin)
		var s := float(cv["n"]) * t
		rects.append([Rect2(cc - Vector2(s, s) * 0.5, Vector2(s, s)), _stroke_y])
	if rects.is_empty():
		return [[], []]
	var blend := maxf(t * 0.75, 2.0)
	var area: Rect2 = rects[0][0]
	for r in rects:
		area = area.merge(r[0])
	area = area.grow(blend + world.terrain.cell_size())
	var cells := world.terrain.cells_of(area)
	var t_before := world.terrain.region(cells)
	var changed := false
	for r in rects:
		if world.terrain.level_rect(r[0], float(r[1]) - world.place_height, blend).size != Vector2i.ZERO:
			changed = true
	if not changed:
		return [[], []]
	var t_after := world.terrain.region(cells)
	var skip := {}
	for rec in before + after:
		skip[rec["uid"]] = true
	var ch: Array = editor.rest_changes(area, world.terrain.set_region.bind(t_before), world.terrain.set_region.bind(t_after), "", false, skip) if editor else [[], []]
	world.terrain.set_region(t_before)
	before.append_array(ch[0])
	after.append_array(ch[1])
	return [[world.terrain.set_region.bind(t_after)], [world.terrain.set_region.bind(t_before)]]


## Height of a cell's tile (kept when it is re-pieced), else the stroke's height.
func _cell_y(c: Vector2i) -> float:
	for uid in _tiles.get(c, []):
		var o := world.get_object(uid)
		if o:
			return o.position.y
	return _stroke_y


## Height of a decoration at `center` in cell c: on the tile's pavement. A tile that
## stays as it is and bends over the ground (BendKeeper) carries it up and down
## with the ground; under a tile being laid (`levelled`) the ground is made level.
func _decor_y(c: Vector2i, center: Vector2, item: Dictionary, levelled: bool) -> float:
	var y := _cell_y(c) + float(item["y"])
	if levelled:
		return y
	for uid in _tiles.get(c, []):
		var o := world.get_object(uid)
		if o and world.bends.rest_base(o) != null:
			return y + world.terrain.height_at(center) - world.terrain.height_at(BuilderWorld.footprint_rect(o).get_center())
	return y


## Transform that puts an asset's footprint centre on `center` (world XZ).
func _place(asset_id: String, center: Vector2, rot: float, y: float) -> Transform3D:
	var e := Catalog.get_asset(asset_id)
	var fo: Array = e.get("footprint_override", [])
	var fpo := Vector2(fo[0], fo[1]) if fo.size() == 2 else Vector2.ZERO
	var basis := Basis(Vector3.UP, deg_to_rad(rot))
	var off := (Transform3D(basis, Vector3.ZERO) * GridMath.footprint_aabb(_piece_size(asset_id), fpo)).get_center()
	return Transform3D(basis, Vector3(center.x - off.x, y, center.y - off.z))


func _part_xf(c: Vector2i, want: Dictionary, part: Dictionary, y: float) -> Transform3D:
	var q := roundi(float(want["rot"]) / 90.0)
	var center := RoadKits.cell_center(c, tile(), world.grid_origin) + RoadKits.turn(part["at"], q)
	return _place(part["asset"], center, fposmod(float(want["rot"]) + float(part["rot"]), 360.0), y)


func _curve_xf(cv: Dictionary) -> Transform3D:
	var center := RoadKits.curve_center(cv["corner"], cv["mask"], cv["n"], tile(), world.grid_origin)
	return _place(cv["asset"], center, cv["rot"], _stroke_y)


func _record(xf: Transform3D, rot: float, asset_id: String, existing: PlacedObject, extra: Dictionary, prop := false) -> Dictionary:
	var e := Catalog.get_asset(asset_id)
	var r: Dictionary
	if existing:
		r = existing.to_record()
	else:
		r = {"uid": world.new_uid(), "scale": [1.0, 1.0, 1.0], "placement": {"mode": "ground"}}
	r["asset"] = {"id": e.get("id", asset_id)}
	r["position"] = WBUtil.vec3_to_arr(xf.origin)
	r["rotation_deg"] = [0.0, snappedf(rot, 0.001), 0.0]
	r["layer"] = String(e.get("layer", "prop")) if prop else LAYER
	r["road_kit"] = kit["id"]
	for k in extra:
		r[k] = extra[k]
	return r


# --- preview --------------------------------------------------------------------------

func _refresh() -> void:
	_plan = _compute()
	var tiles: Dictionary = _plan["tiles"]
	# Objects being replaced or removed are hidden; the ghosts stand in for them.
	var hide := {}
	for c in tiles:
		for uid in tiles[c]["uids"]:
			hide[uid] = true
	for uid in _plan["removed"] + _plan["cleared"]:
		hide[uid] = true
	for uid in _hidden.keys():
		if not hide.has(uid):
			_set_object_visible(uid, true)
	for uid in hide:
		_set_object_visible(uid, false)
	_hidden = hide
	var want := {}    # ghost key -> [asset, transform]
	for c in tiles:
		var t: Dictionary = tiles[c]
		var y := _cell_y(c)
		for i in t["parts"].size():
			var part: Dictionary = t["parts"][i]
			want["t%s/%d" % [c, i]] = [part["asset"], _part_xf(c, t, part, y)]
	for cv in _plan["curves"]:
		want["c%s" % cv["corner"]] = [cv["asset"], _curve_xf(cv)]
	for c in _plan["decor"]:
		var i := 0
		for item in _plan["decor"][c]:
			var center: Vector2 = RoadKits.cell_center(c, tile(), world.grid_origin) + item["at"]
			want["d%s/%d" % [c, i]] = [item["asset"], _place(item["asset"], center, item["rot"], _decor_y(c, center, item, _plan["tiles"].has(c)))]
			i += 1
	for key in _ghosts.keys():
		if not want.has(key) or _ghosts[key]["asset"] != want[key][0]:
			_ghosts[key]["node"].queue_free()
			_ghosts.erase(key)
	for key in want:
		if not _ghosts.has(key):
			_ghosts[key] = {"node": _ghost_for(want[key][0]), "asset": want[key][0]}
		(_ghosts[key]["node"] as Node3D).transform = want[key][1]
	var marks: Array = _plan["refused"].keys() + _plan["erased"]
	var mm := _marks.multimesh
	var t := tile()
	(mm.mesh as BoxMesh).size = Vector3(t * 0.96, 0.6, t * 0.96)
	mm.instance_count = marks.size()
	for i in marks.size():
		var center := RoadKits.cell_center(marks[i], t, world.grid_origin)
		mm.set_instance_transform(i, Transform3D(Basis(), Vector3(center.x, _stroke_y + 0.3, center.y)))
	var text: String
	var ok := true
	if _erase:
		text = "%s · erase %d tiles" % [kit["name"], _plan["erased"].size()]
	else:
		text = "%s · %d new tiles" % [kit["name"], _plan["laid"]]
		var rejoin := tiles.keys().filter(func(c): return not tiles[c]["uids"].is_empty()).size()
		if rejoin > 0:
			text += ", %d re-pieced" % rejoin
		if not _plan["curves"].is_empty():
			text += ", %d curve%s" % [_plan["curves"].size(), "" if _plan["curves"].size() == 1 else "s"]
		if not _plan["cleared"].is_empty():
			text += ", clears %d trees and plants" % _plan["cleared"].size()
	if not _plan["refused"].is_empty():
		text += " · %d cells left out: %s" % [_plan["refused"].size(), _plan["refused"].values()[0]]
		ok = _plan["laid"] > 0
	info_changed.emit(text + " · release to apply, Esc cancels", ok)


func _ghost_for(asset_id: String) -> Node3D:
	var holder := Node3D.new()
	add_child(holder)
	var inst := AssetCache.instantiate(asset_id)
	if inst:
		_style_ghost(inst)
		holder.add_child(inst)
	else:
		var box := MeshInstance3D.new()
		var bm := BoxMesh.new()
		var s := _piece_size(asset_id)
		bm.size = s.max(Vector3(0.05, 0.05, 0.05))
		box.mesh = bm
		box.position.y = s.y * 0.5
		box.transparency = 0.6
		holder.add_child(box)
		# A drag may discard the preview before the model finishes loading.
		AssetCache.request(asset_id, _ghost_loaded.bind(weakref(box)))
	return holder


func _ghost_loaded(aid: String, ok: bool, preview: WeakRef) -> void:
	var box := preview.get_ref() as MeshInstance3D
	if not ok or not box or not box.is_inside_tree() or box.get_parent().is_queued_for_deletion():
		return
	var later := AssetCache.instantiate(aid)
	if later:
		_style_ghost(later)
		box.get_parent().add_child(later)
		box.queue_free()


func _style_ghost(n: Node) -> void:
	for gi in n.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).transparency = 0.3
		(gi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		(gi as GeometryInstance3D).material_overlay = _ok_overlay


func _set_object_visible(uid: String, v: bool) -> void:
	var o := world.get_object(uid)
	if o:
		o.visible = v


func _clear_preview() -> void:
	for uid in _hidden:
		_set_object_visible(uid, true)
	_hidden.clear()
	for key in _ghosts:
		_ghosts[key]["node"].queue_free()
	_ghosts.clear()
	_marks.multimesh.instance_count = 0
	info_changed.emit("", true)
