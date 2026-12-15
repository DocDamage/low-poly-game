extends RefCounted
## A visit streams a single floor at its actual world elevation.
const PLANS=preload("res://scripts/world/site_plans.gd").PLANS
var levels:Array
var index:=0
var plan:Dictionary
var site:PlacedObject
var key:String
var room:Node3D
var obstacles:Array[Rect2]=[]
var positions:Dictionary={}
var was_visible:bool
var habitat:Node3D
var props:RefCounted
var markers:Array[Label3D]=[]
var show_original:=false
const Staircase=preload("res://scripts/world/site_stairs.gd")
var stairs:Staircase

func start(cam,o:PlacedObject):
	site=o
	was_visible=o._model==null or o._model.visible
	key=o.asset_id.get_file()
	levels=PLANS[key]
	room=cam.room
	change(cam,0)

func restore():
	if is_instance_valid(site) and site._model:site._model.visible=was_visible

func cutaway(active:bool):
	if is_instance_valid(site) and site._model:site._model.visible=was_visible and (show_original or not active)

func change(cam,step:int,climbing:=false):
	if not is_instance_valid(site):return
	if not climbing and plan and clear(cam.current) and room.to_local(cam.current).z<plan.depth*.5-.7:positions[index]=room.to_local(cam.current)
	index=posmod(index+step,levels.size())
	plan=levels[index]
	for child in room.get_children():
		if stairs and child==stairs.node:continue
		room.remove_child(child)
		child.queue_free()
	var angle:=site.rotation.y
	var dimensions:=Vector3(site.scale.x,1,site.scale.z)
	if key in ["Wall","Gate"]:
		angle-=PI*.5
		dimensions=Vector3(site.scale.z,1,site.scale.x)
	room.global_transform=Transform3D(Basis(Vector3.UP,angle)*Basis.from_scale(dimensions),site.position+Vector3.UP*plan.elevation*site.scale.y)
	if levels.size()>1:
		if not stairs:
			stairs=preload("res://scripts/world/site_stairs.gd").new()
			var frame:=Transform3D(room.basis,site.position).translated_local(Vector3.BACK*(levels[0].depth*.5+stairs.OFFSET))
			stairs.configure(key,levels,frame,site.scale.y)
			room.add_child(stairs.node)
			stairs.node.top_level=true
			stairs.node.global_transform=frame
		if not climbing:stairs.reset(index)
		room.global_transform=stairs.floor_transform(index,plan.depth)
	show_original=index==0 and key in ["Eiffel","Stonecircle"]
	cutaway(true)
	markers.clear()
	obstacles.clear()
	for b in plan.blocks:block(b[0],b[1],b[2],b[3])
	if not show_original:
		var model:=MeshInstance3D.new()
		model.mesh=load("res://scenes/floors/"+plan.mesh+".res")
		room.add_child(model)
		preload("res://scripts/world/showroom.gd").outfit(room,key,plan,index,model)
	elif key=="Eiffel":
		for x in [-55,55]:
			for z in [-55,55]:block(x,z,17,17)
	else:
		for j in 30:
			if j in [2,6,7,8,14,17,22,28]:continue
			var a:=j*TAU/30
			block(15*cos(a),-15*sin(a),2,2)
		for j in 5:
			var a:=PI*(.05+.9*j/4)
			for s in [-1,1]:block(8*cos(a)+1.4*s*sin(a),-8*sin(a)+1.4*s*cos(a),2,2)
	for i in plan.get("tour",{}):
		var marker:=Label3D.new()
		room.add_child(marker)
		marker.position=stop(int(i))+Vector3(0,2.34,0)
		marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED
		marker.text="%02d   %s"%[int(i)+1,preload("res://scripts/world/landmark_catalog.gd").ENTRIES[key].tour[int(i)]]
		marker.font_size=46
		marker.outline_size=12
		marker.pixel_size=.0036
		markers.append(marker)
		marker.visibility_range_begin=2.6
		marker.modulate=Color("ffe4a5")
		marker.visibility_range_end=28
		marker.visibility_range_end_margin=6
	for j in range(ceili(plan.depth/14.)):
		var light:=OmniLight3D.new()
		room.add_child(light)
		light.position=Vector3(0,minf(plan.height-.4,4),plan.depth*.5-7-j*14)
		light.position.y+=grade(light.position.z)
		light.omni_range=14
		light.light_color=Color("8badff") if key in ["Pearl","Cosmos","Mile"] else (Color("ffe0eb") if key in ["Flush","Cactus","Dice"] else (Color("d4ecff") if key in ["Medical","Neuro","Cache","Pulse"] else Color("ffdfad")))
		light.light_energy=2.2
		light.omni_attenuation=.65
	if preload("res://scripts/world/landmarks.gd").active(cam.ed.world.city,site.uid):
		for j in 6:
			var pos:=Vector3(1.23 if j%2 else -1.23,0,(j-3)*1.4)
			if not clear(room.to_global(pos)):continue
			var visitor:Node3D=cam.main.life._person(8+j)
			room.add_child(visitor)
			visitor.position=pos+Vector3.UP*grade(pos.z)
			visitor.rotation.y=PI*.5 if j%2 else -PI*.5
	habitat=null
	if not plan.live.is_empty():
		habitat=preload("res://scripts/world/living_exhibits.gd").new()
		room.add_child(habitat)
		habitat.populate(plan)
	props=preload("res://scripts/world/exhibit_props.gd").new()
	props.install(self,cam)
	props.hang_selection(key)
	props.furnish(self)
	var locals=preload("res://scripts/world/locals.gd").new()
	locals.name="Locals"
	room.add_child(locals)
	if key=="Mile":
		var shops=preload("res://scripts/world/mile_shops.gd").new()
		shops.name="Shops"
		room.add_child(shops)
		shops.build(self,cam.main.life)
	locals.populate(self,cam.main.life,key,(site.uid+":"+str(index)).hash(),true)
	if climbing:return
	cam.current=room.to_global(positions.get(index,Vector3(0,0,plan.depth*.5-2.35)))
	cam.heading=angle
	cam.pitch=-.06
	cam.room_action=""

func block(x:float,z:float,w:float,d:float):
	obstacles.append(Rect2(x-w/2,z-d/2,w,d).grow(.24))

func clear(p:Vector3)->bool:
	var at:=room.to_local(p)
	if stairs and at.z>plan.depth*.5-1.35:
		if absf(at.x)<.91 and at.z<plan.depth*.5+.25:return true
		if stairs.in_stair(stairs.local_point(p)):return true
	if absf(at.x)>plan.width*.5-.56 or absf(at.z)>plan.depth*.5-.56:return false
	var v:=Vector2(at.x,at.z)
	if plan.round and v.length()>plan.width*.5-.57:return false
	for r in obstacles:
		if r.has_point(v):return false
	return true

func camera_update(cam):
	for marker in markers:
		marker.visible=cam.current.distance_to(marker.global_position)>2.95

func grade(z:float)->float:
	if key=="Khufu" and index==0:return clampf((19.5-z)*.5,0,21)
	return 0

func walk(start_position:Vector3,end_position:Vector3,cam=null)->Vector3:
	var delta:=end_position-start_position
	delta.y=0
	var n:=maxi(1,ceili(delta.length()/(.18*minf(1,minf(room.scale.x,room.scale.z)))))
	var at:=start_position
	for i in n:
		var step:=delta/n
		if stairs and cam and stairs.local_point(at+step).z>=-stairs.OFFSET-.57:
			var moved:=stairs.advance(at,at+step,index)
			if moved==at:
				moved=stairs.advance(at,at+Vector3.RIGHT*step.x,index)
				if moved==at:moved=stairs.advance(at,at+Vector3.BACK*step.z,index)
			at=moved
			var landing:=stairs.nearest()
			if landing!=index:change(cam,landing-index,true)
		elif clear(at+step):at+=step
		elif clear(at+Vector3.RIGHT*step.x):at.x+=step.x
		elif clear(at+Vector3.BACK*step.z):at.z+=step.z
	if key=="Khufu" and index==0 and room.to_local(at).z<=plan.depth*.5-.56:
		at.y=room.global_position.y+grade(room.to_local(at).z)
	return at

func destination(i:int)->int:
	for n in levels.size():
		if levels[n].get("tour",{}).has(str(i)):return n
	return -1

func stop(i:int)->Vector3:
	var v:Array=levels[destination(i)].tour[str(i)]
	return Vector3(v[0],grade(v[1]),v[1])

func guide(cam)->String:
	var result:String=plan.title
	if stairs and stairs.local_point(cam.current).z> -stairs.OFFSET:return "Stairs  •  %.1f m  •  %s"%[cam.current.y-site.position.y,result]
	if levels.size()>1:result+="  %d/%d  [PgUp/Dn • stairs by entry]"%[index+1,levels.size()]
	if cam.tour_stop>=3:return result+"  •  Tour complete"
	var floor_id:=destination(cam.tour_stop)
	if floor_id!=index:return result+"  •  G to "+str(floor_id+1)
	var offset:Vector3=room.to_global(stop(cam.tour_stop))-cam.current
	var bearing:=wrapf(atan2(-offset.x,-offset.z)-cam.heading,-PI,PI)
	var direction:="ahead" if absf(bearing)<.48 else ("behind" if absf(bearing)>2.6 else ("left" if bearing>0 else "right"))
	return result+("  •  E visit" if offset.length()<=2.1 else "  •  %dm %s"%[ceilf(offset.length()),direction])
