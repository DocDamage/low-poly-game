extends RefCounted
# Joint targets in world metres. Local -Y runs from shoulder to elbow and down the club.
static func reach(upper,lower,goal,outward):
	var root=upper.global_position
	var axis=root.direction_to(goal)
	var span=clampf(root.distance_to(goal),.07,.567)
	var along=(.27*.27-.30*.30+span*span)/(2.*span)
	var bend=(outward-axis*outward.dot(axis)).normalized()
	var joint=root+axis*along+bend*sqrt(maxf(0.,.27*.27-along*along))
	for link in [upper,lower]:
		var delta=(joint-root) if link==upper else (goal-joint)
		var local=link.get_parent().global_basis.inverse()*delta
		link.quaternion=Quaternion(Vector3.DOWN,local.normalized())

static func pose(g,dir,side):
	var b=g.player
	var putt=g.selected==5
	var amount=g.back
	var follow=0.
	var settle=1.
	if g.swing>0:
		var t=1.-g.swing/.96
		follow=smoothstep(0.,.4,t)
		settle=1.-smoothstep(.67,1.,t)
		amount=-follow*settle*g.power
	var turn=amount*(.13 if putt else 1.24)
	var shift=clampf(-amount,-.6,.8)
	b.position=g.start-side*.87-Vector3.UP*.14
	b.rotation.y=atan2(-side.x,-side.z)
	b.pose(0.,0.)
	b.hips.rotation.y=turn*.35
	b.hips.position+=Vector3(shift*.075,.0,0)
	b.chest.rotation=Vector3(-.4+maxf(0.,-turn)*.25,turn*.62,turn*.09)
	b.head.rotation=Vector3(-.45, -turn*.82-follow*settle*.78,0)
	for i in 2:
		b.thighs[i].rotation=Vector3(.26+.09*turn*(1 if i else -1),-turn*.31,.26*(1 if i else -1))
		b.shins[i].rotation.x=-.47+shift*(.36 if i else -.18)
	var swing_angle=amount*(.31 if putt else 2.54)
	var address=(-side*.43+Vector3.UP*.903).normalized()
	var axis=(-address).rotated(side,-swing_angle)
	var grip=g.start+address*1.067-dir*.28*sin(swing_angle)+Vector3.UP*(1.-cos(swing_angle))*.245
	# Keep both hands on the handle through address, takeaway and finish.
	for i in 2:
		var s=1 if i else -1
		reach(b.arms[i],b.elbows[i],grip+axis*s*.041,dir*s-side*.37)
	g.club.position=grip
	g.club.basis=Basis(Quaternion(Vector3.DOWN,axis))
