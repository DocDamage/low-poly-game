extends Control
## Overdue Island views that take over the camera: the safari truck tour round the 1.8 km loop
## and the deck of an observation tower. E logs every dinosaur in view, F raises the binoculars,
## mouse or right stick looks around, Esc / B gets off (or climbs down).
const Life=preload("res://scripts/world/citizen_life.gd")
const SPEED:=7.5
const DWELL:=11.
var cam
var isle
var kind:=""
var title:=""
var layer:CanvasLayer
var info:Label
var yaw:=0.
var pitch:=-.08
var zoom:=false
var old_fov:=70.
var travelled:=0.
var lengths:=PackedFloat32Array()
var total:=0.
var dwell:=0.
var stop_index:=-1
var stops:=[]
var eye:=Vector3.ZERO
var heading:=0.
var message:=""
var message_time:=0.
var spin:=0.
var start_at:=0.
## The player on the truck bed or tower deck, seen over the shoulder unless zoomed.
var rider:Node3D

func open(owner_cam,owner_isle,p_kind:String,p_title:String)->void:
	cam=owner_cam
	isle=owner_isle
	kind=p_kind
	title=p_title
	if cam.activity:cam.activity.close()
	old_fov=cam.ed.rig.camera.fov
	layer=CanvasLayer.new()
	layer.layer=110
	cam.main.add_child(layer)
	layer.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	info=Label.new()
	add_child(info)
	info.position=Vector2(28,108)
	info.add_theme_font_size_override("font_size",18)
	info.add_theme_stylebox_override("normal",UITheme.box(Color("101a29ed"),Color("e0702a"),8,10))
	cam.activity=self
	if cam.avatar:cam.avatar.hide()
	rider=PlayerMotion.rider(cam)
	isle.add_child(rider)
	var data:Dictionary=isle.layout()
	if kind=="safari":
		var route:Array=data.route
		lengths.resize(route.size()+1)
		for i in route.size():
			lengths[i]=total
			total+=isle.v3(route[i]).distance_to(isle.v3(route[(i+1)%route.size()]))
		lengths[route.size()]=total
		for name in data.stops:stops.append([float(lengths[int(data.stops[name])]),name])
		stops.sort()
		travelled=lengths[int(data.stops["Tar Pit Garage"])]
		start_at=travelled
		Life.post(cam.ed.world.city,isle.player(),-isle.fee(),"Overdue Island • Safari tour")
		isle.tour_truck.show()
		note("All aboard   •   $%d   •   E logs what you can see"%isle.fee())
	else:
		var t:Array=data.towers[title]
		eye=Vector3(t[0],t[3]+1.65,t[2])
		yaw=PI
		note(title+"   •   22 m deck   •   E logs what you can see")
	_place(0.)

func note(text:String)->void:
	message=text
	message_time=4.

func eye_local()->Vector3:
	return eye

## Position along the loop: point, height and direction.
func _at(d:float)->Array:
	var route:Array=isle.layout().route
	d=fposmod(d,total)
	var i:=0
	var lo:=0
	var hi:=route.size()-1
	while lo<=hi:
		var mid:=(lo+hi)/2
		if lengths[mid]<=d:
			i=mid
			lo=mid+1
		else:hi=mid-1
	var a:Vector3=isle.v3(route[i])
	var b:Vector3=isle.v3(route[(i+1)%route.size()])
	var seg:=maxf(.01,lengths[i+1]-lengths[i])
	var p:=a.lerp(b,(d-lengths[i])/seg)
	return [p,(b-a).normalized()]

func _place(dt:float)->void:
	var basis:Basis
	if kind=="safari":
		var here:Array=_at(travelled)
		var ahead:Array=_at(travelled+3.)
		var dir:Vector3=(ahead[0]-here[0]).normalized()
		heading=lerp_angle(heading,atan2(-dir.x,-dir.z),1.-exp(-dt*4.)) if dt>0. else atan2(-dir.x,-dir.z)
		var truck:Node3D=isle.tour_truck
		truck.position=here[0]+Vector3(0,.05,0)
		truck.rotation=Vector3(asin(clampf(dir.y,-.3,.3)),heading,0)
		for w in truck.get_children():
			if w.name.begins_with("Wheel"):w.rotation.x=spin
		eye=truck.position+truck.basis*Vector3(0,2.75,.2)
		basis=Basis(Vector3.UP,heading+yaw)
	else:basis=Basis(Vector3.UP,yaw)
	var look_yaw:=(heading+yaw) if kind=="safari" else yaw
	basis=basis*Basis(Vector3.RIGHT,pitch)
	var view_eye:=eye
	if is_instance_valid(rider):
		rider.position=eye-Vector3(0,1.65,0)
		rider.rotation=Vector3(0,look_yaw,0)
		var m:=PlayerMotion.of(rider)
		if zoom:m.clip(dt,"Binoculars")
		else:m.ground(dt,{"speed":0.})
		rider.visible=not zoom
		if not zoom:view_eye+=Basis(Vector3.UP,look_yaw)*Vector3(.34,.2,1.7)
	var camera:Camera3D=cam.ed.rig.camera
	camera.near=.08
	camera.global_transform=isle.global_transform*Transform3D(basis,view_eye)
	camera.fov=lerpf(camera.fov,22. if zoom else old_fov,1.-exp(-dt*8.)) if dt>0. else old_fov
	cam.ed.rig.target=camera.global_position-camera.global_basis.z*10.
	cam.ed.rig._cur_target=cam.ed.rig.target
	cam.current=isle.to_global(eye-Vector3(0,1.65,0))

func _process(dt:float)->void:
	if not is_inside_tree() or cam.activity!=self or not is_instance_valid(isle):return
	if kind=="safari":
		if dwell>0.:
			dwell-=dt
		else:
			var before:=travelled
			travelled+=SPEED*dt
			spin-=SPEED*dt/.5
			for s in stops:
				var at:float=s[0]
				if floorf((travelled-at)/total)>floorf((before-at)/total) and s[1]!="Tar Pit Garage":
					dwell=DWELL
					stop_index=stops.find(s)
					note(String(s[1])+"   •   stopping for a look")
			if before<start_at+total and travelled>=start_at+total:
				note("Back at the Tar Pit Garage   •   thanks for riding")
				finish()
				return
	_place(dt)
	message_time-=dt
	var next:=""
	if kind=="safari":
		var d:=1e9
		for s in stops:
			var gap:float=fposmod(float(s[0])-travelled,total)
			if gap>1. and gap<d:
				d=gap
				next="Next: %s  %d m"%[s[1],gap]
		if dwell>0.:next="%s   •   %d s"%[stops[stop_index][1],ceili(dwell)]
	var pad:bool=cam.pad.active
	var keys:="Y log   LB binoculars   B get off" if pad else "E log   F binoculars   Esc get off"
	if kind=="tower":keys="Y log   LB binoculars   B climb down" if pad else "E log   F binoculars   Esc climb down"
	var head:="Safari tour   •   "+next if kind=="safari" else title+"   •   look around"
	info.text=head+"\n"+keys+("\n"+message if message_time>0. else "")

func visible_beasts()->Array:
	var camera:Camera3D=cam.ed.rig.camera
	var reach:=420. if kind=="tower" else 220.
	if zoom:reach*=1.6
	var seen:=[]
	for a in isle.residents+isle.fliers:
		if not a.visible:continue
		var world:Vector3=a.global_position+Vector3.UP*float(a.spec[0])
		if camera.is_position_behind(world):continue
		if camera.global_position.distance_to(world)>reach:continue
		var flat:=camera.unproject_position(world)
		var size:=camera.get_viewport().get_visible_rect().size
		if flat.x<0 or flat.y<0 or flat.x>size.x or flat.y>size.y:continue
		seen.append(a)
	return seen

func log_view()->void:
	if is_instance_valid(rider):PlayerMotion.of(rider).gesture("Take_Notes",1.6)
	var seen:=visible_beasts()
	if seen.is_empty():
		note("Nothing in view   •   turn toward a herd or raise the binoculars")
		return
	var names:={}
	for a in seen:
		names[a.species]=true
		isle.record(a.species,a.task)
	var titles:=[]
	for key in names:titles.append(String(isle.meta_of(key).get("title",key)))
	note("Logged %s   •   %d / %d island species"%[", ".join(titles),isle.species_logged(),isle.species_total()])

func handle(e:InputEvent)->void:
	if e is InputEventMouseMotion:
		yaw-=e.relative.x*.0032*(.35 if zoom else 1.)
		pitch=clampf(pitch-e.relative.y*.0028*(.35 if zoom else 1.),-1.1,.9)
		if kind=="safari":yaw=clampf(yaw,-2.6,2.6)
		return
	var pressed:=false
	var code:=-1
	if e is InputEventKey and e.pressed and not e.echo:
		pressed=true
		code=e.keycode
	elif e is InputEventJoypadButton and e.pressed:
		pressed=true
		code={JOY_BUTTON_Y:KEY_E,JOY_BUTTON_LEFT_SHOULDER:KEY_F,JOY_BUTTON_B:KEY_ESCAPE}.get(e.button_index,-1)
	if not pressed:return
	match code:
		KEY_E:log_view()
		KEY_F:zoom=not zoom
		KEY_ESCAPE,KEY_Q:finish()

## Back on foot: beside the truck where it stopped, or at the foot of the tower.
func finish()->void:
	var foot:Vector3
	if kind=="safari":
		var here:Array=_at(travelled)
		var side:Vector3=Vector3(here[1].z,0,-here[1].x).normalized()*4.5
		foot=here[0]+side
		isle.tour_truck.hide()
	else:
		var t:Array=isle.layout().towers[title]
		foot=Vector3(t[0],t[1],t[2]-4.)
	foot.y=isle.height(Vector2(foot.x,foot.z))
	cam.current=isle.to_global(foot)+Vector3(0,.065,0)
	close()

func close()->void:
	if is_instance_valid(rider):rider.queue_free()
	if cam.activity==self:cam.activity=null
	var camera:Camera3D=cam.ed.rig.camera
	camera.fov=old_fov
	if cam.avatar and cam.mode=="Walk":cam.avatar.show()
	if cam.get("parkour"):cam.parkour.reset()
	cam.velocity=Vector3.ZERO
	if layer:
		layer.hide()
		layer.queue_free()
