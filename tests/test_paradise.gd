extends SceneTree
## Headless coverage for the clock-sampled Paradise Hotel sequence.
const Stage=preload("res://scripts/story/avalon_stage.gd")
const Hotel=preload("res://scripts/story/paradise_hotel.gd")

class StandIn extends "res://scripts/world/resident.gd":
	func piece(parent:Node3D,_key:String,at:Vector3)->MeshInstance3D:
		var pivot=MeshInstance3D.new()
		pivot.name=_key
		parent.add_child(pivot)
		pivot.position=at
		return pivot

var story:
	get:return self
var stage=Stage.new()
var hotel=Hotel.new()
var camera=Camera3D.new()
var errors:=0

func lead(parent):return stage.actor("",parent)

func player():
	return {"style":6,"outfit":4,"glasses":true}

func _person(index,child,appearance,job=""):
	var actor=StandIn.new()
	actor.build(index,child,appearance,job)
	return actor

func _box(parent,size,at,_color,_glow):
	var n=stage.group(parent,at)
	n.scale=size
	return n

func view(eye,target,fov,bank=0.):
	camera.global_position=eye
	camera.look_at(target)
	camera.rotate_object_local(Vector3.FORWARD,deg_to_rad(bank))
	camera.fov=fov

func _initialize():
	_run.call_deferred()

func _check(ok:bool,message:String):
	if not ok:
		printerr("FAIL ",message)
		errors+=1

func screen(point:Vector3)->Vector2:
	var p:=camera.to_local(point)
	if p.z>=0:return Vector2.INF
	var height:float=-2.*p.z*tan(deg_to_rad(camera.fov*.5))
	return Vector2(.5,.5)+Vector2(p.x*.5625,-p.y)/height

func _run():
	root.add_child(stage)
	root.add_child(camera)
	stage.story=self
	stage.life=self
	root.add_child(hotel)
	hotel.setup(self)
	for frame in 760:
		var t:=109.75+frame/24.
		hotel.sample(t)
		_check(camera.global_transform.is_finite() and camera.fov>=24 and camera.fov<71,"camera at "+str(t))
		_check(hotel.hall.visible!=hotel.street.visible,"one set at "+str(t))
		if t>=127.2:
			for o in hotel.street.oranges:_check(o.position.y>=.09,"orange below pavement")
	for cue in [[112.93,hotel.hero],[113.36,hotel.hero],[115.69,hotel.hero],[117.92,hotel.ruth],
		[119.53,hotel.ruth],[120.68,hotel.ruth],[121.65,hotel.hero],[123.64,hotel.hero],
		[124.65,hotel.ruth],[126.7,hotel.hero],[130.69,hotel.ruth],[131.47,hotel.ruth],
		[134.29,hotel.hero],[135.14,hotel.ruth]]:
		hotel.sample(cue[0])
		var eyes:=screen(cue[1].head.to_global(Vector3(0,.16,-.18)))
		_check(Rect2(.085,.085,.83,.789).has_point(eyes),"eyes at %s %s"%[cue[0],eyes])
	hotel.sample(118.54)
	_check(Rect2(.15,.15,.7,.7).has_point(screen(hotel.heels.to_global(Vector3(.042,-.143,0)))),"shoe insert")
	hotel.sample(128.35)
	var orange:Vector3=hotel.street.oranges[8].position
	var hand:Transform3D=hotel.ruth.elbows[1].global_transform
	var lens:Transform3D=camera.global_transform
	hotel.sample(135.4)
	for i in 2:
		var target=hotel.coupe.steering.to_global(Vector3(.177*(2*i-1),.048,0))
		_check(target.distance_to(hotel.hero.elbows[i].to_global(Vector3(0,-.281,0)))<.03,"grip on wheel")
	hotel.sample(135.93)
	var hand_point=hotel.ruth.elbows[0].to_global(Vector3(0,-.281,0))
	_check(Rect2(.06,.11,.88,.83).has_point(screen(hand_point)),"passenger points down")
	hotel.sample(136.32)
	var gas=hotel.coupe.throttle.to_global(Vector3(0,-.082,0))
	_check(Rect2(.12,.11,.76,.78).has_point(screen(gas)),"throttle in footwell")
	hotel.sample(141.19)
	_check(hotel.coupe.position.x>30 and hotel.coupe.hubs[0].rotation.x<-.13,"drive away")
	hotel.sample(128.35)
	_check(orange.is_equal_approx(hotel.street.oranges[8].position),"fruit on seek")
	_check(lens.is_equal_approx(camera.global_transform) and hand.is_equal_approx(hotel.ruth.elbows[1].global_transform),"cast and camera on seek")
	hotel.free()
	print("Paradise Hotel failures ",errors)
	quit(errors)
