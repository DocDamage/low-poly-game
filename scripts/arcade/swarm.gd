extends Control
## Glowroot. Severed links take root. The luminous flowers can be used
## as remote pulses before they grow back into a new hunting vine.

const TITLE := "GLOWROOT"
const TAG := "Swarm shooter"
const TIP := "Move • Hold Space/A to cut vines • Shift/X bursts flowers"
const MINT := Color("#5effbc")
const HONEY := Color("#ffdb69")
const INK := Color("#0b1329")
const ROOTS := [Color("#f75891"), Color("#bc76ff"), Color("#ff7860")]
const CENTER := Vector2(360, 240)

var host
var fx := preload("res://scripts/arcade/a_fx.gd").new()
var bug := CENTER
var vines: Array[Dictionary] = []
var seeds: Array[Dictionary] = []
var flowers: Array[Dictionary] = []
var score := 0
var lives := 4
var wave := 0
var time := 0.0
var grace := 0.0
var cooldown := 0.0
var fire_wait := 0.0
var rest := 0.0
var tilt := 0.0
var running := false
var done := false

func setup(target) -> void:
	host = target
	tilt = 0
	score = 0
	lives = 4
	wave = 0
	time = 0
	done = false
	running = false
	fx.clear()
	_sprout()
	_hud()
	queue_redraw()

func _sprout() -> void:
	wave += 1
	rest = 0
	fire_wait = 0
	cooldown = 0
	grace = 1.5
	bug = CENTER
	vines.clear()
	seeds.clear()
	flowers.clear()
	for i in wave + 1:
		var body: Array[Vector2] = []
		var base := Vector2(105 if i % 2 == 0 else 615, 90 if i < 2 else 390)
		for j in 6 + wave * 2:
			var p := base + Vector2((1 if i % 2 == 0 else -1) * 22 * j, 14 * sin(j * 0.7 + i))
			body.push_front(p)
		_grow(body, i, i * 1.9)
	fx.caption(bug + Vector2(0, 66), "GROTTO  0%d" % wave, MINT)

func _grow(body: Array[Vector2], hue: int, phase: float, sprouted := false) -> void:
	if not body.is_empty():
		vines.append({body=body, sprouted=sprouted, dir=body[0].direction_to(bug), hue=hue % ROOTS.size(),
				t=phase, speed=51.0 + wave * 16.0 + 26.0 / body.size()})

func _hud() -> void:
	var status := "READY" if cooldown <= 0 else "%.1fs" % cooldown
	var hint := TIP
	if not flowers.is_empty() and cooldown <= 0:
		hint = "Shift/X bursts all flowers before they grow back"
	host.text(hint, "%06d   GROTTO %d/3   LIFE %d   VINES %d   PULSE %s" % [
			score, wave, lives, vines.size(), status])

func step(dt: float, axis: Vector2, pressed: bool, held: bool, secondary: bool) -> void:
	if done:
		return
	if not running:
		if axis.is_zero_approx() and not (pressed or held or secondary):
			return
		running = true
	var slices := maxi(1, ceili(dt * 90))
	for i in slices:
		_tick(dt / slices, axis, held or (pressed and i == 0), secondary and i == 0)
		if done:
			break
	if not done:
		_hud()
	queue_redraw()

func _tick(dt: float, axis: Vector2, firing: bool, pulse: bool) -> void:
	fx.advance(dt)
	time += dt
	if rest > 0:
		rest -= dt
		if rest <= 0:
			_sprout()
		return
	bug = (bug + axis.limit_length() * dt * 250.0).clamp(Vector2(18, 18), Vector2(702, 462))
	tilt = move_toward(tilt, 0.4 * axis.x, dt * 4)
	grace -= dt
	cooldown = maxf(0, cooldown - dt)
	fire_wait -= dt
	if pulse and cooldown <= 0:
		_bloom()
	if firing and fire_wait <= 0 and not vines.is_empty():
		fire_wait = 0.195
		var closest := _closest(bug)
		seeds.append({p=bug, v=bug.direction_to(closest) * 480.0, life=1.6})

	for i in range(flowers.size() - 1, -1, -1):
		var flower := flowers[i]
		flower.life -= dt
		if flower.life <= 0:
			flowers.remove_at(i)
			var new_body: Array[Vector2] = [flower.p]
			_grow(new_body, flower.hue, time, true)
			fx.ring(flower.p, ROOTS[flower.hue], 29)

	for vine in vines:
		vine.t += dt
		var body: Array[Vector2] = vine.body
		var aim := body[0].direction_to(bug).rotated(0.65 * sin(vine.t * 3.5))
		vine.dir = vine.dir.lerp(aim, dt * 4.0).normalized()
		body[0] += vine.dir * vine.speed * dt
		body[0] = body[0].clamp(Vector2(10, 10), Vector2(710, 470))
		# Follow each link immediately ahead, keeping the spacing on tight turns.
		for i in range(1, body.size()):
			var link := body[i] - body[i - 1]
			body[i] = body[i - 1] + link.normalized() * 22.0
		for segment in body:
			if grace <= 0 and segment.distance_to(bug) < 18:
				_sting()
				if done:
					return
				break

	for i in range(seeds.size() - 1, -1, -1):
		var seed := seeds[i]
		seed.p += seed.v * dt
		seed.life -= dt
		if seed.life <= 0 or not Rect2(0, 0, 720, 480).has_point(seed.p):
			seeds.remove_at(i)
			continue
		if _strike(seed.p):
			seeds.remove_at(i)

	if vines.is_empty():
		rest = 1.3
		flowers.clear()
		seeds.clear()
		score += 300 * lives
		if wave == 3:
			done = true
			_hud()
			host.result(score, "All three grottos are glowing.", true)
		else:
			fx.caption(CENTER, "BLOOM  +%d" % (300 * lives), HONEY)

func _closest(p: Vector2) -> Vector2:
	var best := Vector2.INF
	for vine in vines:
		for point: Vector2 in vine.body:
			if p.distance_squared_to(point) < p.distance_squared_to(best):
				best = point
	return best

func _strike(p: Vector2) -> bool:
	for i in vines.size():
		var v := vines[i]
		var body: Array[Vector2] = v.body
		for j in body.size():
			if p.distance_squared_to(body[j]) > 15 * 15:
				continue
			vines.remove_at(i)
			_grow(body.slice(0, j), v.hue, v.t)
			_grow(body.slice(j + 1), v.hue, v.t + PI)
			# A regrown bud is a single link and can only sprout once.
			if not v.sprouted:
				flowers.append({p=body[j], life=6.5, hue=v.hue})
			fx.burst(body[j], ROOTS[v.hue])
			score += 130 if j == 0 else 80
			return true
	return false

func _bloom() -> void:
	cooldown = 3.6
	var centers: Array[Vector2] = [bug]
	for flower in flowers:
		centers.append(flower.p)
	flowers.clear()
	for p in centers:
		fx.ring(p, MINT, 78)
		fx.burst(p, MINT, 6)
	# Resolve all pulse circles against the same snapshot. Newly divided
	# vines are not eligible for a second hit from the same burst.
	var before := vines.duplicate()
	vines.clear()
	var count := 0
	for vine in before:
		var remaining: Array[Vector2] = []
		for segment: Vector2 in vine.body:
			var cut := false
			for center in centers:
				if center.distance_squared_to(segment) < 78 * 78:
					cut = true
					break
			if cut:
				_grow(remaining, vine.hue, vine.t, vine.sprouted)
				remaining = []
				fx.burst(segment, MINT, 6)
				count += 1
			else:
				remaining.append(segment)
		_grow(remaining, vine.hue, vine.t, vine.sprouted)
	if count > 0:
		score += 150 * count
		fx.caption(bug - Vector2(0, 19), "+%d" % (150 * count), MINT)

func _sting() -> void:
	lives -= 1
	grace = 1.7
	fx.ring(bug, HONEY, 74)
	fx.burst(bug, HONEY, 16)
	if lives <= 0:
		done = true
		_hud()
		host.result(score, "The vines reclaimed grotto %d." % wave, false)
	else:
		cooldown = 0
		for v in vines:
			v.dir = bug.direction_to(v.body[0])

func _cave() -> void:
	draw_rect(Rect2(0, 0, 720, 480), INK)
	for i in 11:
		draw_circle(CENTER, 415 - i * 35, Color("#0a6d73", 0.07))
	for i in 37:
		var x := i * 20.0
		var extent := 27 + 81 * pow(absf(x - 360) / 360, 2)
		var height := extent * (0.4 + 0.6 * absf(sin(i * 6.87)))
		for edge in [-1, 1]:
			var base := Vector2(x, 240 + edge * 240)
			var tip := base + Vector2(-11 + i % 4 * 7, -edge * height)
			draw_colored_polygon([base - Vector2(19, 0), base + Vector2(27, 0), tip], Color("#1e3354"))
			draw_colored_polygon([base - Vector2(19, 0), base, tip], Color("#112441"))
			if i % 3 == 0:
				draw_line(tip, tip + Vector2(0, -edge * 15), Color("#227470"), 2)
				draw_circle(tip + Vector2(0, -edge * 15), 3, Color("#4fa091"))
	for i in 40:
		var p := Vector2((i * 137) % 720 + 12 * cos(time + i), fposmod(i * 239 - time * (8 + i % 5), 480))
		draw_circle(p, 1.4 + sin(i + time * 2), Color(MINT, 0.32))
	for i in 9:
		var x := 30 + i * 87
		var y := 473 - 24 * (i % 2)
		draw_line(Vector2(x, y), Vector2(x + 5, 480), Color("#27517b"), 5)
		draw_arc(Vector2(x, y), 12, PI, TAU, 16, Color("#246877"), 8, true)
		draw_circle(Vector2(x - 7, y - 8), 2, Color("#86beb2"))

func _draw_vine(v: Dictionary) -> void:
	var body: Array[Vector2] = v.body
	var tint: Color = ROOTS[v.hue]
	if body.size() > 1:
		draw_polyline(PackedVector2Array(body), tint.darkened(0.55), 7, true)
	for j in range(body.size() - 1, -1, -1):
		var p := body[j]
		var dir: Vector2 = v.dir if j == 0 else p.direction_to(body[j - 1])
		draw_set_transform(p, dir.angle())
		if j == 0:
			draw_circle(Vector2.ZERO, 18, Color(tint, 0.21))
			for side in [-1, 1]:
				draw_colored_polygon([Vector2(2, 0), Vector2(16, side * 11), Vector2(-5, side * 10)], tint)
			draw_circle(Vector2.ZERO, 12, tint)
			draw_circle(Vector2(3, 0), 7, INK)
			draw_circle(Vector2(5, 0), 4, Color.WHITE)
			draw_circle(Vector2(6, 0), 2, INK)
		else:
			var r := 8.7 + 1.3 * cos(j + time * 5)
			for side in [-1, 1]:
				draw_colored_polygon([Vector2(-3, 0), Vector2(-8, side * 13), Vector2(5, side * 4)], tint.darkened(0.3))
			draw_circle(Vector2.ZERO, r, tint.darkened(0.22))
			draw_circle(Vector2(2, 0), r * 0.64, tint)
			draw_circle(Vector2(4, -2), 2.5, tint.lightened(0.8))
	draw_set_transform(Vector2.ZERO, 0)

func _draw() -> void:
	_cave()
	for f in flowers:
		var color := MINT if f.life > 1.4 else HONEY.lerp(ROOTS[f.hue], absf(sin(10 * time)))
		draw_circle(f.p, 16, Color(color, 0.12))
		for j in 5:
			var off := Vector2.from_angle(j * TAU / 5.0 + time) * 6
			draw_circle(f.p + off, 3.8, color)
		draw_circle(f.p, 4, INK)
		draw_arc(f.p, 13, -PI / 2, -PI / 2 + TAU * f.life / 6.5, 24, color, 1.5, true)
	for v in vines:
		_draw_vine(v)
	for seed in seeds:
		draw_line(seed.p, seed.p - seed.v * 0.03, Color(HONEY, 0.45), 6, true)
		draw_circle(seed.p, 4.5, HONEY)
		draw_circle(seed.p, 2.5, Color.WHITE)
	draw_set_transform(bug, tilt)
	draw_circle(Vector2.ZERO, 26, Color(HONEY, 0.11))
	draw_arc(Vector2.ZERO, 24, -PI * 0.5, -PI * 0.5 + TAU * (1 - cooldown / 3.6), 40, MINT, 1.5, true)
	if grace > 0:
		draw_arc(Vector2.ZERO, 29, 0, TAU, 40, Color(HONEY, absf(sin(time * 14))), 2.5, true)
	for side in [-1, 1]:
		var flap := Vector2(side * (13 + 4 * sin(time * 36)), -7)
		draw_line(Vector2(side * 5, -9), Vector2(side * 9, -17), HONEY, 2)
		draw_circle(Vector2(side * 9, -17), 2, HONEY)
		draw_line(Vector2.ZERO, flap, Color("#a6fff1"), 7, true)
		draw_circle(flap, 4, Color.WHITE)
		draw_circle(Vector2(10 * side, 5), 4, Color("#a6fff1"))
	draw_circle(Vector2(0, 6), 8, Color("#f19b41"))
	draw_circle(Vector2(0, 7), 6, HONEY)
	draw_circle(Vector2(0, -5), 10, HONEY)
	draw_rect(Rect2(-8, -9, 16, 8), INK)
	for side in [-1, 1]:
		draw_rect(Rect2(side * 4 - 1, -7, 2.5, 4), Color.WHITE)
	draw_set_transform(Vector2.ZERO, 0)
	fx.paint(self)
