extends Node3D
const H=preload("res://scripts/leisure/heron.gd")
const Art=preload("res://scripts/story/location_art.gd")
const Planes=preload("res://scripts/leisure/aviation_art.gd")
const Motor=preload("res://scripts/world/avalon_motor.gd")
var source_world
var parked={}
var barriers=[]
var port
var base
var selected=""
var cam

func label(parent,title,at,size):
	var sign=Label3D.new()
	sign.text=title
	sign.font_size=48
	sign.pixel_size=size
	sign.position=at
	sign.modulate=Color("fff1cc")
	sign.outline_size=8
	sign.double_sided=true
	parent.add_child(sign)

func load_port():
	port=Node3D.new()
	add_child(port)
	port.position=Vector3(H.PORT.x,0,H.PORT.y)
	Art.place(port,"Westwatch")
	for x in [-14,14]:
		for dx in [-1.51,1.51]:barriers.append([port.position+Vector3(x+dx,0,-4),Vector3(.68,10,.68)])
	label(port,"WESTWATCH    /    NAVAL POST",Vector3(0,8, -14.86),.027)
	label(port,"WESTWATCH    /    NAVAL POST",Vector3(0,8,-23.14),.027)
	for i in H.BOATS.size():
		var key=H.BOATS[i]
		var p=H.berth(i)
		var boat=Art.place(port,key)
		boat.position=Vector3(p.x-H.PORT.x,cam.ed.world.water.level_at(p),16)
		boat.rotation.y=PI
		parked[key]=boat
		label(port,"%02d  %s"%[i+1,key.to_upper()],Vector3(12*i-42,1,1.53),.021)

func facilities():
	var kit=preload("res://scripts/world/night_kit.gd")
	var wc=Node3D.new()
	base.add_child(wc)
	wc.position=Vector3(22,.05,17)
	kit.put(wc,"Stalls",Vector3(-1.,0,-1.98))
	kit.put(wc,"Vanity",Vector3(3.1,0,-.7),-PI/2)
	for item in [[0,1.73,-2.6,7,3.46,.14],[3.5,1.73,0,.14,3.46,5.3],[-3.5,1.73,0,.14,3.46,5.3],[-1,1.73,2.6,5,3.46,.14],[0,3.48,0,7.7,.18,5.77]]:
		var pos=Vector3(item[0],item[1],item[2])
		var size=Vector3(item[3],item[4],item[5])
		kit.panel(wc,pos,size,"667359")
		barriers.append([wc.global_position+pos-Vector3.UP*size.y/2,size])
	barriers.append([wc.global_position+Vector3(-1,0,-1.63),Vector3(4,2,1.97)])
	barriers.append([wc.global_position+Vector3(3.1,0,-.7),Vector3(.84,1.,2.85)])
	label(wc,"RESTROOMS   ›",Vector3(-1,2.54,2.71),.009)
	kit.put(wc,"Ice",Vector3(0,3.31,0)).scale=Vector3(2.4,.065,.18)

func load_base():
	base=Node3D.new()
	add_child(base)
	base.position=Vector3(0,.062,H.BASE.y)
	facilities()
	var county=cam.main.hud.phone.tale.stage
	if not is_instance_valid(county):
		Art.place(base,"Airfield")
	for i in H.AIR.size():
		var key=H.AIR[i]
		var air=Node3D.new()
		base.add_child(air)
		Planes.plane(air,null,key)
		air.position=Vector3([-139,-111,-79,-51,51,79,111,139,-26,26][i],.09,44)
		air.position.y-=air.get_node(key).get_aabb().position.y
		air.rotation.y=PI
		parked[key]=air
	for i in H.ROAD.size():
		var key=H.ROAD[i]
		var data=Motor.SPECS[key]
		var rig=Motor.new().build(key,Color(data[6]),data[0])
		base.add_child(rig)
		rig.position=Vector3((1 if i>=6 else -1)*(24+23*(i%6)),.045,62)
		rig.rotation.y=PI
		parked[key]=rig

func update_posts(camera,eye:Vector3,key:String):
	cam=camera
	source_world=cam.ed.world
	var pos=Vector2(eye.x,eye.z)
	if not port and pos.distance_to(H.PORT)<680 and H.enabled(cam.ed.world):load_port()
	var stage=cam.main.hud.phone.tale.stage
	if not base and pos.distance_to(H.BASE)<510 and (not is_instance_valid(stage) or stage.county.paths.has(5)):load_base()
	if base:base.visible=pos.distance_to(H.BASE)<680
	if port:port.visible=pos.distance_to(H.PORT)<770 and H.enabled(cam.ed.world)
	if key==selected and (not parked.has(key) or not parked[key].visible):return
	if parked.has(selected):parked[selected].show()
	selected=key
	if parked.has(selected):parked[selected].hide()

func nearest(at:Vector3):
	var best=7.6
	var found=""
	for key in parked:
		var node=parked[key]
		if not node.is_visible_in_tree():continue
		var d=node.global_position.distance_to(at)
		if d<best:
			found=key
			best=d
	return found
