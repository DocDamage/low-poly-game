extends Control
## Drive two opposed paddles on one rail. Every fourth return or crystal
## hit charges a guided pass through the nearest remaining gold core.

const TITLE := "PRISM RELAY"
const TAG := "Twin paddles"
const TIP := "Break gold • Move both • Space/A serve • Shift/X pierce"
const INK := Color("#110e27")
const MINT := Color("#58f4dc")
const PINK := Color("#ff689f")
const GOLD := Color("#ffce51")
const PALETTE := [Color("#7866ff"), Color("#f259a9"), Color("#43cbd9")]
const LOW := 431.0
const HIGH := 49.0
const SPEED := 292.0
const COST := 4
const BOARDS := [
	[
		"...o.o...",
		".oGo.oGo.",
		"o.o.G.o.o",
		".oGo.oGo.",
		"...o.o..."
	],
	[
		".oG...Go.",
		"..oo.oo..",
		"Go.oGo.oG",
		"..oo.oo..",
		".oG...Go."
	],
	[
		"G..oGo..G",
		".oo.o.oo.",
		".oGoooGo.",
		".oo.o.oo.",
		"G..oGo..G"
	]
]

var host
var fx := preload("res://scripts/arcade/a_fx.gd").new()
var gems: Array[Dictionary] = []
var trail: Array[Vector2] = []
var score := 0
var lives := 5
var board := 0
var gold := 0
var power := 0
var combo := 0
var time := 0.0
var rest := 0.0
var pierce := 0.0
var half_width := 0.0
var bat := 360.0
var ball := Vector2(360, LOW)
var velocity := Vector2.ZERO
var serving := true
var done := false

func setup(cabinet) -> void:
	host = cabinet
	board = 0
	score = 0
	lives = 5
	time = 0
	done = false
	fx.clear()
	_rack()
	_hud()
	queue_redraw()

func _rack() -> void:
	board += 1
	rest = 0
	gold = 0
	power = 0
	half_width = 75.0 - board * 6.0
	gems.clear()
	for row in BOARDS[board - 1].size():
		var line: String = BOARDS[board - 1][row]
		for col in line.length():
			if line[col] == ".":
				continue
			var core := line[col] == "G"
			var p := Vector2(360 + 67 * (col - 4), 240 + 54 * (row - 2))
			var tint: Color = GOLD if core else PALETTE[(col + row + board) % 3]
			gems.append({p=p, core=core, color=tint})
			if core:
				gold += 1
	bat = 360.0
	_reset_ball()
	fx.caption(Vector2(117, 406), "RACK  0%d" % board, GOLD)

func _reset_ball() -> void:
	ball = Vector2(bat, LOW)
	serving = true
	velocity = Vector2.ZERO
	pierce = 0
	combo = 0
	trail.clear()

func _hud() -> void:
	var hint := TIP
	if serving:
		hint = "Aim with left/right • Space/A serves • Break every gold star"
	elif power == COST:
		hint = "Shift/X sends a piercing shot to the nearest gold star"
	host.text(hint, "%06d   RACK %d/3   BALLS %d   GOLD %d   CHARGE %d/%d" % [
			score, board, lives, gold, power, COST])

func step(dt: float, axis: Vector2, pressed: bool, _held: bool, secondary: bool) -> void:
	if done:
		return
	var slices := maxi(1, ceili(dt * 120))
	for i in slices:
		_tick(dt / slices, axis.x, pressed and i == 0, secondary and i == 0)
		if done:
			break
	if not done:
		_hud()
	queue_redraw()

func _aim() -> Vector2:
	return Vector2((360 - bat) * 0.0024 + 0.36 * cos(time * 2.5), -1).normalized()

func _tick(dt: float, steer: float, serve: bool, burst: bool) -> void:
	time += dt
	fx.advance(dt)
	if rest > 0:
		rest -= dt
		if rest <= 0:
			_rack()
		return
	bat = clampf(bat + steer * 565 * dt, half_width + 17, 703 - half_width)
	if serving:
		ball.x = bat
		if not serve:
			return
		serving = false
		velocity = _aim() * (SPEED + board * 17)
	if burst and power == COST and pierce <= 0:
		_focus()
	if pierce > 0:
		pierce = maxf(0.0, pierce - dt)
		if pierce <= 0:
			velocity = velocity.normalized() * 389.0
			_limit_slope()
	trail.push_front(ball)
	if trail.size() > 15:
		trail.pop_back()
	var old_y := ball.y
	ball += velocity * dt
	if ball.x < 23 or ball.x > 697:
		ball.x = clampf(ball.x, 23, 697)
		velocity.x *= -1
		fx.burst(ball, MINT, 4)
	# Test the crossed paddle plane once, even during a long display frame.
	if (old_y < LOW and ball.y >= LOW) or (old_y > HIGH and ball.y <= HIGH):
		if absf(ball.x - bat) <= half_width + 6:
			var offset := clampf((ball.x - bat) / half_width, -1, 1)
			var bounce := clampf(offset * 0.93 + steer * 0.16, -1.03, 1.03)
			# Preserve some sideways travel on a perfectly centered hit.
			if absf(bounce) < 0.11:
				bounce = 0.11 if velocity.x >= 0 else -0.11
			var speed := minf(420.0, velocity.length() + 7)
			var lower := ball.y >= LOW
			ball.y = LOW if lower else HIGH
			velocity = Vector2(sin(bounce), (-1 if lower else 1) * cos(bounce)) * speed
			combo = 0
			pierce = 0
			power = mini(COST, power + 1)
			fx.ring(ball, MINT if lower else PINK, 25, 0.24)
			fx.burst(ball, MINT if lower else PINK, 7)
	if ball.y < -8 or ball.y > 488:
		lives -= 1
		if lives <= 0:
			done = true
			_hud()
			host.result(score, "Relay ended with %d stars on rack %d." % [gold, board], false)
		else:
			fx.caption(ball, "BALL LOST", PINK)
			_reset_ball()
		return
	for i in range(gems.size() - 1, -1, -1):
		var gem := gems[i]
		if ball.distance_squared_to(gem.p) > 28 * 28:
			continue
		if pierce <= 0:
			var normal: Vector2 = gem.p.direction_to(ball)
			if velocity.dot(normal) < 0:
				velocity = velocity.bounce(normal)
			_limit_slope()
		_shatter(i)
		if gold == 0:
			score += 300 * lives
			if board == BOARDS.size():
				done = true
				_hud()
				host.result(score, "All 20 gold stars relayed.", true)
			else:
				rest = 1.2
				fx.caption(Vector2(360, 240), "CLEAR  +%d" % (300 * lives), GOLD)
			return

func _focus() -> void:
	var nearest := Vector2.INF
	for gem in gems:
		if gem.core and ball.distance_squared_to(gem.p) < ball.distance_squared_to(nearest):
			nearest = gem.p
	power = 0
	pierce = ball.distance_to(nearest) / 480.0 + 0.26
	velocity = ball.direction_to(nearest) * 480.0
	fx.ring(ball, GOLD, 46)
	fx.ring(nearest, GOLD, 38, pierce)

func _limit_slope() -> void:
	# A glancing reflection should always return toward a paddle.
	var speed := velocity.length()
	if absf(velocity.y) < speed * 0.38:
		velocity.y = speed * (0.41 if velocity.y >= 0 else -0.41)
		velocity = velocity.normalized() * speed

func _shatter(index: int) -> void:
	var gem := gems[index]
	gems.remove_at(index)
	combo = mini(5, combo + 1)
	var points := (250 if gem.core else 70) * combo
	score += points
	power = mini(COST, power + 1)
	if gem.core:
		gold -= 1
	fx.ring(gem.p, gem.color, 41)
	fx.burst(gem.p, gem.color, 15)
	fx.caption(gem.p, "+%d" % points, GOLD if gem.core else Color.WHITE)

func _arena() -> void:
	draw_rect(Rect2(0, 0, 720, 480), INK)
	for i in range(-12, 20):
		for side in [-1, 1]:
			var start := Vector2(60 * i, 0)
			draw_line(start, start + Vector2(side * 480, 480), Color("#272145"), 1, true)
	draw_circle(Vector2(360, 240), 182, Color("#27194a", 0.45))
	for r in [94, 136, 182]:
		draw_arc(Vector2(360, 240), r, 0, TAU, 72, Color("#392754"), 1.5, true)
	for side in [-1, 1]:
		var x: float = 360 + 345 * side
		draw_rect(Rect2(x - 8, 0, 16, 480), INK)
		draw_rect(Rect2(x - 2, 0, 4, 480), Color("#947cce"))
		for i in 10:
			draw_rect(Rect2(x - 4, 8 + i * 48, 8, 30), Color("#664dab"))
	for bank in [0, 1]:
		var y: int = 32 + bank * 416
		var tint := PINK if bank == 0 else MINT
		draw_rect(Rect2(18, y - 2, 684, 4), Color(tint, 0.18))
		draw_rect(Rect2(bat - half_width, y - 13, half_width * 2, 26), Color(tint, 0.13))
		draw_rect(Rect2(bat - half_width, y - 9, half_width * 2, 18), tint)
		draw_rect(Rect2(bat - half_width + 4, y - 5, half_width * 2 - 8, 10), INK)
		for i in COST:
			var px := bat + 20 * (i - 1.5)
			draw_rect(Rect2(px - 8, y - 3, 16, 6), GOLD if i < power else Color("#392b5a"))
		for side in [-1, 1]:
			var point := Vector2(bat + (half_width - 16) * side, y)
			draw_polyline([point + Vector2(-4 * side, -4), point, point + Vector2(-4 * side, 4)], Color.WHITE, 2)
		draw_line(Vector2(bat - half_width + 4, y), Vector2(bat + half_width - 4, y), Color(tint, 0.2), 1)

func _jewel(gem: Dictionary) -> void:
	var tint: Color = gem.color
	var p: Vector2 = gem.p
	var spin := time * 0.6 if gem.core else PI * 0.125
	var a := Vector2.from_angle(spin)
	if gem.core:
		draw_circle(p, 26 + sin(time * 5.0) * 2, Color(GOLD, 0.13))
	draw_circle(p + Vector2(0, 4), 22, INK)
	for i in 8:
		var b := a.rotated(TAU / 8)
		var shade := tint.lerp(INK, 0.36 + (a.y + a.x) * 0.22)
		draw_colored_polygon([p, p + a * 21, p + b * 21], shade)
		draw_line(p + a * 21, p + b * 21, tint, 1.8, true)
		a = b
	draw_circle(p, 12.5, tint)
	if gem.core:
		var star := PackedVector2Array()
		for i in 10:
			star.append(p + Vector2.from_angle(-PI / 2 + i * PI / 5) * (10.5 if i % 2 == 0 else 4.5))
		draw_colored_polygon(star, INK)
	else:
		draw_colored_polygon([p - Vector2(7, 0), p - Vector2(0, 8), p + Vector2(7, 0), p + Vector2(0, 8)], tint.darkened(0.36))
		draw_line(p - Vector2(6, 0), p - Vector2(0, 7), Color.WHITE, 1.5, true)

func _draw() -> void:
	_arena()
	for gem in gems:
		_jewel(gem)
	if serving:
		draw_dashed_line(ball, ball + _aim() * 86, Color(MINT, 0.88), 2, 6, true, true)
	if rest <= 0:
		var tint := GOLD if pierce > 0 else MINT if serving or velocity.y < 0 else PINK
		for i in trail.size():
			var scale_t := 1.0 - i / 15.0
			draw_circle(trail[i], 7 * scale_t, Color(tint, 0.45 * scale_t))
		draw_circle(ball, 15, Color(tint, 0.22))
		draw_circle(ball, 9, tint)
		draw_circle(ball, 6, Color.WHITE)
	fx.paint(self)
