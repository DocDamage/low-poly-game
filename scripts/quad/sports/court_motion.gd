extends RefCounted
# The resident rig faces -Z. Dribble offsets and gathers live in its local frame.
static func displacement(a):
	if a.motion<=0:return Vector3.ZERO
	var t=1.-a.motion/a.duration
	var burst=sin(t*PI)
	var side=a.side
	match a.move:
		"Stepback":return Vector3(-4.9,0,side*.68)*burst
		"Spin":return Vector3(3.,0,side*3.6*cos(t*PI))*burst
		"Behind the back":return Vector3(1.,0,side*4.3)*burst
		"Crossover","Between legs":return Vector3(1.5,0,side*3.6)*burst
		"In and out":return Vector3(2.6,0,side*3.*(t*2.-.65))*burst
	return Vector3.ZERO

static func animate(g,i,dt,dir):
	var a=g.players[i]
	var b=a.body
	var owns=g.handler==i
	var active=i==g.user
	var defensive=not g.horse and g.handler>=0 and g.players[g.handler].team!=a.team
	var low=active and g.pad.guarding()
	var force=dir.length()
	var t=1.-a.motion/a.duration
	var beat=sin(t*PI)
	var air=sin(PI*a.jump/.71)
	var dunk=g.is_dunk(a.action)
	var gathering=owns and active and g.aiming
	var fake=a.move=="Pump fake" and a.motion>0
	var speed=clampf(force,0.,1.)
	a.run+=dt*speed*11.
	b.pose(a.run,speed)
	var facing=g.hoop(a.team) if owns or i==g.shooter or a.jump>0 and not defensive else g.ball.position
	var yaw=atan2(a.p.x-facing.x,a.p.z-facing.z)
	if owns and low:yaw+=PI
	a.yaw=lerp_angle(a.yaw,yaw,1.-exp(-dt*16.))
	b.rotation.y=a.yaw
	if a.move=="Spin" and a.motion>0:b.rotation.y+=TAU*t*a.side
	if a.action=="Spin layup" and a.jump>0:b.rotation.y+=TAU*smoothstep(0.,.54,1.-a.jump/.71)
	b.position=a.p+Vector3.UP*air*(1.39 if dunk else .82)
	var crouch=(.17 if low else .075 if defensive or owns else .0)+beat*.099
	if gathering:crouch+=.14*sin(minf(1.,g.charge/.74)*PI)
	if fake:crouch-=.1*beat
	b.chest.rotation.z=0
	b.chest.rotation.x-=crouch*.9
	b.hips.position.y-=crouch
	for side in 2:
		var s=side*2-1
		b.thighs[side].rotation.z=s*(.24 if defensive else .09)
		b.thighs[side].rotation.x+=crouch*2.8
		b.shins[side].rotation.x-=crouch*5.2
		b.arms[side].rotation.y=0
		b.elbows[side].rotation.z=0
		if defensive:
			b.arms[side].rotation.z=s*(1.16 if not low else 1.38)
			b.arms[side].rotation.x=.4
			if active and g.pad.hands:
				b.arms[side].rotation.z=s*.35
				b.arms[side].rotation.x=2.75
			if active and g.pad.brace:
				b.arms[side].rotation.z=-s*.32
				b.elbows[side].rotation.x=1.62
				b.arms[side].rotation.x=.34
		if a.cool>0 and a.jump<=0:
			var snap=sin(PI*minf(1.,a.cool/.4))
			if a.action in ["Pass","Lob","Bounce"]:
				b.arms[side].rotation.x={"Lob":2.2,"Bounce":.95,"Pass":1.49}[a.action]
				b.elbows[side].rotation.x=.2+.74*(1.-snap)
			elif a.action=="Steal" and side==1:
				b.chest.rotation.y=-.54*snap
				b.arms[side].rotation.x=1.23*snap
				b.arms[side].rotation.z=.08
		if a.jump>0:
			var lead=s==a.hand
			var both=a.action in ["Block","Rebound","Two-hand dunk","Dunk","Alley-oop"]
			b.thighs[side].rotation.x=air*(.25 if lead else 1.16)
			b.shins[side].rotation.x=-air*(1.32 if lead else .81)
			b.arms[side].rotation.z=s*(.16 if lead or both else .76)
			b.arms[side].rotation.x=(2.52 if lead or both else 1.5)*minf(1.,air*3.)
			b.elbows[side].rotation.x=.38 if lead or both else .95
			if a.action=="Power dunk":b.arms[side].rotation.x+=.84*air
			if a.action=="Reverse":b.chest.rotation.y=a.hand*air*1.55
			if a.action=="Hook" and lead:b.arms[side].rotation.z=s*2.63
			if a.action=="Fadeaway":b.chest.rotation.x+=.42*air
			if a.action in ["Euro step","Hop step"]:
				b.thighs[side].rotation.x+=air*.46
				b.chest.rotation.z=.36*air*sin(a.jump*9.)
	if not owns:return
	var old_beat=int(a.bounce)
	a.bounce+=dt*(2.6 if low or a.motion>0 else 1.8+speed*.36)
	if int(a.bounce)!=old_beat and not gathering and not fake:g.sound()
	var phase=fmod(a.bounce,1.)
	var height=4.*phase*(1.-phase)
	var x=a.hand*.44
	var z=-.27
	if a.motion>0:
		if a.move in ["Between legs","Behind the back","Crossover","Spin"]:
			x=lerpf(a.old_hand*.47,a.hand*.47,smoothstep(.08,.9,t))
			height=absf(cos(t*PI))
			z+=beat*{"Between legs":.27,"Behind the back":.72,"Crossover":-.22,"Spin":.38}[a.move]
			b.chest.rotation.z=-x*.32
			if a.move=="Between legs":
				b.thighs[0].rotation.z-=.42*beat
				b.thighs[1].rotation.z+=.42*beat
		elif a.move=="Hesitation":height=lerpf(height,1.,beat)
		elif a.move=="In and out":x-=a.hand*beat*.51
	if gathering or fake:
		var raise_by=beat if fake else smoothstep(.12,.7,g.charge)
		g.ball.position=b.to_global(Vector3(.09*a.hand,1.05+.74*raise_by,-.47+.19*raise_by))
		for k in 2:
			b.arms[k].rotation.x=1.02+raise_by*.83
			b.arms[k].rotation.z=(1-k*2)*.14
			b.elbows[k].rotation.x=1.1+.22*raise_by
	else:
		g.ball.position=b.to_global(Vector3(x,.14+height*(.94-crouch),z))
		for k in 2:
			var s=k*2-1
			var reach=clampf(.5+s*x*2.,0.,1.)
			b.arms[k].rotation.x=lerpf(.98,.28+.76*height,reach)
			b.arms[k].rotation.z=s*lerpf(.55,.35,reach)
			b.elbows[k].rotation.x=lerpf(.86,.06+.32*height,reach)
	g.ball.rotation.x+=dt*6.
