extends RefCounted
## Race clocks and gates are transient. A save on the circuit restages at
## the rank. Record times and splits, like prize money, survive every reload.
const Book=preload("res://scripts/story/avalon_book.gd")
const COURSE=["East Turn","East Bend","West Bend","West Turn","Cab rank"]
const BONUS=85.
var run:Dictionary
var elapsed=0.
var splits=[]
var vehicle
var last_position:Vector3
var gate

func running(data:Dictionary) -> bool:
	return not run.is_empty() and is_same(data,run)

func clear():
	run={}
	if is_instance_valid(gate):gate.queue_free()
	gate=null
	vehicle=null

func start(s, data:Dictionary):
	var cam=s.cam
	if s.player().get("fuel",100.)<6.:
		s.notify("Top up in Garage first. One lap needs at least 6% fuel.")
		return
	if cam.mode=="Walk":
		cam.enter("Drive")
		if not cam.vehicle:
			cam.vehicle=Node3D.new()
			cam.add_child(cam.vehicle)
			s.stage.motor(cam.vehicle)
	cam.speed=0.
	cam.heading=-PI*.5
	cam.steering=0.
	cam.car_yaw=0.
	cam.current=Book.MAP["Cab rank"]+Vector3(0,.2,-4.)
	last_position=cam.current
	run=data
	elapsed=0.
	vehicle=cam.vehicle
	splits=[]
	gate=s.stage.group(s.stage)
	var line=s.stage.signpost(gate,"",Vector3.UP*5.,.021)
	line.name="Lap"
	line.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	for side in [-1,1]:
		for i in 5:
			s.stage.block(gate,Vector3(.26,.72,.26),Vector3(side*6.,.36+.72*i,0),"7bffce" if i%2==0 else "213949",true)
	move_gate()
	s.notify("Go! Take four right turns. Drive through each gate and cross the line.")

func next_place() -> String:
	return COURSE[splits.size()]

func move_gate():
	gate.position=Book.MAP[next_place()]
	if next_place()=="Cab rank":gate.position.z-=4.
	gate.rotation.y=PI*.5 if splits.size()%2==0 else 0.
	gate.get_node("Lap").text="FINISH" if splits.size()==4 else "GATE %d     →"%(splits.size()+1)

func tick(s, delta:float, best:Array) -> bool:
	var cam=s.cam
	if cam.mode!="Drive" or not is_instance_valid(vehicle) or cam.vehicle!=vehicle or not cam.shift.is_empty() or cam.current.distance_to(last_position)>18.*delta+2.:
		clear()
		s.notify("Lap reset   •   Press Q at the cab rank to try again.")
		return false
	last_position=cam.current
	if s.phone.visible or s.phone.movie:return false
	elapsed+=delta
	if cam.current.distance_to(gate.position)>11.:return false
	var split="Gate %d    •    %.2f s"%[splits.size()+1,elapsed]
	if splits.size()<best.size():split+="    /    %+.2f s vs best lap"%(elapsed-best[splits.size()])
	splits.append(elapsed)
	if splits.size()==COURSE.size():return true
	s.notify(split)
	move_gate()
	return false
