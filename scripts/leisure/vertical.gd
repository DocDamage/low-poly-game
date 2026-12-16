extends Node3D
## Event-local coordinates face -Z. Both doors open onto the south side of a street.
const Run = preload("res://scripts/leisure/vertical_run.gd")
const Wall = preload("res://scripts/leisure/vertical_wall.gd")
const MINT = "52efd0"
const GOLD = "ffb43f"
const INK = "162e40"
const WHITE = "fff4d4"
var host
var body
var course
var elapsed := 0.
var falls := 0
var done := false
var _focus := Vector3.ZERO
var _fill := OmniLight3D.new()

func setup(owner_host, mode:String):
	host = owner_host
	rotation.y = PI
	if mode == "parkour":
		position = Vector3(1436,0,711)
		course = Run.new()
	else:
		position = Vector3(1504,0,-983)
		course = Wall.new()
	body = host.actor(self)
	body.set_process(false)
	# Keep the athlete readable in the city's existing dusk and storm lighting.
	_fill.omni_range = 6.5
	_fill.light_energy = 1.7
	_fill.light_color = Color("ffe8c2")
	add_child(_fill)
	host.cam.projection = Camera3D.PROJECTION_PERSPECTIVE
	course.setup(self)
	step(0., Vector2.ZERO, false, false, false)

func step(dt:float, axis:Vector2, pressed:bool, held:bool, secondary:bool):
	if done: return
	course.step(dt, axis.limit_length(1.), pressed, held, secondary)

func finish(score:int, summary:String):
	if done: return
	done = true
	host.result(maxi(1,score), summary, true)

func box(size:Vector3, at:Vector3, color:String, glow:=false):
	return host.block(self, size, at, color, glow)

func beam(a:Vector3, b:Vector3, thickness:float, color:String, glow:=false):
	var bar = box(Vector3(thickness, a.distance_to(b), thickness), (a+b)*.5, color, glow)
	bar.quaternion = Quaternion(Vector3.UP, (b-a).normalized())
	return bar

func label(words:String, at:Vector3, height:float, color:=WHITE) -> Label3D:
	var sign := Label3D.new()
	sign.font_size = 48
	sign.pixel_size = height/48.
	sign.text = words
	sign.modulate = Color(color)
	sign.outline_modulate = Color(INK)
	sign.outline_size = 6
	sign.position = at
	add_child(sign)
	return sign

func camera(eye:Vector3, focus:Vector3, fov:float, dt:float):
	var cam:Camera3D = host.cam
	_fill.position = body.position+Vector3(-1.35,2.9,2.2)
	var weight := 1. if dt <= 0. else 1.-exp(-11.*dt)
	cam.global_position = cam.global_position.lerp(to_global(eye), weight)
	_focus = _focus.lerp(to_global(focus), weight)
	cam.fov = lerpf(cam.fov, fov, weight)
	cam.look_at(_focus)

## Solve in the joint parent's space so the resident's stature and build are preserved.
func plant(upper:Node3D, lower:Node3D, contact:Vector3, pole:Vector3, end_length:float):
	var base:Node3D = upper.get_parent()
	var delta := base.to_local(to_global(contact))-upper.position
	var axis := delta.normalized()
	if axis.is_zero_approx(): return
	var bend := (base.global_basis.inverse() * global_basis * pole).slide(axis).normalized()
	if bend.is_zero_approx(): return
	var a := lower.position.length()
	var d := clampf(delta.length(), absf(a-end_length)+.001, a+end_length-.001)
	var reach := (d*d + a*a - end_length*end_length)/(2.*d)
	var joint := axis*reach + bend*sqrt(maxf(0., a*a-reach*reach))
	upper.quaternion = Quaternion(Vector3.DOWN, joint.normalized())
	lower.quaternion = Quaternion(Vector3.DOWN, upper.basis.inverse()*(axis*d-joint).normalized())
