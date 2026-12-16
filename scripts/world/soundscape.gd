extends Node
## One controller for the lifetime of the game, including city reloads.
const BUSES:=["Music","Interface","Districts","Weather","World effects","Radio"]
const TRIM:=[0,-3,-2,-4,-2,0]
const Venues=preload("res://scripts/world/venues.gd")
var library:=preload("res://scripts/world/audio_library.gd").new()
var radio:=preload("res://scripts/world/city_radio.gd").new()
var music:=AudioStreamPlayer.new()
var listener:=AudioListener3D.new()
var main
var ed
var cam
var life
var beds:={}
var pools:={}
var next_time:={}
var movers:={}
var passed:={}
var last_cell:=Vector3.INF
var last_incident:=-1
var tick:=0.0
var thunder:=2.5
var zoom:=0.0
var wet:=0.0
var focus:=Vector3.ZERO
var popup:AcceptDialog
var test_mode:=false

func setup(m) -> void:
	main=m
	ed=m.editor
	cam=m.cinema
	life=m.life
	m.add_child(self)
	process_mode=Node.PROCESS_MODE_ALWAYS
	process_priority=30
	for bus in BUSES:
		if AudioServer.get_bus_index(bus)<0:
			AudioServer.add_bus()
			var idx:=AudioServer.bus_count-1
			AudioServer.set_bus_name(idx,bus)
			AudioServer.set_bus_send(idx,"Master")
		level(bus,Settings.get_value("audio_"+bus,100))
	var guard:=AudioEffectHardLimiter.new()
	guard.ceiling_db=-2.0
	AudioServer.add_bus_effect(0,guard)
	library.initialize()
	ed.add_child(listener)
	listener.make_current()
	for key in ["district","rain","wind"]:
		var pair:=[]
		for i in 2:
			var player:=AudioStreamPlayer.new()
			player.bus="Districts" if key=="district" else "Weather"
			add_child(player)
			pair.append(player)
		beds[key]={"pair":pair,"event":"","want":"","index":1,"fade":1.0,"age":0.0,"level":0.0,"target":1.0,"gains":[0.0,0.0]}
	for key in ["screen","area","tools","passes","steps","world"]:
		pools[key]=[]
		for i in {"screen":5,"area":2,"tools":2,"passes":4,"steps":5,"world":8}[key]:
			var player
			if key in ["screen","area"]:
				player=AudioStreamPlayer.new()
				add_child(player)
			else:
				player=point()
			pools[key].append(player)
	add_child(music)
	var suite:=load("res://Music/Morning_to_Midnight.ogg") as AudioStreamOggVorbis
	suite.loop=true
	suite.loop_offset=0
	music.bus="Music"
	music.volume_db=-9
	music.stream=suite
	music.play()
	add_child(radio)
	radio.setup(self)
	var channel=preload("res://scripts/world/broadcast.gd").new()
	channel.game=m
	add_child(channel)
	ed.history.committed.connect(committed)
	ed.placement.info_changed.connect(snap)
	ed.roads.cell_entered.connect(func():
		if available("snap",150):play("Interface_Grid_Snap",Vector3.ZERO,"",0.35))
	ed.message.connect(message)
	get_tree().node_added.connect(watch)
	for b in main.find_children("*","BaseButton",true,false):watch(b)
	listen()
	scan()
	if OS.get_cmdline_user_args().has("--audio-audit"):
		var audit:=preload("res://tests/audio_audit.gd").new()
		add_child(audit)
		audit.begin.call_deferred(self)

func level(bus:String,value:float) -> void:
	var index:=AudioServer.get_bus_index(bus)
	AudioServer.set_bus_mute(index,value<=0)
	AudioServer.set_bus_volume_db(index,TRIM[BUSES.find(bus)]+linear_to_db(maxf(value,0.01)/100))

func point() -> AudioStreamPlayer3D:
	var player:=AudioStreamPlayer3D.new()
	ed.add_child(player)
	player.bus="World effects"
	player.unit_size=6
	player.max_db=0
	return player

func available(tag:String,ms:int) -> bool:
	var now:=Time.get_ticks_msec()
	if next_time.get(tag,0)>now:return false
	next_time[tag]=now+ms
	return true

func play(event:String,at:=Vector3.ZERO,group:="",scale:=1.0):
	if not is_inside_tree():return null
	if not library.events.has(event):
		push_error("Unknown audio event "+event)
		return null
	var spec:Dictionary=library.events[event][0]
	if spec.loop:return null
	if spec.mode=="Screen":group="screen"
	elif spec.mode=="Area":group="area"
	else:
		if group=="":group="world"
		if group!="tools":
			scale*=1-smoothstep(14,90,zoom)
		if scale<0.01 or listener.global_position.distance_to(at)>=spec.range_m:return null
	var pool:Array=pools[group]
	var player=pool[0]
	for candidate in pool:
		if not candidate.playing:
			player=candidate
			break
	pool.erase(player)
	pool.append(player)
	var take:=library.pick(event)
	player.stop()
	player.stream=library.stream(take)
	player.set_meta("event",event)
	if player is AudioStreamPlayer3D:
		player.max_distance=take.range_m
		player.global_position=at
	elif spec.mode=="Screen":player.bus="Interface"
	else:player.bus="Weather" if take.category=="Weather" else "Districts"
	player.volume_linear=db_to_linear(take.gain_db)*scale
	player.play()
	return player

func bed(key:String,event:String,volume:=1.0) -> void:
	var b:Dictionary=beds[key]
	b.want=event
	b.target=volume
	if b.fade<1 or (event==b.event and (event=="" or b.age<100)):return
	b.age=0
	b.index=1-b.index
	b.fade=0.0
	b.event=event
	var player:AudioStreamPlayer=b.pair[b.index]
	player.stop()
	b.gains[b.index]=0.0
	if event!="":
		var take:=library.pick(event)
		player.stream=library.stream(take)
		b.gains[b.index]=db_to_linear(take.gain_db)
		player.volume_linear=0
		player.play()

func fade(dt:float) -> void:
	for b in beds.values():
		b.age+=dt
		b.level=lerpf(b.level,b.target,1-exp(-2*dt))
		b.fade=minf(1,b.fade+dt/2.5)
		var old:int=1-b.index
		b.pair[b.index].volume_linear=b.level*b.gains[b.index]*sin(b.fade*PI/2)
		b.pair[old].volume_linear=b.level*b.gains[old]*cos(b.fade*PI/2)
		if b.fade>=1 and b.pair[old].playing:b.pair[old].stop()

func listen() -> void:
	var rig=ed.rig
	var orbit:bool=cam.mode=="" or (cam.mode=="Follow" and cam.overhead)
	focus=rig._cur_target if orbit else rig.camera.global_position
	zoom=(42.0 if cam.mode=="Follow" else rig._cur_distance) if orbit else 0.0
	var pos:=focus+Vector3.UP*clampf(zoom*0.12,2,16) if orbit else focus
	listener.global_transform=Transform3D(rig.camera.global_basis.orthonormalized(),pos)

func room_mix(kind:String) -> String:
	if kind in Venues.FOOD:return "Neighborhood_Restaurant"
	match kind:
		"Warehouse","Workshop","Farm","Fishery":return "Utilities_Warehouse"
		"Power","Water","Waste":return "Utilities_Plant"
		"Station":return "Rail_Station_Concourse"
		"Art gallery","Hotel","Bank","Hospital":return "Interiors_Museum_Lobby"
		"School":return "Interiors_Conversation" if school_open() else "Interiors_Empty_Office"
		"Homes","Office","Radio studio","Spa","Yoga":return "Interiors_Empty_Office"
		"Cinema","Arcade","Gym","Market":return "Interiors_Crowd"
	return "Interiors_Conversation"

func school_open() -> bool:
	return cam.hour>=8 and cam.hour<16

func district() -> String:
	if cam.room:return room_mix(cam.room_kind)
	if cam.mode=="Follow" and cam.onboard:
		if cam.following.get("cabin","")!="":return cam.following.cabin
		if cam.following.get("vehicle")=="bus":return "Interiors_Coach"
		if cam.following.get("vehicle") in ["truck","van"]:return "Interiors_Truck"
	if cam.mode=="Drive":return "Interiors_Car"
	if zoom>=100:return "Districts_City_Overview"
	var local:String=main.ops.ambience(focus)
	if local!="":return local
	var night:bool=cam.hour>=20 or cam.hour<6
	var nearest:=34.0
	var kind:=""
	var label:=""
	var road:=false
	for o in ed.world.query_aabb(AABB(focus-Vector3(36,16,36),Vector3(72,80,72))):
		if not o.visible:continue
		if o.layer=="road":road=true
		if o.layer!="structure":continue
		var distance:float=o.position.distance_to(focus)
		if distance<nearest:
			nearest=distance
			label=o.display_name.to_lower()
			kind=main.management.role(o)
			if kind=="Business":kind=main.management.venue(o)
	if wet>0.4 and road:return "Districts_Rainy_Intersection"
	if "airport" in label:return "Districts_Airport_Perimeter"
	if "stadium" in label:return "Districts_Sports_Concourse"
	if "port" in label and "airport" not in label:return "Districts_Freight_Port"
	if not night and ("construction" in label or "building frame" in label):return "Districts_Worksite"
	if kind=="School" and school_open():return "Neighborhood_Schoolyard" if nearest<12 else "Districts_School_Recess"
	if kind=="Park":return "Wildlife_Crickets" if night else "Districts_City_Park"
	if kind=="Transit" or kind=="Station":return "Districts_Transit_Hub"
	if kind=="Power":return "Districts_Power_Station"
	if kind=="Water":return "Districts_Water_Treatment"
	if kind=="Fishery":return "Harbor_Docks_At_Night" if night else "Districts_Seafront"
	if kind in ["Warehouse","Workshop","Waste"] and not night:return "Districts_Industrial_Park"
	if kind=="Homes":return "Districts_Suburb_Night" if night else ("Neighborhood_Residential" if cam.hour>=12 else "Districts_Suburb_Morning")
	if night:return "Districts_Downtown_Night"
	if kind in Venues.FOOD:return "Neighborhood_Outdoor_Cafe" if nearest<12 else "Districts_Cafe_Terrace"
	if kind=="Market" and nearest<13:return "Neighborhood_Street_Market"
	if kind in Venues.RETAIL:return "Neighborhood_Shopping_Street" if kind!="Market" else "Districts_Market_Square"
	for i in 8:
		if ed.world.water.is_water(Vector2(focus.x,focus.z)+Vector2.RIGHT.rotated(i*TAU/8)*18,0.05):
			if zoom<16:
				if focus.y>7:return "Water_Sea_Cliff"
				if float(ed.world.water.setting("wind"))>.48:return "Water_Surf"
				return "Water_Gentle_Shore"
			return "Districts_Lake_At_Dusk" if cam.hour>17 else "Districts_Seafront"
	if kind=="":return "Wildlife_Park_Birds" if not road else "Districts_Civic_Center"
	return "Districts_Evening_Plaza" if cam.hour>17 else "Districts_Downtown_Midday"


func scan() -> void:
	var last_wet:=wet
	wet=maxf(1.0 if life.trade.storm else 0.0,float(ed.world.water.setting("rain")))
	radio.observe(wet,life.trade.storm,life.trade.incident)
	var mix:=district()
	if mix in ["Districts_Seafront","Harbor_Docks_At_Night"] and zoom<30 and life.running and available("gulls",23000):
		play("Harbor_Gulls",focus+Vector3(15,10,-10),"world",0.48)
	if mix=="Districts_City_Park" and zoom<35 and life.running and available("birds",13500):
		play("Wildlife_Bird_Call",focus+Vector3(-8,3,7),"world",0.62)
	bed("district",mix)
	var rain:=""
	var wind:=float(ed.world.water.setting("wind"))
	if last_wet<.86 and wet>=.86 and life.running:
		play("Weather_Night_Downpour" if cam.night else "Weather_Storm_Cell",Vector3.ZERO,"",.42)
	if wind>.6 and life.running and not cam.room and available("gust",18000):play("Weather_Gust",focus+Vector3(8,2,0),"world",.49)
	if wet>0.04:
		rain="Weather_Heavy_Rain" if wet>0.5 else "Weather_Drizzle"
		if cam.room:rain="Weather_Rain_On_Metal" if cam.room_kind in ["Warehouse","Workshop"] else "Weather_Rain_On_Roof"
		elif cam.mode=="Drive":rain="Weather_Rain_On_Car"
	bed("rain",rain,wet*(0.24 if mix=="Districts_Rainy_Intersection" or cam.room else 1.0))
	var sky:="Weather_Breeze" if wind>.12 else ""
	if mix in ["Districts_City_Park","Wildlife_Wood_Thrush","Wildlife_Crickets"]:
		sky="Weather_Trees" if wind>.4 else "Weather_Leaves"
	if wet>.7:sky="Weather_Gale"
	if wind>.82:sky="Weather_Howling_Wind"
	bed("wind",sky,0.1 if cam.room else (0.55 if wet>.7 or wind>.5 else .22))
	if life.trade.incident!=last_incident:
		last_incident=life.trade.incident
		if last_incident>=0 and life.graph.has_point(last_incident):
			play("Streets_Tire_Skid",life.graph.get_point_position(last_incident))
		if last_incident<0:
			for p in pools.world:
				if p.get_meta("event","")=="Streets_Tire_Skid":p.stop()
	traffic()

func traffic() -> void:
	var near:=[]
	if not cam.room and zoom<85:
		for rec in main.ops.active_audio.values():
			if not is_instance_valid(rec.node) or not rec.node.is_inside_tree() or not rec.node.is_visible_in_tree():continue
			var d:float=listener.global_position.distance_to(rec.node.global_position)
			if d<minf(95,library.events[rec.event][0].range_m):
				near.append([d,rec.node,rec.event,rec.gain])
	var wanted:={}
	var in_range:={}
	if not cam.room and zoom<85:
		if cam.mode=="Drive" and is_instance_valid(cam.vehicle) and cam.vehicle.is_inside_tree():
			var ride=cam.vehicle.get_node_or_null("AvalonMotor")
			if not ride or not ride.fuel_free:
				var engine="Motors_Small_Car" if absf(cam.speed)>0.4 else "Motors_Car_Idle"
				if ride and ride.spec[2]>.8:engine="Motors_V8"
				elif ride and ride.length_m>6.:engine="Motors_Diesel_Van"
				near.append([0.0,cam.vehicle,engine])
		if life.running:
			for a in life.cars:
				var node:Node3D=a.node
				if not is_instance_valid(node) or not node.is_inside_tree() or not node.is_visible_in_tree():continue
				var d:=node.global_position.distance_to(listener.global_position)
				if d>55:continue
				if a.vehicle=="car" and not is_same(a,cam.following):
					if d<26:in_range[node]=true
					if d<14 and a.speed>1 and not passed.has(node) and available("pass",850):
						play("Streets_Wet_Car_Pass" if wet>0.4 else "Streets_Car_Pass",node.global_position,"passes",0.66)
						passed[node]=true
					continue
				var event:String={"van":"Motors_Diesel_Van","bus":"Bus_Diesel_Idle","truck":"Motors_V8","garbage":"Motors_Truck_Idle"}.get(a.vehicle,"Motors_Small_Car")
				near.append([d,node,event])
			for vessel in life.vessels:
				if not is_instance_valid(vessel.node) or not vessel.node.is_inside_tree():continue
				var d:float=vessel.node.global_position.distance_to(listener.global_position)
				if d<52:near.append([d,vessel.node,"Harbor_Marine_Diesel"])
	for n in passed.keys():
		if not in_range.has(n):passed.erase(n)
	near.sort_custom(func(a,b):return a[0]<b[0])
	var slots:=4
	for p in pools.passes:
		if p.playing:slots-=1
	var factors:={}
	for entry in near.slice(0,maxi(0,slots)):
		factors[entry[1]]=entry[3] if entry.size()>3 else .67
		wanted[entry[1]]=entry[2]
	for n in movers.keys():
		if not wanted.has(n) or wanted[n]!=movers[n].event:
			movers[n].player.stop()
			movers[n].player.queue_free()
			movers.erase(n)
	for n in wanted:
		if movers.has(n):continue
		var p:=point()
		var take:=library.pick(wanted[n])
		p.stream=library.stream(take)
		p.max_distance=take.range_m
		p.global_position=n.global_position
		p.volume_linear=0
		p.play()
		movers[n]={"event":wanted[n],"player":p,"gain":db_to_linear(take.gain_db)*factors[n]}

func _process(dt:float) -> void:
	if test_mode:return
	var screen=cam.room.get_node_or_null("MovieScreen") if cam.room else null
	var watching:bool=screen!=null and screen.player.is_playing() and not screen.player.paused
	radio.sync(watching)
	listen()
	tick-=dt
	if tick<=0:
		tick=0.18
		scan()
	fade(dt)
	if wet>=0.86 and life.running:
		thunder-=dt
		if thunder<=0:
			play("Weather_Thunder",Vector3.ZERO,"",0.32 if cam.room else 0.85)
			thunder=library.rng.randf_range(20,48)
	else:
		thunder=2.5
		for p in pools.area:
			if p.playing:
				p.volume_linear*=exp(-dt*3)
				if p.volume_linear<0.001:p.stop()
	for n in movers.keys():
		var info:Dictionary=movers[n]
		var p:AudioStreamPlayer3D=info.player
		if not is_instance_valid(n) or not n.is_inside_tree() or not n.is_visible_in_tree() or cam.room:
			p.stop()
			p.queue_free()
			movers.erase(n)
		else:
			p.global_position=n.global_position
			p.volume_linear=lerpf(p.volume_linear,info.gain*(1-smoothstep(10,85,zoom)),1-exp(-5*dt))

func foot(at:Vector3,road:=false,npc:=false) -> void:
	if not is_inside_tree() or zoom>18 or listener.global_position.distance_to(at)>11:return
	if not available("pedestrian" if npc else "player",170 if npc else 105):return
	var surface:="Asphalt" if road else "Concrete"
	if cam.room and cam.room_kind in ["Bank","Office","Hotel"]:surface="Heels"
	elif main.ops.platform(at):surface="Metal"
	elif not cam.room and not road:
		if cam.season==3:surface="Snow"
		elif beds.district.event=="Districts_Seafront":surface="Sand"
	play("Footsteps_"+surface,at,"steps",0.42 if npc else 0.76)

func snap(info:Dictionary) -> void:
	if ed.tool!="stamp" or not ed.world.snap or not info.get("ok",false):return
	var cell:Vector3=info.position
	if cell!=last_cell and available("snap",150):
		play("Interface_Grid_Snap",Vector3.ZERO,"",0.35)
	last_cell=cell

func message(value:String,_severity:String) -> void:
	if value.begins_with("Not placed") or value.begins_with("Need $"):play("Interface_Invalid_Placement")
	if value.begins_with("Saved "):play("Interface_Save_Map")

func watch(node:Node) -> void:
	if node is BaseButton and not node.pressed.is_connected(click.bind(node)):
		node.pressed.connect(click.bind(node))
		if node is Button and node.get_parent()==main.hud.bar:
			node.mouse_entered.connect(func():
				if available("hover",260):play("Interface_Hover",Vector3.ZERO,"",.22))
	if node is HSlider:
		node.drag_started.connect(func():play("Interface_Press",Vector3.ZERO,"",.42))
		node.drag_ended.connect(func(_changed):play("Interface_Release",Vector3.ZERO,"",.42))

func click(button:BaseButton) -> void:
	if not is_instance_valid(button) or button.disabled:return
	var title:String=button.text if button is Button else ""
	if title=="Save":return
	var event:="Confirm"
	if button is CheckBox or button is CheckButton:event="Toggle_On" if button.button_pressed else "Toggle_Off"
	elif button is OptionButton:event="Select"
	elif title in ["×","Cancel","Close","Undo"]:event="Cancel"
	elif title=="Build":event="Open_Plans"
	elif title=="Districts":event="Zone_Paint"
	elif title=="Streets":event="Draw_Plan"
	elif title=="Editor":event="Pencil"
	elif title=="Budget":event="Book_Tap"
	elif title in ["Trade","Places","News","People","Life"]:event="Flip_Pages"
	elif title=="Map":event="Thunk"
	elif title=="Dispatch":event="Heavy_Thunk"
	elif title.ends_with("×"):event="Speed_Up"
	elif button==main.hud.play:event="Resume_Time" if life.running else "Pause_Time"
	play("Interface_"+event)

func road_stroke(points:Array) -> void:
	if points.is_empty():return
	var city:Dictionary=ed.world.city
	var prev:Vector3=points[0]
	var count:=0
	for p in points:
		if count>0 and prev.distance_to(p)<28:continue
		if count>0:await get_tree().create_timer(0.36).timeout
		if not is_same(city,ed.world.city):return
		play("Actions_Lay_Road",p,"tools")
		prev=p
		count+=1
		if count==5:break

func committed(action:String,before:Array,after:Array) -> void:
	if action=="Edit avenue":
		if after.size()<before.size():play("Interface_Cancel")
		else:
			for i in after.size():
				if i<before.size() and after[i]==before[i]:continue
				if i>=ed.avenues.routes.size():break
				var points:PackedVector3Array=ed.avenues.routes[i].line
				if ed.avenues.routes[i].wet.size()>0:play("Actions_Place_Bridge",points[0],"tools")
				else:road_stroke(Array(points))
				break
		return
	if action.begins_with("Lay road"):
		var points:=[]
		for r in after:
			if r.layer=="road":points.append(WBUtil.arr_to_vec3(r.position))
		road_stroke(points)
		return
	if action.begins_with("Build ") or action=="Generate city":
		play("Interface_Blueprint_Approved")
		return
	var removing:=after.is_empty() or action.begins_with("Erase")
	if removing and before.is_empty():return
	var rec:Dictionary=before[0] if removing else after[0]
	var at:=WBUtil.arr_to_vec3(rec.position)
	var label:String=String(rec.asset.get("name",rec.asset.get("id",""))).to_lower()
	var event:="Construction_Hammer"
	if removing:
		event="Actions_Demolish_Brick"
		if rec.layer=="nature":event="Actions_Cut_Tree"
		elif rec.layer=="road":event="Actions_Clear_Rubble"
		elif "steel" in label or "tower" in label:event="Actions_Demolish_Steel"
		elif "wood" in label or "cabin" in label:event="Actions_Demolish_Wood"
	elif action=="Upgrade":event="Actions_Upgrade_Building"
	elif not before.is_empty():return
	elif rec.layer=="nature":event="Actions_Plant_Tree"
	elif "bridge" in label:event="Actions_Place_Bridge"
	elif "rail" in label:event="Actions_Lay_Rail"
	elif "pipe" in label:event="Actions_Lay_Pipe"
	elif "pump" in label:event="Actions_Install_Pump"
	elif rec.layer=="road":event="Actions_Lay_Road"
	elif rec.layer=="structure":
		var obj=ed.world.get_object(rec.uid)
		var role:String=main.management.role(obj) if obj else ""
		var report:String={"Power":"power_capacity_added","Water":"water_capacity_added","School":"school_opened","Hospital":"hospital_opened","Park":"park_opened","Business":"business_opened"}.get(role,"")
		if report!="":radio.report(report)
		if role=="Power":event="Actions_Connect_Power"
		elif role=="Water":event="Actions_Open_Water_Main"
		elif role=="Business":event="Actions_Open_Shop"
		elif "tower" in label or "highrise" in label:event="Actions_Place_Highrise"
		else:event="Actions_Place_House"
	play(event,at,"tools")


func entered(kind:String,at:Vector3) -> void:
	await get_tree().process_frame
	if not cam.room:return
	listen()
	listener.global_position=at+Vector3.UP
	var event:="Interiors_Front_Door"
	if kind in Venues.RETAIL or kind in Venues.FOOD:event="Interiors_Shop_Entry"
	elif kind in ["Hospital","Station"]:event="Interiors_Automatic_Door"
	elif kind in ["Hotel","Office","Bank"]:event="Interiors_Revolving_Door"
	play(event,at)

func options() -> void:
	if not popup:
		popup=AcceptDialog.new()
		popup.title="Audio & credits"
		main.add_child(popup)
		var rows:=VBoxContainer.new()
		popup.add_child(rows)
		radio.controls(rows)
		for bus in BUSES:
			var row:=HBoxContainer.new()
			rows.add_child(row)
			var title:=Label.new()
			title.text=bus
			title.custom_minimum_size.x=135
			row.add_child(title)
			var slider:=HSlider.new()
			slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL
			slider.value=Settings.get_value("audio_"+bus,100)
			row.add_child(slider)
			var amount:=Label.new()
			amount.custom_minimum_size.x=60
			amount.text="%d%%"%slider.value
			row.add_child(amount)
			slider.value_changed.connect(func(value):
				amount.text="%d%%"%value
				level(bus,value)
				Settings.set_value("audio_"+bus,value))
		var credits:=RichTextLabel.new()
		credits.custom_minimum_size=Vector2(460,165)
		credits.selection_enabled=true
		credits.text=FileAccess.get_file_as_string("res://Music/Music_Credits.txt").split("Suggested credit for your game")[1].split("Keep the piano")[0].strip_edges()
		credits.text+="\n\nOriginal City Radio audio and scripts — AI-assisted production for the project. Synthetic narration rendered using CMU Flite. No affiliation with third-party radio broadcasters.\n\n"+FileAccess.get_file_as_string("res://CityRadioPack/docs/Flite_License_Notices.txt")
		rows.add_child(credits)
	UITheme.popup_fit(popup,Vector2i(610,570))

