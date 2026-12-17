extends Node3D
## Gameplay climate state, independent dome controllers and local visual precipitation.
signal fault_changed(index:int, operational:bool)
const NAMES=["Emerald Canopy","Crimson Dunes","Frozen Frontier","Midnight Garden","Ancient Earth","Wetlands","Eternal Spring","Project Genesis"]
const TARGETS=[Vector2(28,85),Vector2(38,15),Vector2(-8,42),Vector2(20,75),Vector2(30,78),Vector2(25,95),Vector2(18,58),Vector2(23,68)]
const EFFECTS=[Color(.65,.84,.88,.6),Color(.88,.66,.30,.75),Color(.91,.95,1,.9),Color(.35,.9,.8,.8),Color(.7,.95,.5,.65),Color(.75,.87,.9,.65),Color(1,.52,.74,.8),Color(.65,.4,1,.8)]
var profiles:Array[Dictionary]=[]
var visitor:Node3D
var prefix:=""
var elapsed:=0.0
var active:=-2
var particles:CPUParticles3D
func install(area:String,player:Node3D)->void:
	prefix=area;visitor=player
	for i in range(8):
		profiles.append({"value":TARGETS[i],"target":TARGETS[i],"operational":true})
	particles=CPUParticles3D.new()
	particles.amount=65
	particles.lifetime=3.5
	particles.emission_shape=CPUParticles3D.EMISSION_SHAPE_BOX
	particles.emission_box_extents=Vector3(8,.2,8)
	particles.gravity=Vector3(0,-.9,0)
	particles.initial_velocity_min=.1
	particles.initial_velocity_max=.45
	particles.direction=Vector3(.4,-1,.2)
	particles.spread=28
	particles.scale_amount_min=.6
	particles.scale_amount_max=1.35
	var mesh:=SphereMesh.new()
	mesh.radius=.045;mesh.height=.09
	var m:=StandardMaterial3D.new()
	m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh.material=m
	particles.mesh=mesh
	particles.emitting=false
	add_child(particles)
func center(i:int)->Vector3:
	return Vector3((i%4-1.5)*54,0,34 if i<4 else -34)
func zone_at(world_position:Vector3)->int:
	if prefix!="EN":return -1
	var p:Vector3=get_parent().to_local(world_position)
	for i in range(8):
		if Vector2(p.x-center(i).x,p.z-center(i).z).length()<23:return i
	return -1
func set_operational(i:int,ok:bool)->void:
	if i<0 or i>=profiles.size():return
	profiles[i].operational=ok
	fault_changed.emit(i,ok)
func toggle_near(world_position:Vector3)->String:
	var i:=zone_at(world_position)
	if i<0:return "Enter a biodome to access its climate console"
	var p:Vector3=get_parent().to_local(world_position)
	var panel:=center(i)+Vector3(6,0,-19 if i<4 else 19)
	if p.distance_to(panel)>5:return "Climate console is near the dome entrance"
	set_operational(i,not profiles[i].operational)
	return NAMES[i]+(" climate restored" if profiles[i].operational else " climate fault simulated")
func activity_at(p:Vector3)->float:
	var i:=zone_at(p)
	if i<0:return 1.0
	var error:float=profiles[i].value.distance_to(profiles[i].target)
	return clampf(1-error*.018,.35,1)
func status(p:Vector3)->String:
	var i:=zone_at(p)
	if i<0:return "Outdoor / concourse | %.1f°C" % (16+4*sin(elapsed/50))
	var r:Dictionary=profiles[i];var v:Vector2=r.value
	return "%s | %.1f°C | %.0f%% RH | %s" % [NAMES[i],v.x,v.y,"stable" if r.operational else "FAULT"]
func _physics_process(delta:float)->void:
	elapsed+=delta
	for i in range(profiles.size()):
		var r:Dictionary=profiles[i]
		var desired:Vector2=r.target if r.operational else Vector2(16+5*sin(elapsed/20),35)
		r.value=r.value.move_toward(desired,delta*(1.25 if r.operational else .7))
	if not is_instance_valid(visitor):return
	var i:=zone_at(visitor.global_position)
	if i!=active:
		active=i
		particles.emitting=i>=0
		if i>=0:
			particles.mesh.material.albedo_color=EFFECTS[i]
			particles.gravity=Vector3(.35,-.28,0) if i in [1,3,6,7] else Vector3(0,-.75,0)
			particles.restart()
	if i>=0:particles.position=get_parent().to_local(visitor.global_position)+Vector3(0,3,0)
