extends Node3D
const Motion=preload("res://scripts/quad/sports/court_motion.gd")
var pad=preload("res://scripts/quad/sports/handles.gd").new()
var user=0
var pass_kind=""
var bounce_target=Vector3.ZERO
var view_target=Vector3.ZERO
var camera_angle=0.
var dribble=AudioStreamPlayer.new()
var cheer=AudioStreamPlayer.new()
var meter
var tour
var n
var goal
var players=[]
var crowd=[]
var ball
var handler=0
var last=0
var shooter=-1
var receiver=-1
var score=[0,0]
var vel=Vector3.ZERO
var shot_at
var worth=2
var charge=0.
var aiming=false
var bias=0.
var ai=0.
var event="Check ball"
var lock=0.
var travel=0.
var winner=-1
var horse=false
var copy=false
var spot=Vector3.ZERO
var horse_style=""
var style=""
var clock=24.
var aim_pass=Vector3.RIGHT
var time=0.
func setup(host,size,points):
	tour=host
	for player in [dribble,cheer]:
		add_child(player)
		player.bus="World effects"
	pad.g=self
	tour.get_node("Reticle").hide()
	meter=Control.new()
	tour.add_child(meter)
	meter.mouse_filter=Control.MOUSE_FILTER_IGNORE
	meter.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	meter.draw.connect(draw_meter)
	n=size
	goal=points
	horse=goal==0
	tour.part("Park")
	ball=tour.part("Basketball")
	for i in n*2:
		var team=int(i>=n)
		var body=tour.person(72+i,{"Shirt":5,"Leg":5,"Shoe":2,"Coat":"10a5ab" if team==0 else "fa6734","Trim":"fff1ce","style":i+1})
		players.append({"body":body,"p":Vector3.ZERO,"team":team,"jump":0.,"action":"","cool":0.,"run":0.,"yaw":-PI/2 if team==0 else PI/2,"motion":0.,"duration":1.,"move":"","side":1,"hand":1,"old_hand":1,"bounce":.5,"velocity":Vector3.ZERO})
	for j in 16:
		var guest=tour.person(120+j)
		guest.position=Vector3((j%8-3.5)*2.62,.01,10 if j<8 else -10)
		guest.rotation.y=0 if j<8 else PI
		guest.sit(false)
		crowd.append(guest)
	inbound(0)

func sound(scored=false):
	var bank=tour.phone.main.soundscape.library
	var player=cheer if scored else dribble
	var take=bank.pick("Neighborhood_Stadium_Cheer" if scored else "Neighborhood_Basketball")
	if not take:return
	player.stream=bank.stream(take)
	player.volume_db=-17 if scored else -5
	player.pitch_scale=1. if scored else randf_range(.95,1.05)
	player.play()

func hoop(team):
	return Vector3(12.42 if team==0 or horse else -12.42,3.05,0)

func inbound(team):
	user=0
	pad.reset()
	for i in players.size():
		var a=players[i]
		var slot=i%n
		a.p=Vector3((1 if team==0 else -1)*([-7.,-2.,-1.][slot] if team==a.team else [2.,5.,6.][slot]),0,[0.,-4.,4.][slot])
		a.jump=0.
		a.motion=0.
		a.velocity=Vector3.ZERO
		a.body.position=a.p
		a.cool=0.
	if horse:
		players[team].p=spot if copy else Vector3(4+randf()*6,0,randf_range(-5,5))
		players[1-team].p=Vector3(0,0,7)
	possess(team*n)
	lock=.52

func possess(i):
	var changed=players[last].team!=players[i].team
	handler=i
	last=i
	pad.icons=false
	pad.peak=Vector2.ZERO
	pad.stick_shot=false
	pad.finish=""
	pass_kind=""
	players[i].motion=0.
	receiver=-1
	shooter=-1
	vel=Vector3.ZERO
	ai=.56
	charge=0.
	aiming=false
	travel=0.
	if changed or horse:clock=24.
	ball.position=players[i].p+Vector3.UP

func shot_value(p,team):
	var offset=p-hoop(team)
	return 3 if Vector2(offset.x,offset.z).length()>7.16 or absf(p.z)>6.6 else 2

func controller(e):return pad.input(e)

func button(k,pressed):pad.button(k,pressed)

func look(v):
	if aiming:bias=clampf(bias+v.x*.12,-.65,.65)

func is_dunk(value):return value in ["Dunk","One-hand dunk","Two-hand dunk","Power dunk","Alley-oop"]

func draw_meter():
	if not players:return
	var arc=PackedVector2Array()
	for j in 33:
		var angle=TAU*j/32.
		var point=players[user].p+Vector3(cos(angle)*.54,.04,sin(angle)*.54)
		arc.append(tour.camera.unproject_position(point))
	meter.draw_polyline(arc,Color("132231aa"),5.,true)
	meter.draw_polyline(arc,Color("fff578"),2.,true)
	if pad.icons:
		for i in n:
			if i==user:continue
			var point=tour.camera.unproject_position(players[i].body.position+Vector3.UP*2.35)
			meter.draw_circle(point,17,Color("132231"))
			meter.draw_arc(point,16,0,TAU,24,[Color.GREEN,Color.ORANGE_RED,Color.SKY_BLUE][i],2.,true)
			meter.draw_string(ThemeDB.fallback_font,point+Vector2(-7,7),["A","B","X"][i],HORIZONTAL_ALIGNMENT_LEFT,-1,19)
	if not aiming:return
	var at=tour.camera.unproject_position(players[user].p+Vector3.UP*2.45)
	var x=clampf(at.x-63,12,meter.size.x-145)
	var y=clampf(at.y,84,meter.size.y-120)
	meter.draw_rect(Rect2(x-3,y-3,134,16),Color("102131"))
	meter.draw_rect(Rect2(x,y,128,10),Color("38556b"))
	meter.draw_rect(Rect2(x,y,charge*110.,10),Color("ffad4b"))
	meter.draw_rect(Rect2(x+76,y,11,10),Color("67ffb7"))
	meter.draw_line(Vector2(x+charge*110.,y-4),Vector2(x+charge*110.,y+14),Color.WHITE,3.)

func jump(i,move):
	var a=players[i]
	if a.jump>0 or a.cool>0:return
	a.action=move
	a.jump=.71
	a.cool=.86

func steal(i):
	var a=players[i]
	if a.cool>0 or handler<0 or players[handler].team==a.team:return
	a.cool=.82
	a.action="Steal"
	var d=a.p.distance_to(players[handler].p)
	if d<1.46 and players[handler].jump<=0 and (ball.position.y<.82 or d<.76):
		possess(i)
		event="Steal"

func pass_to(i,kind="Pass"):
	if i==handler or handler<0:return
	pad.icons=false
	pass_kind=kind
	var passer=players[handler]
	var direction=passer.p.direction_to(players[i].p)
	ball.position=passer.p+direction*.47+Vector3.UP*(1.68 if kind=="Lob" else 1.2)
	receiver=i
	last=handler
	var target=players[i].p+Vector3.UP*1.1
	var t=clampf(target.distance_to(ball.position)/17.,.18,1.)
	vel=(target-ball.position)/t+Vector3.UP*4.905*t
	if kind=="Lob":
		t=clampf(t*1.45,.75,1.36)
		vel=(target-ball.position)/t+Vector3.UP*4.905*t
	if kind=="Bounce":
		bounce_target=target
		t=clampf(t*.58,.14,.58)
		var floor_point=ball.position.lerp(target,.58)
		floor_point.y=.123
		vel=(floor_point-ball.position)/t+Vector3.UP*4.905*t
	players[handler].action=kind
	players[handler].cool=.33
	handler=-1
	travel=0.
	aiming=false
	event=kind

func shoot(i,accuracy,finish,requested=""):
	var a=players[i]
	var target=hoop(a.team)
	var from=a.p
	var dist=Vector2(target.x-from.x,-from.z).length()
	style="Dunk" if finish and dist<2.35 else ("Layup" if dist<3.26 else "Jumper")
	if requested!="":style=requested
	if is_dunk(style) and dist>2.6:style="Layup"
	pad.icons=false
	a.motion=0.
	shot_at=from
	worth=shot_value(from,a.team)
	a.cool=0.
	jump(i,style)
	var dir=from.direction_to(Vector3(target.x,0,0))
	ball.position=from+dir*.39+Vector3.UP*2.08
	if is_dunk(style):
		ball.position=from+Vector3.UP*1.93+dir*.32
		vel=Vector3.ZERO
	else:
		var duration=.69+dist*.057
		if style in ["Hook","Floater"]:duration+=.24
		if style=="Fadeaway":duration+=.12
		var miss=(accuracy-.74)*(.84+dist*.35)
		var sideways=bias if i==user else randf_range(-.12,.12)
		for defender in players:
			if not horse and defender.team!=a.team and defender.p.distance_to(from)<1.62:
				miss+=.24 if defender.jump>0 or (defender==players[user] and pad.hands) else .08
		target+=dir*miss+Vector3(-dir.z,0,dir.x)*sideways
		vel=(target-ball.position)/duration+Vector3.UP*4.905*duration
	handler=-1
	shooter=i
	last=i
	receiver=-1
	travel=0.
	event=style
	if i==user and not is_dunk(style):event+="   •   "+("Excellent" if absf(accuracy-.74)<.047 else "Early" if accuracy<.74 else "Late")
	aiming=false
	bias=0.
	charge=0.

func resolve(made):
	if made:sound(true)
	var team=players[last].team
	if horse:
		if copy:
			if not made or style!=horse_style:score[team]+=1
			copy=false
		elif made:
			spot=shot_at
			copy=true
			horse_style=style
		if score[team]>=5:winner=1-team
		event="Match "+horse_style if copy else "Choose a shot"
		inbound(1-team)
	elif made:
		score[team]+=worth
		event=style+"   +"+str(worth)
		if score[team]>=goal:winner=team
		inbound(1-team)
		clock=24.
	else:
		event="Out of bounds"
		inbound(1-team)
		clock=24.
	if winner>=0:
		event="Harbor wins" if winner==0 else "Visitors win"
		tour.record("HORSE" if horse else "Basketball",event+"   "+str(score))

func flight(dt):
	travel+=dt
	if is_dunk(style) and shooter>=0 and travel<.34:
		var rim_point=hoop(players[last].team)
		var start=shot_at+Vector3.UP*1.93
		ball.position=start.lerp(rim_point+Vector3.UP*.39,sin(travel/.34*PI/2))
		vel=Vector3.DOWN*2.7
		return
	var old=ball.position
	vel.y-=9.81*dt
	ball.position+=vel*dt
	var p=ball.position
	var team=players[last].team
	var rim=hoop(team)
	if not horse:
		for i in players.size():
			var a=players[i]
			if a.team==team or a.action!="Block" or a.jump<=0:continue
			if p.distance_to(a.p+Vector3.UP*(1.9+sin(a.jump/.71*PI)))<.81 and vel.y>0:
				vel=-vel*.5
				shooter=-1
				event="Blocked"
				break
	if shooter>=0 and old.y>=3.05 and p.y<3.05:
		var delta=old.lerp(p,(old.y-3.05)/(old.y-p.y))-rim
		if delta.length()<.155:
			resolve(true)
			return
		if delta.length()<.36:
			vel.y=absf(vel.y)*.42
			vel+=delta.normalized()*1.2
			ball.position.y=3.08
	if absf(absf(p.x)-12.95)<.13 and absf(p.z)<1 and p.y>2.84 and p.y<4.05 and p.x*vel.x>0:vel.x*=-.69
	if p.y<=.13:
		if horse:
			resolve(false)
			return
		ball.position.y=.13
		if absf(vel.y)>1.5:sound()
		if pass_kind=="Bounce" and receiver>=0:
			var remain=clampf(bounce_target.distance_to(ball.position)/14.,.21,.68)
			vel=(bounce_target-ball.position)/remain+Vector3.UP*4.905*remain
			pass_kind="After bounce"
			return
		vel.y=absf(vel.y)*.56
		vel*=.82
		shooter=-1
	if absf(p.x)>14 or absf(p.z)>7.5 or travel>6.:
		resolve(false)
		return
	if not horse and travel>.12 and p.y<2.95:
		for i in players.size():
			if i==last and travel<.51:continue
			var a=players[i]
			if p.y>2.03 and (a.jump<=0 or vel.y>0):continue
			if pass_kind=="Bounce" and i==receiver:continue
			if a.p.distance_to(Vector3(p.x,0,p.z))<(.97 if i==receiver else .69):
				event="Caught" if receiver==i else ("Intercepted" if receiver>=0 else "Rebound")
				var oop=pad.awaiting_oop and i==user and receiver==i and pad.distance()<2.5
				pad.awaiting_oop=false
				possess(i)
				if oop:shoot(i,.74,true,"Alley-oop")
				return

func bot(i,dt):
	var a=players[i]
	var target=hoop(a.team)*Vector3(1,0,1)
	var dest=target
	if horse:
		if handler!=i:return dest*0.
		if ai<=0:shoot(i,randf_range(.58,.89),false,horse_style if copy else "")
		return Vector3.ZERO
	if handler<0:
		dest=ball.position*Vector3(1,0,1)
		if receiver==i:dest=a.p
		elif receiver>=0 and players[last].team==a.team:dest=a.p
	elif i==handler:
		var d=target.distance_to(a.p)
		dest.z=sin(time*1.42)*minf(d*.34,2.7)
		if ai<=0 and d>=8.8 and a.motion<=0:
			a.old_hand=a.hand
			a.hand=-a.hand
			a.side=a.hand
			a.move=["Between legs","Crossover","Behind the back"][posmod(int(time)+i,3)]
			a.duration=.44
			a.motion=.44
			ai=1.2
		if ai<=0 and d<8.8:
			if n>1 and d>4 and randf()<.27:
				pass_to(i-(i%n)+(i+1)%n)
			elif d<2.5 or randf()<.4 or clock<3:shoot(i,randf_range(.57,.89),true)
			ai=.62
	elif players[handler].team==a.team:
		dest.x*=.59
		dest.z=5 if i%2 else -5
		if a.team==0 and pad.play_left>0:
			if pad.play=="Screen":dest=players[handler].p+Vector3(1.8,0,.64 if i%2 else -.64)
			if pad.play=="Cut":dest=target+Vector3(-1.,0,1. if i%2 else -1.)
	else:
		var mark=players[(1-a.team)*n+i%n]
		dest=mark.p.move_toward(-target,1.16)
		if a.team==0 and pad.play_left>0 and pad.play=="Double":dest=players[handler].p
		if mark==players[handler] and a.p.distance_to(mark.p)<1.5 and a.cool<=0:
			if aiming and charge>.48:jump(i,"Block")
			elif randf()<dt*.36:steal(i)
	return (dest-a.p).limit_length()

func step(dt,move):
	if cheer.playing and cheer.get_playback_position()>1.:
		cheer.volume_db-=dt*26.
		if cheer.volume_db < -55.:cheer.stop()
	if pad.paused:
		tour.hud("Paused   •   Menu / P resume    |    View / Esc exit","")
		tour.panel.text="A pass / swap   •   X shoot / steal   •   B bounce / charge   •   Y lob / block   •   RT sprint   •   LT post / defend\nFlick RS for moves, hold for shots   •   LB screen / double   •   RB select player   •   D-pad tactics"
		return
	time+=dt
	lock=maxf(0.,lock-dt)
	pad.tick(dt)
	if winner<0 and lock<=0:
		ai-=dt
		if not horse and handler>=0:
			clock-=dt
			if clock<=0:resolve(false)
		if aiming:charge=minf(1.16,charge+dt*1.24)
		for i in players.size():
			var a=players[i]
			var dir=Vector3(move.x,0,move.y) if i==user else bot(i,dt)
			if i==user and horse and (copy or handler!=user):dir=Vector3.ZERO
			if i==user and dir.length()>.2:aim_pass=dir.normalized()
			if a.jump>0. and is_dunk(a.action):
				var basket=hoop(a.team)*Vector3(1,0,1)
				a.p=a.p.move_toward(basket,minf(dt*7.3,maxf(0,a.p.distance_to(basket)-.32)))
				dir=Vector3.ZERO
				a.velocity=Vector3.ZERO
			if not horse:
				for b in players:
					if a.jump<=0 and a!=b and a.p.distance_to(b.p)<.78:dir+=(a.p-b.p).normalized()*.68
			var speed=4.38
			if i==user:
				speed=7.6 if pad.turbo() else 5.7
				if pad.guarding():speed=3.45
				if aiming:speed*=.36
				if pad.brace and handler>=n:speed=.24
			a.velocity=a.velocity.move_toward(dir.limit_length()*speed,dt*32.)
			var delta=a.velocity+Motion.displacement(a)
			if a.jump>0:
				if a.action=="Fadeaway":delta=Vector3(-1.8,0,0)
				if a.action=="Euro step":delta=Vector3(1.3,0,cos(a.jump/.71*PI)*3.8)
				if a.action=="Hop step":delta=Vector3(1.7,0,a.hand*1.2)
			if receiver==i:delta=Vector3.ZERO
			if i==user and horse and (copy or handler!=user):delta=Vector3.ZERO
			a.p=(a.p+delta*dt).clamp(Vector3(-13.9,0,-7.42),Vector3(13.9,0,7.42))
			if i>=n and handler==i and pad.brace and players[user].velocity.length()<.6 and a.p.distance_to(players[user].p)<.84:
				possess(user)
				event="Charge drawn"
			a.jump=maxf(0,a.jump-dt)
			a.cool=maxf(0,a.cool-dt)
			a.motion=maxf(0,a.motion-dt)
			Motion.animate(self,i,dt,dir)
		if handler<0:
			ball.rotation.z+=dt*vel.x*1.3
			for j in 6:
				if handler<0:flight(dt/6.)
	for j in crowd.size():
		crowd[j].pose(time,0.)
		if lock>0:crowd[j].perform("wave",1.-lock,0.)
	meter.queue_redraw()
	var center=players[user].p.lerp(ball.position,.46)*Vector3(1,0,1)
	var close=smoothstep(6.,12.,absf(center.x))
	var lead=clampf(center.x/8.,-1.,1.)
	camera_angle=lerpf(camera_angle,lead*close,1.-exp(-dt*5.))
	if lock>0 or time<.1:view_target=center
	view_target=view_target.lerp(center,1.-exp(-dt*10.))
	tour.view(view_target+Vector3(-4.3*camera_angle,7.7-close*2.6,10.3-close*3.8),view_target+Vector3.UP*(1.+close*.6))
	var title="HORSE    %s   :   %s"%["HORSE".left(score[0]),"HORSE".left(score[1])] if horse else "%dv%d   •   First to %d    |    Harbor %d   :   %d Visitors      %.1fs"%[n,n,goal,score[0],score[1],clock]
	var help="X / Space shoot   •   A / E pass   •   B / C bounce   •   Y / R lob   •   RT sprint   •   RS moves"
	if handler>=n:help="X / Space steal   •   A / E swap   •   B / C charge   •   Y / R block   •   LT guard   •   RS hands up"
	elif handler<0:help="Y / R   Block or rebound"
	elif handler!=user:help="A / E call pass   •   X / Space call shot   •   Y / R call alley-oop   •   B / C screen"
	if horse:help="X / Space shoot   •   RT + X dunk   •   RS moves"
	if pad.icons:help="Choose teammate   •   A first   •   B second   •   X third"
	if aiming:help="Release in green   •   %d%%"%int(charge*100)
	tour.hud(title+"    •    "+event,help)
	tour.panel.text=help+"\nMenu / P   Pause     •     View / Esc   Leave court"
