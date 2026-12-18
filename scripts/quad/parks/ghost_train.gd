extends Control
## Grimsby's Ghost Train: ride the little bat-winged car through the dark. Each of the six scenes lights
## up as the car passes; E takes a photograph of the one in front of you (with the Society's kit, it
## counts toward the Ghost Train case). Esc climbs out early.
var cam
var park
var layer:CanvasLayer
var info:Label
var path:=[]
var lengths:=[]
var total:=0.
var travelled:=0.
var speed:=2.4
var car:Node3D
var skeleton:Node3D
var bride:Node3D
var lights:={}
var snapped:=[]
var message:=""
var message_time:=0.
var flash:=0.
var flash_rect:ColorRect
var old_fov:=70.
var view_yaw:=0.
var old_env:Environment
## The player, seated in the car and reacting (docs/player-character-combat-decisions.md).
var rider:Node3D
const SEAT:=Vector3(0,.12,.15)

func open(owner_cam,owner_park)->void:
	cam=owner_cam
	park=owner_park
	if cam.activity:cam.activity.close()
	old_fov=cam.ed.rig.camera.fov
	layer=CanvasLayer.new()
	layer.layer=110
	cam.main.add_child(layer)
	layer.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	flash_rect=ColorRect.new()
	flash_rect.color=Color(1,1,1,0)
	flash_rect.mouse_filter=Control.MOUSE_FILTER_IGNORE
	flash_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(flash_rect)
	info=Label.new()
	add_child(info)
	info.position=Vector2(28,108)
	info.add_theme_font_size_override("font_size",18)
	info.add_theme_stylebox_override("normal",UITheme.box(Color("101a29ed"),Color("9dff8a"),8,10))
	var data:Dictionary=park.layout()
	for p in data.ride:path.append(park.v3(p))
	lengths=[0.]
	for i in range(1,path.size()):
		total+=path[i].distance_to(path[i-1])
		lengths.append(total)
	car=park.piece("TrainCar",path[0],0.)
	var ghostly:=StandardMaterial3D.new()
	ghostly.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	ghostly.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	ghostly.albedo_color=Color(.8,.97,1.,.55)
	ghostly.cull_mode=BaseMaterial3D.CULL_DISABLED
	for s in data.scares:
		var at:Vector3=park.v3(s.at)
		var lamp:=OmniLight3D.new()
		lamp.position=at+Vector3(0,1.8,0)
		lamp.omni_range=8.5
		lamp.light_color=Color("9dff8a") if s.key in ["coffin","portraits"] else Color("b48aff")
		lamp.light_energy=0.
		park.add_child(lamp)
		lights[s.key]=lamp
		if s.key=="coffin":
			skeleton=park.piece("Skeleton",at+Vector3(0,.35,0),PI/2)
			skeleton.rotation.x=-PI/2
		if s.key=="bride":
			bride=park.piece("GhostLady",at,0.)
			for mesh in bride.find_children("*","MeshInstance3D",true,false)+([bride] if bride is MeshInstance3D else []):mesh.material_override=ghostly
			var to:Vector3=park.v3(s.look)-at
			bride.rotation.y=atan2(to.x,to.z)
	# Inside, the sky's light stays outside: only the scene lamps and the car's lantern light the way.
	var camera:Camera3D=cam.ed.rig.camera
	old_env=camera.environment
	var dark:=Environment.new()
	dark.background_mode=Environment.BG_COLOR
	dark.background_color=Color("07060a")
	dark.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	dark.ambient_light_color=Color("4a3d62")
	dark.ambient_light_energy=.7
	dark.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	dark.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	dark.glow_enabled=true
	dark.glow_intensity=.6
	camera.environment=dark
	var lantern:=OmniLight3D.new()
	lantern.position=Vector3(0,1.1,-1.)
	lantern.omni_range=5.
	lantern.light_energy=.9
	lantern.light_color=Color("ffb54a")
	car.add_child(lantern)
	cam.activity=self
	if cam.avatar:cam.avatar.hide()
	rider=PlayerMotion.rider(cam)
	car.add_child(rider)
	rider.position=SEAT
	rider.rotation.y=PI
	PlayerMotion.of(rider).seated(0.,"Ride_Hold")
	note("Keep your hands inside the car.",2.5)

func note(text:String,seconds:=2.5)->void:
	message=text
	message_time=seconds

func at(d:float)->Array:
	d=clampf(d,0.,total)
	for i in range(1,path.size()):
		if d<=lengths[i]:
			var span:float=lengths[i]-lengths[i-1]
			var t:float=(d-float(lengths[i-1]))/maxf(span,.001)
			return [path[i-1].lerp(path[i],t),(path[i]-path[i-1]).normalized()]
	return [path[-1],(path[-1]-path[-2]).normalized()]

## The scene beside the track that is closest ahead of the car, with its distance.
func scene_near(pos:Vector3,ahead:Vector3)->Array:
	var best=null
	var gap:=7.5
	for s in park.layout().scares:
		var to:Vector3=park.v3(s.at)-pos
		to.y=0.
		var d:=to.length()
		if d<gap and to.normalized().dot(ahead)>-.35:
			gap=d
			best=s
	return [best,gap]

func _process(dt:float)->void:
	if not is_inside_tree() or cam.activity!=self or not is_instance_valid(park):return
	travelled+=speed*dt
	var here:=at(travelled)
	var pos:Vector3=here[0]
	var ahead:Vector3=here[1]
	car.position=pos
	car.rotation.y=atan2(-ahead.x,-ahead.z)+PI
	var near:=scene_near(pos,ahead)
	for key in lights:
		var on:bool=near[0]!=null and near[0].key==key
		lights[key].light_energy=move_toward(lights[key].light_energy,(4.5+sin(Time.get_ticks_msec()*.02)*.8) if on else .15,dt*6.)
	if skeleton:
		var coffin:Vector3=park.v3(park.layout().scares[0].at)
		var up:=clampf(1.-(Vector2(pos.x-coffin.x,pos.z-coffin.z).length()-2.)/3.,0.,1.)
		skeleton.rotation.x=lerpf(-PI/2,0.,up)
	if bride:bride.position.y=.2+sin(Time.get_ticks_msec()*.002)*.15
	# the camera rides in the car and turns toward whatever is lit
	var want:=atan2(-ahead.x,-ahead.z)
	if near[0]!=null:
		var to:Vector3=park.v3(near[0].at)-pos
		want=atan2(-to.x,-to.z)
	view_yaw=lerp_angle(view_yaw,want,dt*3.) if travelled>speed*dt*1.5 else want
	var eye:Vector3=pos+Vector3(0,1.45,0)
	if is_instance_valid(rider):
		var sight:=""
		if near[0]!=null and float(near[1])<6.:sight=String(near[0].key)
		PlayerMotion.of(rider).ride(dt,sight,sight!="" and float(near[1])<3.2)
		# over the rider's shoulder, still turning toward whatever is lit
		eye+=Vector3(sin(view_yaw),0,cos(view_yaw))*1.35+Vector3.UP*.4
	var tilt:=-.12
	if near[0]!=null:tilt=clampf(({"bats":3.6,"spider":3.3,"portraits":3.0}.get(String(near[0].key),1.4)-1.45)/maxf(float(near[1]),1.5),-.3,.6)
	var look:=eye+Vector3(-sin(view_yaw),tilt,-cos(view_yaw))
	var camera:Camera3D=cam.ed.rig.camera
	camera.near=.05
	camera.fov=62.
	camera.global_transform=park.global_transform*Transform3D(Basis.looking_at(look-eye,Vector3.UP),eye)
	cam.ed.rig.target=camera.global_position-camera.global_basis.z*10.
	cam.ed.rig._cur_target=cam.ed.rig.target
	flash=maxf(0.,flash-dt*3.)
	flash_rect.color.a=flash
	message_time-=dt
	var pad:bool=cam.pad.active
	info.text="GRIMSBY'S GHOST TRAIN   •   %d / 6 scenes photographed\n%s photograph   %s get out"%[snapped.size(),"Y" if pad else "E","B" if pad else "Esc"]+("\n"+message if message_time>0. else "")
	if travelled>=total:finish()

func photograph()->void:
	var here:=at(travelled)
	var near:=scene_near(here[0],here[1])
	flash=.9
	if is_instance_valid(rider):
		PlayerMotion.of(rider).gesture("photo",1.2)
	if near[0]==null:
		note("Just the dark. Something in it giggles.")
		return
	var key:String=near[0].key
	if key in snapped:
		note("Already got that one.")
		return
	snapped.append(key)
	note({"coffin":"The skeleton, mid-sit-up","bats":"A blur of bats","spider":"The spider, closer than it looked","portraits":"Four portraits, eight eyes, all on you","bride":"The bride, who was not on the poster","mirrors":"Your own reflection, waving. You weren't."}.get(key,"Got it"),3.)

func handle(e:InputEvent)->void:
	var code:=-1
	if e is InputEventKey and e.pressed and not e.echo:code=e.keycode
	elif e is InputEventJoypadButton and e.pressed:
		code={JOY_BUTTON_Y:KEY_E,JOY_BUTTON_A:KEY_E,JOY_BUTTON_B:KEY_ESCAPE}.get(e.button_index,-1)
	match code:
		KEY_E,KEY_SPACE:photograph()
		KEY_ESCAPE,KEY_Q:finish()

## Back on the platform; the Society counts the photographs if you carry their kit.
func finish()->void:
	var b:Dictionary=park.book()
	var fresh:=0
	if b.kit:
		for key in snapped:
			if not key in b.train:
				b.train.append(key)
				fresh+=1
	var exit:Array=park.layout().places.ghost_train
	cam.current=park.to_global(Vector3(float(exit[0])+4.,.12,float(exit[2])))
	close()
	var tail:=""
	if not b.kit and snapped.size()>0:tail="   •   the Psychical Society would pay for these with their kit"
	elif fresh>0:tail="   •   %d new for the Society (%d / 6)"%[fresh,b.train.size()]
	park.say("Grimsby's Ghost Train   •   %d scene%s photographed%s"%[snapped.size(),"" if snapped.size()==1 else "s",tail],5.)
	park.check_case("train")

func close()->void:
	for node in [car,skeleton,bride,rider]:
		if is_instance_valid(node):node.queue_free()
	for key in lights:
		if is_instance_valid(lights[key]):lights[key].queue_free()
	if cam.activity==self:cam.activity=null
	var camera:Camera3D=cam.ed.rig.camera
	camera.fov=old_fov
	camera.environment=old_env
	if cam.avatar and cam.mode=="Walk":cam.avatar.show()
	if cam.get("parkour"):cam.parkour.reset()
	cam.velocity=Vector3.ZERO
	if layer:
		layer.hide()
		layer.queue_free()
