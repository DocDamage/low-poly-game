extends RefCounted
## Immediate-mode drawing tools for the four illustrated cabinets.
var canvas: Control
var bursts := []

func _init(target: Control):
	canvas = target

func box(x: float, y: float, w: float, h: float, color: Color):
	canvas.draw_rect(Rect2(x, y, w, h), color)

func poly(points: Array, color: Color, offset := Vector2.ZERO):
	var path := PackedVector2Array()
	for i in range(0, points.size(), 2):
		path.append(Vector2(points[i], points[i+1]) + offset)
	canvas.draw_colored_polygon(path, color)

func band(top: float, bottom: float, start: Color, finish: Color, strips := 32):
	var dy := (bottom - top) / strips
	for k in strips:
		box(0, top + dy*k, 720, dy+0.5, start.lerp(finish, float(k)/(strips-1)))

func label(p: Vector2, message: String, size: int, color: Color, width := 130.0):
	canvas.draw_string(ThemeDB.fallback_font, p-Vector2(width*0.5,0), message,
		HORIZONTAL_ALIGNMENT_CENTER, width, size, color)

func burst(p: Vector2, color: Color):
	bursts.append([p, color, 0.0])

func tick(dt: float):
	for b in bursts:
		b[2] += dt
	while bursts.size() and bursts.front()[2] > 0.45:
		bursts.pop_front()

func sparks():
	for b in bursts:
		var t: float = b[2]/0.45
		for i in 10:
			var ray := Vector2.from_angle(TAU*i/10.0)
			var p: Vector2 = b[0] + ray * sqrt(t) * (29+11*(i%3)) + Vector2.DOWN * (24*t*t)
			var c: Color = b[1] if i%3 != 0 else Color.WHITE
			canvas.draw_line(p, p+ray*(1.0-t)*8.0, Color(c,1-t*t), 3.0)
