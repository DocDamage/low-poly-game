extends "res://scripts/world/harvest.gd"
## Fish any painted cell. The float stays in world space from shore and travels with a vessel.
var afloat:=false
var water:WaterMap
var target:=Vector3.INF
var departure:=Vector3.ZERO
var aim:=Vector3.INF
var search_delay:=0.
var notice:=0.
var result:=""
var sport=false
var tackle=preload("res://scripts/quad/sports/tackle.gd").new()

static func on_boat(cam)->bool:
	if cam.mode!="Follow" or not cam.onboard:return false
	var ride:Dictionary=cam.following
	return ride.get("points") is Array or ride.get("title","") in ["Island ferry","Freight barge","Breakwater tug"]

func prepare(cam):
	water=cam.ed.world.water
	afloat=on_boat(cam)
	rod=Street.part(self,"AnglerRod",Vector3.ZERO)
	bobber=Street.part(self,"AnglerFloat",Vector3.ZERO)
	line=cam.main.life._box(self,Vector3(.009,1.,.009),Vector3.ZERO,Color("ffefd1"))
	sport=cam.ed.world.city.get("avalon",false)
	if sport:
		var fish=load("res://data/locations/Shoal.glb").instantiate()
		add_child(fish)
		for row in tackle.FISH:school.append(fish.get_node(row[0]))
	else:
		for key in FISH:school.append(Street.part(self,"Angler"+key,Vector3.ZERO))
	for node in school:node.hide()
	hide()

func active()->bool:
	return bite>=0. or landing>0.

func origin(cam)->Vector3:
	return cam.ed.rig.camera.global_position if afloat else cam.current

func find_water(cam)->Vector3:
	var eye:Vector3=origin(cam)
	var view:Vector3=-cam.ed.rig.camera.global_basis.z
	var p:=Vector2(eye.x,eye.z)
	var direction:=Vector2(view.x,view.z).normalized()
	var best:=INF
	var cell:=Vector2.INF
	var reach:int=int(tackle.settings(cam.main.life.trade.player()).reach) if sport else 0
	var limit:=(14. if afloat else 9.)+reach*6.
	var step:=clampf(water.cell_size()*.49,.14,.65)
	for angle in [0.,-.14,.14,-.34,.34,-.61,.61]:
		var dir:Vector2=direction.rotated(angle)
		var d:=1.2
		while d<=limit:
			var at:=p+dir*d
			if water.has_water_cell(at) and cam.ed.world.world_rect().has_point(at) and preload("res://scripts/quad/sites.gd").isle_ground(at)==null:
				var score:=absf(d-(8. if afloat else 5.6)-reach*6.)+absf(angle)*4.
				if score<best:
					cell=at
					best=score
			d+=step
	if cell==Vector2.INF:return Vector3.INF
	return Vector3(cell.x,water.level_at(cell),cell.y)

func location(_cam)->int:
	return 0 if target.is_finite() else -1

func hint(cam)->String:
	var key:String=(cam.pad.words("RB ") if cam.pad.modern else "→ ") if cam.pad.active else "R "
	if active():return key+(tackle.hint() if sport else prompt(cam))
	if notice>0:return result
	return key+"cast line" if aim.is_finite() else ""

func interact(cam)->bool:
	if landing>0:return true
	if not active():
		target=find_water(cam)
		if not target.is_finite():return false
		departure=origin(cam)
		notice=0.
		show()
	if sport and bite==0.:tackle.reel(cam)
	else:
		use(cam)
		if sport and bite>0:tackle.cast(self,cam)
	if not active():finish(cam)
	return true

func deliver(cam,label:String,_item:String,amount:int)->bool:
	var wallet:Dictionary=cam.main.life.trade.player()
	var record:Dictionary=wallet.get_or_add("harvest_log",{})
	record[label]=int(record.get(label,0))+1
	var bag:Dictionary=wallet.get_or_add("inventory",{})
	bag[label]=int(bag.get(label,0))+1
	if cam.ed.world.city.has("life_version"):
		wallet.get_or_add("fresh_catch",[]).append(label)
		cam.room_action="Caught "+label+" • Open Phone > Jobs to sell"
		if cam.ed.world.city.has("story"):cam.main.hud.phone.tale.event("catch")
	else:
		wallet.cash+=amount*4
		cam.room_action="Caught "+label+" • +$"+str(amount*4)+" • "+str(record[label])+" landed"
	cam.main.life.trade.log_event(cam.room_action)
	cam.ed.history.mark_dirty()
	cam.pad.pulse(.42,.21)
	cam.main.soundscape.play("Actions_Load_Cargo",origin(cam))
	return true

func finish(cam):
	reset_cast()
	landing=0.
	for node in school:node.hide()
	hide()
	result=cam.room_action
	notice=2.7
	target=Vector3.INF
	search_delay=0.

func tick(cam,dt:float):
	elapsed+=dt
	notice=maxf(0.,notice-dt)
	if not active():
		search_delay-=dt
		if search_delay<=0.:
			aim=find_water(cam)
			search_delay=.18
		return
	var eye:Vector3=cam.ed.rig.camera.global_position
	var basis:Basis=cam.ed.rig.camera.global_basis
	if afloat:
		var shift:=origin(cam)-departure
		target+=Vector3(shift.x,0.,shift.z)
		departure=origin(cam)
		var cell:=Vector2(target.x,target.z)
		if not water.has_water_cell(cell) or basis.z.dot(target-eye)>-1.:
			target=find_water(cam)
		else:target.y=water.level_at(cell)
	elif departure.distance_to(cam.current)>2.75:
		cam.room_action="Line withdrawn"
		finish(cam)
		return
	if not target.is_finite():
		cam.room_action="Line out of water"
		finish(cam)
		return
	if landing>0:
		landing=maxf(0.,landing-dt)
		if landing<=0:
			finish(cam)
			return
	else:
		if sport:tackle.step(dt)
		advance_bite(cam,dt)
		if bite<0:
			finish(cam)
			return
	var fish:MeshInstance3D=school[species]
	var swing:=sin(PI*clampf((elapsed-cast_time)/.58,0.,1.))+.42*sin(PI*tug/.33)
	var third:bool=not afloat and cam.avatar.visible
	var yaw:=atan2(eye.x-target.x,eye.z-target.z)
	if third:
		cam.avatar.rotation.y=yaw
		cam.avatar.perform("fish",elapsed,swing)
		rod.position=cam.avatar.elbows[1].to_global(Vector3(0,-.25,0))
	else:
		rod.position=eye+basis*Vector3(.31,-.54,-.43)
	rod.rotation=Vector3(-.34+swing+.028*sin(elapsed*5.),yaw,0)
	var tip:=rod.transform*Vector3(0,1.02,-1.31)
	var flight:=smoothstep(.18,.96,elapsed-cast_time)
	bobber.show()
	line.show()
	bobber.position=tip.lerp(target,flight)+Vector3.UP*(sin(PI*flight)*1.31+.083+.041*sin(elapsed*4.))
	bobber.scale=Vector3.ONE*1.42
	if bite==0.:bobber.position.y-=.23+.076*sin(elapsed*17.)
	fish.position=target+Vector3.UP*(-.17+.043*sin(elapsed*10.))
	fish.rotation=Vector3(0,yaw+sin(elapsed*6.)*.18,0.)
	fish.scale=Vector3.ONE
	fish.visible=bite>=0 and bite<.76
	if landing>0:
		var t:=1.-landing/1.18
		fish.visible=true
		fish.position=target.lerp(eye+basis*Vector3(-.24,-.36,-1.37),t)+Vector3.UP*sin(t*PI)*1.07
		fish.rotation.z=.52*sin(elapsed*19.)
		fish.scale=Vector3.ONE*smoothstep(0.,.2,landing)
		bobber.position=fish.position+Vector3.UP*.12
	if sport:fish.scale*=clampf(.32+sqrt(tackle.kg)*.17,.35,1.3)
	update_line()

