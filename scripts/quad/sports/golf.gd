extends Node3D
const CLUBS=[["Driver",65.,14.],["Wood",57.,19.],["5 iron",46.,26.],["8 iron",36.,35.],["Wedge",28.,48.],["Putter",7.6,0.]]
const Swing=preload("res://scripts/quad/sports/golf_swing.gd")
const SHOTS=[["Normal",1.,0.],["Punch",.83,-12.],["Pitch",.63,12.],["Flop",.51,24.],["Chip",.34,-8.]]
var shot=0
var clubs=[]
var flag
var meter
var phase=""
var stick=Vector2.ZERO
var top=0.
var back=0.
var stick_error=0.
var peak_time=0.
var error=0.
var meter_time=0.
var target_power=1.
var shaping=false
var attack=0.
var loft_delta=0.
var takeaway=false
var practice=false
var paused=false
var help=false
var scout=false
var fast=false
var camera_id=0
var preview=false
var flag_timer=-1.
var zoom=20.
var zoom_out=0.
var zoom_in=0.
var tour
var holes
var limit
var index=0
var terrain
var ball
var player
var club
var hole
var pin
var wind
var strokes=0
var scores=[]
var velocity=Vector3.ZERO
var selected=0
var angle=0.
var power=.0
var curve=0.
var charging=false
var flying=false
var outcome=""
var done=false
var start
var follow
var swing=0.
var overview=false
var elapsed=0.
var par=0
var final=false
func setup(host,n,_g):
	tour=host
	limit=n
	holes=JSON.parse_string(FileAccess.get_file_as_string("res://data/locations/Links.json"))
	ball=tour.part("GolfBall")
	player=tour.person(37,tour.phone.main.life.trade.player())
	for j in CLUBS.size():clubs.append(tour.part("Club"+str(j)))
	flag=tour.part("Flagstick")
	tour.get_node("Reticle").hide()
	meter=Control.new()
	tour.add_child(meter)
	meter.mouse_filter=Control.MOUSE_FILTER_IGNORE
	meter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	meter.draw.connect(overlay)
	begin()
	step(0.,Vector2.ZERO)

func begin():
	if terrain:terrain.queue_free()
	terrain=tour.part("Links%02d"%index)
	hole=holes[index]
	pin=Vector3(hole.path[-1][0],.14,-hole.path[-1][1])
	wind=Vector3(sin(index*8.+1),0,cos(index*5.))*(1.5+index%5)
	ball.position=Vector3(0,.143,0)
	flag.position=pin-Vector3.UP*.05
	flag.show()
	strokes=0
	done=false
	outcome="Tee box"
	ready_ball()

func ready_ball():
	reset_motion()
	fast=false
	loft_delta=0.
	attack=0.
	flying=false
	start=ball.position
	var d=pin-start
	angle=atan2(d.x,-d.z)
	var dist=d.length()
	selected=0 if dist>204 else 1 if dist>159 else 2 if dist>120 else 3 if dist>78 else 4 if dist>13 else 5
	power=0.
	curve=0.
	velocity=Vector3.ZERO
	follow=ball.position
	player.show()
	choose_club(selected)

func lie(p):
	var y=-p.z
	var x=p.x
	if pin.distance_to(p)<11.:return "Green"
	if y< -20 or y> -pin.z+24 or absf(x)>210:return "Out"
	if hole.pond and Vector2(x,y).distance_to(Vector2(hole.pond[0],hole.pond[1]))<=hole.pond[2]:return "Water"
	for pit in hole.traps:
		if Vector2(x,y).distance_to(Vector2(pit[0],pit[1]))<pit[2]:return "Sand"
	for j in 4:
		var a=hole.path[j]
		var b=hole.path[j+1]
		if y<a[1] or y>b[1]:continue
		var u=(y-a[1])/(b[1]-a[1])
		var off=x-lerpf(a[0],b[0],u)
		var r=lerpf(a[2],b[2],u)
		if absf(off)<=r:return "Fairway"
		if hole.shore and off>r+8:return "Water"
	if hole.shore and y> -pin.z and p.distance_to(pin)>21:return "Water"
	return "Rough"

func controller(e):
	if e is InputEventJoypadMotion:
		match e.axis:
			JOY_AXIS_RIGHT_X,JOY_AXIS_RIGHT_Y:
				stick[e.axis-2]=e.axis_value
				if not shaping and not paused and not help and not scout:swing_input()
			JOY_AXIS_TRIGGER_LEFT:zoom_out=e.axis_value
			JOY_AXIS_TRIGGER_RIGHT:zoom_in=e.axis_value
			_:return false
		return true
	if not e is InputEventJoypadButton:return false
	var key={JOY_BUTTON_DPAD_UP:KEY_Q,JOY_BUTTON_DPAD_DOWN:KEY_E,JOY_BUTTON_DPAD_LEFT:KEY_Z,JOY_BUTTON_DPAD_RIGHT:KEY_C,JOY_BUTTON_LEFT_SHOULDER:KEY_SHIFT,JOY_BUTTON_RIGHT_SHOULDER:KEY_R,JOY_BUTTON_LEFT_STICK:KEY_V,JOY_BUTTON_RIGHT_STICK:KEY_T,JOY_BUTTON_X:KEY_X,JOY_BUTTON_Y:KEY_Y,JOY_BUTTON_B:KEY_F,JOY_BUTTON_A:KEY_SPACE,JOY_BUTTON_START:KEY_P,JOY_BUTTON_TOUCHPAD:KEY_H,JOY_BUTTON_BACK:KEY_H}.get(e.button_index,KEY_NONE)
	if key!=KEY_NONE:button(key,e.pressed)
	return true

func swing_input():
	if flying or done or phase!="" or overview or swing>0:return
	if stick.y>.27:
		if not takeaway:
			takeaway=true
			stick_error=0.
			peak_time=elapsed
		if stick.y>back:
			back=stick.y
			peak_time=elapsed
		stick_error=lerpf(stick_error,stick.x,.32)
	if takeaway and stick.y<-.52:
		power=target_power*back
		var tempo=clampf((elapsed-peak_time-.21)*.35,-.09,.09)
		begin_strike((stick.x+stick_error)*.12+tempo)

func choose_club(i):
	selected=posmod(i,CLUBS.size())
	for j in clubs.size():clubs[j].visible=j==selected
	club=clubs[selected]
	shot=0
	target_power=1.
	if selected==5:target_power=clampf(sqrt(2.*1.38*start.distance_to(pin))/7.6,.08,1.)
	preview=false

func reset_motion():
	phase=""
	back=0.
	takeaway=false
	charging=false
	meter_time=0.
	error=0.
	swing=0.
	power=0.
	preview=false
	flag_timer=-1.

func begin_strike(deviation):
	error=clampf(deviation,-.22,.22)
	phase="strike"
	meter_time=0.
	takeaway=false
	charging=false
	back=clampf(power,.06,1.)
	top=back
	preview=false
	scout=false
	overview=false

func button(k,pressed):
	if k==KEY_P and pressed:
		if paused:paused=false
		else:paused=true
		return
	if paused:
		if pressed and k==KEY_F:tour.finish()
		return
	if k==KEY_H and pressed:
		help=not help
		return
	if help:
		if pressed and k==KEY_F:help=false
		return
	if k==KEY_SHIFT:shaping=pressed
	if k==KEY_Y:fast=pressed and flying
	if final:return
	if done:
		if pressed and k==KEY_SPACE:
			index+=1
			begin()
		return
	if flying:
		if k==KEY_SPACE and pressed:fast=true
		return
	if pressed and k==KEY_R:
		reset_motion()
		ready_ball()
		scout=false
		overview=false
		outcome="Shot reset"
		return
	if phase=="strike" or swing>0:return
	if k==KEY_X and selected==5:
		if pressed:flag_timer=0.
		else:
			if flag_timer>=0 and flag_timer<.32:flag.visible=not flag.visible
			preview=false
			flag_timer=-1.
		return
	if k==KEY_SPACE:
		if pressed and phase=="" and not takeaway:
			overview=false
			scout=false
			phase="power"
			charging=true
			meter_time=0.
		elif not pressed and phase=="power":
			power=maxf(.04,back)*target_power
			phase="path"
			charging=false
			meter_time=0.
		elif pressed and phase=="path":
			error=(needle()-.5)*.22
			phase="contact"
			meter_time=0.
		elif pressed and phase=="contact":begin_strike(error+(needle()-.5)*.16)
	elif pressed and phase=="" and not takeaway:
		match k:
			KEY_Q,KEY_E:choose_club(selected+(1 if k==KEY_E else -1))
			KEY_Z,KEY_C:
				if selected!=5:shot=posmod(shot+(1 if k==KEY_C else -1),SHOTS.size())
			KEY_F:
				overview=not overview
				scout=false
			KEY_Y:
				scout=not scout
				overview=false
			KEY_T:
				practice=not practice
				ball.visible=not practice
			KEY_V:camera_id=(camera_id+1)%3

func needle():return pingpong(meter_time*1.55,1.)

func look(v):
	if not paused and not help and not flying and not done and phase=="" and not takeaway:angle+=v.x*.43

func launch():
	var spec=CLUBS[selected]
	var mode=SHOTS[shot]
	var loft=0. if selected==5 else deg_to_rad(clampf(spec[2]+mode[2]+loft_delta*10.+attack*4.,3.,76.))
	var loss={"Sand":.67 if selected<4 else .91,"Rough":.82}.get(lie(start),1.)
	var bearing=angle+error
	return (Vector3(sin(bearing),0,-cos(bearing))*cos(loft)+Vector3.UP*sin(loft))*spec[1]*power*loss*mode[1]

func hit():
	velocity=launch()
	strokes+=1
	swing=.96
	flying=true
	overview=false
	outcome="On line" if absf(error)<.025 else ("Pushed right" if error>0 else "Pulled left")
	elapsed=0.


func cup():
	done=true
	flying=false
	ball.position=pin
	scores.append(strokes)
	par+=int(hole.par)
	outcome="Holed in %d   /   Cross / A / Space next tee"%strokes
	if scores.size()==limit:
		final=true
		outcome="Final   %d shots   /   par %d   •   "%[scores.reduce(func(a,b):return a+b),par]+str(scores)
		tour.record("Golf "+str(limit),outcome)

func advance(dt):
	var old=ball.position
	if old.y>.144 or velocity.y>.01:
		velocity+=acceleration(velocity)*dt
	else:
		velocity.y=0.
		velocity=velocity.move_toward(Vector3.ZERO,dt*friction(old))
	ball.position+=velocity*dt
	if ball.position.y<=.144 and velocity.y<=0.:
		ball.position.y=.143
		var ground=lie(ball.position)
		if ground in ["Out","Water"]:
			ball.position=start
			strokes+=1
			outcome=ground+" • +1 penalty"
			ready_ball()
			return
		if velocity.y<-.82:
			velocity.y*=-.26
			velocity*=.25 if ground=="Sand" else .68
		else:velocity.y=0.
		if Geometry3D.get_closest_point_to_segment(pin,old,ball.position).distance_to(pin)<.19 and velocity.length()<4.5:
			cup()
			return
		if velocity.length()<.072:
			outcome=ground
			ready_ball()

func project_shot():
	var p=start
	var saved=power
	power=target_power
	var v=launch()
	power=saved
	var dots=[p]
	for j in 480:
		var dt=.025
		if p.y>.144 or v.y>.01:v+=acceleration(v)*dt
		else:v=v.move_toward(Vector3.ZERO,dt*friction(p))
		p+=v*dt
		if p.y<.143:
			p.y=.143
			if selected!=5:break
		if j%4==0:dots.append(p)
		if v.length()<.07:break
	dots.append(p)
	return dots

func acceleration(v):
	return Vector3.DOWN*9.81+wind*.24+Vector3(cos(angle),0,sin(angle))*curve*1.5-v*.038

func friction(p):
	return {"Green":1.38,"Fairway":3.1,"Sand":14.}.get(lie(p),6.1)

func inset():
	var factor=minf(.94,174./(-pin.z+20.))
	var origin=Vector2(meter.size.x-113,284)
	var bg=Rect2(origin-Vector2(88,202),Vector2(176,224))
	meter.draw_rect(bg,Color("0b1d2bf2"))
	var shift=Vector2(-pin.x*factor*.5,0.)
	origin+=shift
	var pts=PackedVector2Array()
	for pos in hole.path:
		pts.append(origin+Vector2(pos[0],-pos[1])*factor)
	meter.draw_polyline(pts,Color("6ea576"),maxf(9.,38*factor),true)
	for hazard in hole.traps:
		meter.draw_circle(origin+Vector2(hazard[0],-hazard[1])*factor,maxf(2.,hazard[2]*factor),Color("efd193"))
	if hole.pond:meter.draw_circle(origin+Vector2(hole.pond[0],-hole.pond[1])*factor,hole.pond[2]*factor,Color("49aacf"))
	var end=origin+Vector2(pin.x,pin.z)*factor
	meter.draw_circle(end,6,Color("bee89d"))
	meter.draw_circle(end,3,Color("eb534d"))
	var p=origin+Vector2(ball.position.x,ball.position.z)*factor
	if not flying and not done:
		var guide=Vector2(sin(angle),-cos(angle))*minf(52.,start.distance_to(pin)*factor)
		meter.draw_line(p,p+guide,Color("ffdb77"),2.)
	meter.draw_circle(p,4,Color.WHITE)
	meter.draw_string(ThemeDB.fallback_font,bg.position+Vector2(8,19),"NINE BELLS    /    %02d"%[index+1],HORIZONTAL_ALIGNMENT_LEFT,165,13,Color.WHITE)

func overlay():
	var canvas=meter
	var w=canvas.size.x
	var h=canvas.size.y
	if paused or help:
		var lines=["NINE BELLS     /     "+("PAUSED" if paused else "SHOT GUIDE"),
			"LS  Aim and set distance      •      D-pad  Club ↑ ↓   Shot ← →",
			"RS  Pull down, then push up through centre to swing",
			"Cross / A  Hold for power, let go, tap twice in the green",
			"L1 + LS  Draw or fade     •     L1 + RS  Loft and attack",
			"Triangle / Y  Scout or speed up flight     •     L2 / R2  Zoom",
			"Square / X  Toggle flag on green, hold for putt preview",
			"L3  Camera     •     R3  Practice     •     R1  Reset",
			"Circle / B  Course map     •     Options / Menu  Pause",
			"Options / P  Resume      •      Circle / B  Leave" if paused else "Touchpad / View / H  Close guide"]
		var z=minf(w/790.,h/585.)
		canvas.draw_set_transform(canvas.size*.5,0.,Vector2.ONE*z)
		canvas.draw_rect(Rect2(-360,-220,720,440),Color("081f2af7"))
		for i in lines.size():
			canvas.draw_string(ThemeDB.fallback_font,Vector2(-329,-172+i*39),lines[i],HORIZONTAL_ALIGNMENT_LEFT,670,19,Color("ffdc80") if i in [0,9] else Color.WHITE)
		return
	if not overview and not preview:inset()
	if done or flying:return
	var v=tour.camera
	if scout or overview or preview:
		var dots=project_shot()
		var last=null
		for p in dots:
			if v.is_position_behind(p):continue
			var pixel=v.unproject_position(p)
			if last!=null and (preview or overview):canvas.draw_line(last,pixel,Color("ffdd76"),3,true)
			last=pixel
		if last!=null:canvas.draw_arc(last,12,0,TAU,32,Color("fff997"),3,true)
	var point=Vector2(w*.5-150,h-140)
	canvas.draw_rect(Rect2(point-Vector2(9,30),Vector2(318,56)),Color("0c2433e3"))
	var timing=phase in ["path","contact"]
	var value=needle() if timing else back
	var text=phase.to_upper() if phase else ("PRACTICE" if practice else "READY")
	canvas.draw_string(ThemeDB.fallback_font,point+Vector2(0,-9),text+"     /     "+str(roundi(target_power*100))+"% target",HORIZONTAL_ALIGNMENT_LEFT,300,16,Color.WHITE)
	canvas.draw_rect(Rect2(point,Vector2(300,12)),Color("4e6973"))
	if not timing:canvas.draw_rect(Rect2(point,Vector2(value*300,12)),Color("efb650"))
	canvas.draw_rect(Rect2(point+Vector2(130 if timing else 283,0),Vector2(40 if timing else 17,12)),Color("5de4a6"))
	canvas.draw_line(point+Vector2(value*300,-3),point+Vector2(value*300,16),Color.WHITE,4)

func step(dt,move):
	meter.queue_redraw()
	if paused or help:return
	elapsed+=dt
	if swing>0:swing=maxf(0.,swing-dt)
	if flag_timer>=0:
		flag_timer+=dt
		preview=flag_timer>=.32
	if flying:
		if elapsed>.04:
			for j in (40 if fast else 8):
				if flying:advance(dt/8.)
		if elapsed>.87 and flying:
			player.hide()
			club.hide()
	elif not done and swing<=0:
		meter_time+=dt
		if phase=="power":back=clampf(meter_time*.94,.025,1.)
		elif phase=="strike":
			back=top*(1.-smoothstep(0.,.17,meter_time))
			if meter_time>=.17:
				phase=""
				if practice:
					swing=.96
					outcome="Practice   •   %d%%   /   %+.1f°"%[roundi(power*100),rad_to_deg(error)]
				else:hit()
		elif phase=="" and not takeaway:
			if shaping:
				curve=clampf(curve+move.x*dt,-1.,1.)
				loft_delta=clampf(loft_delta-stick.y*dt,-1.,1.)
				attack=clampf(attack+stick.x*dt,-1.,1.)
			else:
				angle+=dt*move.x*(.25 if selected==5 else .48)
				target_power=clampf(target_power-move.y*dt*.64,.04,1.)
			if scout:zoom=clampf(zoom+dt*(zoom_out-zoom_in)*36.,4.,76.)
	var dir=Vector3(sin(angle),0,-cos(angle))
	var side=Vector3(cos(angle),0,sin(angle))
	Swing.pose(self,dir,side)
	var p=ball.position
	if overview:
		tour.view((p+pin)*.5+Vector3.UP*maxf(28,p.distance_to(pin))+Vector3.BACK*.3,(p+pin)*.5)
	elif scout:
		var aim=project_shot().back()
		tour.view(aim-dir*zoom*.48+Vector3.UP*zoom,aim)
	elif flying and elapsed>.55:
		follow=follow.lerp(p,1.-exp(-dt*8.))
		tour.view(follow-dir*6+Vector3.UP*3.5,p+dir*3)
	elif done:tour.view(pin-dir*3+Vector3.UP*1.7,pin)
	elif camera_id==1:tour.view(start+side*3.65+Vector3.UP*1.18,start-side*.48+Vector3.UP*.73)
	elif camera_id==2 or preview:tour.view(start-dir*1.8+Vector3.UP*3.4,start+dir*1.8)
	else:tour.view(start-dir*3.2+side*.28+Vector3.UP*1.42,start+dir*4+Vector3.UP*.28)
	var stat="%s   /   %s    •    Wind %+.1f across  %+.1f along    •    Curve %+.1f   Loft %+.1f   Attack %+.1f"%[CLUBS[selected][0],SHOTS[shot][0],wind.dot(side),wind.dot(dir),curve,loft_delta,attack]
	tour.hud("%02d / %02d    %s    •    Par %d    •    %.1f m    •    %d strokes    •    %s"%[index+1,limit,hole.title,hole.par,p.distance_to(pin),strokes,outcome],stat)
	tour.panel.text=stat+"\nRS down then up   •   Cross / A / Space three-click   •   Touchpad / View / H help   •   Options / P pause   •   Esc exit"
