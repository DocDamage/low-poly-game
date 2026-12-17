extends Node3D
const MeridianCity=preload("res://scripts/meridian/city_state.gd")
const Transport=preload("res://scripts/world/operations/transport.gd")
const Railway=preload("res://scripts/world/operations/railway.gd")
const Community=preload("res://scripts/world/operations/community.gd")
const Works=preload("res://scripts/world/operations/works.gd")
const SITES:={
	"Rail":["Rail station",80,38,8500],"Metro":["Metro station",80,38,6500],
	"Airfield":["Regional airport",206,76,22000],"Port":["Cargo pier",120,64,9000],
	"Response":["Emergency depot",48,38,6000],"Works":["Utility plant",48,38,7000],
	"Yard":["Building yard",48,38,4000],"Arena":["Basketball arena",63,44,5500],
	"Commons":["Community park",45,42,2500],"Museum":["Gallery & theater",48,42,4400],
	"Boulevard":["Cycle boulevard",79,30,3500],"Reserve":["Lake sanctuary",66,54,3000],
	"River":["Waterfall trail",66,54,3300]}
const EVENTS:={"Building fire":"Incidents_Fire_Spread","Brush fire":"Utilities_Brush_Fire","Flash flood":"Incidents_Flash_Flood","Grid shutdown":"Incidents_Grid_Shutdown","Tremor":"Incidents_Ground_Tremor","Burst main":"Incidents_Pipe_Rupture","Landslide":"Incidents_Slope_Collapse"}
var game
var ed
var world:Dictionary={}
var records:Dictionary={}
var sites:={}
var roster:=[]
var incident:Dictionary={}
var response:Node3D
var engine:Node3D
var effects:=[]
var sirens:=[]
var manual:=false
var ui
var active_audio:={}
var blocked_roads:={}
var selected:=""
var line_paths:=[]
var alignment_mode:=0
var last_school:=false
var recovery=preload("res://scripts/world/operations/disaster_recovery.gd").new()

func setup(m) -> void:
	game=m
	ed=game.editor
	ed.add_child(self)
	ui=preload("res://scripts/ui/operations_panel.gd").new()
	ui.setup(self)
	add_child(recovery)
	recovery.setup(self)
	refresh_world()

func refresh_world() -> void:
	recovery.reset()
	world=ed.world.city
	records=world.get_or_add("operations",{})
	records.get_or_add("sites",[])
	records.get_or_add("incidents",{})
	records.get_or_add("schedule",180.0)
	records.get_or_add("auto",true)
	records.get_or_add("goods",0)
	records.get_or_add("reports",[])
	incident=records.incidents
	last_school=game.cinema.hour>=8 and game.cinema.hour<16
	clear_response()
	ui.hide()
	selected=""
	rebuild()
	if not incident.is_empty():show_response()

func rebuild() -> void:
	game.life.invalidate()
	if game.cinema.following.has("site"):game.cinema.leave()
	for n in sites.values():
		remove_child(n)
		n.queue_free()
	sites.clear()
	line_paths.clear()
	roster.clear()
	active_audio.clear()
	if engine and is_instance_valid(engine):
		roster.append({"node":engine,"title":"Emergency response","job":incident.type,"points":true,"site":"response","activity":"Dispatched","perch":Vector3(0,3.4,-2.7)})
	for d in records.sites:
		if not SITES.has(d.kind):continue
		var n
		match d.kind:
			"Rail","Metro":n=Railway.new()
			"Airfield","Port":n=Transport.new()
			"Works","Response","Yard":n=Works.new()
			_:n=Community.new()
		add_child(n)
		sites[d.id]=n
		n.setup(self,d)
	for key in ["Rail","Metro"]:
		var line:=sites.values().filter(func(n):return n.kind==key)
		line.sort_custom(func(a,b):return a.position.x<b.position.x)
		var standby=null
		var fork=null
		for station in line:
			station.data.standby=false
			if station.data.get("branch",false):fork=station
		if fork and line.size()>=3:
			line.erase(fork)
			standby=fork
			if records.get(key+"_branch",false):
				standby=line.pop_back()
				line.append(fork)
			standby.data.standby=true
			standby.connect_line([standby])
		for stop in line:
			stop.connect_line(line)
			for other in sites.values():
				if not other.data.get("standby",false) and other.kind in ["Rail","Metro"] and other.kind!=key and other.position.distance_to(stop.position)<62:
					stop.transfer=other
					break
		if standby:
			line[0].track_section(line[-2].position,standby.position,true)
	for n in sites.values():
		roster.append_array(n.actors.values())
		if n.kind=="Rail" and n.transfer:
			var p:Vector3=n.transfer.position-n.position
			var deck:MeshInstance3D=n.box(p*.5+Vector3(22,.09,0),Vector3(2.4,.12,p.length()),n.CREAM)
			deck.rotation.y=atan2(p.x,p.z)
	if not sites.has(selected):selected=sites.keys()[0] if sites.size() else ""

func first(key:String):
	for n in sites.values():
		if n.kind==key:return n
	return null

func pad(key:String,at:Vector3) -> Rect2:
	var size:=Vector2(SITES[key][1],SITES[key][2])
	return Rect2(Vector2(at.x,at.z)-size*.5,size)

func available(area:Rect2,water:bool,height:float,crossings:Array=[]) -> String:
	if not ed.world.world_rect().encloses(area):return "Outside city limits."
	for i in ceili(area.size.x/3)+1:
		for j in ceili(area.size.y/3)+1:
			var p:=area.position+Vector2(minf(i*3,area.size.x),minf(j*3,area.size.y))
			if ed.world.water.is_water(p)!=water:return "Choose open water." if water else "Requires dry ground."
			if not water and absf(ed.world.ground_y(p)-height)>.34:return "Level this land first."
			if ed.avenues.height_at(p)!=null:
				var allowed:=false
				for x in crossings:
					if absf(p.x-x)<=5:allowed=true
				if not allowed:return "An avenue crosses this site."
	for o in ed.world.query_aabb(AABB(Vector3(area.position.x,-500,area.position.y),Vector3(area.size.x,1000,area.size.y))):
		if o.visible and BuilderWorld.footprint_rect(o).intersects(area):return "Blocked by "+o.display_name
	return ""

func location(key:String) -> Vector3:
	var p:Vector3=ed.rig.target.round()
	var align=first(key)
	if key in ["Rail","Metro"] and align:
		if alignment_mode==0:p.z=align.position.z
		p.x=align.position.x+snappedf(p.x-align.position.x,8)
	var flat:=Vector2(p.x,p.z)
	p.y=ed.world.water.level_at(flat) if key=="Port" else ed.world.ground_y(flat)
	return p

func problem(key:String,p:Vector3) -> String:
	var area:=pad(key,p)
	for n in sites.values():
		if pad(n.kind,n.position).intersects(area):return "Too close to "+n.title
	for line in line_paths:
		if line.intersects(area) and key not in ["Rail","Metro"]:return "Rail corridor occupied."
	var crossings:=[p.x+31] if key=="Rail" else []
	var result:=available(area,key=="Port",p.y,crossings)
	if result!="":return result
	if key in ["Rail","Metro"] and first(key):
		var line:=sites.values().filter(func(n):return n.kind==key)
		line.sort_custom(func(a,b):return a.position.x<b.position.x)
		if line.any(func(n):return n.data.get("branch",false)):return "Close the branch terminal before extending this line."
		var start:Vector3=line[-1].position
		if alignment_mode==2:
			if line.size()<2:return "Build two stations before branching."
			if p.x<=line[-2].position.x+80:return "Place the branch east of the junction."
			if absf(line[-1].position.z-p.z)<40:return "Separate the two terminals by at least 40 m."
			start=line[-2].position
		elif p.x<line[0].position.x:start=line[0].position
		elif p.x<start.x and line.any(func(n):return n.position.z!=p.z):return "Extend curved lines at either end."
		if p.z!=start.z and absf(p.x-start.x)<80+absf(p.z-start.z)*2:return "Lengthen the curve approach or reduce the offset."
		if absf(start.y-p.y)>.34:return "Stations need level platforms."
		var span:=Rect2(minf(start.x,p.x),minf(start.z,p.z)-3,absf(start.x-p.x),absf(start.z-p.z)+(6 if key=="Metro" else 13))
		for n in sites.values():
			if n.kind!=key and pad(n.kind,n.position).intersects(span):return "Clear the track corridor first."
			if n.kind=="Rail" and key=="Rail":crossings.append(n.position.x+31)
		return available(span,false,start.y,crossings)
	return ""

func change(d:Dictionary,add:bool,amount:int,city:Dictionary) -> void:
	if not is_same(world,city):return
	if add:
		records.sites.append(d)
		selected=d.id
	else:
		for i in records.sites.size():
			if records.sites[i].id==d.id:
				records.sites.remove_at(i)
				break
	transaction(amount)
	rebuild()
	if ui.visible:ui.page()

func place(key:String) -> bool:
	var p:=location(key)
	var error:=problem(key,p)
	if error!="":
		ui.notice(error)
		game.soundscape.play("Interface_Invalid_Placement")
		return false
	var s:Dictionary=game.management.state()
	var price:int=SITES[key][3] if s.get("active",false) else 0
	if price>0 and s.cash<price:
		ui.notice("Insufficient funds.")
		return false
	var d:={"id":ed.world.new_uid(),"kind":key,"at":WBUtil.vec3_to_arr(p)}
	if key in ["Rail","Metro"]:
		d.name=key+" • "+str(int(p.x))
		d.branch=alignment_mode==2 and first(key)!=null
	ed.history.commit_custom("Open "+key,[change.bind(d,true,-price,world)],[change.bind(d,false,price,world)])
	game.soundscape.play("Actions_Lay_Rail" if key in ["Rail","Metro"] else "Construction_Concrete",p,"tools")
	return true

func remove_site() -> void:
	if not sites.has(selected):return
	var d:Dictionary=sites[selected].data
	ed.history.commit_custom("Close "+d.kind,[change.bind(d,false,0,world)],[change.bind(d,true,0,world)])

func transaction(amount:int) -> void:
	var s:Dictionary=game.management.state()
	if s.get("active",false):s.cash+=amount
	records.net=int(records.get("net",0))+amount

func spend(n,value:int) -> bool:
	var s:Dictionary=game.management.state()
	if s.get("active",false) and s.cash<value:
		ui.notice("Not enough city funds.")
		return false
	transaction(-value)
	n.data.spent+=value
	game.soundscape.play("Interface_Budget_Paid")
	return true

func news(msg:String) -> void:
	records.reports.push_front(msg)
	records.reports.resize(mini(10,records.reports.size()))
	game.life.trade.log_event(msg)

func add_goods(count:int) -> void:
	records.goods+=count

func load_goods(limit:int) -> int:
	var available_units:=mini(limit,records.goods)
	records.goods-=available_units
	if available_units==0 and not first("Port"):
		var state:Dictionary=game.management.state()
		if not state.get("active",false) or state.cash>=limit*2:
			transaction(-limit*2)
			available_units=limit
	return available_units

func deliver(n,count:int) -> void:
	if count==0:return
	if n.kind=="Port" and sites.values().filter(func(site):return site.kind=="Rail").size()>1:
		add_goods(count)
		n.earn(count,count,"goods landed")
		return
	var nearest:=""
	var distance:=INF
	for uid in game.life.trade.depots:
		var depot=ed.world.get_object(uid)
		if depot and depot.position.distance_to(n.position)<distance:
			nearest=uid
			distance=depot.position.distance_to(n.position)
	if nearest!="":
		var ledger:Dictionary=game.life.trade.book(nearest)
		ledger.goods+=count
		ledger.received+=count
		n.data.last="Delivered to "+game.management.title(ed.world.get_object(nearest))
	else:n.data.last="Exported"
	n.earn(count,count*3,"goods")

func invoke(n) -> void:
	manual=true
	n.action()
	manual=false
	ed.history.mark_dirty()

func at_site(pos:Vector3):
	for n in sites.values():
		if pad(n.kind,n.position).has_point(Vector2(pos.x,pos.z)):return n
	return null

func ambience(p:Vector3) -> String:
	if not incident.is_empty() and response and p.distance_to(response.global_position)<19:
		if incident.type=="Brush fire":return "Utilities_Brush_Fire"
		if incident.type=="Building fire":return "Utilities_Fire"
		if incident.type=="Flash flood":return "Water_River"
	var n=at_site(p)
	if n:return n.mix()
	return ""

func open_railway() -> void:
	await get_tree().process_frame
	var rail=first("Rail")
	if not rail:return
	game.hud.set_simple(true)
	ed.rig.yaw=22
	game.cinema.hour=12
	game.cinema.lighting()
	selected=rail.data.id
	focus(rail.position+Vector3(-10,0,7),64)
	ui.switch(0)

func enter_ride(a:Dictionary,onboard:=false) -> void:
	if not game.life.running:game.toggle_play()
	game.cinema.enter("Follow")
	game.cinema.following=a.duplicate()
	var site=sites.get(a.get("site",""))
	if site and site.kind in ["Rail","Metro"] and site.head.train==a.node:
		game.cinema.following.train_head=site.head
	else:
		game.cinema.following=a
	game.cinema.onboard=onboard
	game.cinema.chase=Vector3.ZERO
	ui.hide()

func focus(p:Vector3,span:=42.0) -> void:
	game.cinema.leave()
	ed.rig.target=p
	ed.rig.distance=span
	ed.rig.snap_to_target()

func hit(p:Vector2) -> bool:
	var camera:Camera3D=ed.rig.camera
	for a in roster:
		var n:Node3D=a.node
		if n.is_visible_in_tree() and not camera.is_position_behind(n.global_position) and camera.unproject_position(n.global_position+Vector3.UP).distance_to(p)<15:
			enter_ride(a)
			return true
	var point=ed.landscape.point(p)
	if point==null:return false
	var n=at_site(Vector3(point.x,0,point.y))
	if not n:return false
	selected=n.data.id
	ui.page()
	return true

func outage(key:String) -> bool:
	return incident.get("type","")==key

func utility(key:String) -> float:
	var supply:=1.0
	var plant=first("Works")
	if plant and plant.data.mode==0 and key in ["Power","Water"]:supply+=.15
	if outage("Grid shutdown") and key=="Power":supply*=.46
	if outage("Burst main") and key=="Water":supply*=.5
	if outage("Flash flood") and key=="Waste":supply*=.62
	return supply

func emergency(key:String) -> void:
	if not incident.is_empty() or not EVENTS.has(key):return
	var candidates:=[]
	var wanted:String={"Building fire":"Business","Brush fire":"Park","Grid shutdown":"Power","Burst main":"Water","Tremor":"Homes"}.get(key,"")
	for o in ed.world.objects.values():
		if (wanted!="" and game.management.role(o)==wanted) or (wanted=="" and o.layer=="road"):candidates.append(o)
	var pos:Vector3=ed.rig.target
	var district: String="Citywide"
	if candidates.size():
		var o=candidates[int(records.get("cases",0))%candidates.size()]
		district=str(o.extra.get("district","Citywide"))
		pos=o.position+o.basis.z*(o.size.z*.5+1.2)
	pos.y=ed.world.ground_y(Vector2(pos.x,pos.z))
	incident.merge({"type":key,"at":WBUtil.vec3_to_arr(pos),"age":0.0,"sent":false,"travel":0.0,"loss":0})
	records.cases=int(records.get("cases",0))+1
	if world.get("avalon",false) and world.get("citizen",false):
		MeridianCity.incident_open(MeridianCity.state(world),int(records.cases),key,incident.at,int(world.get("day",0)),district)
	news("Emergency • "+key)
	show_response()
	if key!="Brush fire":game.soundscape.play(EVENTS[key],pos)
	game.soundscape.play("Interface_Budget_Alert")
	ed.history.mark_dirty()

func show_response() -> void:
	response=Node3D.new()
	add_child(response)
	response.position=WBUtil.arr_to_vec3(incident.at)
	var label:=Label3D.new()
	response.add_child(label)
	label.text=incident.type
	label.position.y=7
	label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	label.modulate=Color("ffab70")
	for i in 14:
		var c:=Color("e56330") if "fire" in incident.type else (Color("56b7da") if incident.type in ["Burst main","Flash flood"] else Color("8a7564"))
		var n:MeshInstance3D=game.life._box(response,Vector3.ONE,Vector3.ZERO,c,"fire" in incident.type)
		if "fire" in incident.type:
			n.mesh=preload("res://scenes/street/Facet.res")
			if i%2:n.material_override.emission=Color("ffac37")
			if i%3==0:
				n.material_override.emission_enabled=false
				n.material_override.albedo_color=Color("746962")
		effects.append(n)
	if incident.sent:deploy()

func dispatch() -> void:
	if incident.is_empty() or incident.sent:return
	var depot=first("Response")
	var cost:=150 if depot else 500
	transaction(-cost)
	incident.loss+=cost
	incident.sent=true
	incident.travel=0.0
	incident.local=depot!=null
	incident.start=WBUtil.vec3_to_arr(depot.position+Vector3(0,0,6) if depot else response.position+Vector3(-70,0,0))
	incident.time=clampf(response.position.distance_to(WBUtil.arr_to_vec3(incident.start))/12,5,38)+(0 if depot else 15)
	news("Dispatch • "+incident.type)
	deploy()
	game.soundscape.play("Services_Depot_Dispatch",engine.position)
	game.soundscape.play("Services_Distant_Siren",response.position)
	ed.history.mark_dirty()

func deploy() -> void:
	var Motor=preload("res://scripts/world/avalon_motor.gd")
	var style="Engine" if "fire" in incident.type else ("Medic" if outage("Tremor") or outage("Flash flood") else "Patrol")
	engine=Motor.new().build(style,Color(Motor.SPECS[style][6]),Motor.SPECS[style][0])
	add_child(engine)
	engine.position=WBUtil.arr_to_vec3(incident.start)
	var roof=engine.body.mesh.get_aabb().end.y
	for i in 2:
		sirens.append(game.life._box(engine,Vector3(.44,.23,.34),Vector3(i-.5,roof,0),Color("ec3728") if i==0 else Color("2a6bff"),true))
	var path:=PackedVector3Array([engine.position])
	var graph:AStar3D=game.life.graph
	if graph.get_point_count()>0:
		var a:=graph.get_closest_point(engine.position)
		var b:=graph.get_closest_point(response.position)
		path.append_array(graph.get_point_path(a,b))
	path.append(response.position+Vector3.RIGHT*3)
	var route:=Curve3D.new()
	for p in path:route.add_point(p)
	engine.set_meta("route",route)
	roster.append({"node":engine,"title":"Emergency response","job":incident.type,"points":true,"site":"response","activity":"Dispatched","perch":Vector3(0,3.4,-2.7)})

func clear_response() -> void:
	if is_instance_valid(engine):
		if game.cinema.following.get("node")==engine:game.cinema.leave()
		roster=roster.filter(func(a):return a.node!=engine)
		engine.queue_free()
		engine=null
	if is_instance_valid(response):response.queue_free()
	response=null
	sirens.clear()
	effects.clear()
	blocked_roads.clear()

func update_incident(dt:float) -> void:
	if incident.is_empty():
		if sites.is_empty() or not records.auto:return
		records.schedule-=dt
		if records.schedule<=0:
			emergency(EVENTS.keys()[int(records.get("cases",0))%EVENTS.size()])
			records.schedule=240
		return
	var old:=float(incident.age)
	incident.age+=dt
	if int(old/5)!=int(incident.age/5):
		var loss:=mini(160,20+int(old))
		incident.loss+=loss
		transaction(-loss)
	if not incident.sent and records.auto and incident.age>=12:dispatch()
	var severity:=minf(1,incident.age/22+.37)
	for i in effects.size():
		var n:Node3D=effects[i]
		var r:=severity*(i%4+1)
		n.position=Vector3(cos(i*2.4)*r,.43,sin(i*2.4)*r)
		n.rotation.y=i*1.34
		if "fire" in incident.type:
			n.scale=Vector3(1,1.5+sin(i+incident.age*6),1)*severity*1.7
			n.position.y=n.scale.y*.5
			if i%3==0:
				n.position.y+=fmod(incident.age*2+i,7)
				n.scale=Vector3.ONE*(.88+n.position.y*.25)
		elif outage("Burst main"):
			n.position.y=4*absf(sin(incident.age*3+i))
			n.scale=Vector3(.27,.87,.3)
		elif outage("Flash flood"):n.scale=Vector3(4,.17,4)*severity
		elif outage("Grid shutdown"):n.visible=sin(incident.age*8+i)>0.5
		else:n.scale=Vector3(1.4,.95,1.35)*severity
	if not incident.sent:return
	var route:Curve3D=engine.get_meta("route")
	var f:=clampf(incident.travel/incident.time,0,1)
	var before:=float(incident.travel)
	incident.travel+=dt
	var length:=route.get_baked_length()
	var new_point:=route.sample_baked(f*length)
	var delta:=new_point-engine.position
	if delta.length_squared()>.0001:engine.rotation.y=atan2(-delta.x,-delta.z)
	engine.position=new_point
	engine.advance(true)
	for i in 2:sirens[i].visible=int(incident.travel*6)%2==i
	if f<1:
		var siren:="Services_Fire_Engine_Loop" if "fire" in incident.type else "Services_Police_Loop"
		if before<1 and incident.travel>=1:game.soundscape.play("Services_Car_Alarm",response.position)
		if incident.local and incident.type not in ["Tremor","Flash flood"]:
			active_audio["dispatch"]={"node":engine,"event":siren,"gain":.55}
		elif before<incident.time*.6 and incident.travel>=incident.time*.6:
			game.soundscape.play("Services_Ambulance_Pass" if incident.type in ["Tremor","Flash flood"] else ("Services_Fire_Engine_Pass" if "fire" in incident.type else "Services_Police_Pass"),engine.position)
	else:
		if before<incident.time+.2 and incident.travel>=incident.time+.2:game.soundscape.play("Actions_Repair_Road",engine.position)
		response.scale=Vector3.ONE*clampf(1-(incident.travel-incident.time)/7,.02,1)
		if incident.travel>=incident.time+7:
			news("%s cleared • $%d total"%[incident.type,incident.loss])
			if world.get("avalon",false) and world.get("citizen",false):
				if MeridianCity.incident_cleared(MeridianCity.state(world),int(records.get("cases",0)),int(incident.loss),int(world.get("day",0))):
					news("Recovery assessment scheduled • "+incident.type)
					recovery.damage(str(int(records.get("cases",0))),response.position if is_instance_valid(response) else WBUtil.arr_to_vec3(incident.at))
				ed.history.mark_dirty()
			incident.clear()
			clear_response()
			game.soundscape.play("Interface_Confirm")

func delay_at(p:Vector3) -> bool:
	if response and p.distance_squared_to(response.position)<144:return true
	for gate in blocked_roads.values():
		if absf(p.x-gate.x)<4 and absf(p.z-gate.z)<6:return true
	return false

func _process(dt:float) -> void:
	if not is_same(world,ed.world.city):refresh_world()
	if not game.life.running:
		if game.cinema.following.has("site"):
			for n in sites.values():
				if n.kind in ["Rail","Metro"]:
					for train in n.cabs:n.cabs[train].visible=game.cinema.onboard and game.cinema.following.node==train
		active_audio.clear()
		return
	var elapsed:float=dt*game.management.speed
	active_audio.clear()
	blocked_roads.clear()
	for n in sites.values():
		n.advance(elapsed)
		if n.kind=="Rail" and n.closed:blocked_roads[n.data.id]=n.position+Vector3(31,0,4)
		for key in n.loops:active_audio[n.data.id+key]=n.loops[key]
	update_incident(elapsed)
	recovery.update(elapsed)
	var school:bool=game.cinema.hour>=8 and game.cinema.hour<16
	if last_school!=school:
		last_school=school
		for uid in game.life.schools:
			var schoolhouse=ed.world.get_object(uid)
			if schoolhouse:game.soundscape.play("Services_School_Bell",schoolhouse.position)


func walkable(pos:Vector3) -> bool:
	var n=at_site(pos)
	if not n:return true
	var p:=Vector2(pos.x-n.position.x,pos.z-n.position.z)
	for rect in n.blocks:
		if rect.has_point(p):return false
	return true



func platform(p:Vector3):
	var n=at_site(p)
	if n and n.kind in ["Rail","Metro"] and absf(p.x-n.position.x)<26 and p.z<n.position.z-2:return n
	return null

func rail_floor(p:Vector3) -> float:
	var n=at_site(p)
	if not n or n.kind not in ["Rail","Metro"]:return p.y
	var local:Vector3=p-n.position
	if local.z< -2.25 and local.z> -9.18 and absf(local.x)<28:
		return n.position.y+1.38*clampf((28-absf(local.x))/4,0,1)
	return p.y

func exit_train() -> void:
	var cam=game.cinema
	var head=cam.following.get("train_head")
	if not head:return
	var s:Dictionary=head.data.local
	if s.dwell<=0:return
	var stop=head.stations[int(s.index)]
	cam.enter("Walk")
	cam.current=stop.position+Vector3(4,1.38,-4.19)
	cam.heading=PI


func crossing_stop(p:Vector3,direction:Vector3) -> bool:
	for gate in blocked_roads.values():
		var delta:Vector3=gate-p
		if absf(delta.x)<4 and absf(delta.z)>7 and absf(delta.z)<14 and delta.dot(direction)>0:return true
	return false

func occupied(rect:Rect2) -> bool:
	for n in sites.values():
		if rect.intersects(pad(n.kind,n.position)):return true
	for line in line_paths:
		if line.intersects(rect):return true
	return false

