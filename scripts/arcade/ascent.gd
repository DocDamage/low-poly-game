extends Control
## Rooftop launch, moving kites and a steerable fabric wing.
const TITLE = "KITE LIFT"
const TAG = "Platform climb"
const TIP = "Steer • Space/A jumps, hold to glide • Dodge gulls"
const INK = Color("25284b")
const CREAM = Color("fff9db")
const GOLD = Color("ffdb4f")
const HUES = [Color("fb5b6e"),Color("02c5b0"),Color("ff953e"),Color("8f6bde")]
const SKY = [Color("258acf"),Color("805ab8"),Color("1b276d")]
const HORIZON = [Color("ffdebc"),Color("ffad7c"),Color("f094a6")]
const ROUTE = [124,267,405,555,426,276,123,269,418,558,414,269,118,262]
const HEIGHT = 88.0
const START = 428.0

var host
var ink = preload("res://scripts/arcade/b_ink.gd").new(self)
var stage := 1
var score := 0
var lives := 3
var clock := 0.0
var timer := 0.0
var high := 0
var goal := 8
var feet := Vector2.ZERO
var velocity := Vector2.ZERO
var camera_y := 0.0
var on_kite := 0
var coyote := 0.0
var buffer := 0.0
var grace := 0.0
var collected := {}
var face := 1
var gliding := false
var running := false
var over := false

func setup(target):
	host = target
	_start()
	_status()

func _start():
	goal = 6+2*stage
	timer = 28+stage*4
	high = 0
	camera_y = 0
	clock = 0
	collected.clear()
	lives = mini(lives+1,3)
	face = -1 if stage==2 else 1
	_respawn()
	running = false

func _respawn():
	on_kite = high
	feet = _kite(high)
	velocity = Vector2.ZERO
	coyote = 0.1
	buffer = 0.0
	grace = 2.1
	gliding = false

func _kite(i: int) -> Vector2:
	var x: float = ROUTE[i]
	if stage == 2:
		x = 720.0-x
	if i > 0 and i < goal and (i%3 == 0 or (stage>1 and i%2==1)):
		x += (12.0+5*stage)*sin(clock*(0.8+stage*0.31)+i*1.5)
	return Vector2(x,START-i*HEIGHT)

func _width(i: int) -> float:
	if i == 0 or i == goal:
		return 166.0
	return 154.0 - stage*13

func _gull(i: int) -> Vector2:
	var x := fposmod(124*i+clock*(102+stage*29+i*3),800.0)-40.0
	if i%2 == 1:
		x = 720-x
	return Vector2(x,START-i*HEIGHT-38+10*sin(2*clock+i))

func _star(i: int) -> Vector2:
	return _kite(i) + Vector2(0,-34+3*sin(4*clock+i))

func _status():
	host.text(TIP,"%06d   SKY %d/3   KITE %d/%d   LIFE %d   %ds" % [score,stage,high,goal,lives,ceili(timer)])

func _finish(won: bool):
	over = true
	host.result(score,"Above the skyline!" if won else "Sky %d  •  Reached kite %d of %d" % [stage,high,goal],won)

func _hit():
	lives -= 1
	ink.burst(feet-Vector2(0,camera_y+16),Color("ff4269"))
	if lives == 0:
		_finish(false)
	else:
		_respawn()

func _land(i: int):
	feet.y = _kite(i).y
	velocity.y = 0
	on_kite = i
	gliding = false
	coyote = 0.1
	if i > high:
		high = i
		score += 100*stage
		ink.burst(feet-Vector2(0,camera_y),CREAM)
		if i == goal:
			score += 10*ceili(timer)
			if stage == 3:
				_finish(true)
			else:
				stage += 1
				_start()

func _fly(dt: float, horizontal: float, held: bool):
	if on_kite >= 0:
		feet.x -= _kite(on_kite).x
	clock += dt
	if on_kite >= 0:
		feet.x += _kite(on_kite).x
	velocity.x = move_toward(velocity.x, horizontal*265.0, dt*1810)
	if absf(horizontal)>0.2:
		face = int(signf(horizontal))
	if buffer > 0 and coyote > 0:
		on_kite = -1
		velocity.y = -508.0
		buffer = 0
		coyote = 0
		ink.burst(feet-Vector2(0,camera_y),GOLD)
	buffer -= dt
	coyote -= dt
	feet.x = clampf(feet.x+velocity.x*dt,12,708)
	if on_kite>=0:
		if absf(feet.x-_kite(on_kite).x) > _width(on_kite)*0.5+6:
			on_kite = -1
		else:
			coyote = 0.1
	if on_kite < 0:
		gliding = held and velocity.y >= 0
		if gliding:
			velocity.y = move_toward(velocity.y, 106, dt*760)
		else:
			velocity.y = minf(velocity.y+dt*1090,620)
		var previous := feet.y
		feet.y += velocity.y*dt
		if velocity.y >= 0:
			for i in goal+1:
				var p := _kite(i)
				if previous<=p.y and feet.y>=p.y and absf(p.x-feet.x)<_width(i)*0.5+6:
					_land(i)
					break
	if over or not running:
		return
	# Landings, not jump peaks, advance the camera and set the recovery point.
	var target := minf(0.0, _kite(high).y-326)
	camera_y = lerpf(camera_y,target,1.0-exp(-dt*5))
	if feet.y-camera_y > 500:
		_hit()
		return
	var body := feet - Vector2(0,19)
	for i in range(1,goal):
		if not collected.has(i) and body.distance_to(_star(i))<27:
			collected[i] = true
			score += 60
			ink.burst(_star(i)-Vector2(0,camera_y),GOLD)
	for i in range(2,goal,5-stage):
		if grace<=0 and _gull(i).distance_to(body)<23:
			_hit()
			return

func step(dt: float, axis: Vector2, pressed: bool, held: bool, _secondary: bool):
	if over:
		return
	if pressed:
		buffer = 0.14
		running = true
	if absf(axis.x)>0.2:
		running = true
	ink.tick(dt)
	if running:
		timer -= dt
		grace -= dt
		if timer<=0:
			_finish(false)
			return
		var count := maxi(1,ceili(dt*100.0))
		for _n in count:
			_fly(dt/count,axis.x,held)
			if over:
				return
			if not running:
				break
	else:
		clock += dt
	_status()
	queue_redraw()

func _sky():
	ink.band(0,480,SKY[stage-1],HORIZON[stage-1])
	var sun := Vector2(572,88+stage*12)
	draw_circle(sun,65,Color(CREAM,0.1))
	draw_circle(sun,48,Color(CREAM,0.17))
	draw_circle(sun,39,CREAM)
	for i in 10:
		var p := Vector2(fposmod(165*i+clock*(4+i%5),900)-90,fposmod(i*131-0.18*camera_y,480))
		var c := Color(CREAM,0.27)
		draw_circle(p,19,c)
		draw_circle(p+Vector2(25,1),15,c)
		ink.box(p.x-44,p.y+5,94,9,c)
	for layer in 2:
		var tone := Color("796391") if layer == 0 else Color("494579")
		if stage==1:
			tone = tone.lerp(Color("38a8c8"),0.4)
		for i in 16:
			var x := 51*i-26*layer
			var y := 215.0+98*layer+fposmod(671*i+42*layer,96)-camera_y*(0.13+0.1*layer)
			if y>480:
				continue
			ink.box(x+7,y-11,23,12,tone)
			ink.box(x,y,48,480-y,tone)
			if i%4==0:
				ink.box(x+17,y-49,2,46,tone)
				draw_circle(Vector2(x+18,y-49),3,Color("ff567d"))
			for row in 6:
				for col in 4:
					if (i+row+col)%3>0 and y+row*17+16<480:
						ink.box(x+6+col*10,y+8+row*17,5,8,Color(CREAM,0.23))

func _platform(i: int, p: Vector2):
	var w := _width(i)*0.5
	if i == 0:
		ink.box(p.x-w,p.y,2*w,55,INK)
		ink.box(p.x-w,p.y,2*w,6,CREAM)
		for n in 6:
			ink.box(p.x-w+11+n*26,p.y+17,13,23,Color("fe9b72"))
		return
	var c: Color = HUES[(stage+i)%4] if i != goal else GOLD
	var tail := PackedVector2Array()
	for k in 10:
		tail.append(p+Vector2(k*2*sin(clock*3+i+0.6*k),31+k*4))
	draw_polyline(tail,INK,2)
	for k in [4,8]:
		ink.poly([-6,-4,0,-1,6,-4,6,4,0,1,-6,4],c,tail[k])
	ink.poly([-w,0,w,0,w-9,17,0,40,9-w,17],INK,p)
	ink.poly([3-w,3,w-3,3,w-12,15,0,36,12-w,15],c,p)
	ink.poly([1-w,1,0,1,0,35],Color(CREAM,0.32),p)
	ink.poly([-15,1,0,23,15,1],CREAM,p)
	ink.box(p.x-w,p.y-2,2*w,4,CREAM)
	if i == goal:
		draw_line(p,p+Vector2(0,-64),INK,3)
		ink.poly([0,-64,48,-52,0,-40],Color("ff496a"),p)
		ink.label(p+Vector2(20,-48),"TOP",12,CREAM,38)

func _pilot():
	var p := feet - Vector2(0,camera_y)
	draw_set_transform(p,0,Vector2(face,1))
	if grace>0:
		draw_circle(Vector2(0,-19),24,Color("fffbaa47"))
	ink.poly([-7,-23,-29,-28+sin(clock*11)*4,-23,-21,-28,-16,-7,-16],Color("ff415b"))
	for i in [-1,1]:
		ink.box(i*6-5,-11,10,11,INK)
		ink.box(i*6-4,-5,9,4,CREAM)
	ink.box(-10,-22,20,13,INK)
	ink.box(-8,-20,16,10,Color("04b7b0"))
	draw_circle(Vector2(0,-30),15,INK)
	draw_circle(Vector2(0,-30),13,GOLD)
	ink.box(-6,-34,20,10,INK)
	ink.box(1,-32,11,5,Color("6ee6fb"))
	ink.box(-12,-21,22,5,Color("ff415b"))
	if gliding:
		for i in [-1,1]:
			draw_line(Vector2(i*7,-16),Vector2(i*33,-48),INK,2)
		ink.poly([-44,-45,0,-63,44,-45,0,-50],INK)
		ink.poly([-40,-47,0,-61,40,-47,0,-52],Color("ff5272"))
		ink.poly([-12,-53,0,-61,12,-53,0,-52],CREAM)
	draw_set_transform(Vector2.ZERO)

func _bird(i: int, p: Vector2):
	var flap := 10*sin(10*clock+i)
	draw_set_transform(p,0,Vector2(-1 if i%2==1 else 1,1))
	ink.poly([-19,5,-25,-6,-6,-2,7,-8,14,-4,12,5,-6,10],INK)
	ink.poly([-12,0,-20,-17+flap,-3,-10+flap,5,2],Color("a32b57"))
	ink.poly([11,-4,24,1,11,4],Color("ff7953"))
	draw_circle(Vector2(7,-3),3,Color("ff565a"))
	draw_set_transform(Vector2.ZERO)

func _draw():
	_sky()
	var cam := Vector2(0,camera_y)
	for i in goal+1:
		var p := _kite(i)-cam
		if p.y < -90 or p.y > 550:
			continue
		_platform(i,p)
		if i>0 and i<goal and not collected.has(i):
			var s := _star(i)-cam
			draw_circle(s,15,Color(CREAM,0.23))
			ink.poly([0,-13,9,0,0,13,-9,0],Color("e17932"),s)
			ink.poly([0,-11,7,-1,0,10,-7,-1],GOLD,s)
			ink.poly([0,-11,0,2,-7,-1],CREAM,s)
	for i in range(2,goal,5-stage):
		_bird(i,_gull(i)-cam)
	_pilot()
	ink.sparks()
