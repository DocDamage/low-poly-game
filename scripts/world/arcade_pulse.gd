extends Node3D
## Fictional vehicle arcade mode. World edits and saves never receive combat state.
const Art=preload("res://scripts/story/location_art.gd")
const Collapse=preload("res://scripts/world/collapse.gd")
const Sound=preload("res://scripts/leisure/action_audio.gd")
var cam
var audio=Sound.new()
var shots=[]
var targets=[]
var damage={}
var jobs=[]
var removed=[]

func keeps_loaded(node):
	for j in jobs:
		if is_instance_valid(j.obj) and node.is_ancestor_of(j.obj):return true
	return false

func _process(dt):
	if cam.paused:return
	var eye=cam.return_walk.get("at",cam.current) if cam.room else cam.current
	var session=cam.main.hud.phone.tale.ui.session
	if is_instance_valid(session) and session.get("rental"):eye=cam.ed.rig.camera.global_position
	for j in jobs.duplicate():
		if j.step(dt,eye):jobs.erase(j)

var integrity=100
var cooldown=0.
var invulnerable=0.
var wave_clock=0.
var points=0
var active_model=""
var hud=CanvasLayer.new()
var status=Label.new()
var cyan=StandardMaterial3D.new()
var coral=StandardMaterial3D.new()

func _ready():
	add_child(audio)
	for mat in [cyan,coral]:
		mat.albedo_color=Color("51fff1" if mat==cyan else "ff6749")
		mat.emission_enabled=true
		mat.emission=mat.albedo_color
		mat.emission_energy_multiplier=2.
	add_child(hud)
	hud.layer=4
	hud.add_child(status)
	status.set_anchors_preset(Control.PRESET_CENTER_TOP)
	status.grow_horizontal=Control.GROW_DIRECTION_BOTH
	status.position.y=59
	status.add_theme_font_size_override("font_size",16)
	status.add_theme_constant_override("outline_size",6)
	status.add_theme_color_override("font_outline_color",Color("102032"))
	hud.hide()

func end_round():
	for shot in shots:shot.node.queue_free()
	for target in targets:target.node.queue_free()
	shots.clear()
	targets.clear()
	damage.clear()
	for item in removed:
		if is_instance_valid(item) and not item.extra.get("hidden",false):item.show()
	if not removed.is_empty() and is_instance_valid(cam) and is_instance_valid(cam.main.batching):cam.main.batching.invalidate()
	removed.clear()
	for child in get_children():
		if child is Collapse and not child.building:child.queue_free()
	active_model=""
	hud.hide()
	integrity=100
	points=0
	cooldown=0.
	wave_clock=0.
	invulnerable=0.

func flash(at:Vector3,scale_m:float):
	var node=Art.place(self,"Burst")
	node.material_override=coral
	node.position=at
	node.scale=Vector3.ONE*.13
	var tween=node.create_tween()
	tween.tween_property(node,"scale",Vector3.ONE*scale_m,.105)
	tween.tween_property(node,"scale",Vector3.ONE*.01,.23)
	tween.tween_callback(node.queue_free)
	audio.one(audio.impact,"thud",-10.,.79)

func hit(obj,at:Vector3,amount:int):
	if not obj.visible or obj.layer not in ["structure","vehicle"]:return
	var hp=damage.get(obj.uid,4 if obj.layer=="structure" else 2)-amount
	damage[obj.uid]=hp
	flash(at,1.4 if hp>0 else 3.6)
	if hp>0:return
	var debris=Collapse.new()
	add_child(debris)
	debris.fracture(obj,at)
	if debris.building:
		var job=preload("res://scripts/world/rebuild.gd").new()
		job.setup(self,obj,debris)
		jobs.append(job)
	else:removed.append(obj)
	obj.hide()
	cam.main.batching.invalidate()
	points+=100

func spawn(at:Vector3,forward:Vector3,hostile:bool):
	var node=Art.place(self,"Pulse")
	node.material_override=coral if hostile else cyan
	node.position=at
	node.scale=Vector3(1.32,1.32,2.8)
	node.look_at(at+forward,Vector3.RIGHT if absf(forward.y)>.96 else Vector3.UP)
	shots.append({"node":node,"dir":forward,"enemy":hostile,"life":1.68})
	if not hostile:audio.one(audio.tap,"burst",-14.,1.71)

func hurt():
	if invulnerable>0.:return
	integrity=maxi(0,integrity-20)
	invulnerable=.9
	cam.pad.pulse(.36,.16)

func tick(dt:float,key:String,source:Node3D,offset:float,fly:bool,fire:bool):
	if active_model!=key:
		end_round()
		active_model=key
	hud.show()
	var at=source.global_position+Vector3.UP*offset
	var forward=-source.global_basis.z.normalized()
	if not fly:forward=Vector3(forward.x,0,forward.z).normalized()
	cooldown-=dt
	invulnerable-=dt
	wave_clock-=dt
	if integrity<=0:
		status.text="SHIELD DOWN    /    Recharging"
		if invulnerable<=0.:integrity=100
		return
	status.text="%s     /     SHIELD %d     /     %05d     /     %s PULSE"%[key.to_upper(),integrity,points,cam.pad.words("LB") if cam.pad.active else "J"]
	if fire and cooldown<=0.:
		spawn(at+forward*2.,forward,false)
		cooldown=.18
	if wave_clock<=0 and targets.size()<3:
		wave_clock=4.2
		var orb=Art.place(self,"Burst")
		orb.material_override=coral
		orb.scale=Vector3.ONE*1.13
		orb.position=at+forward*(112. if fly else 38.)
		var ring=Art.place(orb,"Ring2")
		ring.scale=Vector3.ONE*.25
		ring.material_override=cyan
		targets.append({"node":orb,"clock":2.5,"life":12.})
	for target in targets.duplicate():
		target.life-=dt
		target.clock-=dt
		var orb=target.node
		orb.rotation.y+=dt*2.
		if target.life<0 or orb.position.distance_to(at)>210:
			orb.queue_free()
			targets.erase(target)
		elif target.clock<=0.:
			target.clock=3.2
			spawn(orb.position,orb.position.direction_to(at),true)
	for shot in shots.duplicate():
		var node=shot.node
		var a:Vector3=node.position
		var b:Vector3=a+shot.dir*(31. if shot.enemy else 214.)*dt
		shot.life-=dt
		var distance=INF
		var victim=null
		var impact=b
		var area=AABB(a,Vector3.ZERO).expand(b).grow(.18)
		var candidates=[]
		candidates.append_array(cam.ed.world.query_aabb(area))
		for building in get_tree().get_nodes_in_group("breakable_sites"):
			if building.is_visible_in_tree() and area.intersects(building.world_aabb()):candidates.append(building)
		for obj in candidates:
			if not obj.visible or obj.layer not in ["structure","vehicle"]:continue
			var contact=obj.world_aabb().intersects_segment(a,b)
			if contact!=null and a.distance_squared_to(contact)<distance:
				distance=a.distance_squared_to(contact)
				victim=obj
				impact=contact
		if shot.enemy:
			var near=Geometry3D.get_closest_point_to_segment(at,a,b)
			if near.distance_to(at)<2.2 and a.distance_squared_to(near)<distance:
				hurt()
				flash(near,.83)
				victim=null
				shot.life=0.
		else:
			for target in targets:
				var near=Geometry3D.get_closest_point_to_segment(target.node.position,a,b)
				if near.distance_to(target.node.position)<1.72 and a.distance_squared_to(near)<distance:
					flash(near,2.4)
					points+=250
					target.node.queue_free()
					targets.erase(target)
					victim=null
					shot.life=0.
					break
		if victim:
			if not shot.enemy:hit(victim,impact,1)
			shot.life=0.
		node.position=b
		if shot.life<=0.:
			node.queue_free()
			shots.erase(shot)
	if integrity==0:invulnerable=3.
