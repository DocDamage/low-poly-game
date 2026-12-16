extends RefCounted
const Kit=preload("res://scripts/world/night_kit.gd")
var attached=false
var auto_pull=false
var length_m=0.
var anchor
var speed=Vector3.ZERO
var cable
var reel
var focus
var bindings=[]
var label=""
var ttl=0.
var space=preload("res://scripts/world/parkour_space.gd").new()
var world_id

func point(a):
	if not is_instance_valid(a.node):return Vector3.INF
	return a.node.to_global(a.local)

func mark(node,p):
	return {"node":node,"local":node.to_local(p)}

func cast(cam,reach):
	var camera=cam.ed.rig.camera
	var origin=cam.current+Vector3.UP*(1.66-cam.duck*.4)
	var end=camera.global_position-camera.global_basis.z*reach
	var ray=origin.direction_to(end)
	end=origin+ray*reach
	var best=reach
	var chosen=null
	if cam.room:
		space.scan(cam,cam.current)
		var edge=cam.fitout.LIMIT
		var base=cam.room.position+Vector3.UP*cam.fitout.floor_offset
		var walls=[]
		for s in [-1,1]:
			walls.append(AABB(base+Vector3(-edge,0,edge*s),Vector3(edge*2,4,.08)))
			walls.append(AABB(base+Vector3(edge*s,0,-edge),Vector3(.08,4,edge*2)))
		for item in space.solids:walls.append(AABB(item.center-Vector3(item.half.x,0,item.half.z),item.half*2))
		for wall in walls:
			var hit=wall.intersects_segment(origin,end)
			if hit!=null and origin.distance_to(hit)<best:
				best=origin.distance_to(hit)
				chosen=mark(cam.room,hit)
		return chosen
	var candidates=[]
	candidates.append_array(cam.ed.world.query_aabb(AABB(origin,Vector3.ZERO).expand(end).grow(.25)))
	candidates.append_array(cam.get_tree().get_nodes_in_group("breakable_sites"))
	for obj in candidates:
		if not obj.is_visible_in_tree() or obj.layer not in ["structure","vehicle","nature","prop","furniture"]:continue
		var box=obj.world_aabb()
		if box.has_point(origin):continue
		var hit=box.intersects_segment(origin,end)
		if hit!=null and origin.distance_to(hit)<best:
			best=origin.distance_to(hit)
			chosen=mark(obj,hit)
	for i in range(1,ceili(best*2)):
		var p=origin+ray*(i*.5)
		var xy=Vector2(p.x,p.z)
		if not cam.ed.world.world_rect().has_point(xy):break
		if p.y<=cam.ed.world.terrain.height_at(xy):
			if not cam.ed.world.water.has_water_cell(xy):chosen=mark(cam,p)
			break
	return chosen

func hint(text):
	label=text
	ttl=3.

func key(cam,k):
	if k not in [KEY_X,KEY_N,KEY_O]:return false
	if cam.mode!="Walk" or cam.activity or cam.swim.active or (cam.room and cam.room_kind=="Landmark") or (cam.expedition and cam.expedition.cave):return false
	if k==KEY_O:return tie(cam)
	if attached:
		release(cam)
		return true
	var target=cast(cam,82. if k==KEY_X else 24.)
	if not target:
		hint("Aim at a solid anchor")
		return true
	return connect_at(cam,target,k==KEY_X)

func connect_at(cam,target,pull):
	var p=point(target)
	length_m=p.distance_to(cam.current+Vector3.UP*1.3)
	if length_m<1.25:
		hint("Step back from the anchor")
		return true
	anchor=target
	auto_pull=pull
	attached=true
	cable=Kit.put(cam,"Line")
	if pull:reel=Kit.put(cam.ed.rig.camera,"Reel",Vector3(.29,-.22,-.54))
	speed=cam.velocity+Vector3.UP*cam.lift
	cam.parkour.state="swing"
	cam.pad.pulse(.31,.08)
	return true

func tie(cam):
	if attached:
		focus=anchor
		release(cam)
		hint("First knot • aim at a second point")
		return true
	var target=cast(cam,12.)
	if not target:
		focus=null
		hint("Knot cancelled")
		return true
	for link in bindings:
		for end in [link.a,link.b]:
			if end.node==target.node and point(end).distance_to(point(target))<1.85:
				link.line.queue_free()
				bindings.erase(link)
				hint("Untied")
				return true
	if not focus or not point(focus).is_finite():
		focus=target
		hint("First knot • aim at another object and tie again")
		return true
	var d=point(focus).distance_to(point(target))
	if d>30. or d<.25:
		hint("Choose a point within 30 m")
		return true
	bindings.append({"a":focus,"b":target,"line":Kit.put(cam,"Line"),"d":d+.24})
	focus=null
	hint("Secured • tie at either knot to undo")
	return true

func drive_clear(cam,next):
	if not cam.parked:return true
	for link in bindings:
		for pair in [[link.a,link.b],[link.b,link.a]]:
			if pair[0].node!=cam.parked:continue
			var p=point(pair[0])+next-cam.parked.position
			if p.distance_to(point(pair[1]))>link.d:return false
	return true

func tick(cam,dt):
	ttl-=dt
	if world_id!=cam.ed.world:
		for link in bindings:link.line.queue_free()
		bindings=[]
		world_id=cam.ed.world
	for link in bindings.duplicate():
		var a=point(link.a)
		var b=point(link.b)
		if not a.is_finite() or not b.is_finite():
			link.line.queue_free()
			bindings.erase(link)
			continue
		if cam.parked:
			if link.a.node==cam.parked:a+=cam.current-cam.parked.position
			if link.b.node==cam.parked:b+=cam.current-cam.parked.position
		Kit.line(link.line,a,b)
	if not attached:return
	var p=point(anchor)
	if not p.is_finite() or not anchor.node.is_visible_in_tree():
		release(cam)
		return
	if reel:
		reel.visible=true
		if cam.avatar.visible:
			if reel.get_parent()!=cam.avatar.elbows[1]:reel.reparent(cam.avatar.elbows[1],false)
			reel.visible=true
			reel.position=Vector3(0,-.26,0)
			reel.look_at(p)
		elif reel.get_parent()!=cam.ed.rig.camera:
			reel.reparent(cam.ed.rig.camera,false)
			reel.transform=Transform3D(Basis.IDENTITY,Vector3(.29,-.22,-.54))
			reel.visible=true
	cam.avatar.arms[1].rotation.x=1.62+cam.pitch
	cam.avatar.elbows[1].rotation.x=.2
	var start=reel.global_position if reel else (cam.avatar.elbows[1].to_global(Vector3.DOWN*.23) if cam.avatar.visible else cam.ed.rig.camera.to_global(Vector3(.22,-.2,-.46)))
	Kit.line(cable,start,p)

func clear_room(cam):
	release(cam)
	focus=null
	for link in bindings.duplicate():
		if cam.room and (link.a.node==cam.room or link.b.node==cam.room):
			link.line.queue_free()
			bindings.erase(link)

func release(cam):
	if not attached:return
	attached=false
	if cable:cable.queue_free()
	if reel:reel.queue_free()
	cable=null
	reel=null
	cam.parkour.reset(cam.current)
	cam.parkour.state="air"
	cam.parkour.velocity=speed*Vector3(1,0,1)
	cam.parkour.vertical=speed.y

func step(cam,dt,wish,up):
	var pivot=point(anchor)
	if not pivot.is_finite():
		release(cam)
		return
	space.scan(cam,cam.current)
	var count=maxi(1,ceili(dt*120))
	var h=dt/count
	var down=Input.is_key_pressed(KEY_SHIFT) or cam.pad.trigger(JOY_AXIS_TRIGGER_RIGHT)>.45
	if down:auto_pull=false
	for i in count:
		var rate=5. if down else (-15. if auto_pull else (-4.6 if up else 0.))
		length_m=clampf(length_m+rate*h,1.05,82.)
		speed+=(wish.limit_length()*12.+Vector3.DOWN*13.)*h
		speed*=exp(-h*.09)
		var start=cam.current
		var p=start+speed*h
		var radial=p+Vector3.UP*1.3-pivot
		if radial.length()>length_m:p-=radial.normalized()*(radial.length()-length_m)
		var limit=(p-start).limit_length(22.*h)
		for axis in [1,0,2]:
			var q=cam.current
			q[axis]+=limit[axis]
			var floor_y=space.ground(q)
			if not is_finite(floor_y):continue
			q.y=maxf(q.y,floor_y)
			if not space.blocker(q):cam.current=q
		speed=(cam.current-start)/h
		length_m=maxf(length_m,(cam.current+Vector3.UP*1.3).distance_to(pivot))
	cam.velocity=speed*Vector3(1,0,1)
	cam.lift=speed.y
	cam.parkour.feet=cam.current
	cam.parkour.state="swing"
