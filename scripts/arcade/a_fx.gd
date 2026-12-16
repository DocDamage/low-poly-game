extends RefCounted
## Brief rings, fragments and score captions in cabinet coordinates.

var sparks: Array[Dictionary] = []
var rings: Array[Dictionary] = []
var captions: Array[Dictionary] = []

func clear() -> void:
	sparks.clear()
	rings.clear()
	captions.clear()

func burst(p: Vector2, tint: Color, count := 10) -> void:
	for i in count:
		var direction := Vector2.from_angle(i * 2.4)
		var speed := 65.0 + fmod(i * 77.0, 151.0)
		sparks.append({p=p, v=direction * speed, tint=tint, life=0.2 + (i % 5) * 0.06})

func ring(p: Vector2, tint: Color, radius: float, duration := 0.38) -> void:
	rings.append({p=p, tint=tint, radius=radius, t=0.0, duration=duration})

func caption(p: Vector2, label: String, tint: Color) -> void:
	p = p.clamp(Vector2(55, 50), Vector2(665, 465))
	captions.append({p=p, tint=tint, label=label, life=0.72})

func advance(dt: float) -> void:
	for i in range(sparks.size() - 1, -1, -1):
		var s := sparks[i]
		s.p += s.v * dt
		s.v *= exp(-3.0 * dt)
		s.life -= dt
		if s.life <= 0.0:
			sparks.remove_at(i)
	for i in range(rings.size() - 1, -1, -1):
		rings[i].t += dt / rings[i].duration
		if rings[i].t >= 1.0:
			rings.remove_at(i)
	for i in range(captions.size() - 1, -1, -1):
		captions[i].p.y -= dt * 48.0
		captions[i].life -= dt
		if captions[i].life <= 0.0:
			captions.remove_at(i)

func paint(canvas: Control) -> void:
	for wave in rings:
		var t: float = wave.t
		canvas.draw_arc(wave.p, wave.radius * (2.0 - t) * t, 0, TAU, 48,
				Color(wave.tint, 1.0 - t), 1.0 + 3.0 * (1.0 - t), true)
	for s in sparks:
		canvas.draw_line(s.p, s.p - s.v * 0.05, Color(s.tint, minf(1, s.life * 4)), 2.5, true)
	for c in captions:
		var a := minf(c.life * 4, 1)
		var start: Vector2 = c.p - Vector2(75, 0)
		canvas.draw_string(ThemeDB.fallback_font, start + Vector2(1, 2), c.label,
				HORIZONTAL_ALIGNMENT_CENTER, 150, 16, Color(0, 0.02, 0.1, a))
		canvas.draw_string(ThemeDB.fallback_font, start, c.label,
				HORIZONTAL_ALIGNMENT_CENTER, 150, 16, Color(c.tint, a))
