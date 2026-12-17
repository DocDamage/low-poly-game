extends Node3D
## Explicit walkable graph and route replanning; no navmesh bake dependency.
var graph:=AStar3D.new()
var rangers:Array[Dictionary]=[]
var blocked:Array[Vector2i]=[]
var cursor:=0
func add_path(points:Array[Vector3])->Array[int]:
	var ids:Array[int]=[]
	for p in points:
		var id:=graph.get_available_point_id()
		graph.add_point(id,p);ids.append(id)
		if ids.size()>1:graph.connect_points(ids[-2],ids[-1])
	return ids
func set_blocked(a:int,b:int,is_blocked:bool)->void:
	if not graph.has_point(a) or not graph.has_point(b):return
	if is_blocked and graph.are_points_connected(a,b):graph.disconnect_points(a,b);blocked.append(Vector2i(a,b))
	elif not is_blocked and blocked.has(Vector2i(a,b)):graph.connect_points(a,b);blocked.erase(Vector2i(a,b))
	for r in rangers:r.path=graph.get_point_path(graph.get_closest_point(r.body.position),r.goal);r.index=0
func spawn(path:Array[int],role:String)->void:
	if path.size()<2:return
	var b:=CharacterBody3D.new()
	b.name=role+"_"+str(rangers.size())
	b.collision_layer=2;b.collision_mask=1
	var col:=CollisionShape3D.new()
	var cap:=CapsuleShape3D.new();cap.radius=.25;cap.height=1.65
	col.shape=cap;col.position.y=.83;b.add_child(col)
	var model:PackedScene=load("res://data/WI_Ranger.glb")
	b.add_child(model.instantiate())
	add_child(b);b.position=graph.get_point_position(path[0])+Vector3.UP*.2
	var r={"body":b,"home":path[0],"goal":path[-1],"path":graph.get_point_path(path[0],path[-1]),"index":0,"phase":0.0,"wait":0.0,"blocked":0.0}
	rangers.append(r)
func install(prefix:String)->void:
	if prefix=="TH":
		spawn(add_path([Vector3(51,0,10),Vector3(44,0,15),Vector3(35,0,10),Vector3(35,0,-6),Vector3(52,0,-11)]),"Canopy_Ranger")
		spawn(add_path([Vector3(-30,0,-18),Vector3(-40,0,-10),Vector3(-44,0,7),Vector3(-28,0,16)]),"Trail_Guide")
	elif prefix=="CT":
		spawn(add_path([Vector3(0,0,15),Vector3(0,.2,8),Vector3(0,.2,0),Vector3(3,.2,-3),Vector3(3,.2,-6)]),"Museum_Guide")
		spawn(add_path([Vector3(-15,0,0),Vector3(-14,0,12),Vector3(-7,0,14),Vector3(7,0,14)]),"Tower_Engineer")
	elif prefix=="EN":
		var spine:Array[Vector3]=[]
		for i in range(4):spine.append(Vector3((i-1.5)*54,.02,0))
		var ids:=add_path(spine)
		var bypass:Array[Vector3]=[]
		for p in spine:bypass.append(p+Vector3(0,0,3.25))
		var alternate:=add_path(bypass)
		for i in range(ids.size()):graph.connect_points(ids[i],alternate[i])
		spawn(ids,"Concourse_Guide")
		for i in range(4):
			var x:float=(i-1.5)*54
			var route:=add_path([Vector3(x,.12,-34),Vector3(x,.12,-24),Vector3(x,.12,-11),Vector3(x,.02,-1),Vector3(x,.02,1),Vector3(x,.12,11),Vector3(x,.12,24),Vector3(x,.12,34)])
			graph.connect_points(ids[i],route[3]);graph.connect_points(ids[i],route[4])
			spawn(route,"Botanist")
func _physics_process(delta:float)->void:
	for r in rangers:
		var b:CharacterBody3D=r.body
		var path:PackedVector3Array=r.path
		if path.is_empty():b.velocity=Vector3.ZERO;continue
		r.phase+=delta
		if r.wait>0:r.wait-=delta;b.velocity=Vector3.ZERO;continue
		if r.index>=path.size():
			var old:int=r.goal;r.goal=r.home;r.home=old
			r.path=graph.get_point_path(graph.get_closest_point(b.position),r.goal);r.index=0;r.wait=1.25;continue
		var d:Vector3=path[r.index]-b.position;d.y=0
		if d.length()<.45:r.index+=1;continue
		var v:=d.normalized()*1.8
		b.velocity.x=v.x;b.velocity.z=v.z
		b.velocity.y=0 if b.is_on_floor() else b.velocity.y-delta*9.81
		b.rotation.y=atan2(-v.x,-v.z)
		var previous:=b.position
		b.move_and_slide()
		if b.position.distance_to(previous)<delta*.1:r.blocked+=delta
		else:r.blocked=0.0
		if r.blocked>2.5:
			r.index=maxi(0,r.index-1);r.wait=1.0;r.blocked=0.0
		for limb in b.find_children("ACT_*","Node3D",true,false):
			var n:=String(limb.name)
			if "Leg" in n or "Arm" in n:limb.rotation.x=sin(r.phase*7+(PI if "-1" in n else 0))*.38
