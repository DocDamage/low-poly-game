extends Control
## Courier run across the skyline. A hop leaves its platform immediately,
## then tests the landing against the new lane position. Roof four saves progress.

const TITLE := "ROOFTOP POST"
const TAG := "Timing adventure"
const TIP := "Dodge red, ride teal, reach mail • Space/A slows traffic"
const INK := Color("#202144")
const SKY := Color("#5c5489")
const TEAL := Color("#46f3d0")
const RED := Color("#ff5365")
const GOLD := Color("#ffce55")
const CREAM := Color("#fff9dd")
const DEST := [552.0, 120.0, 360.0]
const STAMP := [216.0, 504.0, 120.0]
const SPEED := [0, 74, -99, 88, 0, -142, 117, -110, 94, 0]
const PITCH := [0, 248, 242, 225, 0, 219, 261, 208, 237, 0]
const WIDTH := [0, 154, 144, 135, 0, 68, 100, 58, 73, 0]
const HOP := 0.15

var host
var fx := preload("res://scripts/arcade/a_fx.gd").new()
var score := 0
var lives := 4
var run := 0
var clock := 0.0
var traffic := 0.0
var left := 0.0
var slow := 0.0
var cooldown := 0.0
var hop := 0.0
var wait := 0.0
var origin := Vector2.ZERO
var target := Vector2.ZERO
var row := 9
var x := 360.0
var checkpoint := -1.0
var best := 9
var stamp_taken := false
var moving := false
var done := false
var delivered := false
var last_dir := Vector2.ZERO
var queued := Vector2.ZERO

func setup(cabinet) -> void:
	host = cabinet
	score = 0
	lives = 4
	run = 0
	clock = 0
	done = false
	fx.clear()
	_route()
	_hud()
	queue_redraw()

func _route() -> void:
	run += 1
	delivered = false
	moving = false
	checkpoint = -1
	x = 360.0
	row = 9
	best = 9
	stamp_taken = false
	left = 37.0 - 3.0 * run
	slow = 0
	cooldown = 0
	traffic = 3.71 * run
	hop = 0
	wait = 0
	last_dir = Vector2.ZERO
	queued = Vector2.ZERO
	fx.caption(Vector2(x, 427), "ROUTE  0%d" % run, GOLD)

func _hud() -> void:
	var focus := "READY" if cooldown <= 0 else "%.1fs" % cooldown
	var hint := TIP
	if row == 0 and not delivered:
		hint = "Hop left or right to the golden mailbox"
	elif row == 4 and not stamp_taken and not delivered:
		hint = "Pick up the gold stamp for +300 or hop onto a teal tram"
	host.text(hint, "%06d   MAIL %d/3   LIFE %d   %02ds   SLOW %s" % [
			score, run, lives, ceili(maxf(0, left)), focus])

func _speed(lane: int) -> float:
	return SPEED[lane] * (1.0 + 0.16 * (run - 1)) * (-1 if run == 2 else 1)

func _offset(lane: int, at: float) -> float:
	var pitch: float = PITCH[lane]
	return fposmod(at - traffic * _speed(lane) - 71 * lane + pitch * 0.5, pitch) - pitch * 0.5

func _safe(lane: int, at: float) -> bool:
	if SPEED[lane] == 0:
		return true
	var d := absf(_offset(lane, at))
	if lane < 4:
		return d <= WIDTH[lane] * 0.5 - 3
	return d >= WIDTH[lane] * 0.5 + 6

func _spot() -> Vector2:
	return Vector2(x, 24 + row * 48)

func step(dt: float, axis: Vector2, pressed: bool, _held: bool, _secondary: bool) -> void:
	if done:
		return
	var dir := Vector2.ZERO
	if axis.length() > 0.3:
		if absf(axis.x) > absf(axis.y):
			dir.x = signf(axis.x)
		else:
			dir.y = signf(axis.y)
	if dir != last_dir and not dir.is_zero_approx():
		queued = dir
	last_dir = dir
	var slices := maxi(1, ceili(dt * 100))
	for i in slices:
		_tick(dt / slices, dir, pressed and i == 0)
		if done:
			break
	if not done:
		_hud()
	queue_redraw()

func _tick(dt: float, dir: Vector2, pressed: bool) -> void:
	clock += dt
	fx.advance(dt)
	if delivered:
		wait -= dt
		if wait <= 0:
			_route()
		return
	if pressed or not dir.is_zero_approx():
		moving = true
	slow = maxf(0.0, slow - dt)
	cooldown = maxf(0.0, cooldown - dt)
	if pressed and cooldown <= 0:
		slow = 1.55
		cooldown = 5.0
		fx.ring(_spot(), TEAL, 105)
	var motion := dt * (0.18 if slow > 0 else 1.0)
	traffic += motion
	if moving:
		left -= dt
		if left <= 0:
			_miss(true)
			return
	wait -= dt
	if hop > 0:
		hop -= dt
		if hop > 0:
			return
		row = roundi((target.y - 24) / 48)
		x = target.x
		wait = 0.054
		if not _safe(row, x):
			_miss(false)
			return
		if row < best:
			score += 50
			best = row
		if row == 4:
			if checkpoint < 0:
				fx.caption(_spot(), "SAVED", TEAL)
			checkpoint = x
			if not stamp_taken and absf(x - STAMP[run - 1]) <= 24.1:
				stamp_taken = true
				score += 300
				fx.burst(_spot(), GOLD)
				fx.caption(_spot() + Vector2(0, 20), "STAMP  +300", GOLD)
		if row == 0 and absf(x - DEST[run - 1]) <= 24.1:
			_deliver()
			return
		fx.ring(_spot() + Vector2(0, 10), CREAM, 13, 0.18)
	elif row in [1, 2, 3]:
		x += motion * _speed(row)
		if x < 9 or x > 711:
			_miss(false)
			return
	elif not _safe(row, x):
		_miss(false)
		return
	if wait <= 0:
		var direction := dir if queued.is_zero_approx() else queued
		queued = Vector2.ZERO
		origin = _spot()
		target = (origin + direction * 48.0).clamp(Vector2(18, 24), Vector2(702, 456))
		if not direction.is_zero_approx() and not origin.is_equal_approx(target):
			hop = HOP

func _deliver() -> void:
	var bonus := 500 + int(left) * 25
	score += bonus
	delivered = true
	wait = 1.2
	fx.burst(_spot(), GOLD, 24)
	fx.ring(_spot(), GOLD, 72)
	fx.caption(_spot() + Vector2(0, 63), "MAIL  +%d" % bonus, GOLD)
	if run == 3:
		done = true
		score += lives * 300
		_hud()
		host.result(score, "All three sky routes delivered.", true)

func _miss(timeout: bool) -> void:
	lives -= 1
	fx.ring(_spot(), RED, 51)
	fx.burst(_spot(), RED, 17)
	fx.caption(_spot(), "TIME UP" if timeout else "-1", CREAM)
	if lives <= 0:
		done = true
		_hud()
		host.result(score, "Delivered %d of 3 parcels." % (run - 1), false)
		return
	if timeout:
		left = 37.0 - run * 3.0
	row = 4 if checkpoint >= 0 else 9
	x = checkpoint if checkpoint >= 0 else 360.0
	wait = 0.53
	hop = 0
	queued = Vector2.ZERO
	cooldown = 0
	slow = 0
	moving = false

func _skyline() -> void:
	draw_rect(Rect2(0, 0, 720, 480), SKY)
	for i in 12:
		draw_rect(Rect2(0, i * 36, 720, 36), SKY.lerp(Color("#d7818a"), i / 11.0))
	draw_circle(Vector2(156, 161), 77, Color("#edaa93"))
	for i in 14:
		var x0 := i * 56
		var y0 := 100 + (i * 151) % 212
		var color := Color("#484b77", 0.62)
		draw_rect(Rect2(x0, y0, 48, 480 - y0), color)
		draw_rect(Rect2(x0 + 7, y0 - 12, 28, 12), color)
		draw_line(Vector2(x0 + 12, y0 - 12), Vector2(x0 + 12, y0 - 36), color, 2)
		for j in range(y0 + 8, 440, 26):
			draw_rect(Rect2(x0 + 7, j, 26, 5), Color(CREAM, 0.13))
	for lane in range(1, 9):
		if lane == 4:
			continue
		var y := 24.0 + 48 * lane
		if lane > 4:
			draw_rect(Rect2(0, y - 24, 720, 48), Color("#201737", 0.48 if lane % 2 else 0.41))
			draw_dashed_line(Vector2(0, y + 23), Vector2(720, y + 23), Color(CREAM, 0.3), 1, 12)
		else:
			for side in [-1, 1]:
				draw_rect(Rect2(0, y - 2 + 9 * side, 720, 3), Color(INK, 0.4))
		var pitch: float = PITCH[lane]
		var at := -_offset(lane, 0)
		while at < 720 + pitch * 0.5:
			if lane > 4:
				_drone(Vector2(at, y), WIDTH[lane], signf(_speed(lane)))
			else:
				_tram(Vector2(at, y), WIDTH[lane], signf(_speed(lane)))
			at += pitch
	for roof in [0, 4, 9]:
		_roof(roof)

func _roof(lane: int) -> void:
	var y := lane * 48
	draw_rect(Rect2(0, y, 720, 48), INK)
	for i in 15:
		draw_rect(Rect2(1 + i * 48, y + 2, 46, 37), Color("#405a77"))
		draw_rect(Rect2(6 + i * 48, y + 5, 36, 2), Color("#607998"))
		draw_rect(Rect2(i * 48 + 4, y + 42, 18, 3), TEAL if i % 3 == 0 else Color("#365071"))
	for side in [10, 710]:
		draw_rect(Rect2(side - 4, y + 5, 8, 31), Color("#325764"))
		draw_circle(Vector2(side, y + 6), 3, TEAL)
	if lane == 4:
		draw_string(ThemeDB.fallback_font, Vector2(288, y + 27), "CHECKPOINT", HORIZONTAL_ALIGNMENT_CENTER, 144, 15, CREAM)
		if not stamp_taken:
			var p := Vector2(STAMP[run - 1], y + 21 + 2 * sin(clock * 5))
			draw_rect(Rect2(p - Vector2(11, 13), Vector2(22, 26)), INK)
			draw_rect(Rect2(p - Vector2(9, 11), Vector2(18, 22)), GOLD)
			draw_rect(Rect2(p - Vector2(6, 8), Vector2(12, 16)), INK, false, 1.5)
			draw_circle(p, 4, CREAM)
	elif lane == 0:
		var door: float = DEST[run - 1]
		draw_rect(Rect2(door - 29, 0, 58, 43), INK)
		draw_rect(Rect2(door - 26, 0, 52, 40), GOLD, false, 3)
		_envelope(Vector2(door, 20 + sin(clock * 7) * 2), 30)
		for side in [-1, 1]:
			var point := Vector2(door + 39 * side, 20)
			draw_polyline([point + Vector2(9 * side, -8), point, point + Vector2(9 * side, 8)], GOLD, 3)
	else:
		for center in [120, 600]:
			draw_string(ThemeDB.fallback_font, Vector2(center - 70, y + 27), "AIR POST", HORIZONTAL_ALIGNMENT_CENTER, 140, 16, CREAM)
			_envelope(Vector2(center - 55, y + 21), 19)

func _tram(p: Vector2, width: float, direction: float) -> void:
	draw_set_transform(p, 0, Vector2(direction, 1))
	draw_rect(Rect2(-width * 0.5, -15, width, 35), INK)
	draw_rect(Rect2(-width * 0.5, -16, width, 28), TEAL)
	draw_rect(Rect2(-width * 0.5 + 4, -13, width - 8, 22), Color("#1e958e"))
	for i in [-1, 0, 1]:
		var at: int = i * 26
		draw_polyline([Vector2(at - 3, -9), Vector2(at + 4, -2), Vector2(at - 3, 5)], TEAL, 3)
	for side in [-1, 1]:
		draw_rect(Rect2(width * 0.5 * side - 7, 6, 14, 11), INK)
		draw_rect(Rect2(width * 0.5 * side - 4, 10, 8, 4), CREAM)
	for i in range(8, int(width) - 14, 15):
		draw_rect(Rect2(i - width * 0.5, 14, 10, 3), TEAL)
	draw_set_transform(Vector2.ZERO, 0)

func _drone(p: Vector2, width: float, direction: float) -> void:
	var r := width * 0.5
	draw_set_transform(p, 0, Vector2(direction, 1))
	draw_line(Vector2(-r, 4), Vector2(-r - 15, 4), Color(GOLD, 0.42), 3)
	draw_colored_polygon([Vector2(-r, -9), Vector2(r - 15, -12), Vector2(r, 1),
			Vector2(r - 3, 13), Vector2(-r + 5, 14)], INK)
	draw_colored_polygon([Vector2(-r, -12), Vector2(r - 16, -14), Vector2(r, -1),
			Vector2(r - 4, 7), Vector2(-r + 5, 9)], RED)
	draw_rect(Rect2(-r + 8, -15, width - 24, 6), Color("#ff9986"))
	draw_colored_polygon([Vector2(r - 23, -10), Vector2(r - 15, -10), Vector2(r - 5, -1), Vector2(r - 23, -1)], INK)
	draw_rect(Rect2(r - 7, 2, 6, 4), CREAM)
	draw_rect(Rect2(-r - 3, -5, 7, 13), INK)
	draw_rect(Rect2(-r - 4, -3, 4, 9), GOLD)
	draw_polyline([Vector2(-r + 10, -6), Vector2(-r + 14, -1), Vector2(-r + 10, 4)], CREAM, 2)
	draw_set_transform(Vector2.ZERO, 0)

func _envelope(p: Vector2, width: float) -> void:
	var edge := Vector2(width * 0.5, width * 0.35)
	draw_rect(Rect2(p - edge, edge * 2), CREAM)
	draw_polyline([p - edge, p + Vector2(0, width * 0.08), p + Vector2(edge.x, -edge.y)], INK, 1.7)

func _draw() -> void:
	_skyline()
	if slow > 0:
		draw_rect(Rect2(0, 0, 720, 480), Color(TEAL, 0.09))
		draw_rect(Rect2(1, 1, 718, 478), TEAL, false, 3)
		draw_rect(Rect2(0, 473, 720 * slow / 1.55, 7), TEAL)
	var p := _spot()
	var lift := 0.0
	if hop > 0:
		var progress := 1.0 - hop / HOP
		p = origin.lerp(target, progress)
		lift = sin(progress * PI)
		draw_arc(target, 12, 0, TAU, 20, Color.WHITE, 1.5, true)
	draw_line(p + Vector2(-9, 10), p + Vector2(9, 10), Color(INK, 0.64), 5)
	p.y -= lift * 15 + 1.3 * sin(5.0 * clock)
	draw_set_transform(p, lift * last_dir.x * 0.21, Vector2.ONE * (1 + 0.15 * lift))
	for side in [-1, 1]:
		var ear := Vector2(11 * side, -19)
		draw_colored_polygon([Vector2(3 * side, -10), ear, Vector2(13 * side, -4)], INK)
		draw_rect(Rect2(7 * side - 3, 7, 7, 6), INK)
		draw_rect(Rect2(7 * side - 2, 8, 5, 3), GOLD)
	draw_rect(Rect2(-11, -7, 22, 17), INK)
	draw_rect(Rect2(-13, -12, 26, 15), INK)
	draw_rect(Rect2(-11, -11, 22, 14), Color("#ff9b39"))
	draw_rect(Rect2(-10, -7, 20, 6), INK)
	for side in [-1, 1]:
		draw_rect(Rect2(5 * side - 1, -6, 3, 4), CREAM)
	draw_rect(Rect2(-12, 1, 24, 4), GOLD)
	_envelope(Vector2(0, 6), 12)
	draw_set_transform(Vector2.ZERO, 0)
	fx.paint(self)
