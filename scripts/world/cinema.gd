extends Node3D
const Heron=preload("res://scripts/leisure/heron.gd")
var posts
var venues
var arcade_pulse
var wings
var tether=preload("res://scripts/world/traversal_line.gd").new()

func fleet_tick(dt):
	var session=main.hud.phone.tale.ui.session
	var rental=is_instance_valid(session) and session.get("rental")==true
	var key=session.rental_model if rental else fleet_ride
	if not Heron.military(key) or (not rental and Motor.FRONTIER.DATA.has(key)):
		if arcade_pulse and arcade_pulse.active_model!="":arcade_pulse.end_round()
		return
	if paused or main.hud.phone.visible or (rental and (session.paused or session.done or not session.scene)):
		if arcade_pulse:arcade_pulse.hud.hide()
		return
	if not arcade_pulse:
		arcade_pulse=preload("res://scripts/world/arcade_pulse.gd").new()
		arcade_pulse.cam=self
		add_child(arcade_pulse)
	var fly=key in Heron.AIR
	var source=vehicle
	if rental:source=session.scene.body if fly else session.scene.sport.hull
	if not source:return
	var firing=Input.is_physical_key_pressed(KEY_J) or pad.held.has(JOY_BUTTON_LEFT_SHOULDER)
	var devices=[pad.device] if pad.modern and pad.device>=0 else Input.get_connected_joypads()
	for device in devices:firing=firing or Input.is_joy_button_pressed(device,JOY_BUTTON_LEFT_SHOULDER)
	arcade_pulse.tick(minf(dt,.05),key,source,0. if fly else 1.33,fly,firing)

var fleet_ride:=""
## Frontier Motors state: height above ground or water, dive depth, climb rate.
var alt:=0.
var depth:=0.
var climb:=0.
func water_spot(from:Vector3):
	var water=ed.world.water
	var fallback=null
	var shallow=null
	for r in range(8,3200,8):
		var turns:=maxi(24,r/14)
		for k in turns:
			var p:=Vector2(from.x,from.z)+Vector2.from_angle(k*TAU/turns)*r
			if not ed.world.world_rect().grow(-6).has_point(p) or not water.has_water_cell(p):continue
			var room:=true
			for o in [Vector2(5,0),Vector2(-5,0),Vector2(0,5),Vector2(0,-5)]:room=room and water.has_water_cell(p+o)
			if not room:continue
			var spot:=Vector3(p.x,maxf(water.level_at(p)-1.25,water.bed_y(p)+.05),p.y)
			# Launches where there is room to dive (8 m); else the nearest water with any room.
			var deep:float=water.water_depth(p)
			if deep>8.:return spot
			if shallow==null and deep>4.:shallow=spot
			if fallback==null:fallback=spot
		if shallow!=null and r>1600:return shallow
	return shallow if shallow!=null else fallback
func next_post_ride():
	return posts.nearest(current) if is_instance_valid(posts) and mode=="Walk" and not room else ""
const Motor=preload("res://scripts/world/avalon_motor.gd")
## Cinematic camera and lighting. Presentation controls never move placed objects.
const PRESETS := ["Daylight", "Golden hour", "Sunset", "Night", "Overcast"]
const SEASONS := ["Spring", "Summer", "Autumn", "Winter"]
const HOURS := [13.0, 17.1, 18.1, 23.0, 12.0]
const POST := """
shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float tilt;
uniform float dof;
uniform float ao;
uniform float focus;
void vertex() { POSITION=vec4(VERTEX.xy,1.0,1.0); }
float linear_z(vec2 uv, mat4 ip) {
	float d=textureLod(depth_tex,uv,0.0).r;
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	d=d*2.0-1.0;
	#endif
	vec4 p=ip*vec4(uv*2.0-1.0,d,1.0);
	return -p.z/p.w;
}
void fragment() {
	vec2 uv=SCREEN_UV;
	float z=linear_z(uv,INV_PROJECTION_MATRIX);
	float blur=tilt*smoothstep(0.07,0.49,abs(uv.y-0.51+0.12*(uv.x-0.5)));
	blur=max(blur,dof*smoothstep(0.03,0.45,abs(z-focus)/max(1.0,focus*0.3)));
	vec3 col=textureLod(screen_tex,uv,blur*4.5).rgb;
	float shade=0.0;
	if (ao>0.0) {
		for(int i=0;i<12;i++) {
			float a=float(i)*2.39996;
			vec2 q=uv+vec2(cos(a),sin(a))*(2.0+float(i)*0.8)/VIEWPORT_SIZE;
			float diff=z-linear_z(q,INV_PROJECTION_MATRIX);
			shade+=smoothstep(0.01,0.28,diff)*(1.0-smoothstep(0.7,3.0,diff));
		}
	}
	ALBEDO=col*(1.0-ao*shade/15.0);
	ALPHA=1.0;
}
"""
var ed: WorldEditor
var main
var hour := 13.0
var season := 1
var paused := false
var cycle := false
var weather := false
var cloud := 0.0
var clock := 0.0
var post := MeshInstance3D.new()
var effect := ShaderMaterial.new()
var trail
const OpenFishing=preload("res://scripts/world/open_fishing.gd")
var angling
var expedition
var swim:=preload("res://scripts/world/swim.gd").new()

func update_fishing(dt:float):
	var boat:=OpenFishing.on_boat(self)
	if angling and (swim.active or angling.afloat!=boat or room or (not boat and mode!="Walk")):
		angling.queue_free()
		angling=null
	if swim.active or room or (not boat and mode!="Walk"):return
	if not angling:
		angling=OpenFishing.new()
		add_child(angling)
		angling.prepare(self)
	angling.tick(self,dt)
var mode := ""
var previous := {}
var current := Vector3.ZERO
var heading := 0.0
var pitch := 0.0
var speed := 0.0
var touring := false
var seconds := 0.0
var night := false
var vehicle: Node3D
var last_weather := -1.0
var initialized := false
var atmosphere := ShaderMaterial.new()


func setup(owner_main) -> void:
	main = owner_main
	pad.configure()
	Input.joy_connection_changed.connect(pad.connection)
	main.get_window().focus_exited.connect(pad.reset)
	ed = main.editor
	ed.add_child(self)
	var sky := Sky.new()
	atmosphere.shader=preload("res://scripts/world/avalon_sky.gdshader")
	sky.sky_material=atmosphere
	sky.radiance_size=Sky.RADIANCE_SIZE_256
	sky.process_mode=Sky.PROCESS_MODE_REALTIME
	ed.env.environment.sky=sky
	ed.env.environment.background_mode = Environment.BG_SKY
	post.mesh = QuadMesh.new()
	post.mesh.size = Vector2(2, 2)
	effect.shader = Shader.new()
	effect.shader.code = POST
	effect.render_priority = -127
	post.material_override = effect
	post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	post.ignore_occlusion_culling = true
	post.extra_cull_margin = 16000
	post.visible = false
	ed.rig.camera.add_child(post)
	post.position.z = -1
	ed.rig.view_changed.connect(_focus)
	ed.world.water_changed.connect(
		func():
			if initialized:
				lighting()
	)
	process_priority = 5
	lens(false,false,true)


func _focus() -> void:
	effect.set_shader_parameter("focus", maxf(ed.rig.distance * 3, 400) if ed.rig.ortho else ed.rig.distance)


func lens(tilt: bool, dof: bool, ao: bool) -> void:
	post.visible = tilt or dof or ao
	effect.set_shader_parameter("tilt", float(tilt))
	effect.set_shader_parameter("dof", float(dof))
	effect.set_shader_parameter("ao", float(ao))
	_focus()


func preset(index: int) -> void:
	initialized = true
	hour = HOURS[index]
	cloud = 1.0 if index == 4 else 0.0
	cycle = false
	weather = false
	lighting()


func lighting() -> void:
	initialized = true
	var env := ed.env.environment
	var daylight := sin((hour - 6.0) * PI / 12.0)
	var day := smoothstep(-0.14, 0.25, daylight)
	var warm := (1.0 - smoothstep(0.0, 0.52, daylight)) * smoothstep(-0.18, 0.0, daylight)
	var overcast := maxf(0.94 if main.life.trade.storm else cloud, float(ed.world.water.setting("rain")))
	night = hour > 18.25 or hour < 5.75
	ed.sun.rotation_degrees = Vector3(-maxf(4.0, absf(daylight) * 62), -95 + (hour - 6) * 14, 0)
	ed.sun.light_color = Color("98adff").lerp(Color.WHITE, day).lerp(Color("ff944e"), warm)
	ed.sun.light_energy = (0.16 + day * 1.12) * (1.0 - overcast * 0.77)
	ed.sun.light_angular_distance = 2.3 + overcast * 2.0
	ed.sun.shadow_blur = 1.15+overcast
	ed.sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	ed.sun.directional_shadow_blend_splits=true
	ed.sun.shadow_normal_bias=0.48
	ed.sun.shadow_bias=0.04
	env.ambient_light_color = Color("829bec").lerp(Color("e6f3ff"), day).lerp(Color("ffcaac"), warm * 0.6)
	env.ambient_light_energy = 0.22 + day * 0.43
	env.tonemap_exposure = lerpf(1.02, 0.81, day)
	env.background_color = Color("101a39").lerp(Color("98d7fc"), day).lerp(Color("ffa179"), warm).lerp(
		Color("919eac"), overcast * day
	)
	var horizon := env.background_color.lerp(Color("e9eff5"), day * 0.44 * (1.0 - warm))
	var top=Color("080e24").lerp(Color("387dc4"), day).lerp(Color("8996a8"), overcast * day)
	atmosphere.set_shader_parameter("zenith",top)
	atmosphere.set_shader_parameter("horizon",horizon)
	atmosphere.set_shader_parameter("daylight",day)
	atmosphere.set_shader_parameter("sunset",warm)
	atmosphere.set_shader_parameter("coverage",clampf(overcast,0.,1.))
	atmosphere.set_shader_parameter("wind",Vector2(.012,.004)*clock+Vector2(.42,.21)*hour)
	env.adjustment_enabled=true
	env.adjustment_contrast=1.055
	env.adjustment_brightness=1.0
	env.adjustment_saturation=1.065-.12*overcast+.06*warm
	env.fog_sun_scatter=.26+.16*warm
	env.fog_aerial_perspective=.38
	for mat in ed.world.grid_view.coast.materials:
		mat.set_shader_parameter("horizon",horizon)
		mat.set_shader_parameter("snow",.82 if season==3 else 0.)
	env.fog_enabled = true
	env.fog_light_color = horizon
	env.fog_density = 0.0012 + overcast * 0.003
	env.fog_sky_affect = 0.12
	if ed.rig.ortho:
		env.fog_density *= 0.08
	var tint: Color = [Color("dbf5af"), Color.WHITE, Color("ffb26c"), Color("d1e5ff")][season]
	ed.sun.light_color *= tint
	ed.world.grid_view._ground_mat.set_shader_parameter("snow_amount", 0.82 if season == 3 else 0.0)


func bookmark() -> void:
	var marks: Array = ed.world.city.get("views", []).duplicate(true)
	marks.append(ed.rig.to_dict())
	ed.history.commit_setting("Add camera bookmark", _set_marks, ed.world.city.get("views", []), marks)


func _set_marks(value: Array) -> void:
	touring = false
	ed.world.city.views = value.duplicate(true)


func tour() -> void:
	if ed.world.city.get("views", []).size() < 2:
		ed.message.emit("Save two camera bookmarks first.", "warn")
		return
	leave()
	touring = true
	seconds = 0


func _fly(dt: float) -> void:
	var marks: Array = ed.world.city.get("views", [])
	seconds += dt
	var idx := floori(seconds / 5.0)
	if idx >= marks.size() - 1:
		touring = false
		if not marks.is_empty():
			ed.rig.from_dict(marks.back())
		return
	var a: Dictionary = marks[idx]
	var b: Dictionary = marks[idx + 1]
	var t := smoothstep(0.0, 1.0, fmod(seconds, 5.0) / 5.0)
	ed.rig.target = WBUtil.arr_to_vec3(a.target).lerp(WBUtil.arr_to_vec3(b.target), t)
	ed.rig.yaw = rad_to_deg(lerp_angle(deg_to_rad(a.yaw), deg_to_rad(b.yaw), t))
	ed.rig.pitch = lerpf(a.pitch, b.pitch, t)
	ed.rig.distance = lerpf(a.distance, b.distance, t)
	ed.rig.ortho = a.ortho
	ed.rig.snap_to_target()
	ed.rig.view_changed.emit()


var following := {}
var fitout:RefCounted
const Venues=preload("res://scripts/world/venues.gd")
var room_kind:=""
var return_walk:={}
var door_uid:=""
var door_timer:=0.0
var room_uid:=""
var guests:={}
var avatar:Node3D
var third_person:=false
var walk_phase:=0.0
var overhead:=false
var room_action:=""
const Landmarks=preload("res://scripts/world/landmarks.gd")
var tour_stop:=0
var landmark_view:=0
var activity:Control
var orbit_angle:=0.0
var choice:=0
var shift:={}
var shift_result:=""
var descent:=0.0
var approach_view:=Transform3D.IDENTITY

func guest_list() -> void:
	var occupied:Dictionary=main.life.occupancy.get(room_uid,{})
	var school:bool=room_uid in main.life.schools
	if school:
		occupied={}
		for a in main.life.routing.values():
			if a.activity=="At school" and a.destination==room_uid:
				occupied[occupied.size()]=a.index
				if occupied.size()==12:
					break
	for seat in guests.keys():
		if occupied.get(seat)!=guests[seat].index:
			guests[seat].body.queue_free()
			guests.erase(seat)
	for seat in occupied:
		var index:int=occupied[seat]
		if guests.has(seat) or not main.life.routing.has(index):
			continue
		var a:Dictionary=main.life.routing[index]
		var body:Node3D=main.life._person(index,a.child)
		room.add_child(body)
		body.position=Vector3((-3 if seat%4<2 else 3)+(-1.3 if seat%2==0 else 1.3),0,-1 if seat<4 else 2)
		body.rotation.y=-PI/2 if seat%2==0 else PI/2
		body.sit(not school)
		if school:
			body.position=Vector3([-3.92,-1.43,1.43,3.92][seat%4],0,-0.77+int(seat/4)*1.91)
			body.rotation.y=0
			guests[seat]={"body":body,"index":index}
			continue
		var meal:=Node3D.new()
		body.add_child(meal)
		meal.position=Vector3(0,0.87,-0.58)
		preload("res://scripts/world/city_details.gd").place(meal,"Lunch",Vector3.ZERO)
		guests[seat]={"body":body,"index":index,"meal":meal}
	if school:
		return
	for guest in guests.values():
		var a:Dictionary=main.life.routing.get(guest.index,{})
		guest.meal.visible=a.get("activity","")!="Waiting for delivery"
		guest.body.eating=guest.meal.visible

func doorway() -> void:
	door_uid=""
	if not parkour.grounded() or (expedition and expedition.cave):return
	var best:=4.4
	for o in ed.world.query_aabb(AABB(current-Vector3(5,2,5),Vector3(10,6,10))):
		if not o.visible or o.layer!="structure" or main.management.venue(o)=="": continue
		if absf(current.y-o.position.y)>2.:continue
		var delta:Vector3=o.basis.orthonormalized().inverse()*(current-o.position)
		var half:Vector3=o.size*o.scale*0.5
		var distance:=Vector2(maxf(0,absf(delta.x)-half.x),maxf(0,absf(delta.z)-half.z)).length()
		if distance<best:
			best=distance
			door_uid=o.uid

func counter()->Dictionary:
	if room and room.has_node("Shops"):return room.get_node("Shops").nearby(room.to_local(current))
	return {}

func at_comics():
	if room_kind!="Bookshop" or not room.has_node("Comics"):return false
	var p=room.to_local(current)-room.get_node("Comics").position
	return absf(p.x)<1.72 and absf(p.y)<1.8 and p.z>.3 and p.z<2.65

func room_prompt() -> String:
	if at_comics():return "Browse comics and Sunday collections"
	if wings:
		var special=wings.interact()
		if special!="":return special
	var shop:=counter()
	if shop:return room.get_node("Shops").prompt(shop)
	if room_kind=="Landmark":return "X "+preload("res://scripts/world/attraction_list.gd").LIST[fitout.key][1]+"  •  "+Landmarks.prompt(self)+" • 1–3 views"
	if room_uid==ed.world.city.get("player",{}).get("Homes"):return "change floor"
	if room_kind in Venues.FOOD or room_kind in Venues.RETAIL:
		var trade=main.life.trade
		if trade.book(room_uid).get("closed",false):return "Closed"
		if room_kind=="Dispensary":
			var local:=room.to_local(current)
			if local.z>-.6 or absf(local.x)>3.82:return "Browse 1–3 • Walk to the rear counter to buy"
			return "%s $%d • 1–3 select • %d in stock • Wallet $%d"%[Venues.Street.items(room_kind,room_name)[choice],trade.price(room_uid,choice),trade.book(room_uid).goods,trade.player().cash]
		var greeting="Welcome back! • " if trade.book(room_uid).get("visits",0)>=3 else ""
		return greeting+"%s $%d • 1–3 select • Wallet $%d • Phone / Shop here"%[Venues.Street.items(room_kind,room_name)[choice],trade.price(room_uid,choice),trade.player().cash]
	
	if room.has_node("Harvest"):return room.get_node("Harvest").prompt(self)
	if room_kind=="Warehouse":return "check stock"
	if room_kind in ["Power","Water","Waste"]:return "inspect service"
	if room_kind=="Homes":return "meet household"
	return "check in"

func use_room() -> void:
	if at_comics():
		preload("res://scripts/quad/outing.gd").start(main.hud.phone,"comics",0,0)
		return
	if wings and wings.interact(true)!="":return
	if room_kind=="Arcade" and main.hud.phone.tale.active() and (not wings or wings.interact()==""):
		main.hud.phone.tale.activities.enter_arcade(preload("res://scripts/arcade/floor.gd").nearest(room.to_local(current)))
		return
	gesture=1.
	motion="reach"
	var shop:=counter()
	if shop:
		room.get_node("Shops").buy(self,shop)
		return
	if room_kind=="Landmark":
		Landmarks.visit(self)
		return
	var player:Dictionary=ed.world.city.get_or_add("player",{})
	if main.life.trade.book(room_uid).get("closed",false):
		room_action="Closed"
		return
	if room_kind=="Dispensary":
		var at:=room.to_local(current)
		if at.z>-.6 or absf(at.x)>3.82:
			room_action=Venues.Street.items(room_kind,room_name)[choice]+" • "+Venues.Street.shop(room_name)[3][choice]
			return
	if (room_kind in Venues.FOOD or room_kind in Venues.RETAIL) and main.life.trade.player().cash<main.life.trade.price(room_uid,choice):
		room_action="Insufficient funds"
		return
	if room_kind in Venues.SERVICES:
		if not main.life.trade.sale(room_uid,"",false,choice):return
		room_action=Venues.SERVICES[room_kind][1]
		if choice>0:room_action=Venues.Street.items(room_kind,room_name)[choice]
		if room_kind=="Salon":
			player.style=(avatar.style+1)%avatar.STYLES.size()
			var fresh:Node3D=main.life._person(37,false,player)
			fresh.transform=avatar.transform
			fresh.visible=avatar.visible
			avatar.queue_free()
			avatar=fresh
			add_child(fresh)
		main.life.trade.log_event(room_action+" • "+room_name,room_uid)
	elif room_kind in Venues.RETAIL:
		room_action="Purchase recorded" if main.life.trade.sale(room_uid,"",false,choice) else "Awaiting delivery"
		if room_action=="Purchase recorded":
			main.soundscape.play("Interiors_Paper_Bag",current,"",.44)
			if room_kind=="Dispensary":
				room_action=Venues.Street.items(room_kind,room_name)[choice]+" added to inventory"
				pad.pulse(.15,.08)
				main.life.trade.log_event(room_name+" • "+room_action,room_uid)
	elif room.has_node("Harvest"):
		room.get_node("Harvest").use(self)
	elif room_kind=="Warehouse":
		room_action=main.life.trade.describe(room_uid)
	elif room_kind in ["Power","Water","Waste"]:
		room_action="City capacity %d" % main.management.stats.get("limits",{}).get(room_kind,0)
	elif room_kind=="Homes" and room_uid!=player.get("Homes",""):
		var family:Array=[]
		for person in main.life.residents:
			if person.home==room_uid and family.size()<4:family.append(person.title)
		room_action=", ".join(family) if not family.is_empty() else "No residents yet"
	elif room_kind in Venues.FOOD:
		room_action="Local special served" if main.life.trade.sale(room_uid,"",false,choice) else "Waiting for fresh stock"
	elif room_uid==player.get("Homes",""):
		player.decor=1-int(player.get("decor",0))
		fitout.floor_mesh.material_override.albedo_color=Color("608b90") if player.decor else fitout.base_color
		room_action="Floor changed"
	else:
		room_action="Checked in at "+room_name
		main.life.trade.log_event(player.get("name","Alex")+" visited "+room_name,room_uid)
	ed.history.mark_dirty()

var onboard:=false
var parked: PlacedObject
var room: Node3D
var room_name := ""
var chase := Vector3.ZERO

func describe() -> String:
	if expedition and expedition.cave:return pad.words("Underground   •   LB face route   ↑ survey   Y use   B surface") if pad.modern and pad.active else "Underground   •   G / LB face route   •   P / View survey"
	if swim.active:return swim.hint
	if mode=="Walk" and parkour.state=="climb":
		return (pad.words("Hold A" if pad.modern else "Hold X") if pad.active else "Hold Space")+"   •   Forward climb   •   Sideways shimmy   •   Center hang   •   Away kick   •   Release drop"
	if angling and not (trail and trail.album):
		var fishing:String=angling.hint(self)
		if fishing!="":return ("Boat • " if angling.afloat else "Shore • ")+fishing+("  •  R3 view" if pad.active else "  •  V view")
	return pad.hint(self,describe_keys())

func describe_keys() -> String:
	if tether.attached:return "Swing • "+("A / X climb • RT lower • LT + RB release" if pad.active else "Space climb • Shift lower • X release")
	if tether.ttl>0:return tether.label
	if mode=="Follow":
		var o := ed.world.get_object(following.get("destination",""))
		var home := ed.world.get_object(following.get("home",""))
		if following.has("train_head"):
			var head=following.train_head
			var trip:Dictionary=head.data.local
			var dest=head.stations[int(trip.index+(0 if trip.dwell>0 else trip.dir))]
			return following.title+"   •   "+dest.title+("   •   E alight" if trip.dwell>0 else "   •   Next stop")+"   •   V view"
		if following.has("profile"):
			var p:Dictionary=following.profile
			var names:=[]
			for id in p.family:
				if id!=following.index and id<main.life.residents.size():
					names.append(main.life.residents[id].title.get_slice(" ",0))
			var friend:String=main.life.residents[p.friend].title if p.friend<main.life.residents.size() else "—"
			var prompt:=" • E enter" if following.has("seat") and following.destination in main.life.dining else ""
			return "%s • %s • %s %s%s\nFamily %s   •   Friend %s   •   Hunger %d   Energy %d   Social %d" % [following.title,following.job,following.activity,main.management.title(o) if o else "",prompt,", ".join(names),friend,p.hunger,p.energy,p.social]
		return "%s   •   %s   %s   %s" % [following.get("title","Harbor ferry"),following.get("job","Passenger • V changes view"),home.display_name if home else "",following.get("activity","Cruising")+"  "+(main.management.title(o) if o else "")]
	if room and landmark_view>0:return room_name+"   •   "+["","Entrance","Aerial view","Panorama"][landmark_view]+"   •   Mouse to rotate   •   E resume"
	if room:
		if room_kind=="Arcade" and main.hud.phone.tale.active() and (not wings or wings.interact()==""):
			var cabinet=preload("res://scripts/arcade/floor.gd").nearest(room.to_local(current))
			return room_name+"  •  E  "+("Choose a game" if cabinet=="" else "Play "+main.hud.phone.tale.activities.List.title(cabinet))
		if room_kind=="Landmark":
			if room_action!="" and not counter():return room_name+"  •  "+room_action+"   •   "+room_prompt()
			return room_name+"  •  "+room_prompt()+"  "+room_action
		var cinema_keys:="   •   M Play / Pause    , . Browse    Shift ±10" if room.has_node("MovieScreen") else ""
		return room_name+"   •   E "+room_prompt()+cinema_keys+"   "+room_action
	if mode=="Walk":
		var vessel=next_post_ride()
		if vessel!="":return (pad.words("Y") if pad.active else "F")+"   /   Board "+vessel
		var platform=main.ops.platform(current)
		if platform:return platform.title+("  •  E board   •   $3" if platform.ready_to_board() else "  •  "+platform.state)
		var door:=ed.world.get_object(door_uid)
		if door_uid=="avalon_Quad":return "D-pad right   Fail University   •   R3   Reading room" if pad.active else "E   Fail University   •   V   Reading room"
		if door:return "E enter  •  "+main.management.title(door)
		if trail and trail.gear:return trail.hint()
		return ed.world.city.get("player",{}).get("name","Alex")+"   •   WASD   •   Hold Space to climb   •   V view   •   X grapple / N rope / O tie"+("   •   "+trail.hint() if trail else "")
	if mode=="Drive" and shift.get("story",false):
		return "Mrs Bell   •   7 Bell Street, Old Town   •   Stop at the gold marker"
	if mode=="Drive" and not shift.is_empty():
		var target:=ed.world.get_object(shift.stops[shift.index])
		if target:
			var delta:=target.position-current
			var bearing:=rad_to_deg(wrapf(atan2(-delta.x,-delta.z)-heading,-PI,PI))
			return "%s • %s • %s • %dm • %s • Stop beside building"%[shift.duty+shift.get("rider",""),"Pickup" if shift.index==0 else "Drop-off",main.management.title(target),delta.length(),"ahead" if absf(bearing)<15 else ("left" if bearing>0 else "right")]
	if mode=="Drive":
		var radio=main.soundscape.radio
		var tuned:String=radio.station.get("name","Radio off")
		var ride=vehicle.get_node_or_null("AvalonMotor") if vehicle else null
		var extra:String={"fly":"Space climb   C descend   •   ","jet":"Space climb   C descend   •   ","balloon":"Space burner   C vent   •   ","dive":"Space surface   C dive   •   "}.get(ride.mode if ride else "","")
		if ride and ride.mode=="dive" and vehicle:
			var under:=Vector2(current.x,current.z)
			extra="%.0f m down   •   %.0f m to the bed   •   "%[depth,maxf(0.,current.y-ed.world.water.bed_y(under))]+extra
		return "Drive   •   WASD   •   %s%s   •   , . tune   M skip   %s"%[extra,tuned,shift_result]
	return mode+"   •   WASD   "+shift_result

func interact(p:Vector2) -> bool:
	if mode!="" or ed.tool!="select":
		return false
	if main.ops.hit(p):return true
	var nearest:=15.0
	var picked:Dictionary={}
	var camera:=ed.rig.camera
	for a in main.life.agents+main.life.vessels:
		var n:Node3D=a.get("sitter",a.node)
		if not n.visible or camera.is_position_behind(n.position):
			continue
		var d:=camera.unproject_position(n.position+Vector3.UP*0.85).distance_to(p)
		if d<nearest:
			nearest=d
			picked=a
	if not picked.is_empty():
		enter("Follow")
		following=picked
		onboard=picked.has("points") or picked.get("vehicle","")=="bus"
		chase=Vector3.ZERO
		return true
	var o:=ed.world.get_object(ed.selection.pick(p))
	if not o:
		return false
	if o.layer=="vehicle":
		return drive_car(o)
	if main.management.venue(o)!="":
		interior(o)
		return true
	return false

func watercraft(o:PlacedObject) -> bool:
	var title=(o.display_name+" "+o.asset_id).to_lower()
	return "boat" in title or "jet ski" in title or "yacht" in title

func drive_car(o:PlacedObject,duty:="") -> bool:
	if watercraft(o):return false
	if Motor.matches(o) or AssetCache.load_now(o.asset_id):
		enter("Drive")
		parked=o
		main.batching.invalidate()
		o.hide()
		if vehicle:
			vehicle.queue_free()
		vehicle=Node3D.new()
		add_child(vehicle)
		var player:Dictionary=ed.world.city.get("player",{})
		var offset:=0.
		var model:Node3D
		if duty in ["Delivery","City bus"]:
			model=main.life._model("bus" if duty=="City bus" else "van",8.5 if duty=="City bus" else 5.8)
		else:
			offset=PI if o.size.z>o.size.x else PI/2
			if Motor.matches(o):
				model=Motor.new().for_lot(o,player)
			else:
				model=AssetCache.instantiate(o.asset_id)
				model.scale=o.scale
				model.rotation.y=offset
				if o.uid==player.get("vehicle") and player.has("paint"):paint_model(model,Color(player.paint))
		vehicle.add_child(model)
		current=o.position
		main.soundscape.play("Streets_Door_Open",current)
		heading=o.rotation.y-offset
		return true
	return false

func interior(o:PlacedObject) -> void:
	var back:={"at":current,"yaw":heading,"tilt":pitch} if mode=="Walk" and not room else {}
	enter("Walk")
	return_walk=back
	room=Node3D.new()
	add_child(room)
	room.position=Vector3(0,1200,0)
	room_uid=o.uid
	room_action=""
	room_name=main.management.title(o)
	current=room.position+Vector3(0,0,4)
	heading=0
	avatar.rotation.y=heading
	var home:bool=room_uid==ed.world.city.get("player",{}).get("Homes")
	room_kind="Homes" if home else main.management.venue(o)
	var kind:String="Restaurant" if room_kind in Venues.FOOD else room_kind
	fitout=preload("res://scripts/world/interiors.gd").new()
	choice=0
	tour_stop=0
	if room_kind=="Landmark":
		fitout=preload("res://scripts/world/site_walk.gd").new()
		fitout.start(self,o)
		main.soundscape.entered(room_kind,current)
		return
	fitout.site_id=room_uid
	fitout.build(room,main.life,kind,room_name,room_kind,o.uid.hash()%4)
	if home:
		for item in ed.world.city.player.get("layouts",{}).get(room_uid,[]):
			var pos=Vector3(item.x,0,item.z)
			Venues.Street.part(room,item.model,pos,item.yaw)
			fitout.block(item.x,item.z,.85,.85)
		var decor:Dictionary=ed.world.city.player.get("furniture",{})
		for item in decor:
			var pos:Vector3={"Chair":Vector3(1,0,4.6),"Side table":Vector3(1.95,0,4.6),"Planter":Vector3(-2,0,4.6)}[item]
			Venues.Street.part(room,decor[item],pos)
			fitout.block(pos.x,pos.z,.9,.9)
		room_name=ed.world.city.player.get("name","Alex")+"'s home"
		if ed.world.city.player.get("decor",0):
			fitout.floor_mesh.material_override.albedo_color=Color("608b90")
	var locals=preload("res://scripts/world/locals.gd").new()
	locals.name="Locals"
	room.add_child(locals)
	locals.populate(fitout,main.life,room_kind,o.uid.hash(),false)
	wings=preload("res://scripts/world/after_dark.gd").new()
	room.add_child(wings)
	wings.setup(self)
	preload("res://scripts/quad/community/board.gd").host(self)
	if kind in ["Restaurant","School"]:
		guest_list()
	current=room.position+Vector3(0,0,4.85)
	main.soundscape.entered(room_kind,current)
	pitch=-0.1

func track(dt:float) -> void:
	var n:Node3D=following.get("sitter",following.get("node"))
	if not is_instance_valid(n) or n.is_queued_for_deletion():
		if following.has("index") and main.life.routing.has(following.index):
			following=main.life.routing[following.index]
			return
		leave()
		return
	var cam:=ed.rig.camera
	var aim:=n.global_position+Vector3.UP
	if overhead:
		cam.global_position=aim+Vector3(0,42,18)
		cam.look_at(aim)
		ed.rig.target=aim
		ed.rig._cur_target=aim
		return
	var ride:bool=following.get("vehicle","")=="bus" or following.has("points")
	if ride and onboard:
		var perch:Vector3=following.get("perch",Vector3(0,3.4,-3.7) if not following.has("points") else Vector3(0,1.85,-1.95))
		cam.near=0.08
		cam.global_transform=Transform3D(n.global_basis.orthonormalized().rotated(n.global_basis.x.normalized(),-.38 if OpenFishing.on_boat(self) and following.has("site") else -.15),n.global_transform*perch)
		ed.rig.target=aim
		ed.rig._cur_target=aim
		return
	var offset:=n.global_basis.z.normalized()*(6.0 if ride else 8.0)+Vector3.UP*(3.8 if ride else 4.6)
	if following.get("recovery",false):offset=n.global_basis*Vector3(3.2,6.,15.)
	if following.has("site"):offset=n.global_basis*Vector3(15,9,19)
	chase=aim+offset if chase==Vector3.ZERO else chase.lerp(aim+offset,1-exp(-dt*5))
	cam.global_position=chase
	cam.look_at(aim)
	ed.rig.target=aim
	ed.rig._cur_target=aim

func enter(kind: String) -> void:
	leave()
	gesture=0.
	ed.set_tool("select")
	ed.selection.clear()
	previous = ed.rig.to_dict()
	overhead=false
	onboard=false
	mode = kind
	velocity=Vector3.ZERO
	steering=0.
	handling.reset()
	car_yaw=0.
	car_pitch=0. if cockpit else -.24
	recenter=0.
	jump_y=0.
	lift=0.
	alt=0.
	depth=0.
	climb=0.
	crouch=false
	duck=0.
	approach_view=ed.rig.camera.global_transform
	descent=.72 if kind=="Walk" else 0.
	current = ed.rig.target
	var extent:Rect2=ed.world.world_rect().grow(-.5)
	var start:=Vector2(current.x,current.z)
	if not extent.has_point(start):
		start=start.clamp(extent.position,extent.end)
		var shore:=start
		for i in range(1,129):
			if not ed.world.water.has_water_cell(start):break
			start=shore.lerp(extent.get_center(),float(i)/128.)
		current=Vector3(start.x,ed.world.terrain.height_at(start),start.y)
	if kind=="Walk":
		for i in 160:
			var test:=start+Vector2.from_angle(i*2.4)*sqrt(float(i))*2.5
			if not extent.has_point(test) or ed.world.water.has_water_cell(test):continue
			var pos:=Vector3(test.x,ed.world.terrain.height_at(test),test.y)
			var clear:=true
			for obj in ed.world.query_aabb(AABB(pos-Vector3(1,0,1),Vector3(2,3,2))):
				if obj.layer in ["structure","nature","vehicle","prop"] and BuilderWorld.footprint_rect(obj).grow(.85).has_point(test):
					clear=false
					break
			if clear:
				current=pos
				descent=0.
				break
	heading = deg_to_rad(ed.rig.yaw)
	pitch = 0
	speed = 0
	ed.rig.set_perspective(true)
	saved_fov=ed.rig.camera.fov
	if kind == "Drive":
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
		vehicle=Node3D.new()
		add_child(vehicle)
		vehicle.add_child(Motor.new().build("Sprint",Color("c84432"),4.34))
	elif kind=="Walk":
		var player:Dictionary=ed.world.city.get("player",{})
		avatar=main.life._person(37,false,player)
		add_child(avatar)
		avatar.hide()
		avatar.rotation.y=heading
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	main.viewport_panel.grab_focus()
	ed.message.emit(kind + " with WASD. Esc returns to the editor.", "info")


func leave() -> void:
	tether.clear_room(self)
	if arcade_pulse and arcade_pulse.active_model!="":arcade_pulse.end_round()
	fleet_ride=""
	if expedition:expedition.release()
	swim.reset(self)
	parkour.reset()
	if angling:
		angling.queue_free()
		angling=null
	if trail:
		trail.close_album()
		trail.queue_free()
		trail=null
	if activity:activity.close()
	if room and ed.world.city.has("player"):ed.world.city.player.on_duty=false
	if not shift.is_empty() and shift.index>0 and shift.cargo!="":
		main.life.trade.book(shift.stops[0])[shift.cargo]+=int(shift.get("quantity",1))
		ed.world.city.erase("in_transit")
	shift={}
	shift_result=""
	landmark_view=0
	touring = false
	if mode == "":
		return
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	mode = ""
	pad.reset()
	ed.rig.camera.fov=saved_fov
	following={}
	if is_instance_valid(parked):
		main.soundscape.play("Streets_Door_Shut",current)
		parked.show()
		main.batching.invalidate()
		parked=null
	if avatar:
		avatar.queue_free()
		avatar=null
	if room:
		guests.clear()
		wings=null
		if room_kind=="Landmark":fitout.restore()
		fitout=null
		room_uid=""
		return_walk={}
		room.queue_free()
		room=null
	if vehicle:
		vehicle.queue_free()
		vehicle = null
	ed.rig.from_dict(previous)
	lighting()
	ed.rig.view_changed.emit()


var pad:=preload("res://scripts/world/gamepad.gd").new()
var velocity:=Vector3.ZERO
var parkour:=preload("res://scripts/world/parkour.gd").new()
var jump_y:=0.
var lift:=0.
var crouch:=false
var duck:=0.
var cockpit:=false
var car_yaw:=0.
var car_pitch:=-.24
var steering:=0.
var handling=preload("res://scripts/world/road_handling.gd").new()
var recenter:=0.
var saved_fov:=50.

func nearby_vehicle()->PlacedObject:
	var nearest:PlacedObject
	var distance:=4.8
	for car in ed.world.query_aabb(AABB(current-Vector3(5,2,5),Vector3(10,5,10))):
		if car.layer!="vehicle" or not car.visible or watercraft(car):continue
		var d:float=car.position.distance_to(current)
		if d<distance:
			nearest=car
			distance=d
	return nearest

func test_drive(style:String)->bool:
	if mode!="Walk" or room or not shift.is_empty() or not Motor.SPECS.has(style):return false
	if not ed.world.city.get("avalon",false) or main.hud.phone.tale.zone!="":return false
	var spec=Motor.SPECS[style]
	var margin:=2.05 if spec[2]>.8 else 1.4
	var best=INF
	var start:=Vector3.ZERO
	var angle:=0.
	for route in ed.avenues.routes:
		var line=route.line
		for i in range(1,line.size()):
			var a:Vector3=line[i-1]
			var b:Vector3=line[i]
			var pos=Geometry3D.get_closest_point_to_segment(current,a,b)
			var dist=pos.distance_squared_to(current)
			if dist>=best or a.distance_squared_to(b)<.01:continue
			var yaw=atan2(a.x-b.x,a.z-b.z)
			var basis=Basis(Vector3.UP,yaw)
			var clear=true
			var checks=ceili(spec[0]/2.)
			for step in checks+1:
				var point=pos+basis.z*(spec[0]-1.)*(float(step)/checks-.5)
				if ed.avenues.height_at(Vector2(point.x,point.z))==null:clear=false
				if not main.ops.walkable(point):clear=false
				if not clear:break
				for o in ed.world.query_aabb(AABB(point-Vector3(margin,1,margin),Vector3(2.*margin,5,2.*margin))):
					if o.visible and o.layer in ["vehicle","structure"]:clear=false
			if clear:
				best=dist
				start=pos
				angle=yaw
	if Motor.mode_of(style)=="dive":
		var spot=water_spot(current)
		if spot==null:return false
		best=0.
		start=spot
		angle=heading
	if posts and posts.parked.has(style) and next_post_ride()==style:
		start=posts.parked[style].global_position
		angle=PI
	elif best==INF:return false
	enter("Drive")
	fleet_ride=style
	for child in vehicle.get_children():
		vehicle.remove_child(child)
		child.queue_free()
	var ride=Motor.new().build(style,Color(spec[6]),spec[0])
	vehicle.add_child(ride)
	if Motor.carries_rider(style):ride.mount(main.life._person(37,false,ed.world.city.player))
	current=start
	var deck=ed.avenues.height_at(Vector2(start.x,start.z))
	current.y=deck if deck!=null and ride.mode!="dive" else start.y
	heading=angle
	vehicle.transform=Transform3D(Basis(Vector3.UP,heading),current)
	return true

func vehicle_action():
	if mode=="Walk" and not room:
		var key=next_post_ride()
		if key in Heron.ROAD:
			test_drive(key)
			return
		if key!="":
			main.hud.phone.rent("fly" if key in Heron.AIR else "launch",key)
			return
		var car:=nearby_vehicle()
		if car:drive_car(car)
		else:ed.message.emit("Move closer to a parked vehicle.","info")
	elif mode=="Drive":
		var ride=vehicle.get_node_or_null("AvalonMotor") if vehicle else null
		if ride and ride.frontier and ride.mode in ["fly","jet","balloon"] and alt>.5:
			ed.message.emit("Land first: hold C.","info")
			return
		if ride and ride.frontier and ride.mode=="dive" and depth>.3:
			ed.message.emit("Surface first: hold Space.","info")
			return
		if absf(speed)>1.5:
			ed.message.emit("Stop to get out.","info")
			pad.pulse(.32,.12)
			return
		var facing:=heading
		var exit_point:=current
		var side:=Basis(Vector3.UP,facing).x*1.86
		for p in [current-side,current+side]:
			var planar:=Vector2(p.x,p.z)
			if not ed.world.world_rect().has_point(planar) or ed.world.water.has_water_cell(planar):continue
			if not main.ops.walkable(p):continue
			var blocked:=false
			for obj in ed.world.query_aabb(AABB(p-Vector3(.35,1,.35),Vector3(.7,4,.7))):
				if obj.layer=="structure" and obj.visible:blocked=true
			if not blocked:
				exit_point=p
				break
		if exit_point==current:
			if ride and ride.frontier:ed.message.emit("Pull up beside dry land to get out.","info")
			return
		if ride and ride.frontier:exit_point.y=ed.world.terrain.height_at(Vector2(exit_point.x,exit_point.z))
		if is_instance_valid(parked) and shift.is_empty():
			var rotation_offset:=PI if parked.size.z>parked.size.x else PI*.5
			ed.world.set_object_transform(parked.uid,Transform3D(Basis(Vector3.UP,facing+rotation_offset)*Basis.from_scale(parked.scale),current))
			ed.history.mark_dirty()
		enter("Walk")
		current=exit_point
		heading=facing
		descent=0.
		pad.pulse(.26,.12)

func look_input(delta:Vector2):
	if landmark_view>0:
		orbit_angle-=delta.x
	elif mode=="Walk":
		heading-=delta.x
		pitch=clampf(pitch-delta.y,-1.35,1.35)
	elif mode=="Drive":
		car_yaw=wrapf(car_yaw-delta.x,-PI,PI)
		car_pitch=clampf(car_pitch-delta.y,-.85,.42)
		recenter=1.25

func locomotion_key(code:int)->bool:
	if swim.active and code in [KEY_F,KEY_C,KEY_SPACE]:return true
	if mode not in ["Walk","Drive"] or landmark_view>0:return false
	if code==KEY_F and not room:
		if parkour.grounded():vehicle_action()
		return true
	if mode=="Drive" and code==KEY_V:
		cockpit=not cockpit
		car_pitch=0. if cockpit else -.24
		car_yaw=0.
		return true
	if mode=="Walk" and code==KEY_C and jump_y==0:
		crouch=not crouch
		return true
	if mode=="Walk" and code==KEY_SPACE:
		crouch=false
		if not room or room_kind!="Landmark":parkour.press_jump()
		elif lift==0. and jump_y==0.:lift=4.45
		return true
	return false

func tick_look(dt:float):
	var stick:=pad.stick(JOY_AXIS_RIGHT_X)
	if stick==Vector2.ZERO:return
	var motion:=stick*Vector2(3.32,-2.48 if pad.invert else 2.48)*pad.sensitivity*dt
	if activity:
		var mouse:=InputEventMouseMotion.new()
		mouse.relative=motion*380.
		activity.handle(mouse)
	else:look_input(motion)

func foot_camera(dt:float,basis:Basis,previous_step:Vector3,road:bool,running:bool):
	if swim.active:
		swim.camera(self,dt,basis)
		return
	var cam:=ed.rig.camera
	var delta:=current-previous_step
	var traveled:=Vector2(delta.x,delta.z).length()
	var facing:=heading
	if third_person:
		facing=avatar.rotation.y
		if parkour.state in ["climb","mantle","vault"]:
			facing=lerp_angle(facing,atan2(parkour.normal.x,parkour.normal.z),1.-exp(-dt*17.))
		elif traveled>.0001:facing=lerp_angle(facing,atan2(-delta.x,-delta.z),1.-exp(-dt*17.))
	var contact:=floori(walk_phase/PI+.5)
	walk_phase+=traveled*PI/(1.32 if running else .89)
	var on_tour:=room!=null and room_kind=="Landmark"
	if on_tour and (lift!=0. or jump_y>0.):
		lift-=12.6*dt
		jump_y=maxf(0.,jump_y+lift*dt)
		if jump_y==0.:
			lift=0.
			main.soundscape.foot(current,road)
			pad.pulse(.22,.08)
	elif parkour.grounded() and not parkour.landed and contact!=floori(walk_phase/PI+.5):
		main.soundscape.foot(current,road)
	var visual_lift:=jump_y if on_tour else 0.
	duck=move_toward(duck,1. if crouch else 0.,dt*5.5)
	avatar.transform=Transform3D(Basis(Vector3.UP,facing),current+Vector3.UP*visual_lift)
	# The body plays real clips (scripts/world/rig/player_motion.gd) from what the
	# feet and parkour are doing this frame.
	var ground_state:String=parkour.state
	if on_tour:ground_state="air" if jump_y>0. else "ground"
	PlayerMotion.of(avatar).ground(dt,{
		"speed":traveled/maxf(.0001,dt),"running":running,"crouch":duck,"state":ground_state,
		"vertical":lift if on_tour else parkour.vertical,
		"roll":1.-parkour.roll/parkour.ROLL_TIME if parkour.roll>0. else -1.,
		"phase":parkour.phase,
		"slope":delta.y/maxf(.05,Vector2(delta.x,delta.z).length()) if parkour.grounded() and not on_tour else 0.,
		"rain":last_weather if weather and not room else 0.,
		"climb_rate":Vector2(delta.y,Vector2(delta.x,delta.z).length()).length()/maxf(.0001,dt)*signf(delta.y+.0001)})
	var focus:=pad.trigger(JOY_AXIS_TRIGGER_LEFT)
	cam.fov=lerpf(cam.fov,saved_fov-10.*focus,1.-exp(-dt*10.))
	var view:=basis.rotated(basis.x,pitch)
	if pad.modern and pad.held.has(JOY_BUTTON_RIGHT_STICK):view=view.rotated(Vector3.UP,PI)
	var eye:=current+Vector3.UP*(1.72+visual_lift-duck*.43)
	var boom:=lerpf(3.18,1.65,focus) if third_person else 0.
	if third_person:
		var offset:=view.z*boom+view.x*.36+Vector3.UP*.22
		var distance:=offset.length()
		var direction:=offset.normalized()
		for i in range(1,ceili(distance/.16)+1):
			var d:=minf(distance,i*.16)
			var probe:=eye+direction*d
			var hit:=probe.y<current.y+.24
			if room:
				if room_kind=="Landmark":
					hit=hit or not fitout.clear(probe) or probe.y>current.y+fitout.plan.height-.24
				else:
					hit=hit or not fitout.clear(probe,true) or probe.y>room.position.y+fitout.floor_offset+3.68
			elif not hit:
				hit=probe.y<ed.world.terrain.height_at(Vector2(probe.x,probe.z))+.19
				if not hit:
					for obj in ed.world.query_aabb(AABB(probe-Vector3.ONE*.16,Vector3.ONE*.32)):
						if obj.layer in ["structure","vehicle","nature"] and obj.visible:
							hit=true
							break
			if hit:
				distance=maxf(0.,d-.22)
				break
		boom=distance if distance>.67 else 0.
		eye+=direction*boom
	avatar.visible=boom>0.
	cam.global_transform=Transform3D(view,eye)
	if trail:trail.view()
	if room and room.has_node("Harvest"):room.get_node("Harvest").animate(self,dt)
	elif gesture>0:
		gesture=maxf(0.,gesture-dt)
		avatar.perform(motion,1.-gesture,0.)
	if descent>0 and not room and approach_view.origin.distance_to(eye)<150:
		descent=maxf(0,descent-dt)
		cam.global_transform=cam.global_transform.interpolate_with(approach_view,smoothstep(0,.72,descent))
	else:descent=0


func _input(e:InputEvent):
	if main and main.hud.phone.trip:return
	if wings and wings.game:return
	if main and main.hud.atlas.is_inside_tree() and main.hud.atlas.shortcut(e) and main.hud.atlas.available():return
	if main and (main.hud.phone.visible or main.hud.phone.movie):
		# Releases while the phone owns input must still end a hold.
		if e is InputEventJoypadButton and not e.pressed and e.device==pad.device:
			pad.held.erase(e.button_index)
		return
	if expedition and expedition.cave_input(e):
		get_viewport().set_input_as_handled()
		return
	if main and main.hud.phone.tale.zone!="":
		if e.is_action_pressed("ui_cancel"):
			main.hud.phone.tale.exit_zone()
			get_viewport().set_input_as_handled()
		elif e is InputEventMouseMotion:look_input(e.relative*.0025)
		return
	if pad.receive(self,e):
		get_viewport().set_input_as_handled()
		return
	play_input(e)

var gesture:=0.
var motion:="reach"
func play_input(e:InputEvent):
	if venues and mode=="Walk" and not room and ed.world.city.get("avalon",false) and e is InputEventKey and e.pressed and not e.echo and not e.ctrl_pressed and not main._typing() and parkour.grounded():
		if e.keycode==KEY_PERIOD:
			load("res://scripts/quad/outing.gd").start(main.hud.phone,"skate",-1,0)
			get_viewport().set_input_as_handled()
			return
		if e.keycode==KEY_E and venues.use(self):
			PlayerMotion.of(avatar).interact("enter")
			get_viewport().set_input_as_handled()
			return
	if e is InputEventKey and e.pressed and not e.echo and not e.ctrl_pressed and not main._typing() and tether.key(self,e.keycode):
		get_viewport().set_input_as_handled()
		return
	if expedition and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_E and expedition.interact():
		if expedition.cave and expedition.cave.body:PlayerMotion.of(expedition.cave.body).interact("pick_up")
		get_viewport().set_input_as_handled()
		return
	if mode in ["Walk","Drive"] and not room and e is InputEventKey and e.pressed and not e.echo and not e.ctrl_pressed and e.keycode in [KEY_Z,KEY_G] and main.hud.atlas.available() and not main._typing():
		var atlas=main.hud.atlas
		if e.keycode==KEY_Z:atlas.mini.expanded=not atlas.mini.expanded
		else:atlas.gps.clear()
		get_viewport().set_input_as_handled()
		return
	if mode=="Walk" and avatar and e is InputEventKey and e.pressed and not e.echo and not e.ctrl_pressed and e.keycode==KEY_O and not main._typing() and parkour.grounded():
		EmoteWheel.open(self,avatar)
		get_viewport().set_input_as_handled()
		return
	if main and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_T and main.encounters.interact():
		PlayerMotion.of(avatar).interact("talk")
		get_viewport().set_input_as_handled()
		return
	if mode=="Walk" and not room and ed.world.city.get("citizen",false) and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_B:
		for obj in ed.world.query_aabb(AABB(current-Vector3.ONE*3.,Vector3.ONE*6.)):
			if "bench" in obj.display_name.to_lower():
				var needs=main.life.trade.player().needs
				preload("res://scripts/world/citizen_life.gd").advance(main,.5)
				needs.Energy=minf(100.,needs.Energy+14.)
				main.hud.messages=["Rested for half an hour",3]
				get_viewport().set_input_as_handled()
				return
	if angling and not (trail and trail.album) and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_R,KEY_E]:
		if (e.keycode==KEY_R or angling.active() or mode=="Follow" or (door_uid=="" and not main.ops.platform(current))) and angling.interact(self):
			get_viewport().set_input_as_handled()
			return
	if not swim.active and trail and trail.handle(e):
		get_viewport().set_input_as_handled()
		return
	if not activity and e is InputEventKey and e.pressed and not e.echo and locomotion_key(e.keycode):
		get_viewport().set_input_as_handled()
		return
	if mode=="Drive" and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_COMMA,KEY_PERIOD,KEY_M]:
		if e.keycode==KEY_M:main.soundscape.radio.skip_clip()
		else:main.soundscape.radio.tune_car(1 if e.keycode==KEY_PERIOD else -1)
		get_viewport().set_input_as_handled()
		return
	if activity:
		activity.handle(e)
		get_viewport().set_input_as_handled()
		return
	if room and not landmark_view and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_T:
		var locals=room.get_node("Locals")
		var shop:=counter()
		var person:Dictionary=shop.clerk if shop else locals.nearest(room.to_local(current))
		if person:
			gesture=1.
			motion="wave"
			locals.chat(self,person)
		else:room_action="Move closer to someone to talk"
		get_viewport().set_input_as_handled()
		return
	if room and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_M,KEY_COMMA,KEY_PERIOD] and room.has_node("MovieScreen"):
		room.get_node("MovieScreen").key(e.keycode,e.shift_pressed)
		get_viewport().set_input_as_handled()
		return
	if room and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_L:
		activity=preload("res://scripts/world/attraction.gd").new()
		activity.open(self,"Stacks")
		get_viewport().set_input_as_handled()
		return
	if room and room_kind=="Landmark" and not landmark_view and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_X:
		activity=preload("res://scripts/world/attraction.gd").new()
		activity.open(self)
		get_viewport().set_input_as_handled()
		return
	if mode == "" and not touring:
		return
	if e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE:
		var back:=return_walk
		leave()
		if not back.is_empty():
			enter("Walk")
			current=back.at
			heading=back.yaw
			pitch=back.tilt
		get_viewport().set_input_as_handled()
	elif room and room_kind=="Landmark" and landmark_view==0 and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_PAGEUP,KEY_PAGEDOWN,KEY_R,KEY_F,KEY_G,KEY_HOME,KEY_END]:
		var step:=1 if e.keycode in [KEY_PAGEUP,KEY_R] else -1
		if e.shift_pressed:step*=10
		match e.keycode:
			KEY_HOME:step=-fitout.index
			KEY_END:step=fitout.levels.size()-1-fitout.index
			KEY_G:step=fitout.destination(tour_stop)-fitout.index if tour_stop<3 else 0
		if step!=0:fitout.change(self,step)
		get_viewport().set_input_as_handled()
	elif room and e is InputEventKey and e.pressed and e.keycode in [KEY_1,KEY_2,KEY_3]:
		if not landmark_view and counter():
			room.get_node("Shops").choice=e.keycode-KEY_1
		elif room_kind=="Landmark":
			fitout.cutaway(false)
			landmark_view=e.keycode-KEY_1+1
			orbit_angle=0
			room.hide()
			avatar.hide()
		else:choice=e.keycode-KEY_1
		room_action=""
		get_viewport().set_input_as_handled()
	elif mode=="Walk" and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_V,KEY_E]:
		if landmark_view>0:
			landmark_view=0
			fitout.cutaway(true)
			room.show()
		elif not room and door_uid=="avalon_Quad" and parkour.grounded():
			if e.keycode==KEY_V:interior(ed.world.get_object(door_uid))
			else:load("res://scripts/quad/outing.gd").start(main.hud.phone,"campus",0,0)
		elif e.keycode==KEY_V:
			third_person=not third_person
			if third_person:avatar.rotation.y=heading
		elif not parkour.grounded():return
		elif room:
			use_room()
		elif main.ops.platform(current):main.ops.platform(current).board_local()
		else:
			doorway()
			if ed.world.get_object(door_uid):interior(ed.world.get_object(door_uid))
		get_viewport().set_input_as_handled()
	elif mode=="Follow" and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_E:
		if following.has("train_head"):
			main.ops.exit_train()
			get_viewport().set_input_as_handled()
		elif following.has("seat") and following.destination in main.life.dining:
			interior(ed.world.get_object(following.destination))
			get_viewport().set_input_as_handled()
	elif mode=="Follow" and e is InputEventKey and e.pressed and not e.echo and e.keycode==KEY_V:
		if following.has("points") or (following.get("vehicle","")=="bus" and not following.has("home")):
			onboard=not onboard
		else:
			overhead=not overhead
		chase=Vector3.ZERO
		get_viewport().set_input_as_handled()
	elif mode in ["Walk","Drive"] and e is InputEventMouseMotion:
		look_input(e.relative*.0025)
	elif mode != "" and e is InputEventMouseButton:
		if mode == "Walk" or main.viewport_panel.get_global_rect().has_point(e.position):
			get_viewport().set_input_as_handled()


func _move(dt: float) -> void:
	if wings and wings.game:return
	if main.hud.phone.visible or main.hud.phone.movie:return
	if expedition and expedition.cave:
		expedition.step(dt)
		return
	if main.hud.phone.tale.move_special(dt):return
	if mode=="Walk" and not room and not swim.active and ed.world.get_object("pier_fern"):
		if not trail:
			trail=preload("res://scripts/world/river_trail.gd").new()
			add_child(trail)
			trail.setup(self)
		if trail.album:return
		trail.tick(dt)
	tick_look(dt)
	if activity:return
	if room and landmark_view>0:
		var landmark:=ed.world.get_object(room_uid)
		if not landmark:
			leave()
			return
		Landmarks.outdoor(ed.rig.camera,landmark,landmark_view,orbit_angle)
		return
	if mode=="Follow":
		track(dt)
		update_fishing(dt)
		return
	var x := float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A))
	var z := float(Input.is_physical_key_pressed(KEY_W)) - float(Input.is_physical_key_pressed(KEY_S))
	var stick:=pad.stick(JOY_AXIS_LEFT_X)
	var basis:=Basis(Vector3.UP,heading)
	var drive:=mode=="Drive"
	var next:=current
	var previous_step:=current
	var running:=not crouch and (Input.is_key_pressed(KEY_SHIFT) or pad.sprint())
	x=clampf(x+stick.x,-1.,1.)
	var model=vehicle.get_node_or_null("AvalonMotor") if drive and vehicle else null
	var fuel_free:bool=model!=null and model.fuel_free
	var kind:String=model.mode if model else "road"
	var air:=kind in ["fly","jet","balloon"]
	var vertical:=0.
	if drive and (air or kind=="dive"):
		vertical=float(Input.is_key_pressed(KEY_SPACE) or pad.held.has(JOY_BUTTON_DPAD_UP))-float(Input.is_physical_key_pressed(KEY_C) or Input.is_key_pressed(KEY_CTRL) or pad.held.has(JOY_BUTTON_DPAD_DOWN))
	var afloat:bool=drive and ed.world.water.has_water_cell(Vector2(current.x,current.z))
	if drive:
		var gas:=pad.trigger(JOY_AXIS_TRIGGER_RIGHT)
		var brake:=pad.trigger(JOY_AXIS_TRIGGER_LEFT)
		z=clampf(z+gas-brake,-1.,1.)
		if not fuel_free and ed.world.city.get("citizen",false) and ed.world.city.player.get("fuel",100.)<=0:z=0.
		var handbrake:bool=(pad.modern and main.story_pad.stopping) or pad.handbrake() or (Input.is_key_pressed(KEY_SPACE) and not (air or kind=="dive"))
		if not fuel_free and z<0 and speed>14 and main.soundscape.available("backfire",2300):main.soundscape.play("Motors_Exhaust_Pop",current)
		var grip:=.72 if season==3 else lerpf(1.,.83,float(ed.world.water.setting("rain")))
		var heavy:bool=shift.get("duty","") in ["Delivery","City bus"]
		if model and model.length_m>5.6:heavy=true
		var top:float=model.spec[4] if model and shift.is_empty() else 0.
		match kind:
			"fly":if alt<.35:top=minf(top,30.)
			"jet":if alt<.35:top=4.
			"balloon":
				if alt<.5:z=0.
				grip*=.3
			"hover":grip*=.35
			"amphibious":if afloat:top=9.
			"dive":grip*=.6
		var base:float=model.spec[3][0]-model.spec[3][-1] if model and model.rider and model.spec[3].size()>1 else 0.
		next+=handling.step(self,dt,x,z,handbrake,grip,heavy,top,base)
		basis=Basis(Vector3.UP,heading)
	else:
		z=clampf(z-stick.y,-1.,1.)
		var target:=(basis.x*x-basis.z*z).limit_length()*(1.66 if crouch else (8.4 if running else 3.8))
		if ed.world.city.get("citizen",false):
			var needs=ed.world.city.player.get("needs",{})
			if minf(needs.get("Energy",100),needs.get("Hunger",100))<15:target*=.8
		if room and room_kind=="Landmark":
			velocity=velocity.move_toward(target,(36. if target.is_zero_approx() else 26.)*dt)
			next+=velocity*dt
		else:
			var held:=Input.is_key_pressed(KEY_SPACE) or pad.jump()
			if tether.attached:tether.step(self,dt,target,held)
			elif not swim.move(self,dt,target,held,running):parkour.move(self,dt,target,held,running)
	var road:=false
	if drive:
		var area:Rect2=ed.world.world_rect().grow(-.12)
		var planar:=Vector2(current.x,current.z)
		if area.has_point(planar):
			var delta:=Vector2(next.x,next.z)-planar
			# Keep the tangential component so the car slides along the boundary.
			for axis in 2:
				var margin:float=area.end[axis]-planar[axis] if delta[axis]>0 else planar[axis]-area.position[axis]
				delta[axis]*=smoothstep(0.,12.,margin)
			var safe:Vector2=(planar+delta).clamp(area.position,area.end)
			next.x=safe.x
			next.z=safe.y
		var p := Vector2(next.x, next.z)
		var clear := ed.world.world_rect().has_point(p)
		var truck=model
		if truck and (truck.length_m>5.6 or truck.spec[2]>.8):
			var half_width:=2.02 if truck.spec[2]>.8 else 1.14
			var checks=ceili(truck.length_m/2.)
			for step in checks+1:
				var sample_point=next+basis.z*(truck.length_m-1.)*(float(step)/checks-.5)
				var center_point=Vector2(sample_point.x,sample_point.z)
				if not area.has_point(center_point):clear=false
				if expedition and expedition.enabled() and not expedition.lots.road_clear(sample_point):clear=false
				if main.hud.phone.tale.stage and not main.hud.phone.tale.stage.street_clear(center_point):clear=false
				for lot in ed.world.query_aabb(AABB(sample_point-Vector3(half_width,1,half_width),Vector3(2.*half_width,5,2.*half_width))):
					if lot.visible and lot.layer=="structure":clear=false
				if not clear:break
		if ed.world.city.get("avalon",false) and preload("res://scripts/quad/sites.gd").protected_area(p):clear=false
		if expedition and expedition.enabled() and not expedition.lots.road_clear(next):clear=false
		if main.hud.phone.tale.stage and not main.hud.phone.tale.stage.street_clear(p):clear=false
		next.y = ed.world.terrain.height_at(p)
		for obj in ed.world.query_aabb(AABB(next - Vector3(0.4, 1, 0.4), Vector3(0.8, 5, 0.8))):
			if obj.layer == "structure" and obj.visible:
				clear = false
			if obj.layer == "road":
				next.y = maxf(next.y, obj.position.y + 0.24)
				road = true
		var deck: Variant = ed.avenues.height_at(p)
		if deck != null:
			next.y = deck
			road = true
		if posts and (p.distance_squared_to(Heron.PORT)<4900 or p.distance_squared_to(Heron.BASE)<42000):
			for building in get_tree().get_nodes_in_group("breakable_sites"):
				if building.is_visible_in_tree() and building.world_aabb().grow(.87).has_point(next):clear=false
		var lenient:=false
		if model and model.frontier:
			var water=ed.world.water
			var wet:bool=water.has_water_cell(p)
			var surface:float=water.level_at(p) if wet else -INF
			match kind:
				"fly","jet","balloon":
					if kind=="balloon":
						climb=move_toward(climb,vertical*3.,dt*(1.6 if vertical!=0 else .5))
						model.burn=move_toward(model.burn,1. if vertical>0 else 0.,dt*4.)
					else:
						climb=vertical*(8. if kind=="fly" else 6.)
						model.burn=maxf(vertical,0.)
					var ceiling:float={"fly":160.,"jet":70.,"balloon":320.}[kind]
					alt=clampf(alt+climb*dt,1.2 if wet else 0.,ceiling)
					if alt<=0.:climb=maxf(climb,0.)
					model.airborne=alt>.35
					next.y=maxf(next.y,surface)+alt
					if model.airborne:
						lenient=true
						clear=area.has_point(p)
						for obj in ed.world.query_aabb(AABB(Vector3(next.x-.8,-200,next.z-.8),Vector3(1.6,4000,1.6))):
							if obj.layer=="structure" and obj.visible and next.y<obj.world_aabb().end.y+.4:clear=false
				"dive":
					if not wet:clear=false
					else:
						var bed:float=water.bed_y(p)
						# The seabed rising ahead like a wall: stop rather than jump up it.
						if bed+.05>current.y+1.2:clear=false
						# Dives faster the deeper the water (a 300 m trench should not take minutes).
						var rate:=2.5+clampf(depth*.08,0.,10.)
						depth=clampf(depth-vertical*rate*dt,0.,maxf(0.,surface-bed-2.6))
						# Settles on the bed where the water is too shallow to submerge.
						next.y=maxf(surface-1.25-depth,bed+.05)
						lenient=true
				"hover":
					if wet:
						next.y=maxf(next.y,surface)
						lenient=true
				"amphibious":
					if wet and not road:
						next.y=surface-.45
						lenient=true
				"walk":
					if wet and water.water_depth(p)<1.8:lenient=true
		if clear and tether.drive_clear(self,next) and (road or lenient or not ed.world.water.has_water_cell(p)) and (lenient or (main.ops.walkable(next) and not main.ops.crossing_stop(next,(next-current).normalized()))):
			if not fuel_free and ed.world.city.get("citizen",false):
				var motor=ed.world.city.player
				motor.fuel=maxf(0.,motor.get("fuel",100.)-current.distance_to(next)/200.)
			current = next
		else:
			if absf(speed)>9. and arcade_pulse and arcade_pulse.active_model!="":arcade_pulse.hurt()
			if absf(speed)>3.:pad.pulse(.65,.2)
			speed=0.
			velocity=Vector3.ZERO
			if model and model.frontier and (air or kind=="dive"):current.y=lerpf(current.y,next.y,clampf(dt*6.,0.,1.))
	elif room and room_kind=="Landmark":
		current=fitout.walk(current,next,self)
		fitout.camera_update(self)
	else:road=parkour.space.road
	var cam:=ed.rig.camera
	cam.near=.05
	cam.far=3500
	if drive:
		if not shift.is_empty():drive_shift()
		if vehicle:
			vehicle.transform=Transform3D(basis*Basis(Vector3.RIGHT,handling.pitch)*Basis(Vector3.BACK,handling.roll),current)
			vehicle.visible=not cockpit
			var motor=vehicle.get_node_or_null("AvalonMotor")
			if motor:
				var braking=Input.is_key_pressed(KEY_SPACE) or Input.is_physical_key_pressed(KEY_S) or pad.trigger(JOY_AXIS_TRIGGER_LEFT)>.05 or pad.handbrake()
				motor.animate(speed*dt,steering,braking,main.story_pad.lights_on() if pad.modern else night,speed,dt)
		recenter-=dt
		if recenter<0. and absf(speed)>.5:
			car_yaw=lerp_angle(car_yaw,0.,1.-exp(-dt*3.8))
			car_pitch=lerpf(car_pitch,0. if cockpit else -.24,1.-exp(-dt*3.8))
		var rush:=smoothstep(7.,32.,absf(speed))
		cam.fov=lerpf(cam.fov,saved_fov+9.*rush,1.-exp(-dt*4.))
		var lag:float=0. if cockpit else handling.yaw_rate*.11*rush
		var orbit:=Basis(Vector3.UP,heading+car_yaw-lag+(PI if pad.modern and pad.held.has(JOY_BUTTON_RIGHT_STICK) else 0.))
		var view:=orbit.rotated(orbit.x,car_pitch)
		var extra:float=maxf(0.,model.length_m-4.6) if model else 0.
		var roof:float=model.spec[5]*model.scale.x if model else 1.44
		var exposed:bool=model!=null and model.rider!=null
		var focus:=1.32 if exposed else maxf(1.58,roof*.76)
		var distance:float=(5.15 if exposed else 8.)+extra*.89+rush*1.4
		var eye:=current+Vector3.UP*focus+view.z*distance
		if cockpit:
			eye=current+Vector3.UP*(roof-.14)-basis.x*(0. if exposed else .33)-basis.z*(extra*.5)
		eye.y=maxf(eye.y,ed.world.terrain.height_at(Vector2(eye.x,eye.z))+.38)
		cam.global_transform=Transform3D(view,eye)
	else:
		foot_camera(dt,basis,previous_step,road,running)
		update_fishing(dt)
	ed.rig._cur_target = current
	ed.rig.target = current


func advance_clock(dt:float) -> void:
	if cycle and not paused and not main.hud.phone.movie:
		if ed.world.city.has("life_version"):
			if main.life.running:preload("res://scripts/world/citizen_life.gd").advance(main,dt*main.management.speed/75.)
		else:hour = fposmod(hour + dt * main.management.speed * 0.12, 24.0)
		lighting()
	if weather and not paused:
		clock += dt
		cloud = sin(clock * 0.13) * 0.5 + 0.5
		var rain := snappedf(smoothstep(0.58, 0.98, cloud), 0.04)
		if rain != last_weather:
			last_weather = rain
			ed.world.water.settings.rain = rain
			ed.world.water.settings.wind = 0.18 + 0.78 * cloud
			ed.world.water_view.settings_changed()
			lighting()

func _process(dt: float) -> void:
	if not ed:
		return
	if room:
		if room.has_node("GiltBoard"):
			for actor in room.get_node("GiltBoard").get_children():
				var t=Time.get_ticks_msec()*.001+actor.get_meta("exec")*1.61
				actor.pose(t,0.)
				actor.perform("wave" if int(actor.get_meta("exec"))%2 else "reach",fmod(t*.53,1.),0.)
		if room.has_node("Harvest"):room.get_node("Harvest").tick(self,dt)
		guest_list()
	elif mode=="Walk":
		door_timer-=dt
		if door_timer<=0:
			door_timer=0.2
			doorway()
	if not venues and mode in ["Walk","Drive"] and ed.world.city.get("avalon",false):
		venues=preload("res://scripts/quad/districts.gd").new()
		add_child(venues)
	if venues:venues.sync(self,dt)
	advance_clock(dt)
	if touring:
		_fly(dt)
	if mode in ["Walk","Drive"] and ed.world.city.get("avalon",false):
		if posts and posts.source_world!=ed.world:
			posts.queue_free()
			posts=null
		if not posts:
			posts=preload("res://scripts/world/fleet_posts.gd").new()
			add_child(posts)
		var session=main.hud.phone.tale.ui.session
		var rented=is_instance_valid(session) and session.get("rental")!=null and session.rental
		posts.show()
		posts.update_posts(self,ed.rig.camera.global_position if rented else current,session.rental_model if rented else fleet_ride)
		fleet_tick(dt)
	elif posts:
		if arcade_pulse:arcade_pulse.end_round()
		if arcade_pulse and arcade_pulse.keeps_loaded(posts):
			posts.hide()
		else:
			posts.queue_free()
			posts=null
	if mode != "" and get_window().has_focus():
		_move(minf(dt, 0.05))
	if wings and not paused:wings.tick(dt)
	tether.tick(self,dt)


func open_panel() -> void:
	var dlg := AcceptDialog.new()
	dlg.title = "Camera and sky"
	var box := VBoxContainer.new()
	dlg.add_child(box)
	var studio = main.studio
	var pick: OptionButton = studio._choice(box, "Light", PRESETS, "Daylight")
	var time := Dialogs._spin(0, 24, 0.1, hour, "h")
	Dialogs._row(box, "Hour", time)
	time.value_changed.connect(
		func(v):
			hour = v
			lighting()
	)
	var seasons: OptionButton = studio._choice(box, "Season", SEASONS, SEASONS[season])
	seasons.item_selected.connect(
		func(i):
			season = i
			lighting()
	)
	var flags := {}
	for label in ["Day and night", "Changing weather", "Tilt shift", "Depth of field", "Ambient occlusion"]:
		var check := CheckBox.new()
		check.text = label
		box.add_child(check)
		flags[label] = check
	flags["Day and night"].button_pressed = cycle
	flags["Changing weather"].button_pressed = weather
	flags["Day and night"].toggled.connect(func(on): cycle = on)
	flags["Changing weather"].toggled.connect(func(on): weather = on)
	pick.item_selected.connect(
		func(i):
			preset(i)
			time.set_value_no_signal(hour)
			flags["Day and night"].button_pressed = false
			flags["Changing weather"].button_pressed = false
	)
	for label in ["Tilt shift", "Depth of field", "Ambient occlusion"]:
		var key: String = {"Tilt shift": "tilt", "Depth of field": "dof", "Ambient occlusion": "ao"}[label]
		flags[label].button_pressed = post.visible and effect.get_shader_parameter(key) == 1.0
		flags[label].toggled.connect(
			func(_on):
				lens(
					flags["Tilt shift"].button_pressed,
					flags["Depth of field"].button_pressed,
					flags["Ambient occlusion"].button_pressed
				)
		)
	var row := HBoxContainer.new()
	box.add_child(row)
	for kind in ["Walk", "Drive"]:
		studio._button(
			row,
			kind,
			func():
				dlg.hide()
				enter(kind)
		)
	studio._button(row,"Controller",func():
		dlg.hide()
		pad.options(main))
	studio._button(
		row,
		"Save view",
		func():
			bookmark()
			dlg.hide()
	)
	studio._button(
		row,
		"Play tour",
		func():
			dlg.hide()
			tour()
	)
	var views: Array = ed.world.city.get("views", [])
	if not views.is_empty():
		var names: Array = []
		for i in views.size():
			names.append("View %d" % (i + 1))
		var selection: OptionButton = studio._choice(box, "Bookmarks", names, names.front())
		studio._button(
			box,
			"Go to view",
			func():
				leave()
				ed.rig.from_dict(views[selection.selected])
				ed.rig.view_changed.emit()
				dlg.hide()
		)
		studio._button(
			box,
			"Remove bookmark",
			func():
				var next := views.duplicate(true)
				next.remove_at(selection.selected)
				ed.history.commit_setting("Delete view", _set_marks, views, next)
				dlg.hide()
		)
	main.add_child(dlg)
	dlg.visibility_changed.connect(
		func():
			if not dlg.visible:
				dlg.queue_free()
	)
	dlg.popup_centered(Vector2i(380, 470))


func photo(path: String) -> Error:
	var container: SubViewportContainer = main.viewport_panel.container
	var vp: SubViewport = main.viewport_panel.subviewport
	var old_size := vp.size
	var grid := ed.world.grid_visible
	var tool := ed.tool
	var prev_selection := ed.selection.selected.duplicate()
	ed.selection.clear()
	ed.set_tool("select")
	ed.world.set_grid(ed.world.spacing, ed.world.grid_origin, ed.world.snap, false)
	container.stretch = false
	vp.size = Vector2i(3840, 2160)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var img := vp.get_texture().get_image()
	vp.size = old_size
	container.stretch = true
	ed.world.set_grid(ed.world.spacing, ed.world.grid_origin, ed.world.snap, grid)
	ed.selection.set_selection(prev_selection)
	ed.set_tool(tool)
	var result:=img.save_png(path)
	if result==OK:main.soundscape.play("Interface_Snapshot")
	return result

func paint_model(node:Node,color:Color) -> void:
	if node is MeshInstance3D and node.mesh:
		for i in node.mesh.get_surface_count():
			var mat=node.get_active_material(i)
			if mat is StandardMaterial3D and mat.transparency==0 and mat.albedo_color.v>.23:
				var paint=mat.duplicate()
				paint.albedo_color=color
				node.set_surface_override_material(i,paint)
	for child in node.get_children():paint_model(child,color)

func drive_shift() -> void:
	var uid:String=shift.stops[shift.index]
	var obj:=ed.world.get_object(uid)
	if not obj or absf(speed)>1.5:return
	var footprint:=BuilderWorld.footprint_rect(obj)
	if shift.get("story",false):
		if not main.hud.phone.tale.near("Bell Street",10.):return
		main.hud.phone.tale.event("ride")
	elif not footprint.grow(9).has_point(Vector2(current.x,current.z)):
		var stop_id=main.life.locations.get(uid,-1)
		if stop_id<0 or main.life.graph.get_point_position(stop_id).distance_to(current)>9.:return
	var trade=main.life.trade
	if shift.cargo!="":
		var b:Dictionary=trade.book(uid)
		if shift.index==0:
			if b[shift.cargo]<=0:
				shift_result="Pickup sold out"
				shift={}
				return
			shift.quantity=mini(12,b[shift.cargo]) if shift.cargo=="fish" else 1
			b[shift.cargo]-=shift.quantity
			ed.world.city.in_transit={"from":uid,"item":shift.cargo,"amount":shift.quantity}
		else:
			var amount=int(shift.get("quantity",1))
			b[shift.cargo]+=amount
			b.received+=amount
			ed.world.city.erase("in_transit")
			if ed.world.city.has("life_version"):
				var supply=trade.book(shift.stops[0])
				supply.gross+=2*amount
				supply.revenue+=2*amount
				b.cost+=2*amount
				if shift.cargo=="fish":
					trade.player().supplied=true
					main.hud.phone.tale.event("freight")
			trade.refresh(uid)
	shift.index+=1
	if shift.index==shift.stops.size():
		var wage:int={"Taxi":55,"City bus":80,"Delivery":65}[shift.duty]
		if ed.world.city.has("life_version"):
			wage=preload("res://scripts/world/citizen_life.gd").pay(main,shift.duty,wage)
		else:trade.player().cash+=wage
		shift_result="%s complete • +$%d"%[shift.duty,wage]
		trade.log_event(shift_result,uid)
		shift={}
		ed.history.mark_dirty()

