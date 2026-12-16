extends RefCounted
## Four pitches, each with a technical traverse and a timed, three-move shortcut.
## Points are measured at the hands in the plane of the wall.
const HEIGHTS = [1.6, 5.75, 10.05, 14.6, 19.4]
const EASY = [[.86,.21],[1.61,.41],[2.02,.59],[1.05,.79],[0.,1.]]
const HARD = [[1.18,.33],[1.59,.68],[0.,1.]]
const CHARGE_MIN := .38
const CHARGE_MAX := .82
var v
var pitch := 0
var hold := 0
var gold := false
var shortcuts := 0
var routes := []
var grip := 100.
var chalk := 1
var charging := false
var charge := 0.
var progress := 0.
var state := "rest"
var source := Vector2(0.,1.6)
var contact := Vector2(0.,1.6)
var target := Vector2.ZERO
var leading := 0
var time := 0.
var idle := 0.
var message := ""
var message_time := 0.
var rock := SphereMesh.new()
var paints := {}
var marker := Node3D.new()
var line
var harness
var belay := Vector3.ZERO
var gauge
var zone

func setup(event):
	v = event
	rock.radial_segments = 8
	rock.rings = 4
	_build()
	_select(false)

func _side() -> float:
	return 1. if pitch%2==0 else -1.

func _select(hard:bool):
	gold = hard
	target = routes[pitch][int(gold)][hold]

func _build():
	var summit:float = HEIGHTS.back()
	v.box(Vector3(8.7,summit,1.6),Vector3(0,summit*.5,-.84),v.INK)
	v.box(Vector3(9.,.24,5.),Vector3(0,0,1.1),"254762")
	for side in [-1.,1.]:
		v.box(Vector3(.21,summit+.42,.32), Vector3(side*4.19,summit*.5,-.04),"d77b3d")
		v.beam(Vector3(side*4.19,0.,-4.6),Vector3(side*4.19,summit,-.35),.24,v.INK)
		v.box(Vector3(.13,2.,.13),Vector3(side*3.65,summit+1.,-.7),v.GOLD,true)
		v.box(Vector3(.83,.58,.08),Vector3(side*3.65+.4,summit+1.7,-.7),v.MINT)
	for j in HEIGHTS.size()-1:
		var start:float = HEIGHTS[j]
		var span:float = HEIGHTS[j+1]-start
		var edge := .12 if j==0 else start
		var h:float = HEIGHTS[j+1]-edge
		var paths := []
		for side in [-1.,1.]:
			v.box(Vector3(4.04,h-.035,.075),Vector3(2.04*side,edge+h*.5,-.037),["355b70","3e6976"][(j+int(side>0))%2])
			v.box(Vector3(.59,h-.04,.05),Vector3(side*3.73,edge+h*.5,.02),v.INK)
			v.label("%02d" % (j+1),Vector3(side*3.73,start+1.08,.055),.35)
			for tick in 4:
				v.box(Vector3(.27,.025,.03),Vector3(side*3.73,HEIGHTS[j+1]-.36-tick*.235,.054),v.WHITE)
		_grips(Vector2(0,start),v.WHITE)
		for hard in [false,true]:
			var route := []
			var sign_x := (1. if j%2==0 else -1.) * (1. if hard else -1.)
			var tint:String = v.GOLD if hard else v.MINT
			for point in (HARD if hard else EASY):
				var x:float = point[0]*sign_x*(1.+.06*j)
				var coord := Vector2(x,start+point[1]*span)
				route.append(coord)
				if point[1]<1.: _grips(coord,tint)
			paths.append(route)
			v.label("LEAP" if hard else "REACH",Vector3(sign_x*2.94,start+.32,.055),.22,tint)
		routes.append(paths)
	v.box(Vector3(8.66,.12,1.63),Vector3(0,summit-.04,-.8),v.WHITE)
	_grips(Vector2(0,summit),v.WHITE)
	v.label("E A S T    R I D G E", Vector3(0,summit-.74,.04),.28)
	# The belay travels with the harness. The illuminated corners mark the next grip.
	belay = Vector3(1.05,summit+.72,.68)
	v.box(Vector3(.12,.78,.12),Vector3(belay.x,summit+.39,-.53),v.INK)
	v.beam(Vector3(belay.x,belay.y,-.53),belay,.12,v.INK)
	_stone(belay,Vector3(.21,.21,.15),v.GOLD,0.)
	harness = v.box(Vector3(.43,.09,.33),Vector3(0,.04,0),v.INK)
	harness.reparent(v.body.hips,false)
	var pouch = v.box(Vector3(.13,.17,.1),Vector3(-.12,-.01,.18),v.GOLD)
	pouch.reparent(v.body.hips,false)
	var rim = v.box(Vector3(.15,.034,.12),Vector3(-.12,.08,.18),v.WHITE)
	rim.reparent(v.body.hips,false)
	line = v.box(Vector3(.026,1.,.026),Vector3.ZERO,"e98547")
	v.add_child(marker)
	for x in [-1.,1.]:
		for y in [-1.,1.]:
			var corner = v.box(Vector3(.17,.037,.04),Vector3(x*.42,y*.2,0.),v.WHITE,true)
			corner.reparent(marker,false)
			var bar = v.box(Vector3(.037,.13,.04),Vector3(x*.49,y*.15,0.),v.WHITE,true)
			bar.reparent(marker,false)
	gauge = v.box(Vector3(.01,.054,.02),Vector3.ZERO,v.WHITE,true)
	zone = v.box(Vector3(.51,.088,.018),Vector3.ZERO,v.MINT,true)

func _grips(anchor:Vector2, tint:String):
	for side in [-1.,1.]:
		var hand := _contact(anchor,side,true)
		var toe := _contact(anchor,side,false)
		_stone(hand-Vector3(0,.062,.048),Vector3(.38,.19,.25),tint,side*.14)
		_stone(toe-Vector3(0,.048,.1),Vector3(.21,.13,.19),"a0b5af",side*-.18)

func _contact(anchor:Vector2, side:float, hand:bool) -> Vector3:
	if hand: return Vector3(anchor.x+.26*side,anchor.y,.17)
	return Vector3(anchor.x+.36*side,anchor.y-1.35+.072*side,.23)

func _stone(at:Vector3, size:Vector3, color:String, angle:float):
	if not paints.has(color):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(color)
		mat.roughness = .88
		mat.emission_enabled = true
		mat.emission = Color(color)
		mat.emission_energy_multiplier = .34
		paints[color] = mat
	var mesh := MeshInstance3D.new()
	mesh.mesh = rock
	mesh.material_override = paints[color]
	mesh.position = at
	mesh.scale = size
	mesh.rotation.z = angle
	v.add_child(mesh)

func step(dt:float, axis:Vector2, pressed:bool, held:bool, secondary:bool):
	time += dt
	message_time -= dt
	if v.elapsed>0. or pressed or hold>0 or state!="rest": v.elapsed += dt
	if state=="rest":
		_input(dt,axis,pressed,held,secondary)
	else:
		_motion(dt)
	_pose(dt)
	if state=="top" and progress>=1.:
		var score := 1000 + shortcuts*165 + maxi(0,roundi(900.-v.elapsed*11.)-120*v.falls)
		v.finish(score,"%.1f s   •   %d gold pitches   •   %d slips" % [v.elapsed,shortcuts,v.falls])
		return
	_hud()

func _input(dt:float, axis:Vector2, pressed:bool, held:bool, secondary:bool):
	if hold==0 and not charging and absf(axis.x)>.38: _select(axis.x*_side()>0.)
	idle += dt
	if hold>0 and idle>1.75: grip -= dt*2.9
	if secondary and chalk>0 and grip<95.:
		chalk -= 1
		grip = minf(100.,grip+78.)
		_notice("Fresh chalk")
	if grip<=0.:
		_slip()
		return
	if pressed:
		if not gold:
			_reach()
			return
		charging = true
		charge = 0.
	if charging:
		charge += dt
		if not held or charge>CHARGE_MAX:
			charging = false
			if charge>=CHARGE_MIN and charge<=CHARGE_MAX:
				_reach()
			else:
				_notice("Release sooner" if held or charge>CHARGE_MAX else "Hold longer")
				grip = maxf(0.,grip-5.)
				if grip<=0.: _slip()

func _reach():
	var cost := 39. if gold else 22.
	if grip<cost:
		_slip()
		return
	grip -= cost
	leading = int(target.x>contact.x)
	progress = 0.
	state = "reach"
	source = contact
	message_time = 0.

func _notice(words:String):
	message = words
	message_time = 1.1

func _slip():
	v.falls += 1
	state = "slip"
	source = contact
	target = Vector2(0,HEIGHTS[pitch])
	progress = 0.
	charging = false
	grip = 0.

func _motion(dt:float):
	var duration := .63 if gold else .46
	if state=="slip" or state=="top": duration = .92
	progress = minf(1.,progress+dt/duration)
	if state=="top": return
	contact = source.lerp(target,smoothstep(0.,1.,progress))
	if progress<1.: return
	contact = target
	idle = 0.
	if state=="slip":
		hold = 0
		grip = 100.
		chalk = 1
		_notice("Belay caught you")
		_select(false)
	else:
		hold += 1
		if hold == routes[pitch][int(gold)].size():
			shortcuts += int(gold)
			pitch += 1
			hold = 0
			grip = 100.
			chalk = 1
			if pitch==routes.size():
				state = "top"
				progress = 0.
				return
			_notice("Anchor secured")
			gold = false
		_select(gold)
	state = "rest"

func _pose(dt:float):
	var actor = v.body
	actor.pose(0.,0.)
	var pulse := sin(PI*progress) if state!="rest" else 0.
	var away := .18*pulse if gold or state=="slip" else 0.
	var anchor := Vector3(contact.x,contact.y,.48+away)
	var top := state=="top"
	actor.position = anchor-Vector3(0,1.55,0)
	actor.hips.position.y = .78+.012*sin(time*3.)-.115*minf(charge/.5,1.)*float(charging)
	actor.chest.rotation.x = -.17
	actor.head.rotation.x = .43
	actor.head.rotation.y = clampf((contact.x-target.x)*.4,-.42,.42)
	if top:
		actor.position.y += 1.61*smoothstep(0.,.85,progress)
		actor.position.z -= 1.24*smoothstep(.54,1.,progress)
		actor.chest.rotation.x = -.72*pulse
		actor.head.rotation.x = .12
	for i in 2:
		var side := 1. if i else -1.
		var hand_anchor := contact
		var foot_anchor := contact
		if state=="reach":
			var lead := pulse*(.16 if i==leading else -.16)
			hand_anchor = source.lerp(target,smoothstep(0.,1.,progress+lead))
			foot_anchor = source.lerp(target,smoothstep(0.,1.,progress-lead*.75))
		if state=="slip":
			actor.arms[i].rotation = Vector3(1.2+.6*pulse,0.,side*1.28)
			actor.elbows[i].rotation = Vector3(.4,0.,0.)
			actor.thighs[i].rotation = Vector3(.31+.77*pulse,0.,side*.21)
			actor.shins[i].rotation = Vector3(-.25-.81*pulse,0.,0.)
			continue
		if top and progress>.62:
			actor.arms[i].rotation = Vector3(.86*pulse,0,side*.31)
			actor.elbows[i].rotation = Vector3(.32,0,0)
		else:
			v.plant(actor.arms[i],actor.elbows[i],_contact(hand_anchor,side,true),Vector3(.7*side,-1.,.4),.28)
		if top:
			actor.thighs[i].rotation = Vector3(pulse*(1.34+i*.42),0,0)
			actor.shins[i].rotation = Vector3(-1.65*pulse,0,0)
		else:
			v.plant(actor.thighs[i],actor.shins[i],_contact(foot_anchor,side,false),Vector3(side,-.1,-.8),.394)
	var waist:Vector3 = v.to_local(harness.to_global(Vector3(.47,0,.47)))
	line.scale.y = waist.distance_to(belay)
	line.position = (waist+belay)*.5
	line.quaternion = Quaternion(Vector3.UP,(belay-waist).normalized())
	line.visible = not top
	marker.visible = state=="rest"
	marker.position = Vector3(target.x,target.y-.04,.31)
	marker.scale = Vector3.ONE*(1.+.055*sin(6.*time))
	gauge.visible = charging
	zone.visible = charging
	if charging:
		var fill := minf(1.,charge/CHARGE_MAX)
		gauge.scale.x = .96*fill
		gauge.position = marker.position+Vector3(-.48+.48*fill,.36,.06)
		zone.position = marker.position+Vector3(.225,.36,.03)
	var focus := Vector3(contact.x*.62,contact.y+.13,0.)
	if top: focus.y += progress*.95
	v.camera(focus+Vector3(.33,-.19,5.5),focus,50.,dt)

func _hud():
	var hint := "Space/A reach   •   Shift/X chalk when grip runs low"
	if state=="slip": hint = "Out of grip   •   Returning to the last anchor"
	elif state=="top": hint = "Summit"
	elif charging:
		hint = "Release now!" if charge>=CHARGE_MIN else "Hold Space/A until the white bar reaches mint"
	elif grip<(39. if gold else 22.) and chalk>0:
		hint = "Grip too low   •   Shift/X to chalk before the next reach"
	elif gold: hint = "Gold leap   •   Hold Space/A and release in the mint zone"
	elif hold==0:
		hint = "Left/right choose   •   Space/A reach   •   Hold for gold"
	var detail := message if message_time>0. else "%d chalk" % chalk
	v.host.text(hint,"%.1f m   •   %d/4   •   %d%% grip   •   %s   •   %.1f s" % [contact.y,mini(4,pitch+1),ceili(grip),detail,v.elapsed])
