class_name LineTool
extends Node3D
## The line tool: drag a path across the ground and copies of the picked asset are
## laid along it. A fence, wall or hedge (an asset much longer than it is deep) is
## laid end to end, each piece turned along the path; anything else (lamps, bollards,
## trees) goes every `spacing` metres. A second, smaller asset picked with it (a
## fence post) goes at both ends and wherever the line bends. Shift: a straight line
## in 15° steps. R turns the pieces. One drag is one undo step.
##
## Fit (pieces laid end to end): "stretch" gives each straight leg the nearest whole
## number of pieces and stretches them a little along their length to fill it
## exactly; "whole" snaps each leg to a whole number of pieces at their true size.

signal info_changed(text: String, ok: bool)
signal options_changed             # spacing or fit changed

const MAX_ITEMS := 1500
## A piece at least this many times longer than deep, and not much taller than it
## is long (a fence, wall or hedge; not a street lamp), is laid end to end.
const RUN_RATIO := 2.5

var world: BuilderWorld
var rig: CameraRig
var history: History
var placement: PlacementTool       # for the ground / surface mode

var segment := ""                  # asset laid along the path
var post := ""                     # optional asset at the ends and bends
var spacing := 0.0                 # metres between spaced items; 0 = automatic
var turn_deg := 0.0                # extra turn added with R
var fit := "stretch"               # stretch | whole
var active := false
var stroking := false

var _points: Array = []            # the drag, world XZ
var _start := Vector2.ZERO
var _straight := false
var _items: Array = []             # [{asset, center: Vector2, yaw, ok}]
var _ghosts: Array = []            # [{node, asset}]
var _cursor: MeshInstance3D
var _bad_overlay: Material
var _ok_overlay: Material
var _pinned: Array = []


func _ready() -> void:
	_cursor = MeshInstance3D.new()
	_cursor.name = "LineCursor"
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.25
	cyl.bottom_radius = 0.25
	cyl.height = 0.1
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.3, 0.9, 0.5)
	m.no_depth_test = true
	cyl.material = m
	_cursor.mesh = cyl
	_cursor.visible = false
	add_child(_cursor)
	_ok_overlay = PlacementTool._tint(Color(0.35, 0.85, 1.0, 0.12))
	_bad_overlay = PlacementTool._tint(Color(1.0, 0.15, 0.1, 0.55))
	spacing = float(Settings.get_value("line_spacing", 0.0))
	fit = "whole" if String(Settings.get_value("line_fit", "stretch")) == "whole" else "stretch"


## Picks the line's assets from the drawer selection: the longest is the one laid
## along the path; a much smaller second one becomes the post. Returns false when
## none is usable.
func set_assets(ids: Array) -> bool:
	var list := ids.filter(func(id): return not Catalog.get_asset(id).is_empty())
	segment = ""
	post = ""
	if list.is_empty():
		return false
	list.sort_custom(func(a, b): return _long(a) > _long(b))
	segment = list[0]
	if list.size() > 1 and _long(list[-1]) <= _long(segment) * 0.5:
		post = list[-1]
	if active:
		_pin()
	return true


func _size(id: String) -> Vector3:
	return WBUtil.arr_to_vec3(Catalog.get_asset(id).get("size", [1, 1, 1]), Vector3.ONE)


func _scale_for(id:String) -> float:
	return preload("res://scripts/catalog/asset_traits.gd").normalized(Catalog.get_asset(id)) if Settings.get_value("normalize",false) else 1.0


func _long(id: String) -> float:
	var s := _size(id)
	return maxf(s.x, s.z)*_scale_for(id)


## Whether the segment asset is laid end to end (a fence) rather than spaced out.
func is_run() -> bool:
	if segment == "":
		return false
	var s := _size(segment)
	var l := maxf(s.x, s.z)
	return l >= 1.0 and l >= RUN_RATIO * maxf(0.01, minf(s.x, s.z)) and s.y <= l * 1.25


func auto_spacing() -> float:
	return snappedf(maxf(2.0, _long(segment) * 3.0), 0.5) if segment != "" else 4.0


func step() -> float:
	return _long(segment) if is_run() else (spacing if spacing > 0.0 else auto_spacing())


func set_spacing(v: float) -> void:
	spacing = maxf(0.0, v)
	Settings.set_value("line_spacing", spacing)
	options_changed.emit()
	if stroking:
		_refresh()


func set_fit(mode: String) -> void:
	fit = "whole" if mode == "whole" else "stretch"
	Settings.set_value("line_fit", fit)
	options_changed.emit()
	if stroking:
		_refresh()


func turn_by(deg: float) -> void:
	turn_deg = fposmod(turn_deg + deg, 360.0)
	if stroking:
		_refresh()


func describe() -> String:
	if segment == "":
		return "no asset"
	var s := String(Catalog.get_asset(segment).get("name", "?"))
	if post != "":
		s += " with %s posts" % Catalog.get_asset(post).get("name", "?")
	return s


func activate() -> bool:
	if segment == "":
		return false
	active = true
	_pin()
	return true


func deactivate() -> void:
	cancel()
	active = false
	_cursor.visible = false
	for id in _pinned:
		AssetCache.unpin(id)
	_pinned.clear()
	info_changed.emit("", true)


func _pin() -> void:
	for id in _pinned:
		AssetCache.unpin(id)
	_pinned.clear()
	for id in [segment, post]:
		if id != "":
			_pinned.append(id)
			AssetCache.pin(id)
			AssetCache.request(id)


# --- input --------------------------------------------------------------------------

func _point(screen_pos: Vector2) -> Variant:
	var cp := PlacementTool.cursor_point(world, rig, screen_pos, "ground")
	if cp.is_empty():
		return null
	var p: Vector3 = cp["point"]
	return Vector2(p.x, p.z)


func _snap(p: Vector2) -> Vector2:
	if not world.snap:
		return p
	return Vector2(GridMath.snap_value(p.x - world.grid_origin.x, world.spacing) + world.grid_origin.x,
		GridMath.snap_value(p.y - world.grid_origin.y, world.spacing) + world.grid_origin.y)


func hover(screen_pos: Vector2) -> void:
	if not active or stroking:
		return
	var p: Variant = _point(screen_pos)
	if p == null:
		_cursor.visible = false
		return
	var s := _snap(p)
	_cursor.position = Vector3(s.x, world.ground_y(s) + 0.05, s.y)
	_cursor.visible = true
	info_changed.emit("Line: %s · drag to draw · Shift: straight · R turns the pieces · right-click: done" % describe(), true)


func hide_hover() -> void:
	if not stroking:
		_cursor.visible = false


func begin(screen_pos: Vector2, straight: bool) -> bool:
	if not active:
		return false
	var p: Variant = _point(screen_pos)
	if p == null:
		return false
	stroking = true
	_start = _snap(p)
	_points = [_start]
	_straight = straight
	_cursor.visible = false
	_refresh()
	return true


func update(screen_pos: Vector2, straight: bool) -> void:
	if not stroking:
		return
	var p: Variant = _point(screen_pos)
	if p == null:
		return
	_straight = straight
	if straight:
		_points = [_start, _snap(LayoutMath.snap_angle(_start, p, 15.0))]
	elif (p as Vector2).distance_to(_points[-1]) >= 0.4:
		_points.append(p)
	_refresh()


func cancel() -> void:
	if not stroking:
		return
	stroking = false
	_items = []
	_clear_ghosts()
	info_changed.emit("", true)


func finish() -> String:
	if not stroking:
		return ""
	stroking = false
	var items := _items
	_items = []
	_clear_ghosts()
	info_changed.emit("", true)
	var recs := []
	var skipped := 0
	for it in items:
		if not it["ok"]:
			skipped += 1
			continue
		recs.append(_record(it))
	if recs.is_empty():
		return "Nothing laid: drag further." if skipped == 0 else "Nothing laid: %d pieces were blocked." % skipped
	var what := String(Catalog.get_asset(segment).get("name", "object"))
	history.commit("Line of %d %s" % [recs.size(), what], [], recs)
	return "Laid %d piece(s) along the line%s." % [recs.size(), ", %d blocked" % skipped if skipped > 0 else ""]


# --- layout ---------------------------------------------------------------------------

func _path() -> Array:
	var poly: Array
	if _straight or _points.size() < 3:
		poly = _points.duplicate()
	else:
		poly = LayoutMath.simplify(_points, maxf(0.3, step() * 0.25))
	if is_run():
		poly = LayoutMath.drop_short_legs(poly, _long(segment) * 0.5)
		if fit == "whole":
			poly = LayoutMath.snap_legs(poly, _long(segment))
	return poly


func _layout() -> Array:
	var poly := _path()
	var out := []
	if poly.size() < 2 or (poly[0] as Vector2).distance_to(poly[-1]) < 0.05 and poly.size() == 2:
		return out
	var long_x := _size(segment).x >= _size(segment).z
	if is_run():
		var length := _long(segment)
		var pieces := LayoutMath.chain(poly, length, MAX_ITEMS)
		for pc in pieces:
			var share: float = (pc[0] as Vector2).distance_to(pc[1])
			var d: Vector2 = (pc[1] - pc[0]) / share
			var s := share / length
			out.append({"asset": segment, "center": (pc[0] + pc[1]) * 0.5, "yaw": LayoutMath.yaw_along(d, long_x) + turn_deg,
				"scale": Vector3(s, 1, 1) if long_x else Vector3(1, 1, s)})
		if post != "":
			var post_long_x := _size(post).x >= _size(post).z
			var dirs := pieces.map(func(pc): return (pc[1] - pc[0]).normalized())
			var pts := LayoutMath.post_points(pieces)
			for i in pts.size():
				var d: Vector2 = dirs[mini(i, dirs.size() - 1)] if not dirs.is_empty() else Vector2.RIGHT
				out.append({"asset": post, "center": pts[i], "yaw": LayoutMath.yaw_along(d, post_long_x) + turn_deg})
	else:
		for pd in LayoutMath.spaced(poly, step(), MAX_ITEMS):
			out.append({"asset": segment, "center": pd[0], "yaw": LayoutMath.yaw_along(pd[1], long_x) + turn_deg})
	for item in out:
		item.scale=item.get("scale",Vector3.ONE)*_scale_for(item.asset)
	return out.slice(0, MAX_ITEMS)


func _xf(it: Dictionary) -> Transform3D:
	var e := Catalog.get_asset(it["asset"])
	var fo: Array = e.get("footprint_override", [])
	var fpo := Vector2(fo[0], fo[1]) if fo.size() == 2 else Vector2.ZERO
	var basis := Basis(Vector3.UP, deg_to_rad(it["yaw"])) * Basis.from_scale(it.get("scale", Vector3.ONE))
	var y := _ground_y(it["center"])
	var g := GridMath.compute(Vector3(it["center"].x, y, it["center"].y), _size(it["asset"]), basis,
		world.spacing, world.grid_origin, false, y, fpo)
	if placement == null or placement.mode != "surface":
		# On a slope: stand where settling (BuilderWorld.object_rest_y) would put it.
		var rect := BuilderWorld.rest_rect(g["center"], Transform3D(basis, g["position"]), _size(it["asset"]))
		g["position"].y += world.support_y(rect, String(e.get("layer", "prop"))) - y
	return Transform3D(basis, g["position"])


func _ground_y(p: Vector2) -> float:
	if placement == null or placement.mode != "surface":
		return world.ground_y(p)
	var hit := world.raycast(Vector3(p.x, 10000.0, p.y), Vector3(p.x, -10000.0, p.y))
	if not hit.is_empty() and (hit["normal"] as Vector3).y > 0.5:
		return (hit["position"] as Vector3).y
	return world.ground_y(p)


func _refresh() -> void:
	_items = _layout()
	var wr := world.world_rect()
	var blocked := 0
	for i in _items.size():
		var it: Dictionary = _items[i]
		var xf := _xf(it)
		it["xf"] = xf
		var aabb := xf * GridMath.natural_aabb(_size(it["asset"]))
		var e := Catalog.get_asset(it["asset"])
		it["ok"] = wr.has_point(it["center"]) and world.conflicts(aabb, String(e.get("layer", "prop"))).is_empty()
		if not it["ok"]:
			blocked += 1
		if i >= _ghosts.size():
			_ghosts.append({"node": null, "asset": ""})
		var g: Dictionary = _ghosts[i]
		if g["asset"] != it["asset"]:
			if g["node"]:
				g["node"].queue_free()
			g["node"] = _ghost_for(it["asset"])
			g["asset"] = it["asset"]
		(g["node"] as Node3D).transform = xf
		_tint(g["node"], it["ok"])
	while _ghosts.size() > _items.size():
		var g: Dictionary = _ghosts.pop_back()
		if g["node"]:
			g["node"].queue_free()
	var length := LayoutMath.path_length(_path())
	var text := "Line: %d × %s · %s long" % [_items.size(), Catalog.get_asset(segment).get("name", "?"), WBUtil.fmt_m(snappedf(length, 0.1))]
	var stretch := 0.0
	for it in _items:
		var sv: Vector3 = it.get("scale", Vector3.ONE)
		stretch = maxf(stretch, absf(sv.x * sv.z - 1.0))    # one of the two is 1
	if stretch > 0.001:
		text += " · pieces stretched up to %d%%" % ceili(stretch * 100.0)
	if blocked > 0:
		text += " · %d blocked" % blocked
	info_changed.emit(text + " · release to lay, Esc cancels", blocked < _items.size() or _items.is_empty())


func _ghost_for(asset_id: String) -> Node3D:
	var holder := Node3D.new()
	add_child(holder)
	var inst := AssetCache.instantiate(asset_id)
	if inst:
		_style(inst)
		holder.add_child(inst)
	else:
		var box := MeshInstance3D.new()
		var bm := BoxMesh.new()
		var s := _size(asset_id)
		bm.size = s.max(Vector3(0.05, 0.05, 0.05))
		box.mesh = bm
		box.position.y = s.y * 0.5
		box.transparency = 0.6
		holder.add_child(box)
		AssetCache.request(asset_id, func(aid: String, ok: bool):
			if ok and is_instance_valid(holder) and is_instance_valid(box):
				var later := AssetCache.instantiate(aid)
				if later:
					box.queue_free()
					_style(later)
					holder.add_child(later))
	return holder


func _style(n: Node) -> void:
	for gi in n.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).transparency = 0.3
		(gi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _tint(holder: Node, ok: bool) -> void:
	for gi in holder.find_children("*", "GeometryInstance3D", true, false):
		(gi as GeometryInstance3D).material_overlay = _ok_overlay if ok else _bad_overlay


func _clear_ghosts() -> void:
	for g in _ghosts:
		if g["node"]:
			g["node"].queue_free()
	_ghosts.clear()


func _record(it: Dictionary) -> Dictionary:
	var e := Catalog.get_asset(it["asset"])
	var xf: Transform3D = it["xf"]
	return {
		"uid": world.new_uid(),
		"asset": {"id": e["id"]},
		"position": WBUtil.vec3_to_arr(xf.origin),
		"rotation_deg": [0.0, snappedf(fposmod(it["yaw"], 360.0), 0.001), 0.0],
		"scale": WBUtil.vec3_to_arr(it.get("scale", Vector3.ONE)),
		"layer": String(e.get("layer", "prop")),
		"placement": {"mode": placement.mode if placement else "ground"},
	}
