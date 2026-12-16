extends Control
## A three-sector coastline sprint. Distances are metres and speed is m/s.
const TITLE = "SUNSET SHIFT"
const TAG = "Time trial"
const TIP = "Space/A or Up for gas • Down brakes • Cyan arrows boost"
const STAGES = ["COAST","CANYON","NIGHT"]
const INK = Color("18143a")
const LIGHT = Color("fff1be")
const MINT = Color("46fff1")
const CORAL = Color("ff6176")
const SKY = [Color("423185"),Color("7a2a69"),Color("141354")]
const HAZE = [Color("ff9776"),Color("ffbf74"),Color("b4419c")]
const CAR = [Color("f8af4f"),Color("6d8eea"),Color("984ea9"),Color("80cc93")]
const PATTERN = [1,-1,0,1,0,-1,1,-1,0,-1,1,0]
const HALF = 290.0
const HORIZON = 135.0
const DEPTH = 35.0
const FAR = 620.0
const LIMIT = 58.0

var host
var ink = preload("res://scripts/arcade/b_ink.gd").new(self)
var stage := 1
var score := 0
var bank := 0
var timer := 0.0
var clock := 0.0
var road := 0.0
var finish := 0.0
var speed := 0.0
var lateral := 0.0
var steering := 0.0
var turbo := 0.0
var impact := 0.0
var objects := []
var running := false
var over := false

func setup(target):
	host = target
	_start()
	_status()

func _start():
	timer = 25.0 + 3.0*stage
	finish = 720.0 + 300.0*stage
	road = 0.0
	speed = 0.0
	lateral = 0.0
	steering = 0.0
	turbo = 0.0
	impact = 0.0
	running = false
	objects.clear()
	var spacing := 125.0-15*stage
	for i in range(ceili((finish-100)/spacing)):
		objects.append({"lane":0.63*PATTERN[(i+stage*3)%12], "z":125.0+spacing*i, "id":i%4, "hit":false})
	for i in range(ceili((finish-90)/185.0)):
		objects.append({"lane":0.63*PATTERN[(i+stage)%12], "z":90.0+i*185.0, "id":-1, "hit":false})

func _status():
	host.text(TIP,"%06d   %s %d/3   %dm   %d km/h   %.1fs" % [
		score,STAGES[stage-1],stage,ceili(finish-road),roundi(speed*3.6),timer])

func _finish(won: bool):
	over = true
	host.result(score,"Three sectors cleared!" if won else "%s  •  %dm short of the line" % [STAGES[stage-1],ceili(finish-road)],won)

func _curve() -> float:
	return 0.76*sin(road*0.009 + stage*1.18) + 0.24*sin(road*0.021)

func _update(dt: float, axis: Vector2, throttle: bool):
	timer -= dt
	impact = maxf(0,impact-dt)
	turbo = maxf(0,turbo-dt)
	if axis.y>0.3:
		speed = move_toward(speed,0,dt*40)
		turbo = 0
	elif turbo>0:
		speed = move_toward(speed,81.0,dt*85)
	elif throttle:
		speed = move_toward(speed,LIMIT,dt*20)
	else:
		speed = move_toward(speed,0,dt*13)
	steering = move_toward(steering,axis.x,dt*7)
	var turn := _curve()*(0.49+stage*0.13)*pow(speed/LIMIT,1.6)
	lateral += (steering*2.0-turn)*dt*clampf(speed*0.11,0,1)
	lateral = clampf(lateral,-1.14,1.14)
	if absf(lateral)>0.96:
		speed = move_toward(speed,minf(speed,24.0),dt*60)
		turbo = 0.0
	road += speed*dt
	for o in objects:
		if o.hit:
			continue
		var pad: bool = o.id < 0
		if not pad:
			o.z += (12.0+stage*1.5)*dt
			if o.z > finish:
				o.hit = true
				continue
		var distance: float = o.z - road
		if distance>7:
			continue
		var gap := absf(o.lane-lateral)
		if distance < -7:
			o.hit = true
			if not pad:
				bank += 110 if gap<0.43 else 30
		elif pad and gap<0.31:
			o.hit = true
			turbo = 1.5
			bank += 200
			ink.burst(_project(0,lateral), MINT)
		elif not pad and gap<0.28 and impact<=0:
			o.hit = true
			speed *= 0.38
			turbo = 0
			impact = 0.72
			ink.burst(_project(0,lateral)-Vector2(0,28),CORAL)
	score = bank + floori(minf(road,finish))
	if road>=finish:
		score += ceili(maxf(timer,0)*100)
		bank = score
		if stage==3:
			_finish(true)
		else:
			stage += 1
			_start()
	elif timer <= 0:
		_finish(false)

func step(dt: float, axis: Vector2, pressed: bool, held: bool, _secondary: bool):
	if over:
		return
	clock += dt
	ink.tick(dt)
	var throttle := held or pressed or axis.y < -0.3
	if throttle:
		running = true
	if running:
		var count := maxi(1,ceili(dt*60))
		for k in count:
			_update(dt/count,axis,throttle)
			if over:
				return
			if not running:
				break
	_status()
	queue_redraw()

# Scale by reciprocal distance. Road geometry, traffic and brake marks all use this projection.
func _scale(z: float) -> float:
	return DEPTH/(DEPTH+z)

func _project(z: float, lane := 0.0) -> Vector2:
	var k := _scale(z)
	var bend := _curve()*210.0*(1-k)*(1-k)
	return Vector2(360.0 + bend + lane*HALF*k, HORIZON + 270.0*k)

func _strip(back: Vector2, front: Vector2, start: float, end: float, c: Color):
	var r := (back.y-HORIZON)*HALF/270.0
	var w := (front.y-HORIZON)*HALF/270.0
	ink.poly([back.x+start*r,back.y,back.x+end*r,back.y,front.x+end*w,front.y,front.x+start*w,front.y],c)

func _vista():
	ink.band(0,160,SKY[stage-1],HAZE[stage-1],48)
	for i in 36:
		var p := Vector2(fposmod(i*79-road*0.027,720),fposmod(i*133,75))
		draw_circle(p,0.9+0.55*sin(clock*3+i),Color(LIGHT,0.8))
	var sun := Vector2(510-70*sin(road*0.004),78.0)
	draw_circle(sun,68,Color("ff98391a"))
	draw_circle(sun,57,Color("ffbe783b"))
	draw_circle(sun,48,Color("ffdfa2") if stage<3 else Color("fad4ff"))
	for i in 7:
		ink.box(sun.x-48,sun.y+i*7,96,1+i*0.5,HAZE[stage-1])
	for layer in 2:
		for i in range(-1,16):
			var x := i*61.0 - fposmod(road*(layer+1)*0.04,61)
			var peak := 100+19*layer+20*cos((i+floorf(road*0.04*(layer+1)/61))*5.1)
			var c := Color("b9537b") if layer==0 else Color("64376e")
			ink.poly([x-61,153,x,peak,x+83,153],c)
			ink.poly([x-61,153,x,peak,x-12,peak+36],c.lightened(0.09))
	ink.band(148,480,Color("913c74"),Color("221640"),22)
	for i in 22:
		var x := fposmod(i*133-road*0.12,800)-40
		var h := 7.0+fposmod(i*157,27)
		var width := 13.0 + i%7
		ink.box(x,150-h,width,h,Color("382257"))
		ink.box(x+2,146-h,width*0.6,4,Color("382257"))
		for j in floori(h/6):
			ink.box(x+3+(j%2)*4,154-h+5*j,5,1.5,MINT if i%2 else CORAL)

func _highway():
	var back := _project(FAR)
	# Fixed screen spacing keeps shaded strips dense even near the camera.
	for y in range(151,489,4):
		var z := DEPTH*(270.0/(y-HORIZON)-1.0)
		var front := _project(z)
		var stripe := floori((z+road)/6.0)%2 == 0
		_strip(back,front,-1.09,1.09,CORAL if stripe else LIGHT)
		_strip(back,front,-1.0,1.0,Color("302750") if stripe else Color("332951"))
		for side in [-1,1]:
			_strip(back,front,side*0.969,side*0.986,Color("f892b1"))
			if stripe:
				_strip(back,front,side*0.319,side*0.342,Color("a189ae"))
		back = front
	for i in range(14,-1,-1):
		var z := i*44-fposmod(road,44)
		if z < -7:
			continue
		for side in [-1,1]:
			var p := _project(z,side*1.31)
			var k := _scale(z)
			if p.x< -90 or p.x>810:
				continue
			draw_set_transform(p,0,Vector2(k*side,k))
			ink.poly([-5,0,6,0,22,-117,10,-117],INK)
			for j in 5:
				var angle := -2.9 + j*0.75
				var d := Vector2.from_angle(angle)
				var origin := Vector2(15,-110)
				var ortho := d.orthogonal()
				var tip := origin+d*74+Vector2(0,23)
				draw_colored_polygon(PackedVector2Array([origin,origin+d*36+ortho*13,tip,origin+d*36-ortho*12]),INK)
			ink.box(-9,-26,21,6,MINT if side<0 else CORAL)
			draw_set_transform(Vector2.ZERO)

func _gate(z: float):
	var p := _project(z)
	var k := _scale(z)
	draw_set_transform(p,0,Vector2.ONE*k)
	for x in [-298,290]:
		ink.box(x,-166,8,166,LIGHT)
	ink.box(-298,-181,596,48,INK)
	for i in 24:
		for j in 2:
			ink.box(-288+i*24,-181+24*j,24,24,INK if (i+j)%2 else LIGHT)
	ink.box(-110,-181,220,48,INK)
	ink.label(Vector2(0,-146),"FINISH",33,LIGHT)
	draw_set_transform(Vector2.ZERO)

func _car(p: Vector2, k: float, color: Color, driver: bool):
	var roll := steering*0.052 if driver else 0.0
	if driver and impact>0:
		roll += impact*sin(clock*32)*0.23
	draw_set_transform(p,roll,Vector2.ONE*k)
	ink.box(-48,-7,96,9,Color("110d29bc"))
	for x in [-43,29]:
		ink.box(x,-22,14,22,INK)
		if driver and turbo>0:
			var flame := 30+14*sin(clock*37+x)
			ink.poly([x,-9,x+5,flame,x+15,-9],MINT)
			ink.poly([x+4,-9,x+5,flame*0.65,x+11,-9],Color.WHITE)
	ink.poly([-44,-9,-46,-33,-34,-37,-25,-55,25,-55,34,-37,46,-33,44,-9],INK)
	ink.poly([-43,-12,-43,-31,-31,-37,-22,-53,22,-53,31,-37,43,-31,43,-12],color)
	ink.poly([-29,-36,-20,-49,20,-49,29,-36],INK)
	ink.poly([-27,-37,-20,-48,12,-48,2,-37],Color("4d396f"))
	ink.box(-44,-31,88,4,color.lightened(0.32))
	ink.box(-40,-26,80,11,INK)
	for x in [-36,14]:
		ink.box(x,-24,22,7,Color("ff4766"))
		ink.box(x,-22,21,3,Color("ffdb92"))
	ink.box(-8,-19,16,7,LIGHT)
	ink.box(-39,-11,78,3,color.darkened(0.35))
	if driver:
		ink.box(-38,-37,76,4,INK)
		ink.box(-39,-39,78,3,MINT)
	draw_set_transform(Vector2.ZERO)

func _objects():
	if finish-road<FAR:
		_gate(finish-road)
	# The bright arrows sit on the tarmac, under every car.
	for obj in objects:
		var z: float = obj.z-road
		if obj.hit or obj.id>=0 or z< -7 or z>FAR:
			continue
		draw_set_transform(_project(z,obj.lane),0,Vector2.ONE*_scale(z))
		ink.box(-58,-38,116,52,Color("1b8b9f"))
		for j in 3:
			ink.poly([-51,2,0,-8,51,2,51,9,0,-1,-51,9],MINT,Vector2(0,-j*16))
		draw_set_transform(Vector2.ZERO)
	for i in range(objects.size()-1,-1,-1):
		var obj: Dictionary = objects[i]
		var z: float = obj.z-road
		if obj.hit or obj.id<0 or z< -7 or z>FAR or obj.z>finish:
			continue
		_car(_project(z,obj.lane),_scale(z),CAR[obj.id],false)

func _draw():
	_vista()
	_highway()
	_objects()
	_car(_project(0,lateral),1.0,CORAL,true)
	ink.sparks()
	ink.box(26,23,264,10,INK)
	ink.box(29,26,258*clampf(road/finish,0,1),4,MINT)
	draw_circle(Vector2(29+258*clampf(road/finish,0,1),28),5,LIGHT)
	if not running or impact>0 or turbo>0 or absf(lateral)>0.96:
		var msg := "HOLD GAS" if not running else "OFF ROAD"
		if impact>0:
			msg = "IMPACT"
		elif turbo>0:
			msg = "TURBO"
		ink.box(280,432,160,32,INK)
		ink.label(Vector2(360,455),msg,18,MINT if turbo>0 else LIGHT,160)
