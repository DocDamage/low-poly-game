extends Node3D
## Airfield sports. All positions are in New Avalon world coordinates. The
## street avatar and the scheduled airport flights keep their own transforms.
const Art = preload("res://scripts/leisure/aviation_art.gd")
const START := Vector3(344,122,-328)
const ROUTE := [
	Vector3(-24,122,-328), Vector3(-407,96,-167), Vector3(-572,70,191),
	Vector3(-366,102,519), Vector3(24,156,598), Vector3(390,129,474),
	Vector3(619,78,162), Vector3(634,105,-218), Vector3(352,155,-511)
]
const RADIUS := 39.
const DROP := Vector3(472,580,-126)
const ZONE := Vector2(580,-385)
const PAD_RADIUS := 34.
const CEILING := 475.

var host
var world
var cam:Camera3D
var bounds := Rect2(-2000,-2000,4000,4000)
var body:Node3D
var rudder:=0.
var throttle_axis:=0.
var touring := false
var flying := false
var elapsed := 0.
var done := false
var altitude := 0.
var points := 0

var toggle_acro:=false
var aerobatics:=false
var rental_model:=""
var cruise_speed:=42.
var helicopter:=false
var lift_rate:=0.
var rotor:Node3D
var gate:Node3D
var preview:Node3D
var index := 0
var heading := PI*.5
var bank := 0.
var pitch := 0.
var speed := 42.
var precision := false
var boosting := false
var notice := ""
var until := 0.

var jumper
var canopy:Node3D
var shadow:Node3D
var carrier:Node3D
var drift := Vector2(0,-16)
var sink := 3.
var deployed := false
var opening := 0.
var fast_glide := false
var flare := 0.

func setup(controller, mode:String) -> void:
	host = controller
	cam = host.cam
	cam.projection = Camera3D.PROJECTION_PERSPECTIVE
	if host.story and host.story.hud:
		var area = host.story.hud.ed.world
		if area is Object and area.has_method("query_aabb"):
			world = area
			bounds = world.world_rect()
	touring = mode == "fly"
	flying = touring or mode == "plane"
	body = Art.part(self,START if flying else DROP)
	if flying:
		var model:=rental_model if touring and rental_model!="" else "Plane"
		var data=preload("res://scripts/leisure/rental_fleet.gd").MODELS[model]
		cruise_speed=data[2]
		helicopter=data[3]
		speed=0. if helicopter else cruise_speed
		rotor = Art.plane(body,host,model)
		if not touring:
			gate = Art.gate(self,RADIUS,true)
			preview = Art.gate(self,RADIUS,false)
			_set_gate()
		if model in preload("res://scripts/leisure/heron.gd").AIR:
			body.position=Vector3(0,127,-2570)
			heading=PI
		body.rotation.y = heading
	else:
		carrier = Art.part(self,DROP + Vector3(3.2,1.8,-1.2))
		rotor = Art.plane(carrier,host)
		jumper = host.actor(body)
		jumper.set_process(false)
		preload("res://scripts/story/location_art.gd").place(jumper.chest,"Harness")
		canopy = Art.canopy(body)
		Art.landing_pad(self,Vector3(ZONE.x,_ground(ZONE),ZONE.y),PAD_RADIUS)
		shadow = Art.part(self)
		Art.ring(shadow,1.,.15,Art.INK)
		Art.ring(shadow,.78,.22,Art.CREAM)
	altitude = body.position.y - _ground(_xz())
	_draw()

func _xz() -> Vector2:
	return Vector2(body.position.x,body.position.z)

func _ground(p:Vector2) -> float:
	return world.terrain.height_at(p) if world else 0.

func step(dt:float, axis:Vector2, pressed:bool, held:bool, secondary:bool) -> void:
	if done or dt <= 0.: return
	if flying:
		if toggle_acro and touring and not helicopter:
			toggle_acro=false
			aerobatics=not aerobatics
			if not aerobatics:
				heading=atan2(body.basis.z.x,body.basis.z.z)
				pitch=asin(clampf(-body.basis.z.y,-1.,1.))
				bank=0.
		if secondary: precision = not precision
		boosting = held
	elif not deployed:
		if pressed: deployed = true
	elif secondary and altitude > 55.:
		fast_glide = not fast_glide
	# Bound integration error at low frame rates. A one-frame tap acts once.
	var steps := ceili(dt*60.)
	var h := dt / steps
	for i in steps:
		elapsed += h
		if flying:
			_flight(h,axis)
		else:
			_fall(h,axis.limit_length(1.),held)
		if done: return
	_draw()

func _finish(summary:String, won:=false) -> void:
	done = true
	host.result(points,summary,won)

func _contact(previous:Vector3) -> bool:
	altitude = body.position.y - _ground(_xz())
	if not bounds.has_point(_xz()):
		_finish("Outside New Avalon airspace. Turn back before the map edge.")
		return true
	if world:
		# Oriented hull, wings or risers swept through the current substep.
		var size := Vector3(1.5,1.8,6.5) if flying else Vector3(.8,1.7,.8)
		var hull := AABB(-size*.5,size)
		if not flying: hull.position.y = 0.
		var area := body.transform * hull
		if helicopter:
			area=area.merge(body.transform*AABB(Vector3(-4.7,1.56,-4.5),Vector3(9.4,.26,9.4)))
			area=area.merge(body.transform*AABB(Vector3(-.35,0,3.),Vector3(.7,1.92,3.)))
		elif flying:
			area = area.merge(body.transform * AABB(Vector3(-5.,-.25,-1.),Vector3(10.,.5,1.5)))
		elif opening > .8:
			area = area.expand(body.position + Vector3.UP*5.)
		area = area.merge(AABB(area.position+previous-body.position,area.size))
		for building in get_tree().get_nodes_in_group("breakable_sites"):
			if building.is_visible_in_tree() and area.intersects(building.world_aabb()):
				_finish("Clipped a building. Stay above the roofline.")
				return true
		for o in world.query_aabb(area):
			if o.visible and o.layer in ["structure","nature","prefab","prop"]:
				_finish("Clipped an obstacle. Stay clear of the skyline." if flying else "Off course. Guide the canopy into the open field.")
				return true
	return false

func _set_gate() -> void:
	preview.visible = index+1 < ROUTE.size()
	for i in (2 if preview.visible else 1):
		var target:Node3D = preview if i else gate
		var n := index+i
		target.position = ROUTE[n]
		var from:Vector3 = START if n==0 else ROUTE[n-1]
		target.basis = Basis.looking_at(target.position-from)

func _flight(dt:float, axis:Vector2) -> void:
	var previous := body.position
	if helicopter:
		bank=lerpf(bank,-axis.x*.32,1.-exp(-dt*4.))
		pitch=lerpf(pitch,axis.y*.27,1.-exp(-dt*4.))
		heading+=dt*(bank*3.7-rudder*.83)
		var power:=1.29 if boosting else (.38 if precision else 1.)
		speed=move_toward(speed,-axis.y*cruise_speed*power,dt*14.)
		lift_rate=move_toward(lift_rate,throttle_axis*13.*power,dt*18.)
		body.rotation=Vector3(pitch,heading,bank)
		body.position+=dt*(Vector3.UP*lift_rate-Basis(Vector3.UP,heading).z*speed)
		rotor.rotation.y+=dt*28.
		body.get_node("TailRotor").rotation.x+=dt*47.
	else:
		var throttle := 61. if boosting else (27. if precision else 42.)
		if absf(throttle_axis)>.06:throttle=42.+throttle_axis*19.
		throttle*=cruise_speed/42.
		if aerobatics:
			var rate:=.53 if precision else 1.
			var rotation_step:=Vector3(-axis.y*1.93,-rudder*.92,-axis.x*3.61)*dt*rate
			body.basis=(body.basis*Basis.from_euler(rotation_step)).orthonormalized()
			heading=atan2(body.basis.z.x,body.basis.z.z)
			pitch=asin(clampf(-body.basis.z.y,-1.,1.))
			speed=move_toward(speed,throttle-12.*sin(pitch),dt*16.)
		else:
			heading-=dt*rudder*.48
			bank=lerpf(bank,-axis.x*.98,1.-exp(-dt*5.8))
			pitch=lerpf(pitch,-axis.y*.49,1.-exp(-dt*5.6))
			speed=move_toward(speed,throttle-9.*sin(pitch)-2.*absf(bank),dt*9.)
			heading+=dt*sin(bank)*27./speed
			body.rotation=Vector3(pitch,heading,bank)
		body.position -= body.basis.z * speed * dt
		if rotor:rotor.rotation.z += dt*(16.+speed)
	if _contact(previous): return
	if altitude < 1.42:
		_finish("Flight ended at ground level. Pull up earlier.")
		return
	if altitude > CEILING:
		_finish("Above the flight ceiling of %d m." % CEILING)
		return
	if touring:return
	# Score only a crossing of the active ring's disc, in either direction.
	# A near miss can be retried by banking back around.
	var a := gate.to_local(previous)
	var b := gate.to_local(body.position)
	if a.z*b.z > 0. or is_equal_approx(a.z,b.z): return
	var miss := a.lerp(b,a.z/(a.z-b.z)).length()
	if miss > RADIUS:
		if miss < 130.:
			notice = "Missed the ring. Bank around for another pass."
			until = elapsed+2.
		return
	var earned := 100 + roundi(100.*(1.-miss/RADIUS))
	points += earned
	index += 1
	notice = "Gate %d cleared   +%d   •   %d points" % [index,earned,points]
	until = elapsed+1.5
	if index == ROUTE.size():
		var bonus := maxi(0,roundi((125.-elapsed)*5.))
		points += bonus
		_finish("Nine gates in %.1f s   •   +%d time bonus" % [elapsed,bonus],true)
	else:
		_set_gate()

func _fall(dt:float, axis:Vector2, held:bool) -> void:
	var previous := body.position
	if elapsed < 2.:
		carrier.position += Vector3(0,2.,-42.)*dt
		rotor.rotation.z += dt*55.
	else:
		carrier.hide()
	if altitude <= 55.: fast_glide = false
	if deployed: opening = minf(1.,opening+dt)
	var open := smoothstep(0.,1.,opening)
	var brake := 1. if open >= 1. and held and altitude < 10. else 0.
	flare = lerpf(flare,brake,1.-exp(-dt*4.))
	# Drag rises with the square of freefall speed. The canopy takes a full
	# second to fill, so pulling at the last instant cannot stop the descent.
	var gravity := 14.*(1.-(sink/56.)*(sink/56.))
	var descent := (15. if fast_glide else 6.) - 3.5*flare
	sink += dt*lerpf(gravity,(descent-sink)*5.,open)
	var wind := Vector2(1.6+1.2*sin(elapsed*.56),-.8+.8*cos(elapsed*.4))
	var target := wind + axis * lerpf(25.,14.-flare*8.,open)
	drift = drift.lerp(target,1.-exp(-dt*lerpf(2.1,3.6,open)))
	body.position += Vector3(drift.x,-sink,drift.y)*dt
	if _contact(previous): return
	if altitude > .18: return
	if opening < 1. or sink > 8.:
		_finish("Too low for the canopy. Deploy near 180 m.")
		return
	var miss := ZONE.distance_to(_xz())
	if miss > PAD_RADIUS:
		_finish("%.1f m from center. Land inside the mint circle." % miss)
		return
	points = 100+roundi(800.*(1.-miss/PAD_RADIUS))
	var soft := sink < 4.
	if soft: points += 100
	body.position.y = _ground(_xz())+.18
	jumper.hips.rotation = Vector3.ZERO
	for thigh in jumper.thighs: thigh.rotation.z = 0.
	jumper.pose(0.,0.)
	canopy.hide()
	shadow.hide()
	_finish("%s   •   %.1f m off center%s" % ["Bullseye" if miss<=5. else "On target",miss,"   •   +100 soft landing" if soft else ""],true)

func _draw() -> void:
	if flying:
		_chase()
	else:
		_jump_view()

func _chase() -> void:
	var follow := Basis.from_euler(Vector3(.64*pitch,heading,0.))
	cam.fov = 54.+absf(speed)*.14
	# Pull back in turns so the low wing stays above the control strip.
	cam.global_position = body.global_position+follow*Vector3(bank*1.4,4.2,12.+1.4*bank*bank)
	cam.look_at(body.global_position+follow*Vector3(0,.35-bank*bank,-14.))
	if aerobatics:
		cam.global_transform=Transform3D(body.global_basis,body.global_position+body.global_basis*Vector3(0,2.49,13.))
	var local := Vector3.FORWARD if touring else Basis(Vector3.UP,-heading)*(gate.position-body.position)
	var angle := rad_to_deg(atan2(local.x,-local.z))
	var bearing := "Ahead"
	if absf(angle)>3.:
		bearing = "%s %d°" % ["Right" if angle>0. else "Left",roundi(absf(angle))]
	if absf(local.y)>8.:
		bearing += "  %s %d m" % ["up" if local.y>0. else "down",roundi(absf(local.y))]
	var hint := "A/D bank   W/S climb/dive   Space/A boost   Shift/X precision"
	if touring:hint="A/D roll   W/S pitch   Space boost   C aerobatics   Q/E yaw"
	if aerobatics:hint="Aerobatics   A/D roll   W/S loop   Q/E yaw   C level out"
	if helicopter:hint="W/S move   A/D turn   E/Q climb/descend   Space boost   Shift precision"
	if elapsed < until: hint = notice
	if not bounds.grow(-215.).has_point(_xz()): hint = "Map edge ahead. Turn back."
	if altitude > CEILING-60.: hint = "Flight ceiling at %d m. Descend." % CEILING
	if altitude < 40. and not helicopter: hint = "Low altitude. Climb with W or stick up."
	var mode := "Hover" if helicopter and absf(speed)<.1 and absf(lift_rate)<.1 else "Boost" if boosting else ("Precision" if precision else "Cruise")
	if touring:
		host.text(hint,"Alt %d m    •    %s   %d km/h    •    %03d°"%[roundi(altitude),mode,roundi(absf(speed)*3.6),posmod(roundi(-rad_to_deg(heading)),360)])
		return
	host.text(hint,"Gate %d/9   %s   •   Alt %d m   •   %s %d km/h   •   %.1f s" % [index+1,bearing,roundi(altitude),mode,roundi(absf(speed)*3.6),elapsed])

func _jump_view() -> void:
	var open := smoothstep(0.,1.,opening)
	var turn := clampf(drift.x/18.,-1.,1.)
	var wave := sin(elapsed*5.)
	jumper.hips.rotation = Vector3(lerpf(-1.42,-.15,open),-turn*.32,-turn*.21)
	jumper.head.rotation.x = .48*(1.-open)
	for i in 2:
		var side := -1. if i==0 else 1.
		jumper.arms[i].rotation.z = side*lerpf(1.83+.07*wave,2.58-.72*flare,open)-turn*.12
		jumper.elbows[i].rotation.x = lerpf(.34,.13,open)
		jumper.thighs[i].rotation.z = side*lerpf(.48,.13,open)
		jumper.thighs[i].rotation.x = lerpf(-.15+.12*wave*side,.2-.09*flare,open)
		jumper.shins[i].rotation.x = lerpf(-.67+.1*wave*side,-.68+.46*flare,open)
	canopy.visible = deployed
	canopy.scale = Vector3(maxf(.015,open),maxf(.015,sqrt(open)),maxf(.015,open))
	canopy.rotation = Vector3(-.09*flare,-turn*.18,-turn*.16+.035*sin(elapsed*2.))
	shadow.position = Vector3(body.position.x,_ground(_xz())+.26,body.position.z)
	shadow.scale = Vector3.ONE*maxf(1.,altitude*.019)
	var landing := 1.-smoothstep(0.,32.,altitude)
	var exit_view := 1.-smoothstep(0.,1.6,elapsed)
	cam.fov = 65.+(12.-landing*3.)*open
	var jump_eye := Vector3(0,4.8,2.2)*(1.+exit_view*1.3)
	var glide_eye := Vector3(0,9.6-landing*3.4,4.9+landing*3.2)
	cam.global_position = body.global_position + jump_eye.lerp(glide_eye,open)
	var view_angle := lerpf(64.,65.-landing*34.,open)
	cam.global_rotation_degrees = Vector3(-view_angle,0,0)
	var delta := ZONE - _xz()
	var hint := "WASD / stick to steer   •   Space/A opens canopy near 180 m"
	if altitude < 225.: hint = "Deploy now with Space/A"
	if deployed:
		hint = "Steer onto the target   •   Hold Space/A below 10 m to flare"
		if altitude>55.: hint = "WASD / stick to steer   •   Shift/X toggles fast descent"
		if altitude<10.: hint = "Hold Space/A to flare" if flare<.5 else "Flaring   •   Keep the center under your feet"
	var state := "Freefall"
	if deployed: state = "Opening" if open<1. else ("Fast glide" if fast_glide else "Glide")
	var bearing := "%d m %s   %d m %s" % [roundi(absf(delta.x)),"right" if delta.x>0. else "left",roundi(absf(delta.y)),"forward" if delta.y<0. else "back"]
	host.text(hint,"%s   •   %d m high   •   %.1f m/s down   •   %s" % [state,roundi(altitude),sink,bearing])
