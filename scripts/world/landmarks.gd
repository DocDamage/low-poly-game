extends RefCounted
const ENTRIES=preload("res://scripts/world/landmark_catalog.gd").ENTRIES
const PREFIX="@site/Landmark/"
const Street=preload("res://scripts/world/high_street.gd")

static func spec(id:String) -> Dictionary:
	return ENTRIES.get(id.trim_prefix(PREFIX),{}) if id.begins_with(PREFIX) else {}

static func asset(id:String) -> Dictionary:
	var d:=spec(id)
	if d.is_empty():return {}
	return {"id":id,"name":d.title,"size":d.size,"pack":d.group,"layer":"structure","category":"Buildings"}

static func mesh(key:String) -> Mesh:
	return load("res://scenes/landmarks/"+key+".res")

static func scene(key:String) -> PackedScene:
	var root:=Node3D.new()
	var model:=MeshInstance3D.new()
	model.mesh=mesh(key)
	if key in ["Pearl","Mile"]:model.add_to_group("broadcast_sites",true)
	if key=="Mile":model.add_to_group("mile_sites",true)
	preload("res://scripts/world/showroom.gd").display(model,key)
	if key in ["Breeze","HelixWind"]:
		for surface in model.mesh.get_surface_count():
			var original:=model.mesh.surface_get_material(surface) as StandardMaterial3D
			if not original:continue
			var rotor:=ShaderMaterial.new()
			rotor.shader=preload("res://scripts/world/rotors.gdshader")
			rotor.set_shader_parameter("vertical",key=="HelixWind")
			rotor.set_shader_parameter("paint",original.albedo_color)
			model.set_surface_override_material(surface,rotor)
		model.extra_cull_margin=10
	model.position=WBUtil.arr_to_vec3(ENTRIES[key].origin)
	root.add_child(model)
	model.owner=root
	var packed:=PackedScene.new()
	packed.pack(root)
	root.free()
	return packed

static func entrance(o:PlacedObject) -> Vector3:
	return o.position+o.basis.z*(o.size.z*.5+1.8)

static func rating(id:String) -> String:
	var d:=spec(id)
	if d.get("output",0)>0:return "Power +%d  •  average capacity"%d.output
	if d.get("care",0)>0:return "Hospital +%d  •  capacity"%d.care
	if d.get("demand",0)>0:return "Power −%d  •  grid demand"%d.demand
	return ""

static func service(id:String) -> String:
	var d:=spec(id)
	if d.get("output",0)>0:return "Power"
	if d.get("care",0)>0:return "Hospital"
	return {"GrandTerminal":"Transit","Quad":"School","Medical":"Hospital","Stacks":"School","Orbit":"School","GlassGarden":"Park","Bowl":"Park","Lagoon":"Park","Lyric":"Park","Baths":"Park","Cosmos":"School","Ice":"Park","Flight":"School","RailHall":"School","Forma":"Park","Works":"School"}.get(id.trim_prefix(PREFIX),"")

static func cost(id:String) -> int:
	return int(spec(id).get("cost",8000))

static func record(city:Dictionary,uid:String) -> Dictionary:
	return city.get_or_add("landmarks",{}).get_or_add(uid,{"visits":0,"tours":0,"receipts":0,"event_month":-1})

static func month(city:Dictionary) -> int:
	var s:Dictionary=city.get("economy",{})
	return int(s.month if s.get("active",false) else city.get("calendar",0))

static func active(city:Dictionary,uid:String,key: String="") -> bool:
	if city.get("avalon",false) and key=="Bowl" and int(city.get("day",0))%7==6:return true
	if uid=="avalon_Lyric" and int(city.get("day",0))%7==4:return true
	return record(city,uid).event_month==month(city)

static func ticket(life,uid:String,wallet:Dictionary) -> bool:
	var city:Dictionary=life.w.city
	var site=life.w.get_object(uid)
	var fee:=8 if active(city,uid,str(site.asset_id).trim_prefix(PREFIX) if site else "") else 4
	var s:Dictionary=city.get("economy",{})
	if s.get("active",false):
		if wallet.get("cash",0)<fee:return false
		wallet.cash-=fee
		s.cash+=fee
	else:fee=0
	var data:=record(city,uid)
	data.visits+=1
	data.receipts+=fee
	return true

static func sign(life,o:PlacedObject) -> Node3D:
	var d:=spec(o.asset_id)
	var frame:=Node3D.new()
	life.detail.add_child(frame)
	frame.position=entrance(o)-o.basis.orthonormalized().x*4
	frame.rotation.y=o.rotation.y
	if o.asset_id==PREFIX+"Mile":
		var troupe:=preload("res://scripts/world/showroom.gd").new()
		frame.add_child(troupe)
		troupe.position=Vector3(9,0,1.3)
		troupe.buskers()
	var panel:=Street.part(frame,"House",Vector3.UP*1.52)
	Street.line(panel,d.title.to_upper(),.141,.22,5.26,.422)
	Street.line(panel,"",-.275,.22,2.45,.18,true)
	var caption:Label3D=panel.get_child(1)
	caption.text=d.event.to_upper() if active(life.w.city,o.uid) else "ENTRANCE"
	caption.pixel_size=minf(.18/64.,2.49/caption.font.get_string_size(caption.text,HORIZONTAL_ALIGNMENT_LEFT,-1,64).x)
	for i in [-1,1]:
		var post:=MeshInstance3D.new()
		post.mesh=preload("res://scenes/fixtures/Spindle.res")
		post.scale=Vector3(.23,1.4,.23)
		post.position=Vector3(i*2.22,.7,-.24)
		frame.add_child(post)
		if active(life.w.city,o.uid):Street.part(frame,"Planter",Vector3(i*2.3,0,.38),PI*.5)

	if active(life.w.city,o.uid):
		for i in [-1,1]:
			var light:=SpotLight3D.new()
			frame.add_child(light)
			light.position=Vector3(i*6,1,0)
			light.rotation_degrees.x=38
			light.spot_range=42
			light.spot_angle=25
			light.light_energy=12
			light.light_color=Color("ffbb64") if i<0 else Color("84d5ff")
	return frame

static func prompt(cam) -> String:
	var o:PlacedObject=cam.ed.world.get_object(cam.room_uid)
	if not o:return "Exit"
	var d:=spec(o.asset_id)
	if cam.tour_stop>=3:return cam.fitout.guide(cam)
	var price:=" • $8" if active(cam.ed.world.city,o.uid) else " • $4"
	if cam.tour_stop>0 or not cam.main.management.state().get("active",false):price=""
	return "%s  •  %s%s"%[cam.fitout.guide(cam),d.tour[cam.tour_stop],price]

static func visit(cam) -> void:
	if cam.tour_stop>=3:return
	var life=cam.main.life
	var o:PlacedObject=cam.ed.world.get_object(cam.room_uid)
	if not o:return
	var d:=spec(o.asset_id)
	if cam.fitout.index!=cam.fitout.destination(cam.tour_stop) or cam.current.distance_to(cam.room.to_global(cam.fitout.stop(cam.tour_stop)))>2.1:
		cam.room_action="Follow the distance guide"
		return
	if cam.tour_stop==0 and not ticket(life,o.uid,life.trade.player()):
		cam.room_action="Insufficient funds"
		return
	cam.room_action="Visited "+d.tour[cam.tour_stop]
	cam.tour_stop+=1
	if cam.tour_stop==3:
		var data:=record(life.w.city,o.uid)
		data.tours+=1
		var player:Dictionary=life.trade.player()
		player.get_or_add("passport",{})[d.title]=month(life.w.city)
		cam.room_action="Passport stamped • "+d.title
		life.trade.log_event(cam.room_action,o.uid)
	cam.ed.history.mark_dirty()

static func outdoor(camera:Camera3D,o:PlacedObject,view:int,angle:float) -> void:
	var dim:Vector3=o.size*o.scale
	var basis:=Basis(Vector3.UP,o.rotation.y+angle)
	var radius:=maxf(dim.x,dim.z)*.5
	var centre:=o.position
	camera.near=.12
	camera.far=6000
	match view:
		1:
			camera.global_position=centre+basis.z*(radius*1.12+6)+Vector3.UP*2.1
			camera.look_at(centre+Vector3.UP*minf(radius*.34,dim.y*.37))
		2:
			camera.global_position=centre+basis.z*maxf(radius*2.15,dim.y*1.2)+Vector3.UP*(dim.y+radius*1.8)
			camera.look_at(centre+Vector3.UP*dim.y*.4)
		3:
			var height:=dim.y+2.
			var reach:=minf(radius*.34,14.)
			if o.asset_id==PREFIX+"Eiffel":
				height=282.*o.scale.y
				reach=10.*o.scale.x
			camera.global_position=centre+basis.z*reach+Vector3.UP*height
			camera.look_at(camera.global_position+basis.z-Vector3.UP*.45)

