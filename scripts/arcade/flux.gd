extends Control
## Kites fan out, lock a dive path and regroup. Intercept inside the flux field
## to turn incoming stars back toward their nearest sender.

const TITLE := "FLUX PATROL"
const TAG := "Formation shooter"
const TIP := "Move • Hold Space/A to fire • Shift/X reflects stars"
const ICE := Color("#63f9ff")
const GOLD := Color("#ffbf54")
const PINK := Color("#ff5487")
const VIOLET := Color("#ac77fa")
const INK := Color("#0b0c29")

var host
var fx := preload("res://scripts/arcade/a_fx.gd").new()
var pilot := Vector2(360, 420)
var kites: Array[Dictionary] = []
var shots: Array[Dictionary] = []
var stars: Array[Dictionary] = []
var score := 0
var hull := 4
var wave := 0
var streak := 0
var chain := 0.0
var elapsed := 0.0
var fire_wait := 0.0
var star_wait := 0.0
var dive_wait := 0.0
var shield := 0.0
var recharge := 0.0
var grace := 0.0
var rest := 0.0
var roll := 0.0
var salvo := 0
var running := false
var done := false

func setup(target) -> void:
	host = target
	pilot = Vector2(360, 420)
	done = false
	running = false
	score = 0
	hull = 4
	wave = 0
	elapsed = 0
	grace = 0
	roll = 0
	fire_wait = 0
	fx.clear()
	_new_flight()
	_hud()
	queue_redraw()

func _new_flight() -> void:
	wave += 1
	streak = 0
	chain = 0
	rest = 0
	shield = 0
	recharge = 0
	salvo = 0
	shots.clear()
	stars.clear()
	kites.clear()
	star_wait = 1.1
	dive_wait = 2.0
	var columns := 5 + wave
	for row in 3:
		for col in columns:
			var kite := {row=row, col=col, wing=col - (columns - 1) * 0.5,
					p=Vector2.ZERO, t=-1.0, origin=Vector2.ZERO, target=Vector2.ZERO}
			kite.p = _slot(kite)
			kites.append(kite)
	fx.caption(Vector2(360, 295), "FLIGHT  0%d" % wave, ICE)

func _slot(kite: Dictionary) -> Vector2:
	var t := elapsed * (1.0 + 0.13 * wave)
	var wing: float = kite.wing
	var y: float = 53 + kite.row * 52 + 11 * sin(wing + t * 1.8)
	match wave:
		1: y += absf(wing) * 16
		2: y += (3.0 - absf(wing)) * 20
		3: y += 33 + 31 * sin(wing * 1.5 + t)
	return Vector2(360 + wing * (68 + cos(t) * 4) + (112 - 15 * wave) * sin(t + 0.34 * kite.row), y)

func _hud() -> void:
	var status := "READY" if recharge <= 0 else "%.1fs" % recharge
	host.text(TIP, "%06d   FLIGHT %d/3   HULL %d   x%d   FLUX %s" % [
			score, wave, hull, maxi(1, streak), status])

func step(dt: float, axis: Vector2, pressed: bool, held: bool, secondary: bool) -> void:
	if done:
		return
	if not running:
		if axis.is_zero_approx() and not (pressed or held or secondary):
			return
		running = true
	var slices := maxi(1, ceili(dt * 100))
	for i in slices:
		_tick(dt / slices, axis, held or (pressed and i == 0), secondary and i == 0)
		if done:
			break
	if not done:
		_hud()
	queue_redraw()

func _tick(dt: float, axis: Vector2, firing: bool, reflecting: bool) -> void:
	elapsed += dt
	fx.advance(dt)
	pilot = (pilot + axis.limit_length() * 350.0 * dt).clamp(Vector2(24, 310), Vector2(696, 446))
	roll = move_toward(roll, axis.x * 0.17, dt * 2.7)
	grace = maxf(0, grace - dt)
	if rest > 0:
		rest -= dt
		if rest <= 0:
			_new_flight()
		return
	fire_wait -= dt
	star_wait -= dt
	dive_wait -= dt
	shield = maxf(0, shield - dt)
	recharge = maxf(0, recharge - dt)
	chain -= dt
	if chain <= 0:
		streak = 0
	if reflecting and recharge <= 0:
		shield = 0.82
		recharge = 3.8
		fx.ring(pilot, ICE, 62)
	if firing and fire_wait <= 0:
		fire_wait = 0.123
		shots.append({p=pilot - Vector2(0, 19), v=Vector2(0, -610), flux=false})

	# Resolve passes first. Lock the target early enough for a clean sidestep.
	for i in range(kites.size() - 1, -1, -1):
		var k := kites[i]
		if k.t < 0.0:
			k.p = _slot(k)
			if dive_wait <= 0:
				k.t = 0.0
				k.origin = k.p
				k.target = pilot
				dive_wait = 3.1 - 0.5 * wave
		else:
			k.t += dt * (0.83 + 0.08 * wave)
			if k.t > 0.42:
				var f: float = (k.t - 0.42) / 0.85
				k.p = k.origin.lerp(k.target, f * f)
				if k.p.y > 510:
					k.t = -1.0
					k.p = _slot(k)
		if pilot.distance_to(k.p) < (62.0 if shield > 0 else 21.0):
			if shield > 0:
				_drop(i, true)
			else:
				k.t = -1.0
				k.p = _slot(k)
				_hit()
				if done:
					return

	if star_wait <= 0 and not kites.is_empty():
		star_wait = 0.94 - wave * 0.145
		var origin: Vector2 = kites[(salvo * 7 + 3) % kites.size()].p
		salvo += 1
		var dir := origin.direction_to(pilot)
		stars.append({p=origin, v=dir * (136 + wave * 29)})
		if wave > 1 and salvo % 3 == 0:
			for side in [-1, 1]:
				stars.append({p=origin, v=dir.rotated(0.23 * side) * 192.0})

	for i in range(stars.size() - 1, -1, -1):
		var star := stars[i]
		star.p += star.v * dt
		var distance := pilot.distance_to(star.p)
		if shield > 0 and distance < 57:
			var aim := Vector2.INF
			for k in kites:
				if pilot.distance_squared_to(k.p) < pilot.distance_squared_to(aim):
					aim = k.p
			if aim.is_finite():
				shots.append({p=star.p, v=star.p.direction_to(aim) * 510.0, flux=true})
			stars.remove_at(i)
			fx.burst(star.p, ICE, 6)
			score += 40
		elif distance < 14:
			stars.remove_at(i)
			_hit()
			if done:
				return
		elif not Rect2(-10, -10, 740, 500).has_point(star.p):
			stars.remove_at(i)

	for i in range(shots.size() - 1, -1, -1):
		var s := shots[i]
		s.p += s.v * dt
		if not Rect2(-10, -10, 740, 500).has_point(s.p):
			shots.remove_at(i)
			continue
		for j in range(kites.size() - 1, -1, -1):
			if s.p.distance_to(kites[j].p) < (30 if s.flux else 18):
				_drop(j, s.flux)
				shots.remove_at(i)
				break

	if kites.is_empty():
		stars.clear()
		shots.clear()
		score += hull * 250
		if wave == 3:
			done = true
			_hud()
			host.result(score, "Orbit clear. %d hull remaining." % hull, true)
		else:
			rest = 1.1
			fx.caption(Vector2(360, 260), "CLEAR  +%d" % (hull * 250), GOLD)

func _drop(index: int, reflected: bool) -> void:
	var k := kites[index]
	kites.remove_at(index)
	chain = 1.12
	streak = mini(5, streak + 1)
	var points := (220 if reflected or k.t >= 0.0 else 100) * streak
	score += points
	fx.burst(k.p, [PINK, VIOLET, GOLD][k.row], 14)
	fx.ring(k.p, ICE, 33)
	fx.caption(k.p, "+%d" % points, ICE if reflected else Color.WHITE)

func _hit() -> void:
	if grace > 0:
		return
	grace = 1.6
	hull -= 1
	streak = 0
	fx.burst(pilot, PINK, 20)
	fx.ring(pilot, PINK, 53)
	if hull <= 0:
		done = true
		_hud()
		host.result(score, "Patrol lost in flight %d." % wave, false)

func _backdrop() -> void:
	draw_rect(Rect2(0, 0, 720, 480), INK)
	for i in 28:
		draw_rect(Rect2(0, 202 + i * 10, 720, 10), INK.lerp(Color("#422967"), i / 28.0))
	for i in 120:
		var p := Vector2((i * 83 + 39) % 720, fmod(i * i * 41 + elapsed * (8 + (i % 7) * 6), 480))
		draw_rect(Rect2(p, Vector2(1.7, 1.7 + i % 3)), Color(ICE, 0.13 + (i % 5) * 0.1))
	# A ringed moon rising above the edge of the orbital dock.
	var moon := Vector2(563, 208)
	draw_circle(moon, 105, Color("#211948"))
	draw_arc(moon, 104, PI, TAU, 48, Color("#63428a"), 2, true)
	for i in 10:
		var side := sqrt(104.0 * 104.0 - i * i * 100)
		draw_rect(Rect2(563 - side, 208 + i * 10, side * 2, 8 - i * 0.7), Color("#41295d"))
	draw_line(Vector2(389, 271), Vector2(719, 169), Color("#63407d"), 5, true)
	draw_line(Vector2(374, 269), Vector2(715, 164), Color("#41295d"), 2, true)
	for i in range(-12, 13):
		draw_line(Vector2(360 + i * 34, 344), Vector2(360 + i * 112, 480), Color(VIOLET, 0.17), 1, true)
	for i in 9:
		var f := fmod(i + elapsed * 1.6, 9) / 9.0
		draw_rect(Rect2(0, 344 + 136 * f * f, 720, 1), Color(VIOLET, 0.21))
	for x in range(4, 720, 24):
		draw_rect(Rect2(x, 293, 8, 1), Color(ICE, 0.24))

func _draw_kite(k: Dictionary) -> void:
	var tint: Color = [PINK, VIOLET, GOLD][k.row]
	if k.t >= 0:
		if k.t <= 0.42:
			draw_dashed_line(k.origin, k.target, Color(PINK, 0.75), 2, 6)
			draw_arc(k.target, 22, 0, TAU, 24, PINK, 2, true)
		tint = Color.WHITE if k.t < 0.42 else PINK
	var flap := 5 * sin(elapsed * 5 + k.col)
	draw_set_transform(k.p, 0)
	draw_circle(Vector2.ZERO, 21, Color(tint, 0.11))
	for side in [-1, 1]:
		var tip := Vector2(side * (20 - k.row * 2), -10 + k.row * 6 + flap)
		var keel := Vector2(10 * side, 9)
		draw_colored_polygon([Vector2(0, -5), tip, keel, Vector2(0, 3)], tint.darkened(0.4))
		draw_line(Vector2(0, -5), tip, tint, 3, true)
		draw_line(tip, keel, tint, 2, true)
	draw_colored_polygon([Vector2(0, -12), Vector2(9, 0), Vector2(0, 14), Vector2(-9, 0)], tint)
	draw_colored_polygon([Vector2(0, -8), Vector2(6, 0), Vector2(0, 8), Vector2(-6, 0)], INK)
	draw_rect(Rect2(-4, -1, 8, 3), Color.WHITE)
	draw_set_transform(Vector2.ZERO, 0)

func _draw() -> void:
	_backdrop()
	for k in kites:
		_draw_kite(k)
	for s in shots:
		var tail: Vector2 = s.p - s.v.normalized() * 16
		draw_line(s.p, tail, Color(ICE, 0.3), 10, true)
		draw_line(s.p, tail, ICE, 4, true)
		draw_line(s.p, tail, Color.WHITE, 1.5, true)
		if s.flux:
			draw_circle(s.p, 7, ICE)
	for star in stars:
		draw_line(star.p, star.p - star.v * 0.1, Color(PINK, 0.5), 7, true)
		draw_circle(star.p, 10, Color(PINK, 0.26))
		draw_circle(star.p, 6, GOLD)
		draw_circle(star.p, 3, Color.WHITE)
	draw_set_transform(pilot, roll)
	if shield > 0:
		draw_circle(Vector2.ZERO, 55, Color(ICE, 0.12))
		draw_arc(Vector2.ZERO, 55, 0, TAU, 48, ICE, 3, true)
	if grace <= 0 or fmod(grace, 0.15) < 0.09:
		for side in [-1, 1]:
			var jet := Vector2(7 * side, 11)
			draw_line(jet, jet + Vector2(0, 13 + 5 * cos(elapsed * 38)), ICE, 4, true)
			draw_line(jet, jet + Vector2(0, 8), Color.WHITE, 2, true)
			draw_colored_polygon([Vector2(0, -24), Vector2(side * 9, 0), Vector2(side * 19, -2),
					Vector2(side * 23, 16), Vector2(0, 9)], Color("#defbff"))
			draw_colored_polygon([Vector2(0, -12), Vector2(side * 21, 14), Vector2(0, 6)], Color("#2eadde"))
			draw_line(Vector2(side * 19, -4), Vector2(side * 22, 12), ICE, 3)
		draw_colored_polygon([Vector2(0, -13), Vector2(5, 5), Vector2(-5, 5)], INK)
		draw_circle(Vector2.ZERO, 2.6, ICE)
	draw_set_transform(Vector2.ZERO, 0)
	fx.paint(self)
