extends Node3D
## Visual actors with deterministic wander, flee, rest and articulation.
var points: Array[Vector3] = []
var visitor: Node3D
var species := ""
var speed := 1.0
var flying := false
var aquatic := false
var cursor := 0
var state := "wander"
var phase := 0.0
var rest := 0.0
var limbs: Array[Node3D] = []
var climate: Node
func setup(kind: String, route: Array[Vector3], player: Node3D, settings: Dictionary, climate_source: Node) -> void:
	species=kind
	points=route
	visitor=player
	climate=climate_source
	speed=float(settings.get("speed",1.0))
	flying=bool(settings.get("flying",false))
	aquatic=bool(settings.get("aquatic",false))
	var scene := load("res://data/WI_"+kind+".glb") as PackedScene
	assert(scene != null,kind)
	add_child(scene.instantiate())
	for n in find_children("ACT_*","Node3D",true,false):
		limbs.append(n as Node3D)
	position=points[0]
func _physics_process(delta: float) -> void:
	if points.size()<2:return
	phase+=delta
	var p:=points[cursor]
	var afraid:=is_instance_valid(visitor) and not aquatic and global_position.distance_to(visitor.global_position)<3.0
	var temp_factor:=1.0
	if is_instance_valid(climate):temp_factor=climate.activity_at(global_position)
	if afraid:
		state="flee"
		rest=0.0
		# flee to the furthest reachable habitat waypoint, never outside its route
		if visitor.global_position.distance_to(to_global(Vector3.ZERO))<3.2:
			var farthest:=0.0
			for i in range(points.size()):
				var d:=visitor.global_position.distance_to(get_parent().to_global(points[i]))
				if d>farthest:farthest=d;cursor=i
		p=points[cursor]
	elif rest>0:
		state="rest";rest-=delta
	else:state="wander"
	var v:=p-position
	if v.length()<.25:
		cursor=(cursor+1)%points.size()
		if not flying and not aquatic and not afraid:rest=.65
	if state!="rest":
		var step:=speed*delta*temp_factor*(1.65 if afraid else 1.0)
		position=position.move_toward(p,step)
		if Vector2(v.x,v.z).length()>.02:rotation.y=atan2(-v.x,-v.z)
	var motion:=1.0 if state!="rest" else .08
	for limb in limbs:
		var n:=String(limb.name)
		if "Wing" in n:
			limb.rotation.z=sin(phase*(12 if flying else 3))*.65*motion*(-1 if "-1" in n else 1)
		elif "Tail" in n:limb.rotation.y=sin(phase*6)*.35*motion
		elif "Leg" in n:
			limb.rotation.x=sin(phase*7+(PI if "-1" in n else 0))*0.45*motion
