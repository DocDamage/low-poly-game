extends RefCounted
## A stop retains its world coordinates (or lot ID), never a transient AStar ID.
const Book = preload("res://scripts/story/avalon_book.gd")
const LIMIT := 8
var hud
var life
var cam
var phone
var world
var stops := []
var auto_stop := {}
var legs := []
var remaining := 0.
var turn := ""
var turn_in := 0.
var at := Vector2.ZERO
var revision := -1
var last_start := Vector2.INF
var last_plan := []
var last_city := {}
var status := ""
var status_time := 0.

func setup(owner):
	hud=owner
	life=hud.m.life
	cam=hud.m.cinema
	phone=hud.phone
	world=hud.ed.world

static func xy(v:Vector3) -> Vector2:
	return Vector2(v.x,v.z)

static func point(pos:Vector2,title:String,kind="pin",uid="") -> Dictionary:
	return {"x":pos.x,"z":pos.y,"title":title,"kind":kind,"uid":uid}

func building(o,kind="shop") -> Dictionary:
	return point(xy(o.position),life.title(o),kind,o.uid)

func site_by_id(id):
	for site in world.city.get("operations",{}).get("sites",[]):
		if site.id==id:return site
	return {}

func position(stop:Dictionary) -> Vector2:
	if stop.has("site"):
		var site=site_by_id(stop.site)
		if site:return Vector2(site.at[0],site.at[2])
	var obj=world.get_object(stop.uid) if stop.uid!="" else null
	if obj and obj.asset_id.begins_with("@site/Landmark/"):
		return xy(preload("res://scripts/world/landmarks.gd").entrance(obj))
	return xy(obj.position) if obj else Vector2(stop.x,stop.z)

func origin() -> Vector2:
	var obj=world.get_object(cam.room_uid) if cam.room else null
	if obj:return xy(obj.position)
	if phone.tale.zone!="":return xy(Book.MAP.Union if phone.tale.zone=="tube" else Book.MAP["Bell Street"])
	return xy(hud.ed.rig.target if cam.mode=="" else cam.current)

func automatic() -> Dictionary:
	var job=cam.shift
	var uid=phone.target
	var kind="shop"
	if not job.is_empty():
		if job.get("story",false):return point(xy(Book.MAP["Bell Street"]),"Bell Street","story")
		uid=job.stops[job.index]
		kind="work"
	if uid!="":
		var o=world.get_object(uid)
		if o:return building(o,kind)
	if phone.expeditions.enabled() and job.is_empty():
		var trip=phone.expeditions.lead()
		if not trip.is_empty():return point(xy(trip.pos),trip.get("title","Expedition"),"story")
	if phone.tale.active() and phone.tale.zone=="":
		var v=phone.tale.destination()
		if v.is_finite():
			var place=Book.MAP.find_key(v)
			return point(xy(v),place if place!=null else "Story lead","story")
	return {}

func sync():
	if is_same(last_city,world.city):return
	last_city=world.city
	stops=[]
	for saved in last_city.get("gps_stops",[]):
		if not saved is Dictionary or not saved.has_all(["x","z","title","kind","uid"]):continue
		if typeof(saved.x) in [TYPE_FLOAT,TYPE_INT] and typeof(saved.z) in [TYPE_FLOAT,TYPE_INT] and saved.uid is String and saved.title is String and saved.kind is String:
			stops.append(saved.duplicate())
			if stops.size()>=LIMIT:break
	revision=-1
	status_time=0.
	last_start=Vector2.INF

func save():
	if stops.is_empty():world.city.erase("gps_stops")
	else:world.city.gps_stops=stops.duplicate(true)
	if phone.tale.active():phone.tale.dirty()
	else:hud.ed.history.mark_dirty()
	refresh(true)

func message(text):
	status=text
	status_time=3.

func plot(stop:Dictionary,append=false) -> bool:
	sync()
	if append and stops.size()>=LIMIT:
		message("Up to %d stops"%LIMIT)
		return false
	if append and stops.size()>0 and position(stops.back()).distance_to(position(stop))<1.:return false
	if not append:stops.clear()
	stops.append(stop.duplicate())
	phone.target=""
	status_time=0.
	save()
	return true

func remove(i:int):
	if i>=0 and i<stops.size():
		stops.remove_at(i)
		save()

func clear():
	sync()
	phone.target=""
	status_time=0.
	if stops.size()>0:
		stops.clear()
		save()
	else:refresh(true)

func marker() -> Dictionary:
	return stops[0] if stops.size() else auto_stop

func tick(dt:float):
	status_time=maxf(0.,status_time-dt)
	refresh()
	if stops.is_empty() or cam.room or cam.mode not in ["Walk","Drive"] or phone.tale.zone!="" or phone.movie:return
	var stop=stops[0]
	var radius=12. if cam.mode=="Drive" else 6.
	var reached=at.distance_to(position(stop))<=radius
	if stop.uid!="" and legs.size()>0:
		reached=reached or at.distance_to(legs[0].end)<=radius
	if reached:
		message("Arrived  ·  "+stop.title)
		remove(0)

func nearest(pos:Vector2,height:float=INF) -> int:
	var y=height if is_finite(height) else world.ground_y(pos)
	return life.graph.get_closest_point(Vector3(pos.x,y,pos.y))

func refresh(force=false):
	sync()
	at=origin()
	if revision!=life.census_version:
		var valid=stops.filter(func(s):
			if s.has("site"):return not site_by_id(s.site).is_empty()
			return s.uid=="" or world.get_object(s.uid)!=null)
		if valid.size()!=stops.size():
			stops=valid
			if stops.is_empty():world.city.erase("gps_stops")
			else:world.city.gps_stops=stops.duplicate(true)
	auto_stop=automatic()
	var plan=stops if stops.size() else ([] if auto_stop.is_empty() else [auto_stop])
	# Movement changes only the first leg. Editing the graph or queue invalidates every leg.
	var same_route=not force and revision==life.census_version and last_plan==plan
	if same_route and last_start.distance_to(at)<2.:return
	var previous=legs if same_route else []
	revision=life.census_version
	if not same_route:last_plan=plan.duplicate(true)
	last_start=at
	remaining=0.
	legs=[]
	turn=""
	turn_in=0.
	var start=at
	var graph=life.graph
	if plan.is_empty():return
	var height=cam.current.y if not cam.room and cam.mode in ["Walk","Drive"] and phone.tale.zone=="" else INF
	var a=nearest(start,height) if graph.get_point_count()>0 else -1
	for index in plan.size():
		if index>0 and index<previous.size():
			legs.append(previous[index])
			remaining+=previous[index].distance
			continue
		var stop=plan[index]
		var finish=position(stop)
		var b=life.locations.get(stop.uid,-1)
		if graph.get_point_count()>0 and (b<0 or not graph.has_point(b)):b=nearest(finish)
		var line=PackedVector2Array()
		if a>=0 and b>=0:
			for v in graph.get_point_path(a,b):
				var p=xy(v)
				if line.size()>1 and absf((line[-1]-line[-2]).angle_to(p-line[-1]))<.001:line[-1]=p
				else:line.append(p)
		var length=0.
		if not line.is_empty():
			length=start.distance_to(line[0])
			for i in range(1,line.size()):
				length+=line[i-1].distance_to(line[i])
				if i+1<line.size() and legs.is_empty() and turn=="":
					var angle=(line[i]-line[i-1]).angle_to(line[i+1]-line[i])
					if absf(angle)>.6:
						turn="Right" if angle>0 else "Left"
						turn_in=length
			if stop.uid=="":length+=line[-1].distance_to(finish)
		else:length=start.distance_to(finish)
		var end=line[-1] if line.size() else finish
		legs.append({"start":start,"end":end,"goal":finish,"path":line,"distance":length})
		remaining+=length
		start=finish if stop.uid=="" else end
		a=b

static func distance(meters:float) -> String:
	return "%.1f km"%(meters/1000.) if meters>=1000 else "%d m"%roundi(meters)
