extends Node3D
## Connect actual native mesh collapse and contractor crews to saved incident
## records. Does not create new placeholder buildings or overwrite the city.
const City=preload("res://scripts/meridian/city_state.gd")
const Book=preload("res://scripts/story/avalon_book.gd")
const Collapse=preload("res://scripts/world/collapse.gd")
const Rebuild=preload("res://scripts/world/rebuild.gd")
var ops
var cam
var world
var visual:Dictionary={}
var jobs:Dictionary={}
var scan:=0.

func setup(owner) -> void:
	ops=owner
	cam=ops.game.cinema
	world=ops.ed.world

func reset() -> void:
	# A load discards only transient scene nodes; the saved city owns buildings.
	for child in get_children():child.queue_free()
	visual.clear()
	jobs.clear()
	scan=0.

func safe_target(o, point: Vector3) -> bool:
	if not o or not o.visible or o.missing or not o.loaded or o.layer!="structure":return false
	if o.asset_id.begins_with("@site/Landmark/") or o.uid in Book.ROOMS.values():return false
	if o.uid==cam.room_uid or o.uid==str(ops.game.life.trade.player().get("Homes","")):return false
	if ops.game.management.role(o)!="Business" or o.size.length()>70.:return false
	if o.position.distance_to(point)>60. or o.position.distance_to(cam.current)<35.:return false
	# Story anchors keep their routes, clues and original asset entrances.
	for at in Book.MAP.values():
		if o.position.distance_to(at)<24.:return false
	return not o.find_children("*","MeshInstance3D",true,false).is_empty()

func damage(key: String, point: Vector3) -> bool:
	var sim:=City.state(world.city)
	var row: Dictionary=sim.repairs.get(key,{})
	if row.get("phase","")!="assessment" or row.has("physical_uid"):return false
	if row.get("type","") not in ["Building fire","Flash flood","Tremor","Landslide"]:return false
	var chosen
	var distance:=INF
	for o in world.query_aabb(AABB(point-Vector3(60,30,60),Vector3(120,60,120))):
		if safe_target(o,point) and o.position.distance_squared_to(point)<distance:
			chosen=o
			distance=o.position.distance_squared_to(point)
	if not chosen:return false
	var debris=make_debris(chosen,point)
	if not debris:return false
	if not City.physical_damage(sim,key,chosen.uid):debris.queue_free();return false
	visual[key]=debris
	var record: Dictionary=chosen.to_record()
	record.hidden=true
	record.disaster_case=key
	world.apply_records([record])
	ops.game.life.invalidate()
	ops.news("Unsafe building closed • "+chosen.display_name+"; closed pending reconstruction")
	ops.ed.history.mark_dirty()
	return true

func make_debris(o, point:Vector3):
	var debris=Collapse.new()
	add_child(debris)
	debris.fracture(o,point)
	if debris.sections.is_empty():
		debris.queue_free()
		return null
	return debris

func update(dt: float) -> void:
	if not world.city.get("avalon",false) or not world.city.get("citizen",false):return
	var sim:=City.state(world.city)
	var day:=int(world.city.get("day",0))
	var eye:Vector3=cam.return_walk.get("at",cam.current) if cam.room else cam.current
	for key in jobs.keys():
		var job=jobs[key]
		if job.step(dt,eye):
			jobs.erase(key)
			visual.erase(key)
			if job.completed and City.physical_closed(sim,key,str(job.obj.uid),day):
				ops.news("Contractor reconstruction complete • "+job.address)
				ops.game.life.invalidate()
				ops.ed.history.mark_dirty()
	scan-=dt
	if scan>0.:return
	scan=1.
	for key in sim.repairs:
		var row: Dictionary=sim.repairs[key]
		if not row.has("physical_uid") or row.phase=="closed" or jobs.has(key):continue
		var obj=world.get_object(row.physical_uid)
		if not obj or str(obj.extra.get("disaster_case",""))!=str(key):
			# If a builder deletes/replaces the parcel, don't claim a rebuild.
			row.phase="parcel_missing"
			ops.ed.history.mark_dirty()
			continue
		if obj.missing or not obj.loaded:continue
		# Restore native debris after reload using its real mesh. A saved closure
		# stays hidden and out of traffic routing until actual reconstruction.
		if not is_instance_valid(visual.get(key)):
			var debris=make_debris(obj,obj.position)
			if not debris:continue
			visual[key]=debris
		if row.phase=="work_scheduled" and day>=int(row.ready_day):
			var job=Rebuild.new()
			job.setup(self,obj,visual[key])
			job.persistent_case=str(key)
			jobs[key]=job
