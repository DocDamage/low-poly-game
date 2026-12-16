extends RefCounted
## Ironworks. Each roof is [center x, height, near edge, far edge, half width].
## All contacts and construction use the same measurements in meters.
const ROOFS = [
	[0., 5.25, -3., 11., 2.9], [-.8, 5.55, 13., 19., 2.25], [1.6, 6., 21., 26., 2.],
	[1.6, 8.35, 27.4, 38., 2.8], [-1.2, 8.65, 40., 45., 1.95], [-2.2, 6.45, 47.5, 54.5, 1.6],
	[.4, 6.75, 56.85, 62.5, 2.2], [2.2, 9., 64.25, 74., 2.2], [-.1, 9.25, 76.4, 82., 1.55],
	[-2., 9.7, 84., 89., 2.05], [.1, 12., 90.9, 101., 2.3], [2.1, 12., 103.5, 110., 2.55]
]
const RAILS = {0:5.5, 3:33.5, 7:69., 10:96.}
const CHECKS = [0, 3, 6, 9]
const GOAL := 106.
const SPEED := 6.8
var v
var p := Vector3(0, 5.25, 0)
var vel := Vector3.ZERO
var floor_id := 0
var last_roof := 0
var checkpoint := 0
var vaults := {}
var rolls := {}
var mantles := {}
var stride := 0.
var coyote := 0.
var jump_buffer := 0.
var roll_buffer := 0.
var landing := 0.
var rolling := 0.
var stumble := 0.
var moving := false
var move_kind := ""
var move_id := 0
var move_time := 0.
var move_from := Vector3.ZERO
var move_to := Vector3.ZERO
var note := ""
var note_time := 0.
var shadow
var snap := true

func setup(event):
	v = event
	for i in ROOFS.size(): _build_roof(i)
	for side in [-1.,1.]:
		v.box(Vector3(.15,3.6,.16), Vector3(2.1+2.32*side,13.8,-GOAL), v.MINT, true)
	v.box(Vector3(4.88,.76,.19), Vector3(2.1,15.35,-GOAL), v.INK)
	v.label("F I N I S H", Vector3(2.1,15.35,-GOAL+.105), .45)
	shadow = v.box(Vector3(.49,.012,.37), Vector3.ZERO, "22333d")

func _build_roof(i:int):
	var r:Array = ROOFS[i]
	var x:float = r[0]
	var h:float = r[1]
	var near:float = r[2]
	var far:float = r[3]
	var w:float = 2.*r[4]
	var middle := -(near+far)*.5
	var high:bool = i>0 and h-ROOFS[i-1][1] > 1.6
	var accent:String = v.MINT if i in CHECKS else v.GOLD
	v.box(Vector3(w,h-.25,far-near), Vector3(x,(h-.25)*.5,middle), ["ad5842","476576","99634b"][i%3])
	v.box(Vector3(w+.06,.29,far-near+.02), Vector3(x,h-.145,middle), "364955")
	# Clerestory glass and flashing make the height of the next landing readable.
	v.box(Vector3(w-.35,.8,.06), Vector3(x,h-1.46,-near+.03), v.INK)
	for n in 5:
		v.box(Vector3((w-.52)/5.-.07,.59,.07), Vector3(x+(n-2)*(w-.52)/5.,h-1.46,-near+.055), "78a4ae")
	v.box(Vector3(w+.08,.13,.23), Vector3(x,h-.047,-near+.04), accent, true)
	if high: v.label("HOLD   •   PULL UP", Vector3(x,h-.62,-near+.12), .28)
	elif i in CHECKS: v.label("CHECKPOINT", Vector3(x,h-.64,-near+.12), .28)
	for side in [-1.,1.]:
		var edge:float = x+side*(w*.5-.12)
		v.box(Vector3(.095,.018,far-near-.25), Vector3(edge,h+.012,middle), accent)
		v.box(Vector3(.14,h-.3,.16), Vector3(edge,(h-.3)*.5,-near+.05), v.INK)
		if i in CHECKS:
			v.box(Vector3(.12,1.5,.12),Vector3(edge,h+.75,-near-.25),v.INK)
			v.box(Vector3(.42,.72,.09),Vector3(edge+.18*side,h+1.14,-near-.25),v.MINT)
			v.label("%02d" % (CHECKS.find(i)+1),Vector3(edge+.18*side,h+1.16,-near-.19),.24)
		if RAILS.has(i):
			v.box(Vector3(.11,1.1,.12), Vector3(edge,h+.55,-RAILS[i]), "e36238")
	if RAILS.has(i):
		v.box(Vector3(w, .15,.14), Vector3(x,1.02+h,-RAILS[i]), "f66c38")
		for n in range(-2,3):
			v.box(Vector3(.31,.16,.15), Vector3(x+n*.71,h+1.02,-RAILS[i]), v.WHITE, true)
	if i+1 == ROOFS.size(): return
	# Painted chevrons point into the next roof. Jump from the yellow stripe.
	var dx:float = clampf((ROOFS[i+1][0]-x)*.35, -.83,.83)
	var tip := Vector3(x+dx,h+.039,-far+1.48)
	for side in [-1.,1.]:
		v.beam(tip,tip+Vector3(.56*side-dx*.68,0,.7+dx*side*.38),.077,v.WHITE)
	v.box(Vector3(w-.29,.022,.27), Vector3(x,h+.012,-far+.84), v.GOLD, true)

func _rail_ahead() -> bool:
	return RAILS.has(floor_id) and p.z+RAILS[floor_id] > 0. and p.z+RAILS[floor_id] < 2.5

func step(dt:float, axis:Vector2, pressed:bool, held:bool, secondary:bool):
	if pressed or secondary or axis.length()>.1: moving = true
	if moving: v.elapsed += dt
	if pressed: jump_buffer = .16
	if secondary:
		if _rail_ahead(): _start_move("vault",floor_id)
		elif floor_id < 0: roll_buffer = .48
	# Substep on slower PCs. A rail is thinner than one frame's sprint at 30 Hz.
	var steps := ceili(dt*120.)
	for substep in steps:
		var t := dt/steps
		jump_buffer = maxf(0.,jump_buffer-t)
		roll_buffer = maxf(0.,roll_buffer-t)
		landing = maxf(0.,landing-t)
		rolling = maxf(0.,rolling-t)
		stumble = maxf(0.,stumble-t)
		note_time -= t
		if move_kind != "": _traverse(t)
		else: _run(t,axis,held)
		if floor_id == ROOFS.size()-1 and -p.z >= GOAL: break
	_pose(dt)
	if floor_id == ROOFS.size()-1 and -p.z >= GOAL:
		var score := 800 + 65*vaults.size() + 80*rolls.size() + maxi(0, roundi(1100.-v.elapsed*20.)-100*v.falls)
		v.finish(score,"%.1f s   •   %d vaults   •   %d pull-ups   •   %d falls" % [v.elapsed,vaults.size(),mantles.size(),v.falls])
		return
	_hud()

func _run(dt:float, axis:Vector2, held:bool):
	coyote = .13 if floor_id>=0 else maxf(0.,coyote-dt)
	if coyote > 0. and jump_buffer > 0. and stumble <= 0.:
		vel.y = 7.35
		coyote = 0.
		jump_buffer = 0.
		floor_id = -1
		rolling = 0.
	var speed := SPEED * (.29 if stumble>0. else (1.2 if rolling>0. else 1.))
	var accel := 34. if floor_id>=0 else 13.
	vel.x = move_toward(vel.x,axis.x*speed,accel*dt)
	vel.z = move_toward(vel.z,axis.y*speed,accel*dt)
	vel.y -= 20.*dt
	var before := p
	p += vel*dt
	# Rail vaults can also be cleared with a well-timed running jump.
	for key in RAILS:
		var roof:Array = ROOFS[key]
		if absf(p.x-roof[0]) > roof[4]+.13 or p.y > roof[1]+1.095: continue
		var side := signf(before.z+RAILS[key])
		if side*(p.z+RAILS[key]) < .21 and side*(before.z+RAILS[key]) >= .209:
			p.z = -RAILS[key]+side*.21
			vel.z = 0.
	var surface := -1
	for i in ROOFS.size():
		var r:Array = ROOFS[i]
		var height:float = r[1]
		if absf(p.x-r[0])>r[4]+.14 or -p.z < r[2]-.25 or -p.z > r[3]+.19: continue
		if before.y>=height-.001 and p.y<=height+.0001 and vel.y<=0.:
			surface = i
			break
		if p.y >= height-.0001: continue
		if -before.z <= r[2]-.249:
			p.z = -r[2]+.25
			vel.z = 0.
		elif -before.z >= r[3]+.189:
			p.z = -r[3]-.19
			vel.z = 0.
		elif absf(before.x-r[0]) >= r[4]+.139:
			p.x = r[0]+signf(before.x-r[0])*(r[4]+.14)
			vel.x = 0.
		if held and floor_id<0 and absf(p.z+r[2]-.25)<.01 and height-p.y<1.75:
			_start_move("mantle",i)
			return
	if surface>=0:
		p.y = ROOFS[surface][1]
		if floor_id<0: _land(surface,-vel.y)
		vel.y = 0.
		stride += Vector2(vel.x,vel.z).length()*dt*2.08
	floor_id = surface
	if p.y < ROOFS[last_roof][1]-4.6: _reset()

func _land(index:int, impact:float):
	last_roof = index
	landing = .18
	if index in CHECKS and index>checkpoint:
		checkpoint = index
		_notice("Checkpoint %d" % (CHECKS.find(index)+1))
	if impact > 10.:
		if roll_buffer>0.:
			rolling = .43
			rolls[index] = true
			_notice("Breakfall  +80")
		else:
			stumble = .32
			_notice("Heavy landing")
	roll_buffer = 0.

func _start_move(kind:String, index:int):
	move_kind = kind
	move_id = index
	move_time = 0.
	move_from = p
	var r:Array = ROOFS[index]
	move_to = Vector3(clampf(p.x,r[0]-r[4]+.3,r[0]+r[4]-.3),r[1],-r[2]-1.)
	if kind == "vault": move_to.z = -RAILS[index]-1.68
	vel = Vector3.ZERO
	floor_id = -1
	jump_buffer = 0.

func _traverse(dt:float):
	var vault := move_kind == "vault"
	move_time = minf(1., move_time + dt/(.49 if vault else .69))
	var t := move_time
	if vault:
		var rail:float = -RAILS[move_id]
		p.z = lerpf(move_from.z,rail,t*2.) if t<.5 else lerpf(rail,move_to.z,t*2.-1.)
		p.y = move_from.y + sin(t*PI)*.86
	else:
		p.y = lerpf(move_from.y, move_to.y, smoothstep(.08,.88,t))
		p.z = lerpf(move_from.z, move_to.z, smoothstep(.56,1.,t))
	p.x = lerpf(move_from.x,move_to.x,t)
	if t<1.: return
	p = move_to
	vel.z = -SPEED if vault else -3.3
	if vault:
		if not vaults.has(move_id): _notice("Vault  +65")
		vaults[move_id] = true
	else: mantles[move_id] = true
	move_kind = ""
	floor_id = move_id
	_land(move_id,0.)

func _reset():
	v.falls += 1
	var r:Array = ROOFS[checkpoint]
	p = Vector3(r[0],r[1],-r[2]-1.3) if checkpoint else Vector3(0,r[1],0)
	vel = Vector3.ZERO
	floor_id = checkpoint
	last_roof = checkpoint
	jump_buffer = 0.
	roll_buffer = 0.
	snap = true
	_notice("Back to checkpoint %d" % (CHECKS.find(checkpoint)+1))

func _notice(words:String):
	note = words
	note_time = 1.05

func _pose(dt:float):
	var actor = v.body
	var pace := minf(1.,Vector2(vel.x,vel.z).length()/SPEED)
	actor.position = p
	var yaw := atan2(-vel.x,-vel.z) if pace>.04 else 0.
	actor.rotation.y = lerp_angle(actor.rotation.y,yaw,1.-exp(-16.*dt))
	actor.hips.rotation.x = 0.
	for i in 2:
		actor.arms[i].rotation = Vector3.ZERO
		actor.elbows[i].rotation = Vector3.ZERO
	actor.pose(stride,pace)
	actor.run_stride(stride,pace)
	actor.head.rotation.x = .09
	if floor_id < 0:
		var tuck := sin(PI*move_time) if move_kind!="" else .55
		var vault := move_kind=="vault"
		actor.hips.position.y -= .27*tuck
		actor.chest.rotation.x = -tuck*(1.16 if vault else .54)
		for i in 2:
			actor.thighs[i].rotation.x = (.56 if i else 1.14)+.79*tuck
			actor.shins[i].rotation.x = -.9-1.14*tuck
			actor.arms[i].rotation = Vector3(1.04-.23*vel.y,0,(1. if i else -1.)*.84)
			actor.elbows[i].rotation.x = .42
			if move_kind=="mantle" and move_time<.66:
				v.plant(actor.arms[i],actor.elbows[i],Vector3(p.x+(i-.5)*.63,move_to.y+.03,move_to.z+1.08),Vector3(i-.5,-1,.3),.28)
			elif vault and i==0 and absf(move_time-.5)<.22:
				v.plant(actor.arms[0],actor.elbows[0],Vector3(p.x-.22,move_to.y+1.12,-RAILS[move_id]),Vector3.LEFT,.28)
	elif rolling>0.:
		var phase := 1.-smoothstep(0.,.43,rolling)
		actor.hips.rotation.x = -TAU*phase
		actor.hips.position.y = (.69+.31*sin(PI*phase))*actor.hips.scale.y
		actor.chest.rotation.x = -.81
		actor.head.rotation.x = -.87
		for i in 2:
			actor.thighs[i].rotation.x = 1.82
			actor.shins[i].rotation.x = -2.3
			actor.arms[i].rotation.x = 1.66
	elif landing>0.:
		var absorb := sin(landing/.18*PI)
		actor.hips.position.y -= .17*absorb
		for i in 2:
			actor.thighs[i].rotation.x += .62*absorb
			actor.shins[i].rotation.x -= 1.22*absorb
	shadow.hide()
	for r in ROOFS:
		if absf(p.x-r[0])<r[4] and -p.z>=r[2] and -p.z<=r[3] and p.y>=r[1]:
			shadow.position = Vector3(p.x,r[1]+.016,p.z)
			shadow.show()
			break
	# Keep the rising edge visible underneath the runner's feet.
	var trail := Vector3(p.x*.88, maxf(p.y,ROOFS[last_roof][1]-2.4), p.z)
	v.camera(trail+Vector3(0,4.1,5.25),trail+Vector3(vel.x*.13,.55,-2.9),57.+pace*4.,0. if snap else dt)
	snap = false

func _hud():
	var hint := "Run forward   •   Space/A jump at yellow stripes   •   Hold to grip"
	if _rail_ahead() or (floor_id==0 and p.z>-5.5):
		hint = "WASD / left stick to run   •   Shift/X near striped rails to vault"
	elif floor_id>=0 and floor_id+1<ROOFS.size():
		var rise:float = ROOFS[floor_id+1][1]-p.y
		if rise>1.6: hint = "Jump from yellow and HOLD Space/A to catch the high ledge"
		elif rise< -1.6: hint = "Jump at yellow   •   Tap Shift/X before landing to roll"
	elif move_kind!="": hint = "Vault" if move_kind=="vault" else "Pull-up"
	elif floor_id<0 and vel.y< -5.: hint = "Hold Space/A for a ledge   •   Shift/X to roll on a big drop"
	var detail := note if note_time>0. else "%d vaults" % vaults.size()
	v.host.text(hint,"%d / %d m   •   %.1f s   •   %s   •   %d falls" % [clampi(int(-p.z),0,int(GOAL)),int(GOAL),v.elapsed,detail,v.falls])
