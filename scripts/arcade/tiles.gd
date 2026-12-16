extends Control
## Hop among floating flower beds. A frost front marks a row before it strikes.
const TITLE = "BLOOM HOP"
const TAG = "Isometric"
const TIP = "Hop to bloom every bed • Space/A spreads pollen • Dodge ice"
const DIRS = [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]
const STAGES = ["GLADE", "DELTA", "RIDGE"]
const OPEN = Color("459b97")
const BLOOM = Color("e3be50")
const ICE = Color("49baff")
const INK = Color("282057")
const LIGHT = Color("fff9ca")

var host
var ink = preload("res://scripts/arcade/b_ink.gd").new(self)
var stage := 1
var score := 0
var size_n := 5
var planted := 0
var clock := 0.0
var timer := 0.0
var running := false
var over := false
var beds := {}
var here: Vector2i
var destination: Vector2i
var jump := 0.0
var last := Vector2i.ZERO
var queued := Vector2i.ZERO
var buffer := 0.0
var chill := 0.0
var cooldown := 0.0
var wave := 0
var frost := 0.0
var face := 1.0

func setup(target):
	host = target
	_start()
	_status()

func _start():
	size_n = stage + 4
	timer = 34.0 + stage*5
	wave = 0
	frost = _period()
	cooldown = 0.0
	chill = 0.0
	jump = 0.0
	buffer = 0.0
	beds.clear()
	for x in size_n:
		for y in size_n:
			if stage == 2 and x in [1,4] and y in [1,4]:
				continue
			if stage == 3 and (Vector2i(x,y) in [Vector2i(2,1),Vector2i(4,5),Vector2i(1,4),Vector2i(5,2),Vector2i(2,3),Vector2i(4,3)]):
				continue
			beds[Vector2i(x,y)] = false
	here = Vector2i(0,size_n-1)
	destination = here
	beds[here] = true
	planted = 1
	running = false
	ink.bursts.clear()

func _status():
	var state := "POLLEN" if cooldown <= 0 else "POLLEN %ds" % ceili(cooldown)
	var hint := "Ice incoming! Leave the striped beds" if frost < 1.55 else TIP
	if chill > 0:
		hint = "Frozen! You lost 4 seconds. Replant the icy bed."
	host.text(hint,"%06d   %s %d/3   %d/%d   %ds   %s" % [score,STAGES[stage-1],stage,planted,beds.size(),ceili(timer),state])

func _period() -> float:
	return 5.3 - stage*0.55

func _in_frost(at: Vector2i) -> bool:
	var line := (3*(wave%2)+1+floori(wave/2.0))%size_n
	var index := at.x if wave%2==0 else at.y
	return index == line or (stage>=2 and index == (line+1)%size_n)

func _bed(at: Vector2i) -> Vector2:
	return Vector2(360,240) + Vector2((at.x-at.y)*(300.0/size_n), (at.x+at.y-(size_n-1))*(172.0/size_n))

func _plant(at: Vector2i):
	if not beds.has(at) or beds[at]:
		return
	beds[at] = true
	planted += 1
	score += 35*stage
	ink.burst(_bed(at), LIGHT)

func _finish(won: bool):
	over = true
	host.result(score, "Three gardens in full bloom!" if won else "%s  •  %d of %d in bloom" % [STAGES[stage-1],planted,beds.size()],won)

func _land():
	here = destination
	if frost <= 0 and _in_frost(here):
		_freeze()
	else:
		_plant(here)

func _freeze():
	timer -= 4.0
	chill = 0.6
	ink.burst(_bed(here),ICE)
	if beds[here]:
		planted -= 1
		beds[here] = false

func step(dt: float, axis: Vector2, pressed: bool, _held: bool, _secondary: bool):
	if over:
		return
	clock += dt
	ink.tick(dt)
	var input := Vector2i.ZERO
	if axis.length() > 0.3:
		if absf(axis.x) > absf(axis.y):
			input.x = int(signf(axis.x))
		else:
			input.y = int(signf(axis.y))
	if input != last and input != Vector2i.ZERO:
		queued = input
		buffer = 0.16
	last = input
	if pressed or input != Vector2i.ZERO:
		running = true
	if running:
		timer -= dt
		cooldown = maxf(0.0,cooldown-dt)
		chill = maxf(0.0,chill-dt)
		var before := frost
		frost -= dt
		if before > 0.0 and frost <= 0.0 and jump<=0.0 and _in_frost(here):
			_freeze()
		if frost < -0.42:
			wave += 1
			frost = _period()
		if timer <= 0:
			_finish(false)
			return
		if jump>0:
			jump = maxf(0.0,jump-dt/0.205)
			if jump == 0:
				_land()
		if pressed and cooldown <= 0 and chill <= 0:
			cooldown = 7.0
			var center := destination if jump>0 else here
			_plant(center)
			for d: Vector2i in DIRS:
				_plant(center+d)
			ink.burst(_bed(center),BLOOM)
		if planted == beds.size():
			score += ceili(timer)*10
			if stage == 3:
				_finish(true)
				return
			stage += 1
			_start()
		elif jump <= 0 and chill <= 0:
			var dir := queued if buffer>0 else input
			if dir != Vector2i.ZERO and beds.has(here+dir):
				buffer = 0
				destination = here+dir
				jump = 1.0
				face = signf(float(dir.x-dir.y))
		buffer -= dt
	_status()
	queue_redraw()

func _canopy():
	ink.band(0,480,Color("342358"),Color("955a8e"))
	draw_circle(Vector2(590,79),54,Color("ffecad22"))
	draw_circle(Vector2(590,79),40,Color("ffeabc"))
	for i in 66:
		var p := Vector2((i*127)%720,(i*i*19+8)%445)
		draw_circle(p,1+(i%3)*0.5,Color(LIGHT,0.55+0.4*sin(i+clock*2)))
	for i in 19:
		var x := i*41-8.0
		var h := 250+69*sin(1.8*i)
		ink.poly([-46,480,0,h,46,480],Color("492e63"),Vector2(x,0))
	for i in 12:
		var x := i*68-26.0
		var h := 310+45*cos(2.9*i)
		ink.poly([-80,480,0,h,80,480],INK,Vector2(x,0))
		for j in 5:
			ink.poly([-46,0, 0,-54, 46,0, 0,-12],INK,Vector2(x,h+50+j*27))
	for i in 24:
		var p := Vector2(32*i+8*cos(clock+i),426+27*sin(i*3+clock*0.6))
		draw_circle(p,5,Color("ffe4832e"))
		draw_circle(p,2,LIGHT)

func _draw_bed(at: Vector2i):
	var p := _bed(at)
	var w := 300.0/size_n - 1
	var h := 172.0/size_n - 1
	var ice := frost <= 1.55 and _in_frost(at)
	var c := BLOOM if beds[at] else OPEN
	var shade := Color("284466") if not beds[at] else Color("924456")
	if ice:
		shade = Color("2f4ea3")
		c = ICE.lerp(Color.WHITE,0.2+0.2*cos(12*frost)) if frost>0 else Color("d6f7ff")
	ink.poly([-w,0,0,h,0,h+19,-w,19],shade,p)
	ink.poly([0,h,w,0,w,19,0,h+19],shade.darkened(0.28),p)
	ink.poly([-w,0,0,-h,w,0,0,h],c,p)
	var edge := c.lightened(0.4)
	draw_polyline(PackedVector2Array([p+Vector2(-w,0),p+Vector2(0,-h),p+Vector2(w,0)]),edge,2.0)
	if ice:
		for i in [-0.5,0.0,0.5]:
			var a := p+Vector2(w*i,0)
			var d := Vector2(w,h)*(1.0-absf(i))*0.44
			draw_line(a-d,a+d,Color("3a7dd0"),4.0)
	if not beds[at]:
		ink.poly([-13,0,0,-7,13,0,0,7],Color("285585") if ice else Color("256073"),p)
		draw_circle(p,3,Color("8affdc"))
		if not ice:
			var side := 1 if (at.x+at.y)%2 else -1
			ink.poly([0,0,1,-6,9*side,-9,7*side,-3],Color("9ef0aa"),p)
			ink.poly([0,0,-6*side,-1,-8*side,-5,-3*side,-5],Color("74d792"),p)
	else:
		var center := p + Vector2(sin(clock*2+at.x+at.y)*2,-6)
		ink.poly([-17,-1,0,1,16,-4,10,7,-10,8],Color("66914b"),p)
		for i in 6:
			var petal := center+Vector2.from_angle(TAU*i/6)*8
			draw_circle(petal+Vector2.DOWN*2,6,Color("b14b6c"))
			draw_circle(petal,6,Color("ff7996") if (at.x+at.y)%2 else LIGHT)
		draw_circle(center,6,Color("d57640"))
		draw_circle(center+Vector2.UP,4,Color("ffda4a"))

func _moth():
	var p := _bed(here).lerp(_bed(destination),1.0-jump)
	var height := sin(jump*PI)
	draw_set_transform(p,0,Vector2(1,0.4))
	draw_circle(Vector2.ZERO,15-height*6,Color("18173277"))
	p.y -= height*30 + 18 + sin(clock*6)*2
	draw_set_transform(p,0,Vector2(face,1))
	if cooldown>6.42:
		draw_arc(Vector2.ZERO,(7-cooldown)*160,0,TAU,32,Color(LIGHT,0.7),3)
	for side in [-1,1]:
		var tip := Vector2(side*23,-9+sin(clock*16)*7)
		draw_line(Vector2(side*9,1),tip,INK,14)
		draw_line(Vector2(side*9,1),tip,Color("ff9ecd"),10)
		draw_line(Vector2(side*4,-11),Vector2(side*10,-23),INK,2)
		draw_circle(Vector2(side*10,-23),3,LIGHT)
	draw_circle(Vector2.ZERO,17,INK)
	draw_circle(Vector2.ZERO,14,Color("a0e4ff") if chill>0 else Color.WHITE)
	draw_circle(Vector2(3,1),10,INK)
	for i in [-1,1]:
		draw_circle(Vector2(4+i*4,0),2,Color.WHITE)
	ink.box(-9,10,20,5,Color("ff577d"))
	draw_set_transform(Vector2.ZERO)

func _draw():
	_canopy()
	for diagonal in (size_n*2-1):
		for x in size_n:
			var at := Vector2i(x,diagonal-x)
			if beds.has(at):
				_draw_bed(at)
	_moth()
	ink.sparks()
	# Control diagram follows the projected axes of the garden.
	var center := Vector2(83,73)
	draw_circle(center,62,Color("20194580"))
	for i in 4:
		var p := center + (_bed(DIRS[i])-_bed(Vector2i.ZERO)).normalized()*42
		draw_line(center,p,Color("c58cc7"),2)
		ink.label(p+Vector2(0,5),["UP","R","DN","L"][i],15,LIGHT,36)
	draw_circle(center,6,LIGHT)
	ink.label(Vector2(630,444),"ICE  %ds"%ceili(maxf(frost,0.0)),18,Color("b3efff"))
