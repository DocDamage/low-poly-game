class_name SculptTool
extends Node3D
## The Sculpt tool: a round brush that shapes the ground (TerrainMap). Hold the
## mouse button down to raise the ground under it, Ctrl to lower it, Shift to
## smooth it; Flatten levels it to the height where the stroke began. The longer
## you hold, the more it changes; Strength sets how fast.
##
## What stands on the ground (and what rests in water there) moves with it while
## the button is held, and road tiles bend over it (BendKeeper); one stroke is one
## undo step (WorldEditor.commit_terrain).

signal info_changed(text: String, ok: bool)

const MODES := ["raise", "lower", "smooth", "flatten"]
const MODE_NAMES := {"raise": "Raise", "lower": "Lower", "smooth": "Smooth", "flatten": "Flatten"}
const COLORS := {
	"raise": Color(0.4, 0.95, 0.55, 0.95),
	"lower": Color(1.0, 0.6, 0.3, 0.95),
	"smooth": Color(0.45, 0.75, 1.0, 0.95),
	"flatten": Color(1.0, 0.88, 0.35, 0.95),
}

var world: BuilderWorld
var rig: CameraRig
var editor: Node                   # WorldEditor (to commit the stroke)

var radius := 20.0
var strength := 0.5                # 0.05 … 1
var mode := "raise"
var active := false
var stroking := false

var _stroke_mode := "raise"        # the mode with Ctrl / Shift applied
var _before: PackedFloat32Array    # the heights when the stroke began
var _box := Rect2i()               # cells the stroke changed
var _target := 0.0                 # flatten to this height
var _cur := Vector2.INF            # where the brush is now
var _last := Vector2.INF           # where the last dab was
var _ring: MeshInstance3D
var _ring_mat: ShaderMaterial
var _follow := {}                  # uid -> {xf: where it was, f: how it follows (WorldEditor.follow_of), moved}
var _still := {}                   # uid -> true: looked at, stays where it is


func _ready() -> void:
	_ring = MeshInstance3D.new()
	_ring.name = "SculptBrush"
	var pm := PlaneMesh.new()
	_ring_mat = ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = ScatterTool.RING_SHADER
	_ring_mat.shader = sh
	pm.subdivide_width = 48
	pm.subdivide_depth = 48
	pm.material = _ring_mat
	_ring.mesh = pm
	_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ring.visible = false
	add_child(_ring)
	radius = float(Settings.get_value("sculpt_radius", radius))
	strength = float(Settings.get_value("sculpt_strength", strength))
	var m := String(Settings.get_value("sculpt_mode", mode))
	mode = m if MODES.has(m) else "raise"


func set_radius(r: float) -> void:
	radius = clampf(r, 1.0, 200.0)
	Settings.set_value("sculpt_radius", radius)


func set_strength(s: float) -> void:
	strength = clampf(s, 0.05, 1.0)
	Settings.set_value("sculpt_strength", strength)


func set_mode(m: String) -> void:
	if MODES.has(m):
		mode = m
		Settings.set_value("sculpt_mode", m)


func resize_by(factor: float) -> void:
	set_radius(radius * factor)


func activate() -> bool:
	active = true
	return true


func deactivate() -> void:
	if stroking:
		cancel()
	active = false
	_ring.visible = false


## The mode a stroke uses with these keys held: Ctrl turns raise and lower round,
## Shift smooths.
func mode_with(ctrl: bool, shift: bool) -> String:
	if shift:
		return "smooth"
	if ctrl and mode == "raise":
		return "lower"
	if ctrl and mode == "lower":
		return "raise"
	return mode


func _point(screen_pos: Vector2) -> Variant:
	var ray := rig.ray(screen_pos)
	var p: Variant = world.terrain.ray_hit(ray["from"], ray["dir"])
	if p == null or not world.world_rect().has_point(Vector2(p.x, p.z)):
		return null
	return p


func hover(screen_pos: Vector2) -> void:
	if not active:
		return
	var p: Variant = _point(screen_pos)
	if p == null:
		_ring.visible = false
		if stroking:
			_cur = Vector2.INF
		return
	var m := _stroke_mode if stroking else mode_with(Input.is_key_pressed(KEY_CTRL), Input.is_key_pressed(KEY_SHIFT))
	_show_ring(p, m)
	if stroking:
		_cur = Vector2(p.x, p.z)
		return
	info_changed.emit("Sculpt · %s · %s brush · hold to %s · Ctrl: %s · Shift: smooth · Ctrl+wheel: brush size · right-click: done · ground here %s" % [
		MODE_NAMES[m], WBUtil.fmt_m(radius * 2.0), _verb(m), "lower" if mode != "lower" else "raise",
		WBUtil.fmt_m(world.terrain.height_at(Vector2(p.x, p.z)))], true)


func _verb(m: String) -> String:
	return {"raise": "raise the ground", "lower": "lower the ground", "smooth": "smooth it", "flatten": "level it to where you start"}[m]


func _show_ring(p: Vector3, m: String) -> void:
	(_ring.mesh as PlaneMesh).size = Vector2(radius, radius) * 2.0
	_ring.position = Vector3(p.x, 0.0, p.z)
	world.water_view.bind_field(_ring_mat)
	_ring_mat.set_shader_parameter("lift", 0.08)
	_ring_mat.set_shader_parameter("color", COLORS[m])
	_ring.visible = true


func hide_hover() -> void:
	if not stroking:
		_ring.visible = false


func begin(screen_pos: Vector2, ctrl: bool, shift: bool) -> bool:
	if not active:
		return false
	var p: Variant = _point(screen_pos)
	if p == null:
		return false
	stroking = true
	_stroke_mode = mode_with(ctrl, shift)
	_before = world.terrain.data.duplicate()
	_box = Rect2i()
	_follow = {}
	_still = {}
	_cur = Vector2(p.x, p.z)
	_last = Vector2.INF
	_target = world.terrain.height_at(_cur)
	_show_ring(p, _stroke_mode)
	info_changed.emit("Sculpt · %s … release to finish, Esc cancels" % MODE_NAMES[_stroke_mode], true)
	return true


func update(screen_pos: Vector2) -> void:
	hover(screen_pos)


## Raise and lower work while the button is held; dabs follow the brush's path.
func _process(delta: float) -> void:
	if not stroking or _cur == Vector2.INF:
		return
	delta = minf(delta, 0.1)
	var t := world.terrain
	var amount: float
	match _stroke_mode:
		"raise", "lower":
			amount = clampf(radius, 4.0, 60.0) * 0.3 * strength * delta     # metres a second in the middle
		"smooth":
			amount = clampf(strength * 7.0 * delta, 0.0, 1.0)
		_:
			amount = clampf(strength * 5.0 * delta, 0.0, 1.0)
	var pts := [_cur]
	if _last != Vector2.INF and _last.distance_to(_cur) > radius * 0.25:
		var n := clampi(int(_last.distance_to(_cur) / (radius * 0.25)), 1, 32)
		pts.clear()
		for i in n:
			pts.append(_last.lerp(_cur, float(i + 1) / n))
	var each := amount / pts.size() if _stroke_mode in ["raise", "lower"] else amount
	var changed := Rect2i()
	for p in pts:
		var r := t.sculpt(p, radius, _stroke_mode, each, _target, world.world_rect())
		if r.size != Vector2i.ZERO:
			changed = r if changed.size == Vector2i.ZERO else changed.merge(r)
	_last = _cur
	if changed.size != Vector2i.ZERO:
		_box = changed if _box.size == Vector2i.ZERO else _box.merge(changed)
		t.rebuild(false, changed)
		_follow_ground(changed)


## What stands on the ground the stroke changed follows it while the button is held.
## Whether something follows is decided on the ground as it was when the stroke
## began, for everything within reach of the change before anything moves (so a lamp
## on a road tile is looked at before its tile moves). The undo step is made from the
## old places when the stroke ends.
func _follow_ground(cells: Rect2i) -> void:
	if editor == null:
		return
	var t := world.terrain
	var cs := t.cell_size()
	var r := Rect2(t.world_of(Vector2(cells.position)), Vector2(cells.size) * cs).grow(cs)
	var fresh := []
	for o in world.query_aabb(_column(r.grow(64.0))):
		if not _follow.has(o.uid) and not _still.has(o.uid):
			fresh.append(o)
	if not fresh.is_empty():
		var now := t.data
		t.data = _before
		for o in fresh:
			var f: Dictionary = editor.follow_of(o)
			if f.is_empty():
				_still[o.uid] = true
			else:
				_follow[o.uid] = {"xf": o.transform, "f": f, "moved": false}
		t.data = now
	for o in world.query_aabb(_column(r)):
		var info: Dictionary = _follow.get(o.uid, {})
		if info.is_empty():
			continue
		var xf: Transform3D = info["xf"]
		var y: float = editor.followed_y(o, info["f"])
		if absf(y - o.position.y) > 0.002:
			xf.origin.y = y
			world.set_object_transform(o.uid, xf)
			info["moved"] = true


static func _column(r: Rect2) -> AABB:
	return AABB(Vector3(r.position.x, -1.0e6, r.position.y), Vector3(r.size.x, 2.0e6, r.size.y))


## Puts what followed the stroke back where it was (before the undo step is made).
func _put_back() -> void:
	for uid in _follow:
		var info: Dictionary = _follow[uid]
		if info["moved"] and world.get_object(uid):
			world.set_object_transform(uid, info["xf"])
	_follow = {}
	_still = {}


## Ends the stroke as one undo step. Returns a message for the status bar.
func finish() -> String:
	if not stroking:
		return ""
	stroking = false
	_put_back()
	if _box.size == Vector2i.ZERO:
		_before = PackedFloat32Array()
		return ""
	var g := _box.grow(1).intersection(Rect2i(0, 0, TerrainMap.N, TerrainMap.N))
	var before := TerrainMap.region_of(_before, g)
	var after := world.terrain.region(g)
	var most := 0.0
	var a: PackedFloat32Array = before["data"]
	var b: PackedFloat32Array = after["data"]
	for i in a.size():
		if absf(b[i] - a[i]) > absf(most):
			most = b[i] - a[i]
	var cs := world.terrain.cell_size()
	var area := Rect2(Vector2(g.position) * cs - Vector2.ONE * world.terrain.span * 0.5, Vector2(g.size) * cs)
	editor.commit_terrain("Sculpt: %s" % MODE_NAMES[_stroke_mode].to_lower(), before, after, area)
	_before = PackedFloat32Array()
	return "Ground %s (%s%s at most). Ctrl+Z to undo." % [{"raise": "raised", "lower": "lowered", "smooth": "smoothed", "flatten": "levelled"}[_stroke_mode],
		"+" if most > 0.0 else "", WBUtil.fmt_m(most)]


func cancel() -> void:
	if not stroking:
		return
	stroking = false
	_put_back()
	if _box.size != Vector2i.ZERO:
		world.terrain.data = _before
		world.terrain.rebuild()
	_before = PackedFloat32Array()
