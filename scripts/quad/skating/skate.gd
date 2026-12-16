extends Node3D
const Deck=preload("res://scripts/quad/skating/deck.gd")
# Ordered by numpad direction, with 5 for neutral. Left stick, D-pad and WASD share this table.
const FLIP_KEYS=["","Varial kickflip","Pop shove-it","Varial heelflip","Kickflip","Kickflip","Heelflip","Hardflip","Impossible","Inward heelflip"]
const GRAB_KEYS=["","Benihana","Tailgrab","Airwalk","Melon","Indy","Indy","Japan","Nosegrab","Madonna"]
const RAIL_KEYS=["","Feeble","5-0","Smith","Noseslide","50-50","Tailslide","Overcrook","Nosegrind","Crook"]
const GRABS={"Melon":[0,.08,.41,.15],"Indy":[1,.11,-.47,.09],"Nosegrab":[1,.54,.19,.56],"Tailgrab":[0,-.55,-.21,-.32],"Japan":[0,.36,.81,.35],"Madonna":[1,.62,-.58,.3],"Benihana":[0,-.63,.74,-.29],"Airwalk":[1,.28,.13,.45]}
const GRINDS={"50-50":[0.,0.],"Noseslide":[1.57,-.13],"Tailslide":[-1.57,.13],"Nosegrind":[0.,-.24],"5-0":[0.,.24],"Overcrook":[.57,-.22],"Crook":[-.57,-.22],"Feeble":[.49,.14],"Smith":[-.49,.14]}
const SPOTS=[["Street spine",-57,-73],["Cashew • deep end",-68,69],["Cashew • waist",-41,10],["Halfpipe",44,42],["Triple quarters",47,-57],["Pyramid",-5,-60],["Stair rail",-33,-59],["Transition boxes",-55,-30],["Rainbow rail",25,-67],["Board shop",0,-73]]
var tour
var player
var stats
var rig=Deck.new()
var panel
const Sites=preload("res://scripts/quad/sites.gd")
var space=preload("res://scripts/world/parkour_space.gd").new()
var street=false
var start_point
var start_yaw
var rails=[]
var mode=""
var selected=0
var style
var p=Vector2.ZERO
var y=0.
var yaw=0.
var speed=0.
var pushing=false
var air=false
var vy=0.
var velocity=Vector2.ZERO
var flight=0.
var spin=0.
var action=""
var duration=.42
var action_age=0.
var charge=0.
var impact=1.
var line=-1
var segment=0
var line_progress=0.
var line_dir=1
var cooldown=0.
var manual=0
var last_tap=0
var tap_time=0.
var balance=0.
var drift=0.
var score=0.
var chain=[]
var window=0.
var text=""
var notice=0.
var elapsed=0.
var orbit=0.
var elevation=.38
var trigger=false
var escape_vert=false
var ignore_release=false
var vert=false
var vert_dir
var shop_angle=0.
var last_dir=0
var previous_cam=Vector3.ZERO
var active_spot=0

func setup(host,_n,_goal):
	tour=host
	player=tour.phone.main.life.trade.player()
	stats=player.get_or_add("kickturn",{"style":Deck.DEFAULT.duplicate(),"best":0,"score":0})
	style=stats.style.duplicate()
	var park=load("res://data/locations/Kickturn.glb").instantiate()
	add_child(park)
	add_child(rig)
	rig.load_parts(park)
	rig.install(style)
	rig.rider=tour.person(37,player)
	rig.rider.reparent(rig,false)
	rig.rider.set_process(false)
	var plan=Sites.park()
	for row in plan.rails:
		var points=PackedVector3Array()
		for a in row[1]:points.append(Vector3(a[0],a[2],-a[1]))
		rails.append(points)
	panel=Label.new()
	tour.add_child(panel)
	panel.position=Vector2(24,88)
	panel.add_theme_font_size_override("font_size",18)
	panel.add_theme_stylebox_override("normal",UITheme.box(Color("101a29f5"),Color("d1f43e"),8,17))
	panel.hide()
	var sign=Label3D.new()
	add_child(sign)
	sign.text="K I C K T U R N     /     D E C K   L A B"
	sign.position=Vector3(0,4.56,75.59)
	sign.rotation.y=PI
	sign.modulate=Color("ddf748")
	sign.font_size=72
	sign.pixel_size=.009
	var vendor=tour.person(401)
	vendor.position=Vector3(0,0,78.2)
	tour.camera.environment=tour.phone.main.editor.env.environment
	street=tour.shared
	if street:
		space.swim_enabled=true
		space.scan(tour.phone.cam,tour.phone.cam.current)
	if street and _n==-1:
		var local=tour.scene.to_local(tour.phone.cam.current)
		start_point=Vector2(local.x,-local.z)
		start_yaw=tour.phone.cam.heading
		y=local.y
		reset(-1)
	else:reset(0)

func reset(i):
	active_spot=i
	cooldown=0.
	last_tap=0
	last_dir=0
	tap_time=0.
	drift=0.
	vy=0.
	p=start_point if i<0 else Vector2(SPOTS[i][1],SPOTS[i][2])
	y=height(p)
	yaw=start_yaw if i<0 else PI if i in [1,9] else -PI/2 if i==8 else 0.
	speed=0.
	air=false
	vert=false
	charge=0.
	manual=0
	line=-1
	spin=0.
	action=""
	balance=0.
	orbit=0.
	impact=1.
	previous_cam=Vector3.ZERO
	chain.clear()
	score=0.
	window=0.
	rig.rider.show()
	mode=""
	panel.hide()
	announce("Street session" if i<0 else SPOTS[i][0])

func height(q):
	if not street or (absf(q.x)<=90 and absf(q.y)<=90):return Sites.height(q)
	var at=tour.scene.to_global(Vector3(q.x,y,-q.y))
	var base=space.ground(at)
	if not is_finite(base):return y
	return space.floor_at(at,at.y+.36,base)-tour.scene.position.y

func blocked():
	var at=tour.scene.to_global(current())
	return not is_finite(space.ground(at)) or space.open_depth(at)>.12 or space.blocker(at)!=null

func gradient(q):
	var a=Vector2(.27,0)
	var b=Vector2(0,.27)
	return Vector2(height(q+a)-height(q-a),height(q+b)-height(q-b))/.54

func current():return Vector3(p.x,y,-p.y)
func direction():return Vector2.DOWN.rotated(yaw)
func near_shop():return absf(p.x)<8.7 and p.y< -70 and p.y> -86
func announce(s):
	text=s
	notice=2.
func add_move(title,value):
	if chain.size()<16:chain.append(title)
	score+=value
	window=1.35
func bank():
	if score>0.:
		var points=roundi(score)*maxi(1,chain.size())
		stats.score=int(stats.score)+points
		stats.best=maxi(int(stats.best),points)
		tour.record("kickturn",stats)
		announce("Landed   +%d   •   Best %d"%[points,stats.best])
	chain.clear()
	score=0.
	window=0.
func bail():
	announce("Bail   •   Line dropped")
	speed*=.27
	impact=0.
	line=-1
	manual=0
	action=""
	balance=0.
	score=0.
	chain.clear()
	window=0.
	cooldown=.48
	y=height(p)

func pop(launch=false):
	if air:return
	air=true
	var grade=gradient(p).dot(direction()) if line<0 else 0.
	var takeoff=speed/sqrt(1.+grade*grade)
	vert=launch and not escape_vert
	flight=0.
	spin=0.
	action=""
	action_age=0.
	vy=5.1+charge*2.05+maxf(0.,grade*takeoff)*.72
	velocity=direction()*takeoff
	if vert:
		vert_dir=direction()
		vy=maxf(8.6,speed*.85)
		velocity=direction()*.35
	elif launch:
		velocity=direction()*maxf(5.,takeoff)
	charge=0.
	line=-1
	cooldown=.23
	manual=0
	balance=0.
	y+=.045

func land():
	var rotations=roundi(spin/PI)
	var miss=absf(spin-rotations*PI)
	var failed=miss>.81 or action in rig.clips and action_age<duration*.78
	air=false
	y=height(p)
	if vert:
		yaw+=PI
		vert=false
	else:speed=minf(22.,velocity.length())
	if rotations%2!=0:rig.facing*=-1
	if abs(rotations)>0:add_move(str(abs(rotations)*180)+"°",abs(rotations)*120)
	if action=="" and rotations==0 and flight>.28:add_move("Ollie",45)
	spin=0.
	impact=0.
	action=""
	if failed:bail()
	else:window=1.35

func try_grind():
	if cooldown>0 or speed<1.:return
	var best=1.13
	var candidate=-1
	var point=current()
	for i in rails.size():
		var r=rails[i]
		for j in range(1,r.size()):
			var a=r[j-1]
			if point.distance_squared_to(a)>9.:continue
			var d=r[j]-a
			var t=clampf((point-a).dot(d)/d.length_squared(),0.,1.)
			var dist=point.distance_to(a+t*d)
			if dist<best:
				best=dist
				candidate=i
				segment=j-1
				line_progress=t*d.length()
				line_dir=1 if Vector2(d.x,-d.z).dot(direction())>=0 else -1
	if candidate<0:return
	line=candidate
	air=false
	vert=false
	spin=0.
	manual=0
	balance=0.
	drift=0.
	action=RAIL_KEYS[combo()]
	add_move(action,110)
	ride_line(0.)

func ride_line(dt):
	var r=rails[line]
	line_progress+=dt*speed*line_dir
	while segment>=0 and segment+1<r.size():
		var a=r[segment]
		var d=r[segment+1]-a
		if line_progress>d.length():
			line_progress-=d.length()
			segment+=1
			continue
		if line_progress<0:
			segment-=1
			if segment>=0:line_progress+=r[segment].distance_to(r[segment+1])
			continue
		var pos=a+d.normalized()*line_progress
		p=Vector2(pos.x,-pos.z)
		y=pos.y+.06
		yaw=atan2(-d.x*line_dir,-d.z*line_dir)
		score+=speed*dt*12
		return
	pop()
	vy=1.5

func balance_step(dt,axis):
	drift+=dt
	balance+=dt*(.73*balance+sin(2.85*drift+.46)*(.57+.17*drift)+axis*1.8)
	if absf(balance)>1.:bail()
	else:score+=dt*34.

func simulate(dt,move):
	var before=p
	var old_y=y
	impact+=dt
	cooldown=maxf(0.,cooldown-dt)
	action_age+=dt
	if tour.down(KEY_SPACE) and not air:charge=minf(1.,charge+dt*2.65)
	if line>=0:
		balance_step(dt,move.x)
		if line>=0:ride_line(dt)
		return
	if air:
		flight+=dt
		var axis=float(tour.down(KEY_Q))-float(tour.down(KEY_SHIFT))
		if axis==0:axis=-move.x
		spin+=axis*dt*6.6
		if vert and vy<0:velocity=-vert_dir*.94
		p+=velocity*dt
		vy-=14.4*dt
		y+=vy*dt
		if y<=height(p) and (vy<0 or flight>.12):land()
	else:
		if manual:
			if speed<.9:
				manual=0
				balance=0.
				bank()
			else:balance_step(dt,move.y)
		yaw-=move.x*dt*(2.35 if speed<9 else 1.68)
		pushing=move.y<-.25 or tour.down(KEY_SPACE)
		var slope=gradient(p)
		var heading=direction()
		var grade=slope.dot(heading)
		var factor=sqrt(1.+grade*grade)
		var accel=(8.8 if pushing else -1.58 if speed>0 else 0.)-11.*grade/factor
		if move.y>.3 and not manual:accel-=18.
		speed=clampf(speed+accel*dt,0.,22.)
		if speed<.5 and grade>.56:
			yaw+=PI
			speed=1.45
		var after=p+direction()*speed*dt/factor
		var lip=gradient(after+heading*.29).dot(heading)
		p=after
		y=height(p)
		if grade>1.55 and lip<grade*.46 and speed>6. and cooldown<=0:pop(true)
		if not manual and not air and window>0:
			window-=dt
			if window<=0:bank()
	if not vert and line<0 and tour.down(KEY_R):try_grind()
	if (street and blocked()) or (not street and (absf(p.x)>86 or p.y>78 or p.y< -85 or absf(p.x)<9.25 and p.y< -76.1)):
		p=before
		y=old_y
		yaw+=PI
		speed*=.35
		velocity=-velocity*.3


func stick():
	var key=Vector2(int(tour.down(KEY_D) or tour.down(KEY_RIGHT))-int(tour.down(KEY_A) or tour.down(KEY_LEFT)),int(tour.down(KEY_S) or tour.down(KEY_DOWN))-int(tour.down(KEY_W) or tour.down(KEY_UP)))
	if tour.left.length()>.18:key+=tour.left
	return key.limit_length()
func combo():
	var d=stick()
	return 5+(int(signf(d.x)) if absf(d.x)>.36 else 0)-(int(signf(d.y))*3 if absf(d.y)>.36 else 0)
func tap(axis):
	if air or line>=0:return
	if last_tap==-axis and elapsed-tap_time<.36 and speed>1.:
		if manual:
			manual=0
			window=1.35
		else:
			manual=axis
			balance=0.
			drift=0.
			add_move("Manual" if axis==1 else "Nose manual",90)
		last_tap=0
	else:last_tap=axis
	tap_time=elapsed

func stance():
	if mode:return
	rig.facing*=-1
	if impact<.34 and chain:
		add_move("Revert",80)
		impact=.5
	else:announce("Switch" if rig.facing<0 else "Regular")

func controller(e):
	if e is InputEventJoypadMotion:
		if e.axis==JOY_AXIS_TRIGGER_LEFT:
			escape_vert=e.axis_value>.5
			return true
		if e.axis==JOY_AXIS_TRIGGER_RIGHT:
			if e.axis_value>.5 and not trigger:stance()
			trigger=e.axis_value>.5
			return true
	if e is InputEventJoypadButton and e.button_index in [JOY_BUTTON_BACK,JOY_BUTTON_LEFT_STICK,JOY_BUTTON_RIGHT_STICK]:
		if e.pressed:button(KEY_TAB if e.button_index==JOY_BUTTON_BACK else KEY_T if e.button_index==JOY_BUTTON_LEFT_STICK else KEY_C,true)
		return true
	return false

func open_menu(kind):
	charge=0.
	mode=kind
	panel.show()
	selected=0
	if kind=="shop":
		style=stats.style.duplicate()
		rig.rider.hide()
		shop_angle=0.
		rig.install(style)
func close_menu():
	if mode=="shop":
		rig.install(stats.style)
		rig.rider.show()
		previous_cam=Vector3.ZERO
	mode=""
	panel.hide()

func button(k,pressed):
	if k==KEY_CTRL:escape_vert=pressed
	if mode:
		if not pressed:
			if k==KEY_SPACE:ignore_release=false
			return
		if k==KEY_SPACE:ignore_release=true
		if k in [KEY_F,KEY_TAB,KEY_C]:
			close_menu()
			return
		var step={KEY_UP:-1,KEY_DOWN:1,KEY_W:-1,KEY_S:1}.get(k,0)
		var change={KEY_LEFT:-1,KEY_RIGHT:1,KEY_A:-1,KEY_D:1}.get(k,0)
		if mode=="guide":
			selected=posmod(selected+step,SPOTS.size())
			if k in [KEY_SPACE,KEY_E,KEY_ENTER]:
				reset(selected)
				if selected==9:open_menu("shop")
		elif mode=="shop":
			selected=posmod(selected+step,Deck.FIELDS.size())
			if change:
				var count=3 if selected==0 else 4 if selected==1 else Deck.COLORS.size()
				style[selected]=posmod(int(style[selected])+change,count)
				rig.install(style)
			if k in [KEY_SPACE,KEY_ENTER]:
				stats.style=style.duplicate()
				tour.record("kickturn",stats)
				close_menu()
				announce("Deck equipped")
		return
	if k==KEY_SPACE and not pressed:
		if ignore_release:
			ignore_release=false
			return
		pop()
		return
	if not pressed:return
	if k==KEY_SPACE:ignore_release=false
	if k==KEY_TAB:
		open_menu("guide")
	elif k==KEY_C:open_menu("controls")
	elif k==KEY_T:reset(active_spot)
	elif k==KEY_V:stance()
	elif k==KEY_E and not air and near_shop():
		reset(9)
		open_menu("shop")
	elif k==KEY_R and line<0:try_grind()
	elif k in [KEY_E,KEY_F] and air:
		var id=combo()
		if k==KEY_E:
			var next=FLIP_KEYS[id]
			if action==next and action_age<.23:
				next={"Kickflip":"Double kickflip","Heelflip":"Double heelflip","Pop shove-it":"360 shove-it","Varial kickflip":"Tre flip","Varial heelflip":"Laser flip","Hardflip":"360 hardflip","Inward heelflip":"360 inward heel","Impossible":"Double impossible"}.get(next,next)
				if action==next:return
				if chain:chain.pop_back()
				score-=120
			elif action in rig.clips and action_age<duration:return
			action=next
			duration=(rig.clips[action].size()-1)/60.
			add_move(action,245 if duration>.5 else 120)
		else:
			if action in rig.clips and action_age<duration:return
			if action==GRAB_KEYS[id]:return
			action=GRAB_KEYS[id]
			duration=.5
			add_move(action,105)
		action_age=0.

func look(v):
	if tour.down(KEY_UP) or tour.down(KEY_DOWN) or tour.down(KEY_LEFT) or tour.down(KEY_RIGHT):return
	if mode=="shop":shop_angle-=v.x
	elif not mode:
		orbit-=v.x
		elevation=clampf(elevation-v.y,.075,1.32)

func menus(dt):
	var rows=[]
	if mode=="controls":
		rows=["KICKTURN   /   TRICK BOOK","","WASD / stick or D-pad    push, brake, steer","Space / A    crouch, release to ollie","E / X    flip     •     F / B    grab     •     R / Y    grind","Q and Shift / LB and RB    spin","Ctrl / LT    clear the lip      V / RT    switch or revert","Up then down    manual    •    reverse    nose manual","","Direction                Flip                 Grab                 Grind","←     Kickflip                  Melon               Noseslide","→     Heelflip                 Indy                   Tailslide","↑      Impossible           Nosegrab         Nosegrind","↓      Pop shove-it         Tailgrab            5-0","↖     Hardflip                 Japan                Overcrook","↗     Inward heel           Madonna          Crook","↙     Varial kick              Benihana          Feeble","↘     Varial heel             Airwalk              Smith","","Double X / E   •   ↑ double impossible    ↙ tre    ↘ laser    ↖ 360 hard    ↗ 360 inward   •   B / F back"]
		tour.hud("TRICK BOOK","Counter-steer to balance grinds. Lean forward or back to balance manuals.")
	elif mode=="guide":
		rows=["KICKTURN   /   DROP POINTS",""]
		for j in SPOTS.size():rows.append(("▶  " if j==selected else "     ")+SPOTS[j][0])
		var point=Vector3(SPOTS[selected][1],0,-SPOTS[selected][2])
		if selected in [1,2]:point=Vector3(-41,0,-43)
		tour.view(point+Vector3(14,70,27),point+Vector3(-15,0,0))
		tour.hud("PARK GUIDE   /   "+SPOTS[selected][0],"↑ ↓ select   •   A / Space drop in   •   B / F back")
	else:
		rows=["DECK LAB     /     BUILD YOUR BOARD",""]
		for i in Deck.FIELDS.size():
			rows.append(("▶  " if selected==i else "     ")+Deck.FIELDS[i]+"   /   "+rig.value(style,i))
		rows.append("\nQ / LB   Grip view   •   Right stick rotate")
		shop_angle+=dt*.23
		var anchor=Vector3(0,2.5,76)
		rig.position=anchor
		rig.basis=Basis(Vector3.RIGHT,PI*.5)*Basis(Vector3.FORWARD,shop_angle)*Basis(Vector3.UP,PI if tour.down(KEY_Q) else 0.)
		rig.board.transform=Transform3D.IDENTITY
		tour.view(anchor+Vector3(.26,.06,-.98),anchor+Vector3(.26,0,0))
		tour.hud("KICKTURN     /     CUSTOM SHOP","↑ ↓ part    •    ← → change    •    A / Space equip    •    B / F cancel")
	panel.text="\n".join(rows)

func step(dt,_move):
	if street:space.scan(tour.phone.cam,tour.scene.to_global(current()))
	var city=tour.phone.main.editor
	tour.sun.rotation=city.sun.rotation
	tour.sun.light_energy=city.sun.light_energy
	tour.sun.light_color=city.sun.light_color
	if mode:
		menus(dt)
		return
	elapsed+=dt
	notice-=dt
	var move=stick()
	var d=int(signf(move.y)) if absf(move.y)>.6 else 0
	if d!=last_dir and d:tap(d)
	last_dir=d
	var steps=maxi(1,ceili(dt*120.))
	for i in steps:simulate(dt/steps,move)
	var slope=gradient(p) if not air and line<0 else Vector2.ZERO
	var up=Vector3(-slope.x,1,slope.y).normalized()
	var right=Basis(Vector3.UP,yaw).x
	var forward=up.cross(right).normalized()
	rig.position=current()
	rig.basis=Basis(forward.cross(up),up,-forward)*Basis(Vector3.UP,spin)
	rig.animate(self,dt,move.x)
	var target=current()+Vector3.UP*.86
	var offset=.42 if speed<1 else .28
	var cam_offset=Basis(Vector3.UP,yaw+orbit+offset)*Basis(Vector3.RIGHT,-elevation)*Vector3.BACK*(3.18+speed*.084)
	var eye=target+cam_offset
	if previous_cam.is_finite() and previous_cam!=Vector3.ZERO:eye=previous_cam.lerp(eye,1-exp(-dt*14.))
	eye.y=maxf(eye.y,height(Vector2(eye.x,-eye.z))+1.04)
	if eye.distance_to(target)<.2:eye=target+cam_offset
	tour.view(eye,target)
	previous_cam=eye
	var info="KICKTURN    /    %d km/h     •     Best %d"%[roundi(speed*3.6),stats.best]
	if near_shop():info="DECK LAB     /     X or E   Customize board"
	elif chain:info=" + ".join(chain.slice(-3))+"    •    %d × %d"%[score,chain.size()]
	elif notice>0:info=text
	if line>=0 or manual:
		var needle=clampi(roundi(10+10*balance),0,20)
		info+="   [ "+"·".repeat(needle)+"◆"+"·".repeat(20-needle)+" ]"
	tour.hud(info,"A / Space ollie    •    X / E flip    •    B / F grab    •    Y / R grind    •    View / Tab map    •    R3 / C tricks    •    L3 / T reset")
