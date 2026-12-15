extends "res://scripts/world/operations/site.gd"
const KIT:="@local/HanX Construction::"
const JOBS:=[
	["Survey","Construction_Tape_Measure"],["Clear brush","Terrain_Snip"],["Cut roots","Terrain_Chop"],["Remove soil","Terrain_Soil"],["Excavate footings","Terrain_Excavate"],["Drain trench","Terrain_Mud"],["Compact pebbles","Terrain_Pebbles"],["Lay gravel","Terrain_Gravel"],["Set stone","Terrain_Stone_Tap"],["Open road","Construction_Jackhammer"],["Drive piles","Harbor_Pile_Driver"],["Pour slab","Construction_Concrete"],["Roll pavement","Construction_Roll"],["Repair road","Actions_Repair_Road"],["Fit pipes","Construction_Wrench"],["Run cable","Construction_Coil"],["Shape plates","Construction_Anvil"],["Fit beams","Construction_Fit_Steel"],["Hammer joints","Construction_Steel_Hit"],["Mount braces","Construction_Ratchet"],["Set girder","Construction_Steel_Slam"],["Cut rafters","Construction_Saw"],["Frame roof","Construction_Timber_Strike"],["Open nail box","Construction_Nail_Box"],["Fix timber","Construction_Hammer_Run"],["Roof panels","Construction_Sheet_Metal"],["Drill hinges","Construction_Drill"],["Hang doors","Construction_Hinge"],["Pack tools","Construction_Tools"]]
const DEMO:=[["Remove windows","Demolition_Glass_Break"],["Collect glass","Demolition_Glass_Debris"],["Cut frame","Demolition_Timber_Snap"],["Lower rafters","Demolition_Drop_Wood"],["Dismantle beams","Demolition_Drop_Steel"],["Sort scrap","Demolition_Metal_Scrap"],["Break slab","Demolition_Rock_Fracture"],["Clear site","Demolition_Rubble"]]
var parts:=[]
var worker:Node3D
var machine:Node3D
var truck:Node3D
var debris:Node3D
var gauge:Node3D
var smoke:=[]
var units:=[]
var lid:Node3D
func construct() -> void:
	yard(48,38)
	period=48
	if kind=="Yard":
		model(KIT+"Site_Office",Vector3(-17,0,-12),8)
		model(KIT+"Tower_Crane",Vector3(13,0,-9),24)
		machine=model(z(10,126),Vector3(-10,0,8),7)
		truck=model(KIT+"Concrete_Mixer_Truck",Vector3(0,0,13),7,-90)
		for i in 7:
			model(KIT+["Lumber_Stack","Pipe_Stack","Rebar_Bundle","Tool_Box","Steel_Beam_Stack","Pallet_Bricks","Cable_Reel"][i],Vector3(-17+i*5,0,-16),3.5)
		for i in 9:model(KIT+"Barrier_Plastic_"+("Red" if i%2 else "White"),Vector3(i*4-16,0,17),3)
		parts.append(box(Vector3(0,.1,0),Vector3(18,.21,10),wood))
		parts.append(model(KIT+"Foundation_Rebar",Vector3.ZERO,17))
		parts.append(box(Vector3(0,.35,0),Vector3(17,.7,9),CREAM))
		parts.append(model(KIT+"Building_Frame",Vector3(0,.6,0),16))
		parts.append(model(KIT+"Scaffold_Module",Vector3(7,0,5),7))
		parts.append(model("@local/HanX City::Historic_Building",Vector3(0,.6,0),16))
		debris=model(KIT+"Gravel_Pile",Vector3.ZERO,8)
		worker=person(Vector3(0,.06,6),18)
		model(KIT+"Hard_Hat",Vector3(0,1.79,0),.5,0,worker)
		data.get_or_add("job",0.0)
	elif kind=="Works":
		units.append(model(KIT+"Generator",Vector3(-13,0,2),6))
		units.append(model(z(6,389),Vector3(9,0,0),13))
		units.append(model(z(6,43),Vector3(-10,0,-10),12))
		units.append(model(z(6,357),Vector3(16,0,-9),12))
		for i in 3:box(Vector3(0,.45+i*.32,6),Vector3(33,.26,.34),[BLUE,RED,GOLD][i])
		gauge=box(Vector3(9,3,0),Vector3(10,.18,.43),TEAL)
		for i in 8:smoke.append(oval(Vector3.ZERO,Vector3.ONE,CREAM))
		placard("NORTH WATER   /   04",Vector3(0,3,7),.68)
		machine=model(z(10,122),Vector3(-14,0,12),4)
		truck=model(KIT+"Generator",Vector3(18,0,12),4)
	else:
		model(z(6,291),Vector3(-11,.08,-9),18)
		model(z(6,294),Vector3(11,.08,-9),16)
		model(z(10,133),Vector3(-9,.08,1),7.5)
		model(z(10,145),Vector3(12,.08,1),5)
		model(z(10,134),Vector3(0,.08,1),6)
		truck=model("Mini City Islands::Prop_032",Vector3.ZERO,6)
		moving(truck,"Sanitation","Interiors_Truck",Vector3(0,2.8,-3.1))
		lid=box(Vector3(7,1.4,11),Vector3(3,.19,2),INK)
		box(Vector3(7,.66,11),Vector3(2.95,1.35,1.9),TEAL)

func animate(dt:float) -> void:
	if kind=="Yard":project(dt)
	elif kind=="Works":
		var enabled:bool=data.mode==0 and not ops.outage("Grid shutdown")
		state="Water & power +15%" if enabled else "Offline"
		gauge.rotation.y=data.elapsed*.84
		for i in smoke.size():
			smoke[i].visible=enabled
			smoke[i].position=Vector3(16+sin(i+t),8+fmod(i+t*2,8),-9)
		if not enabled:return
		machine.position.x=pingpong(data.elapsed*1.2,25)-13
		machine.rotation.y=PI/2 if fmod(data.elapsed*1.2,50)<25 else -PI/2
		if game.cinema.hour>=6 and game.cinema.hour<20:loop("tractor","Motors_Tractor",machine,.5)
		loop("aux","Utilities_Machinery_Hum",truck,.27)
		for i in units.size():
			loop(str(i),["Utilities_Generator","Utilities_Machine","Utilities_Boiler","Utilities_Furnace"][i],units[i],.42)
		if crossed(8):sound("Utilities_Pump_Stroke",units[1].position)
		if crossed(19):sound("Utilities_Steam_Release",units[3].position)
		if crossed(37):sound("Utilities_Air_Valve",units[2].position)
	else:
		state="On call" if not ops.incident.size() else ops.incident.type
		var x:=lerpf(-20,7,smoothstep(0,16,t))-27*smoothstep(28,48,t)
		truck.position=Vector3(x,.11,8)
		truck.rotation.y=PI/2 if t>24 else -PI/2
		lid.rotation.x=1.1*smoothstep(16,19,t)*(1-smoothstep(22,25,t))
		if crossed(16):sound("Services_Sanitation_Stop",truck.position)
		if crossed(17):sound("Services_Truck_Shutter_Open",truck.position)
		if crossed(19):sound("Actions_Dumpster_Collect",truck.position)
		if crossed(21):sound("Services_Trash_Compactor",truck.position)
		if crossed(25):sound("Services_Truck_Shutter_Close",truck.position)
		if crossed(28):sound("Motors_Reverse_Beeper",truck.position)
		if crossed(37):earn(1,6,"bins")

func project(dt:float) -> void:
	var done:bool=data.mode==2
	var demo:bool=data.mode==3
	var jobs:Array=DEMO if demo else JOBS
	var active:bool=data.mode in [1,3] and game.cinema.hour>=6 and game.cinema.hour<20
	var step:=int(data.job/2)
	var progress:float=1.0 if done else clampf(data.job/(2*jobs.size()),0,1)
	if demo:progress=1-progress
	for i in parts.size():
		parts[i].visible=progress>=[.06,.24,.35,.56,.74,.92][i] and (i not in [3,4] or progress<.92)
	debris.visible=demo and progress<.73
	machine.rotation.y=sin(data.job)*.63
	truck.position.x=pingpong(data.job,32)-16
	worker.visible=active
	worker.position.x=sin(data.job*.53)*7
	worker.pose(data.job*6,1 if active else 0)
	state="Ready to build" if data.mode==0 else ("Leased" if done else "Night shift closed")
	if done and crossed(12):earn(1,220,"rent payments")
	if not active:return
	state=jobs[step][0]
	loop("site","Construction_Site",machine,.38)
	data.job+=dt
	if int(data.job/2)!=step:
		sound(jobs[step][1],worker.position)
		if int(data.job/2)>=jobs.size():
			data.mode=0 if demo else 2
			data.job=0
			if not demo:earn(1,800,"completed projects")
			else:ops.add_goods(8)

func action() -> void:
	match kind:
		"Yard":
			if data.mode in [1,3]:return
			if not ops.spend(self,1200 if data.mode==0 else 200):return
			data.mode=1 if data.mode==0 else 3
			game.soundscape.play("Interface_New_Permit")
		"Works":
			data.mode=1-int(data.mode)
			sound("Utilities_Air_Valve")
		_:ops.dispatch()

func mix() -> String:
	if kind=="Yard":return "Districts_Worksite" if worker.visible else "Districts_Rooftop_HVAC"
	if kind=="Works":return "Districts_Storm_Drain" if game.soundscape.wet>.2 else "Utilities_Plant"
	return "Districts_Civic_Center"

func control() -> String:
	if kind=="Yard":return ["Build • $1,200","Building…","Salvage • $200","Clearing…"][int(data.mode)]
	if kind=="Works":return "Stop pumps" if not data.mode else "Restore supply"
	return "Dispatch"

