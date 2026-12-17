extends Node
## Collision-query parkour; player remains a CharacterBody3D throughout.
var body:CharacterBody3D
var stamina:=100.0
var mode:="ground"
var mantle_phase:=0
var mantle_top:=Vector3.ZERO
var mantle_target:=Vector3.ZERO
var mantle_timer:=0.0
var wall_normal:=Vector3.ZERO
var jump_latched:=false
var crouched:=false
var shape:CollisionShape3D
func setup(p:CharacterBody3D,c:CollisionShape3D)->void:
	body=p;shape=c
func ray(a:Vector3,b:Vector3)->Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(a,b,1,[body.get_rid()])
	return body.get_world_3d().direct_space_state.intersect_ray(q)
func clear_at(pos:Vector3,height:float=1.72)->bool:
	var cap:=CapsuleShape3D.new();cap.radius=.32;cap.height=height
	var q:=PhysicsShapeQueryParameters3D.new()
	q.shape=cap;q.transform=Transform3D(Basis.IDENTITY,pos+Vector3.UP*(height*.5+.035));q.collision_mask=1;q.exclude=[body.get_rid()]
	return body.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty()
func set_crouch(enable:bool)->void:
	if not enable and crouched and not clear_at(body.global_position):return
	crouched=enable
	var cap:CapsuleShape3D=shape.shape
	cap.height=1.04 if enable else 1.72
	shape.position.y=cap.height/2
func try_mantle(forward:Vector3)->bool:
	var p:=body.global_position
	var obstacle:=ray(p+Vector3.UP*.65,p+Vector3.UP*.65+forward*1.05)
	if obstacle.is_empty():return false
	if absf(obstacle.normal.y)>.25:return false
	var ahead:Vector3=obstacle.position+forward*.55
	var high:=Vector3(ahead.x,p.y+2.75,ahead.z)
	var hit:=ray(high,Vector3(ahead.x,p.y+.55,ahead.z))
	if hit.is_empty() or hit.normal.y<.7:return false
	var top:Vector3=hit.position+Vector3.UP*.07
	var h:=top.y-p.y
	if h<.42 or h>2.2 or not clear_at(top):return false
	mantle_top=Vector3(p.x,top.y+.16,p.z)
	mantle_target=top
	if not clear_at(mantle_top):return false
	mantle_phase=1;mantle_timer=1.4;mode="vault" if h<1.05 else "mantle"
	stamina=maxf(0,stamina-15)
	return true
func update(delta:float,direction:Vector3,forward:Vector3,jump:bool,sprint:bool,duck:bool)->bool:
	# returns true if this controller owns the player's velocity
	var pressed:=jump and not jump_latched
	jump_latched=jump
	set_crouch(duck)
	if body.is_on_floor():stamina=minf(100,stamina+delta*23)
	if mantle_phase>0:
		mantle_timer-=delta
		var target:=mantle_top if mantle_phase==1 else mantle_target+Vector3.UP*.12
		var d:=target-body.global_position
		if d.length()<.13:
			mantle_phase+=1
			if mantle_phase>2:mantle_phase=0;mode="ground";return false
		if mantle_timer<0:mantle_phase=0;mode="fall";return false
		body.velocity=d.normalized()*minf(6.2,d.length()/maxf(delta,.001))
		return true
	if pressed and stamina>15 and not crouched and try_mantle(forward):return true
	var p:=body.global_position
	var wall:=ray(p+Vector3.UP*1.15,p+Vector3.UP*1.15+forward*.85)
	if not wall.is_empty() and absf(wall.normal.y)<.22 and jump and stamina>0 and not crouched:
		mode="climb";stamina=maxf(0,stamina-delta*28)
		wall_normal=wall.normal
		var lateral:=direction-wall_normal*direction.dot(wall_normal)
		body.velocity=Vector3.UP*2.6+lateral*1.2-wall_normal*.8
		return true
	if not body.is_on_floor() and sprint and stamina>8 and direction.length()>.3:
		for side in [-1,1]:
			var r:Vector3=body.global_transform.basis.x*float(side)
			var hit:=ray(p+Vector3.UP*1.0,p+Vector3.UP*1.0+r*.85)
			if not hit.is_empty() and absf(hit.normal.y)<.2:
				var n:Vector3=hit.normal
				mode="wallrun";stamina-=delta*34
				var tang:=direction-n*direction.dot(n)
				body.velocity=tang.normalized()*7-n*.6+Vector3.UP*maxf(body.velocity.y-delta*2,-.65)
				if pressed:body.velocity=n*4.5+Vector3.UP*5.5;mode="walljump";stamina=maxf(0,stamina-12)
				return true
	mode="crouch" if crouched else ("sprint" if sprint and body.is_on_floor() else ("ground" if body.is_on_floor() else "fall"))
	if sprint and body.is_on_floor() and direction.length()>.2:stamina=maxf(0,stamina-delta*10)
	return false
