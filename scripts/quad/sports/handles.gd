extends RefCounted
# Input context and timing belong to the game, never to other phone outings.
var g
var stick=Vector2.ZERO
var peak=Vector2.ZERO
var held=0.
var arc=0.
var fired=false
var sprint=false
var post=false
var icons=false
var brace=false
var paused=false
var play=""
var play_left=0.
var awaiting_oop=false
var since_tap=3.
var pattern="Spread"
var finish=""
var stick_shot=false
var hands=false

func reset():
	peak=Vector2.ZERO
	stick=Vector2.ZERO
	held=0.
	arc=0.
	fired=false
	finish=""
	icons=false
	awaiting_oop=false
	stick_shot=false
	play_left=0.
	hands=false
	brace=false

func input(e):
	if e is InputEventJoypadMotion:
		match e.axis:
			JOY_AXIS_TRIGGER_RIGHT:sprint=e.axis_value>.35
			JOY_AXIS_TRIGGER_LEFT:post=e.axis_value>.35
			JOY_AXIS_RIGHT_X,JOY_AXIS_RIGHT_Y:
				var v=stick
				v[e.axis-2]=e.axis_value
				gesture(v)
			_:return false
		return true
	if not e is InputEventJoypadButton:return false
	if e.button_index==JOY_BUTTON_BACK and e.pressed:
		g.tour.finish()
		return true
	var k={JOY_BUTTON_A:KEY_E,JOY_BUTTON_X:KEY_SPACE,JOY_BUTTON_Y:KEY_R,JOY_BUTTON_B:KEY_C,JOY_BUTTON_RIGHT_SHOULDER:KEY_TAB,JOY_BUTTON_LEFT_SHOULDER:KEY_Q,JOY_BUTTON_DPAD_UP:KEY_1,JOY_BUTTON_DPAD_RIGHT:KEY_2,JOY_BUTTON_DPAD_DOWN:KEY_3,JOY_BUTTON_DPAD_LEFT:KEY_4,JOY_BUTTON_START:KEY_P,JOY_BUTTON_BACK:KEY_ESCAPE}.get(e.button_index,KEY_NONE)
	if k==KEY_ESCAPE:return false
	if k!=KEY_NONE:button(k,e.pressed)
	return true

func gesture(v):
	var old=stick
	stick=v
	if paused or g.handler!=g.user or g.lock>0:return
	if v.length()>.54:
		if peak==Vector2.ZERO:peak=v
		elif old.length()>.45:
			arc+=old.angle_to(v)
			if v.length()>peak.length():peak=v
		if absf(arc)>3.45 and not fired:
			dribble("Spin",signf(arc))
			fired=true
	elif v.length()<.28 and peak!=Vector2.ZERO:
		if stick_shot and g.aiming:release()
		elif not fired:
			var side=1 if peak.x>0 else -1
			if peak.y>.52 and absf(peak.x)>.42:dribble("Behind the back",side)
			elif peak.y>.58:dribble("Stepback",side)
			elif peak.y<-.61 and absf(peak.x)<.4:dribble("In and out",g.players[g.user].hand)
			elif peak.y<-.32:dribble("Between legs",side)
			elif side==g.players[g.user].hand:dribble("Hesitation",side)
			else:dribble("Crossover",side)
		peak=Vector2.ZERO
		arc=0.
		held=0.
		fired=false
		stick_shot=false

func turbo():return sprint or g.tour.down(KEY_SHIFT)
func guarding():return post or g.tour.down(KEY_CTRL)
func distance():
	return g.players[g.user].p.distance_to(Vector3(12.42,0,0))

func dribble(name,side):
	if g.handler!=g.user or g.aiming or (g.horse and g.copy):return
	var a=g.players[g.user]
	if a.motion>.17 or a.jump>0:return
	a.old_hand=a.hand
	if name in ["Crossover","Between legs","Behind the back","Spin"]:a.hand=-a.hand
	a.side=side
	a.duration=.58 if name=="Spin" else .43
	a.motion=a.duration
	a.move=name
	g.event=name

func tick(dt):
	since_tap+=dt
	play_left=maxf(0.,play_left-dt)
	hands=g.handler>=g.n and stick.length()>.45
	if g.handler!=g.user:
		peak=Vector2.ZERO
		held=0.
		arc=0.
		fired=false
		stick_shot=false
		finish=""
		return
	if peak!=Vector2.ZERO and not fired and stick.length()>.54:
		held+=dt
		if held>.19 and absf(arc)<1.15 and not g.aiming:
			fired=true
			stick_shot=true
			g.aiming=true
			g.charge=.19
			var a=g.players[g.user]
			if distance()<3.6:
				if absf(stick.x)>.46 and stick.y>.45:finish="Hop step" if turbo() else "Euro step"
				elif turbo() and distance()<2.6:
					finish="Two-hand dunk" if stick.y<-.55 else ("Power dunk" if stick.y>.55 else "One-hand dunk")
					if absf(stick.x)>.46:a.hand=int(signf(stick.x))
				elif stick.y>.52:finish="Floater"
				elif absf(stick.x)>.65:finish="Reverse" if a.p.x>11.6 else "Layup"
			elif guarding():finish="Hook"
			elif stick.y>.58:finish="Fadeaway"

func release():
	var a=g.players[g.user]
	if not g.aiming:return
	if g.charge<.13 and not stick_shot and not g.horse:
		g.aiming=false
		g.charge=0.
		if since_tap<.34 and distance()<3.6:
			g.shoot(g.user,.74,false,"Spin layup" if turbo() else "Euro step")
		else:
			a.move="Pump fake"
			a.motion=.33
			a.duration=.33
			g.event=a.move
		since_tap=0.
	else:
		if finish=="" and guarding():finish="Hook" if distance()<4 else "Fadeaway"
		g.shoot(g.user,g.charge,turbo() and distance()<2.35,finish)
	finish=""
	stick_shot=false

func teammate():
	var best=-1
	for i in g.n:
		if i==g.user:continue
		if best<0 or g.players[g.user].p.direction_to(g.players[i].p).dot(g.aim_pass)>g.players[g.user].p.direction_to(g.players[best].p).dot(g.aim_pass):best=i
	return best

func button(k,pressed):
	if pressed and k==KEY_P:
		paused=not paused
		g.aiming=false
		g.charge=0.
		reset()
		return
	if k==KEY_C and not pressed:brace=false
	if k==KEY_TAB and not pressed:icons=false
	if paused or g.winner>=0 or g.lock>0:return
	var u=g.user
	var on=g.handler==u
	var mate=g.handler>=0 and g.handler<g.n and not on
	if not pressed:
		if k==KEY_SPACE and on and not stick_shot:release()
		return
	if k in [KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN,KEY_Z,KEY_V,KEY_B]:
		var side=g.players[u].hand
		dribble({KEY_LEFT:"Crossover",KEY_RIGHT:"Hesitation",KEY_UP:"In and out",KEY_DOWN:"Stepback",KEY_Z:"Spin",KEY_V:"Between legs",KEY_B:"Behind the back"}[k],-side)
		return
	if icons and k in [KEY_E,KEY_C,KEY_SPACE]:
		icons=false
		var target=[KEY_E,KEY_C,KEY_SPACE].find(k)
		if target<g.n and target!=u:
			if on:g.pass_to(target)
			elif not mate:g.user=target
		return
	if k==KEY_TAB and g.n>1 and not mate:
		icons=not icons
		return
	if k in [KEY_1,KEY_2,KEY_3,KEY_4]:
		pattern=["Spread","Cut","Screen","Double"][k-KEY_1]
		play=pattern
		play_left=4.
		g.event=play
		return
	if on:
		if k==KEY_SPACE and not g.aiming:
			g.aiming=true
			g.charge=0.
		elif k==KEY_F:g.shoot(u,.74,true)
		elif not g.horse and g.n>1:
			if k in [KEY_E,KEY_C,KEY_R]:g.pass_to(teammate(),{KEY_E:"Pass",KEY_C:"Bounce",KEY_R:"Lob"}[k])
			elif k==KEY_Q:
				play="Screen" if pattern=="Spread" else pattern
				play_left=3.
				g.event=play
	elif not g.horse:
		if mate:
			match k:
				KEY_E,KEY_R:
					awaiting_oop=k==KEY_R
					g.pass_to(u,"Lob" if awaiting_oop else "Pass")
				KEY_SPACE:g.shoot(g.handler,.72,false)
				KEY_C,KEY_Q:
					play="Screen"
					play_left=3.
					g.event="Screen"
		elif k==KEY_R:g.jump(u,"Rebound" if g.handler<0 and g.shooter<0 else "Block")
		elif k in [KEY_SPACE,KEY_F]:g.steal(u)
		elif k==KEY_C:brace=true
		elif k==KEY_Q:
			play="Double"
			play_left=2.
			g.event="Double team"
		elif k==KEY_E and g.n>1:
			var best=-1
			for i in g.n:
				if i!=u and (best<0 or g.players[i].p.distance_to(g.ball.position)<g.players[best].p.distance_to(g.ball.position)):best=i
			g.user=best
