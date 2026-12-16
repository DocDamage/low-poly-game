extends Control
# Local hot-seat billiards and 301. Table coordinates are independent of viewport scale.
const POCKETS=[Vector2(100,120),Vector2(500,120),Vector2(900,120),Vector2(100,520),Vector2(500,520),Vector2(900,520)]
const NUMBERS=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5]
var kind
var balls=[]
var score=[0,0]
var turn=0
var aim=0.
var power=.74
var moving=false
var scored=false
var scratch=false
var darts=[]
var cursor=Vector2.ZERO
var time=0.
var result=""
var winner=-1
var cam
var host

func start(camera,mode):
	cam=camera
	kind=mode
	host=CanvasLayer.new()
	host.layer=42
	cam.room.add_child(host)
	host.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if kind=="Pool":
		add_ball(Vector2(280,320))
		for col in 5:
			for row in col+1:add_ball(Vector2(655+col*19,320+(row-col*.5)*21))
	else:score=[301,301]
	cam.velocity=Vector3.ZERO

func add_ball(pos):
	balls.append({"p":pos,"v":Vector2.ZERO,"out":false})

func _input(e):
	if not visible or cam.main.hud.phone.visible:return
	get_viewport().set_input_as_handled()
	if e is InputEventMouseMotion:
		if kind=="Pool":aim+=e.relative.x*.004
		else:cursor=(cursor+e.relative*.85).limit_length(221)
	var k=e.keycode if e is InputEventKey and e.pressed and not e.echo else KEY_NONE
	var b=e.button_index if e is InputEventJoypadButton and e.pressed else -1
	if k in [KEY_ESCAPE,KEY_Q] or b==JOY_BUTTON_B:
		cam.wings.game=null
		host.queue_free()
	elif k in [KEY_SPACE,KEY_ENTER,KEY_E] or b==JOY_BUTTON_A or (e is InputEventMouseButton and e.pressed and e.button_index==1):shoot()

func shoot():
	if moving or winner>=0:return
	if kind=="Pool":
		balls[0].v=Vector2.from_angle(aim)*power*1640.
		scored=false
		moving=true
		return
	var pos=sight()
	var points=value(pos)
	darts.append(pos)
	var bust=points>score[turn]
	if not bust:score[turn]-=points
	result="Bust" if bust else str(points)+" points"
	if score[turn]==0:winner=turn
	elif bust or darts.size()>=3:
		turn=1-turn
		darts=[]
		cursor=Vector2.ZERO

func sight():
	return cursor+Vector2(sin(time*3.1),cos(time*4.3))*6.

func value(pos):
	var r=pos.length()
	if r>190:return 0
	if r<8:return 50
	if r<19:return 25
	var i=posmod(roundi((pos.angle()+PI/2)*10./PI),20)
	return NUMBERS[i]*(2 if r>178 else (3 if r>108 and r<120 else 1))

func physics(dt):
	var live=false
	for i in balls.size():
		var a=balls[i]
		if a.out:continue
		a.p+=a.v*dt
		a.v=a.v.move_toward(Vector2.ZERO,220.*dt)
		for hole in POCKETS:
			if hole.distance_to(a.p)<20.:
				a.out=true
				a.v=Vector2.ZERO
				if i==0:scratch=true
				else:
					scored=true
					score[turn]+=1
				break
		if a.out:continue
		for axis in 2:
			var q=clampf(a.p[axis],POCKETS[0][axis]+10,POCKETS[5][axis]-10)
			if q!=a.p[axis]:
				a.v[axis]*=-.84
				a.p[axis]=q
		for j in i:
			var b=balls[j]
			if b.out:continue
			var diff=a.p-b.p
			var d=diff.length()
			if d>=20.:continue
			var n=diff.normalized()
			a.p+=n*(20.-d)*.5
			b.p-=n*(20.-d)*.5
			var impulse=minf(0,(a.v-b.v).dot(n))*.97
			a.v-=n*impulse
			b.v+=n*impulse
		if a.v.length()>0.:live=true
	if live:return
	moving=false
	if scratch:
		for i in 22:
			var p=Vector2(280,140+i*17)
			if balls.all(func(a):return a.out or a.p.distance_to(p)>21.):
				balls[0].p=p
				break
		balls[0].out=false
	if not scored or scratch:turn=1-turn
	scratch=false
	if score.max()>=8:winner=score.find(score.max())

func _process(dt):
	time+=dt
	var stick=cam.pad.stick(JOY_AXIS_LEFT_X)+Input.get_vector("ui_left","ui_right","ui_up","ui_down")
	if moving:
		var n=ceili(minf(.08,dt)*240.)
		for i in n:
			if moving:physics(minf(.08,dt)/n)
	elif kind=="Pool":
		aim+=dt*stick.x*(.32 if Input.is_key_pressed(KEY_SHIFT) else 1.55)
		power=clampf(power-dt*stick.y*.56,.09,1.)
	else:cursor=(cursor+stick*dt*158.).limit_length(221)
	queue_redraw()

func caption(y,s):
	draw_string(ThemeDB.fallback_font,Vector2(0,y),s,HORIZONTAL_ALIGNMENT_CENTER,1000,21,Color.WHITE)

func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),Color("081022ef"))
	var zoom=minf(size.x/1000.,size.y/640.)
	draw_set_transform((size-Vector2(1000,640)*zoom)/2.,0,Vector2.ONE*zoom)
	caption(46,kind.to_upper()+"     /     P1  %d      P2  %d     /     "%score+("Player %d wins"%(winner+1) if winner>=0 else "Player %d"%(turn+1)))
	if kind=="Pool":
		draw_rect(Rect2(78,98,844,444),Color("a66a41"))
		draw_rect(Rect2(100,120,800,400),Color("136354"))
		for hole in POCKETS:draw_circle(hole,18,Color("09171e"))
		if not moving:
			draw_dashed_line(balls[0].p,balls[0].p+Vector2.from_angle(aim)*150,Color.WHITE,1.5)
			draw_line(balls[0].p-Vector2.from_angle(aim)*18,balls[0].p-Vector2.from_angle(aim)*132,Color("efba75"),5)
		for i in balls.size():
			var b=balls[i]
			if b.out:continue
			draw_circle(b.p,10,Color.WHITE if i==0 else Color.from_hsv(i*.19,.75,.94))
			if i>8:draw_line(b.p-Vector2(9,0),b.p+Vector2(9,0),Color.WHITE,5)
			draw_circle(b.p-Vector2(3,4),2,Color.WHITE)
		caption(579,"First to 8   •   Left / right aim   •   Up / down power  %d%%"%int(power*100))
	else:
		var c=Vector2(500,310)
		draw_circle(c,224,Color("192029"))
		for i in 20:
			var a=PI*i/10-PI/2
			for j in 4:
				var r=[184,149,114,63][j]
				draw_arc(c,r,a-PI/20,a+PI/20,15,Color(["bd373a","10755d","17202a","eee0ba"][i%2+2*(j%2)]),[12,58,12,90][j])
			draw_string(ThemeDB.fallback_font,c+Vector2.from_angle(a)*207-Vector2(16,-7),str(NUMBERS[i]),HORIZONTAL_ALIGNMENT_CENTER,32,19)
		draw_circle(c,19,Color("10755d"))
		draw_circle(c,8,Color("bd373a"))
		for d in darts:draw_circle(c+d,5,Color("f7ac41"))
		draw_arc(c+sight(),8,0,TAU,26,Color.CYAN,2)
		caption(579,"301   •   Reach zero exactly   •   Arrows / stick aim   •   "+result)
	caption(614,"Space / A to play         Q / B to leave")
