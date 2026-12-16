extends RefCounted
const Motor=preload("res://scripts/world/avalon_motor.gd")
## A call is transient. The fare and a delivered vehicle belong to the saved city.
var phone
var gps
var cam
var city
var vehicle
var cargo
var tow=false
var riding=false
var fare=0
var stop={}
var points=PackedVector3Array()
var index=0
var revision=-1
var meters=0.
var speed=0.
var pickup=Vector2.ZERO

func setup(owner):
	phone=owner
	cam=phone.cam
	gps=phone.hud.atlas.gps

func active():
	return is_instance_valid(vehicle)

func page():
	phone.note("AVALON   /   "+("ROADSIDE" if phone.page=="Tow" else "RIDES"),true)
	if active():
		phone.note(("Towing" if tow else "Ride")+"  •  "+stop.title+"  •  $"+str(fare))
		phone.note("On board   ·   "+gps.distance(meters)+" left" if riding else "Driver approaching   ·   "+gps.distance(meters))
		phone.action("End trip here" if riding else "Cancel request",cancel)
		return
	tow=phone.page=="Tow"
	phone.note("Stop in a car or stand next to it. Ride with the recovery truck to the selected road access." if tow else "Meet your driver at the nearest road. The fare is charged at pickup.")
	phone.action("Choose destination on map",phone.hud.atlas.open)
	var issue=quote()
	if issue!="":
		phone.note(issue)
		return
	phone.note(stop.title+"   •   "+gps.distance(meters)+"   •   ~"+str(ceili(meters/(12. if tow else 16.)))+" sec")
	phone.action(("Dispatch tow truck" if tow else "Request ride")+"   ·   $"+str(fare),request)

func quote():
	if not cam.shift.is_empty() or phone.tale.zone!="" or cam.activity:return "Finish your current activity first."
	if cam.room or cam.mode not in ["Walk","Drive"]:return "Step outside to meet your driver."
	if cam.mode=="Drive" and not tow:return "Park and exit your vehicle first."
	if cam.mode=="Drive" and absf(cam.speed)>0.5:return "Stop the car before requesting recovery."
	cargo=null
	if tow:
		cargo=cam.parked if cam.mode=="Drive" else cam.nearby_vehicle()
		if not is_instance_valid(cargo):return "Move within five metres of the vehicle."
	if gps.life.dirty:gps.life.rebuild()
	gps.refresh(true)
	if gps.legs.is_empty():return "Set a destination first."
	var leg=gps.legs[0]
	if leg.path.size()<2:return "Choose a different destination connected by road."
	if not tow and gps.at.distance_to(leg.path[0])>24:return "Move closer to a road for pickup."
	var graph=gps.life.graph
	points=graph.get_point_path(gps.nearest(gps.at,cam.current.y),gps.nearest(leg.end))
	if points.size()<2:return "No connected route."
	stop=gps.marker().duplicate()
	meters=0.
	for i in range(1,points.size()):meters+=points[i].distance_to(points[i-1])
	if meters<25:return "Choose a destination at least 25 m away."
	fare=(45 if tow else 5)+ceili(meters*(.04 if tow else .012))
	if phone.main.life.trade.player().cash<fare:return "You need $%d for this trip."%fare
	return ""

func request():
	if active():return
	var error=quote()
	if error!="":
		phone.change(error)
		return
	pickup=gps.at
	city=gps.world.city
	revision=gps.life.census_version
	vehicle=Motor.new().build("Recovery",Color("ee9d22"),7.68) if tow else Motor.new().build("Taxi",Color("ffb118"),4.72)
	phone.hud.ed.add_child(vehicle)
	index=0
	meters=0.
	while index+1<points.size() and meters<75.:
		meters+=points[index].distance_to(points[index+1])
		index+=1
	vehicle.position=points[index]
	index-=1
	riding=false
	speed=0.
	phone.close()
	phone.hud.messages=["Driver approaching   •   Stay near pickup   •   P to cancel",5.]

func board():
	var wallet=phone.main.life.trade.player()
	if wallet.cash<fare or (tow and not is_instance_valid(cargo)):
		cancel()
		return
	phone.Life.post(city,wallet,-fare,"Tow service" if tow else "Avalon ride")
	phone.hud.ed.history.mark_dirty()
	cam.enter("Follow")
	cam.chase=Vector3.ZERO
	cam.onboard=false
	cam.following={"node":vehicle,"recovery":tow,"points":true,"title":"Roadside" if tow else "Avalon Ride","job":stop.title,"perch":Vector3(0,1.4,-.4)}
	if tow:
		cargo.hide()
		phone.main.batching.invalidate()
		if Motor.matches(cargo):
			var recovered=Motor.new().for_lot(cargo,wallet)
			recovered.position=Vector3(0,1.08,1.31)
			vehicle.add_child(recovered)
		else:
			var model=AssetCache.instantiate(cargo.asset_id)
			vehicle.add_child(model)
			model.scale=cargo.scale
			model.rotation.y=PI if cargo.size.z>cargo.size.x else PI/2
			model.position=Vector3(0,1.08,1.31)
	riding=true
	index=1
	speed=0.
	meters=0.
	for i in range(1,points.size()):meters+=points[i].distance_to(points[i-1])

func tick(dt):
	if not active():return
	if not is_same(city,gps.world.city):
		cleanup()
		return
	if riding and (cam.mode!="Follow" or cam.following.get("node")!=vehicle):
		finish(false,false)
		return
	if revision!=gps.life.census_version or (tow and not is_instance_valid(cargo)):
		cancel()
		return
	if not riding and (cam.room or cam.mode not in ["Walk","Drive"] or not cam.shift.is_empty() or (tow and cam.mode=="Drive" and cam.parked!=cargo) or (not tow and cam.mode!="Walk") or gps.origin().distance_to(pickup)>12):
		cancel()
		return
	if phone.visible or phone.movie:return
	var pace=12. if tow else 16.
	speed=move_toward(speed,minf(pace,sqrt(16.*meters)+.8),dt*8.)
	var budget=speed*dt
	while budget>0. and index>=0 and index<points.size():
		var delta=points[index]-vehicle.position
		var step=minf(delta.length(),budget)
		if delta.length_squared()>.0001:
			vehicle.rotation.y=lerp_angle(vehicle.rotation.y,atan2(-delta.x,-delta.z),minf(1.,dt*10.))
		vehicle.position=vehicle.position.move_toward(points[index],step)
		meters=maxf(0.,meters-step)
		budget-=step
		if step>=delta.length():index+=1 if riding else -1
		else:break
	if vehicle is Motor:vehicle.advance(cam.night)
	if not riding:
		if index<0:board()
		return
	cam.current=vehicle.position
	cam.heading=vehicle.rotation.y
	cam.following.activity=gps.distance(meters)+"   •   V view   •   P service"
	if index>=points.size():finish(true,true)

func cleanup():
	if active():vehicle.queue_free()
	if is_instance_valid(cargo):cargo.show()
	vehicle=null
	cargo=null
	riding=false
	phone.main.batching.invalidate()

func cancel():
	phone.close()
	if riding:finish(false,true)
	else:
		cleanup()
		phone.hud.messages=["Pickup cancelled   •   No charge",4.]

func finish(arrived,return_to_walk):
	var here=vehicle.position
	if tow and is_instance_valid(cargo):
		var angle=vehicle.rotation.y+(PI if cargo.size.z>cargo.size.x else PI*.5)
		gps.world.set_object_transform(cargo.uid,Transform3D(Basis(Vector3.UP,angle)*Basis.from_scale(cargo.scale),here))
		phone.hud.ed.history.mark_dirty()
	if arrived and gps.stops.size() and gps.stops[0]==stop:gps.remove(0)
	cleanup()
	if return_to_walk:
		cam.leave()
		phone.hud.ed.rig.target=here
		cam.enter("Walk")
		if tow:cam.current=here+Vector3.RIGHT*2.5
	phone.hud.messages=[("Arrived   •   " if arrived else "Trip ended   •   ")+"$%d paid"%fare,5.]
