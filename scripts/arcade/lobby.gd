extends Control
## One hand-painted marquee per cabinet. Draw in 1024 x 572 cabinet coordinates.
const NEON=["ff739e","4adcd4","ffb541","c597ff","85ef85","79aeff","ff9582","ffe482"]
const WHITE=Color("fffbeb")
const INK=Color("0b1022")
const PANEL=Color("161c37")
const LOGICAL=Vector2(1024,572)
var games
var records
var cursor=0
var seconds=0.
var launch:Callable
var canvas_scale=1.
var padding=Vector2.ZERO
var wait_stick=false
var font:Font

func setup(catalog,history,idx,action):
	games=catalog
	records=history
	cursor=idx
	launch=action
	font=get_theme_default_font()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	queue_redraw()

func _process(dt):
	seconds+=dt
	queue_redraw()

func move(step:int):
	cursor=posmod(cursor+step,games.size())
	queue_redraw()

func _input(e:InputEvent):
	if not is_visible_in_tree() or is_queued_for_deletion():return
	var start=false
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_A,KEY_LEFT:move(-1)
			KEY_S,KEY_DOWN:move(4)
			KEY_D,KEY_RIGHT:move(1)
			KEY_W,KEY_UP:move(-4)
			KEY_ENTER,KEY_SPACE: start=true
			_:return
	elif e is InputEventJoypadButton and e.pressed:
		match e.button_index:
			JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_DPAD_UP:move(4)
			JOY_BUTTON_DPAD_RIGHT:move(1)
			JOY_BUTTON_DPAD_LEFT:move(-1)
			JOY_BUTTON_A:start=true
			_:return
	elif e is InputEventJoypadMotion and e.axis in [JOY_AXIS_LEFT_X,JOY_AXIS_LEFT_Y]:
		if absf(e.axis_value)<.35:
			wait_stick=false
			return
		if wait_stick or absf(e.axis_value)<.65:return
		move(int(signf(e.axis_value)) if e.axis==JOY_AXIS_LEFT_X else 4)
		wait_stick=true
	else:return
	get_viewport().set_input_as_handled()
	if start:launch.call(games.keys()[cursor])

func _gui_input(e:InputEvent):
	if not e is InputEventMouse:return
	var local=(e.position-padding)/canvas_scale
	for i in games.size():
		if not card(i).has_point(local):continue
		cursor=i
		if e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
			accept_event()
			launch.call(games.keys()[i])
		break

func card(i:int):
	return Rect2(22+(i%4)*248,99+floori(i/4.)*190,236,176)

func line(words:String,at:Vector2,width:float,px:int,color:Color):
	draw_string(font,at,words,HORIZONTAL_ALIGNMENT_CENTER,width,px,color)

func _draw():
	canvas_scale=minf(size.x/LOGICAL.x,size.y/LOGICAL.y)
	padding=(size-LOGICAL*canvas_scale)*.5
	draw_rect(Rect2(Vector2.ZERO,size),INK)
	draw_set_transform(padding,0.,Vector2.ONE*canvas_scale)
	for i in 22:
		var x=(i*97)%1024
		var y=9+fposmod(78.*i+seconds*5.,548.)
		draw_circle(Vector2(x,y),1.4,Color("584982"))
	line("A F T E R G L O W",Vector2(3,56),1024,40,Color("dc337d"))
	line("A F T E R G L O W",Vector2(0,52),1024,40,WHITE)
	line("HIGH STREET    /    FREE PLAY    •    NEW AVALON",Vector2(0,80),1024,14,Color("74e6ef"))
	for i in games.size():
		var id=games.keys()[i]
		var spec=games[id]
		var r=card(i)
		var color=Color(NEON[i])
		var focus=i==cursor
		if focus:
			draw_rect(r.grow(5),Color(color,.19+.06*sin(seconds*4.)))
		draw_rect(r,PANEL.lightened(.1) if focus else PANEL)
		draw_rect(r,color if focus else Color("354063"),false,3. if focus else 1.)
		draw_rect(Rect2(r.position+Vector2(0,0),Vector2(r.size.x,4)),color)
		line("%02d    /    "%(i+1)+spec.TAG.to_upper(),r.position+Vector2(0,25),236,13,color)
		badge(i,r.position+Vector2(118,73+sin(seconds*3+i)*int(focus)*4),color)
		line(spec.TITLE,r.position+Vector2(0,133),236,20,WHITE)
		var record=records.get(id,{})
		line(("HI   %06d"%record.best if record.has("best") else "INSERT CREDIT"),r.position+Vector2(0,158),236,14,color)
	var chosen=games[games.keys()[cursor]]
	line(chosen.TIP,Vector2(0,506),1024,19,WHITE)
	line("ARROWS   /   SELECT         SPACE   /   PLAY         ESC   /   LEAVE",Vector2(0,544),1024,14,Color("90afcb"))

func badge(i:int,p:Vector2,c:Color):
	var pale=Color(c,.38)
	match i:
		0:
			for x in [-36,0,36]:
				var center=p+Vector2(x,-10+abs(x)*.3)
				draw_colored_polygon([center+Vector2(-14,2),center+Vector2(0,-12),center+Vector2(14,2),center+Vector2(0,14)],c)
				draw_circle(center,5,INK)
			draw_line(p+Vector2(0,11),p+Vector2(0,28),WHITE,3)
		1:
			for j in 3:
				draw_arc(p,11+j*10,.9+1.6*j,5.97+1.6*j,30,c,5)
			draw_circle(p+Vector2(18,14),6,WHITE)
		2:
			for j in 4:
				draw_rect(Rect2(p+Vector2(j*27-51,14-j*9),Vector2(19,32)),pale)
			draw_arc(p,31,PI,TAU,24,c,3)
			draw_rect(Rect2(p+Vector2(-10,-33),Vector2(20,14)),WHITE)
		3:
			for j in 3:
				for k in 3:
					var q=p+Vector2((k-j)*20,(k+j-2)*11)
					draw_colored_polygon([q+Vector2(-18,0),q+Vector2(0,-10),q+Vector2(18,0),q+Vector2(0,10)],c if j!=k else WHITE)
		4:
			for j in 10:
				var pt=p+Vector2((j-4.5)*11,17*sin(j*.72+seconds))
				draw_circle(pt,7,c)
				draw_circle(pt,3,INK)
		5:
			draw_polyline([p+Vector2(0,-20),p+Vector2(0,7),p+Vector2(-10,17),p+Vector2(8,29)],WHITE,2.)
			draw_colored_polygon([p+Vector2(-35,0),p+Vector2(0,-30),p+Vector2(35,0),p+Vector2(0,13)],c)
			draw_line(p+Vector2(0,-30),p+Vector2(0,13),WHITE,3)
		6:
			draw_polyline([p+Vector2(-37,25),p+Vector2(0,-30),p+Vector2(37,25),p+Vector2(-37,25)],c,4)
			draw_line(p+Vector2(-56,4),p,WHITE,3)
			for j in 3:draw_line(p,p+Vector2(56,-16+j*15),Color(NEON[j]),3)
		7:
			for j in 7:draw_line(p+Vector2(-27+j,-26+j*6),p+Vector2(27-j,-26+j*6),c,3)
			for side in [-1,1]:
				draw_line(p+Vector2(10*side,8),p+Vector2(48*side,32),WHITE,3)
