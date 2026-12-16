extends "res://scripts/world/operations/site.gd"
## One reversible passenger consist per corridor. Freight has its own alignment.
var riders:=0
var metro:=false
var stations:Array=[]
var head
var train:Node3D
var freight:Node3D
var queue:Node3D
var bus:Node3D
var gate:Node3D
var gate2:Node3D
var truck:Node3D
var lamp:MeshInstance3D
var lamp_red:MeshInstance3D
var blade:Node3D
var load_bins:=[]
var panel:Label3D
var gauges:={}
var platform_board:Label3D
var connector:Node3D
var links:Array=[]
var alighting:=0
var closed:=false
var bus_stop:=false
var transfer
var waiting:=0
var network:Node3D
var cabs:={}
var distance:=0.0

func part(asset:String,pos:Vector3,yaw:=0.0,parent:Node3D=null) -> Node3D:
	var scene=load("res://scenes/rail/"+asset+".glb")
	var n:Node3D=scene.instantiate()
	(parent if parent else root).add_child(n)
	n.position=pos
	n.rotation_degrees.y=yaw
	return n

func construct() -> void:
	metro=kind=="Metro"
	title=data.get("name",title)
	yard(78,32)
	part("Platform",Vector3.ZERO)
	part("TicketHall",Vector3(0,0.05,-16.7))
	block(Vector3(0,0,-16.7),17,6)
	panel=placard(title,Vector3(0,5.02,-13.34),0.68)
	for i in [-10,0,10]:
		var board_label:=placard("M   •   01" if metro else "PIER   •   01",Vector3(i,4.7,-4.3),0.38)
		if i==0:platform_board=board_label
	queue=build_node(Vector3(0,1.37,-3.74))
	for i in 12:
		person(Vector3((i-5.5)*2.35,0,0.36*sin(i)),i+int(absf(position.x)),180,false,queue)
	data.get_or_add("waiting",mini(12,int(game.management.state().get("people",0))/12))
	data.get_or_add("departures",0)
	data.get_or_add("transfers",0)
	data.get_or_add("cargo",0)
	bus=game.life._model("bus",7.9)
	root.add_child(bus)
	bus.rotation.y=-PI/2
	moving(bus,title+" shuttle","Interiors_Coach",Vector3(0,2.7,-4.2))
	box(Vector3(0,0.08,-11.5),Vector3(76,0.07,5.5),ROAD)
	model("@local/HanX Traffic::Bus_Stop",Vector3(-14,0.09,-9.72),4.7)
	part("Signal",Vector3(25,0,2.13))
	lamp=box(Vector3(25,3.43,2.49),Vector3(.31,.31,.09),Color("21ed8a"),null,true)
	lamp_red=box(Vector3(25,4.43,2.49),Vector3(.31,.31,.09),RED,null,true)
	if metro:
		model("@local/HanX City::Metro_Entrance",Vector3(-19,0.1,7),9)
		for i in [-1,1]:part("Tunnel",Vector3(i*34,0,0))
		return
	for s in [-1,1]:
		part("CrossingPost",Vector3(31-3.25*s,0,3.5+7.4*s),0 if s==1 else 180)
	gate=part("GateArm",Vector3(27.75,1.13,10.9))
	gate2=part("GateArm",Vector3(34.25,1.13,-3.9),180)
	truck=road_vehicle("Parcel",Vector3(31,0.36,14),5.4)
	box(Vector3(31,.2,0),Vector3(6.66,.16,32),ROAD)
	for i in 7:box(Vector3(31,.31,13+i*.36),Vector3(5.8,.04,.19),CREAM)
	# The diverging road leads through a two-ended maintenance shed.
	part("Turnout",Vector3(-20,0,12))
	part("Turnout",Vector3(20,0,12)).scale.x=-1
	for i in [-8,0,8]:part("Track",Vector3(i,0,12))
	part("Depot",Vector3(0,0,12))
	block(Vector3(0,0,12),18,5)
	blade=box(Vector3(-26,0.36,7.73),Vector3(4.2,0.11,0.09),GOLD)
	for i in 3:model(z(10,90+i),Vector3(-33,0.06,3.2+i*5),5.5,90)

func connect_line(line:Array) -> void:
	stations=line
	head=line[0]
	if self!=head:return
	distance=line[-1].position.x-position.x
	network=build_node()
	track_section(position-Vector3.RIGHT*40,position)
	for i in range(1,line.size()):
		track_section(line[i-1].position,line[i].position)
	var end:Vector3=line[-1].position
	track_section(end,end+Vector3.RIGHT*40)
	for edge in [position-Vector3.RIGHT*39,end+Vector3.RIGHT*39]:
		part("Buffer",edge-position,0 if edge.x<position.x else 180)
		if not metro:part("Buffer",edge-position+Vector3(0,0,7),0 if edge.x<position.x else 180)
	if line.size()<2:return
	train=consist(false)
	if not metro:freight=consist(true)
	for key in (["local"] if metro else ["local","haul"]):
		var s:Dictionary=data.get_or_add(key,{"index":0,"dir":1,"dwell":7.0,"run":0.0,"onboard":0,"runs":0})
		if int(s.index)>=line.size():s.index=0
		if int(s.index+s.dir)<0 or int(s.index+s.dir)>=line.size():s.dir=1 if int(s.index)==0 else -1
		drive(s,key=="haul",0)

func consist(goods:bool) -> Node3D:
	var n:=build_node()
	var label:="Pier Freight 07" if goods else ("Underground M1" if metro else "Coastliner 01")
	moving(n,label,("Interiors_Truck" if goods else ("Interiors_Subway" if metro else "Interiors_Passenger_Train")),Vector3(0,3.04,-19.37))
	var cab:=part("Cab",Vector3(0,1,-20.76),90,n)
	var readouts:=[]
	for side in [-1,0,1]:
		var dial:=placard("",Vector3(1.14,1.45,side*.87),.115,cab)
		dial.rotation.y=-PI/2
		readouts.append(dial)
	gauges[n]=readouts
	cab.visible=false
	cabs[n]=cab
	for i in 3:
		var car:=build_node(Vector3(0,0,(i-1)*12.28),n)
		var asset:String=(["Diesel","Wagon","Wagon"] if goods else ["Motor","Coach","Motor"])[i]
		part(asset,Vector3.ZERO,-90 if i==2 and not goods else 90,car)
		if goods and i>0:
			var bin:=model(z(10,90+i),Vector3(0,1.1,0),8.7,0,car)
			load_bins.append(bin)
	return n

func drive(s:Dictionary,goods:bool,dt:float) -> void:
	var a=stations[int(s.index)]
	var b=stations[int(s.index+s.dir)]
	var n:Node3D=freight if goods else train
	var span:float=absf(a.position.x-b.position.x)
	var seconds:=maxf(9,a.position.distance_to(b.position)/(8.0 if goods else 11.0))
	var direction:=int(s.dir)
	var x:float=a.position.x-position.x
	var waiting_here:bool=s.dwell>0
	var held:bool=waiting_here and (a.data.mode==1 if goods or metro else data.get("suspended",false))
	if waiting_here:
		if not held:s.dwell=maxf(0,s.dwell-dt)
		if s.dwell==0:
			a.data.departures+=1
			if goods:
				s.onboard=ops.load_goods(12)
				if s.onboard>0:a.sound("Actions_Load_Cargo",Vector3(0,0,7))
				a.sound("Rail_Freight_Horn",Vector3(0,0,7))
			else:
				var boarding:=mini(int(a.data.waiting),maxi(0,36-riders))
				a.data.waiting-=boarding
				s.onboard=boarding
				a.sound("Rail_Track_Joint" if metro else "Rail_Commuter_Horn")
	else:
		var prev_run:float=s.run
		s.run=minf(s.run+dt,seconds)
		x+=span*direction*smoothstep(0,seconds,s.run)
		if prev_run<seconds-3 and s.run>=seconds-3:
			b.sound("Rail_Subway_Arrival" if metro else ("Rail_Track_Joint" if goods else "Rail_Passing_Train"))
		if s.run>=seconds:
			s.index+=direction
			s.run=0
			s.dwell=9.0 if goods else 6.0
			s.runs+=1
			if int(s.index)==0 or int(s.index)==stations.size()-1:s.dir=-direction
			if goods:
				b.data.cargo+=s.onboard
				ops.deliver(b,int(s.onboard))
			else:
				b.earn(int(s.onboard),int(s.onboard)*3,"fares")
				b.interchange(int(s.onboard))
			s.onboard=0
	# Both ends have a cab. Only reverse viewing direction at a terminal.
	var world_x:=x+position.x
	var level:=alignment(a.position,b.position,world_x)
	var angle:=-atan2(alignment(a.position,b.position,world_x+.5)-alignment(a.position,b.position,world_x-.5),1.)
	n.position=Vector3(x,.33,level-position.z+(7 if goods else 0))
	n.rotation.y=-PI/2*direction+angle
	if goods:
		for item in load_bins:item.visible=s.onboard>0
		if not waiting_here:
			loop("freight","Rail_Freight_Engine",n.get_child(0),.72)
			loop("bogies","Rail_Freight_Wagons",n.get_child(2),.39)
		# Follow the siding geometry during approach, dwell and departure.
		for car in n.get_children():
			if car==cabs[n]:continue
			var dx:float=(position.x+x-direction*car.position.z)
			var offset:=0.0
			var tangent:=0.0
			for stop in stations:
				if stop.data.mode!=1:continue
				var cx:float=dx-stop.position.x
				if absf(cx)>=28:continue
				var k:=clampf((28-absf(cx))/16,0,1)
				offset=5*k*k*(3-2*k)
				tangent=atan(30*signf(cx)*k*(1-k)/16)
			car.position.x=move_toward(car.position.x,direction*offset,dt*8)
			car.rotation.y=tangent
	if cabs[n].visible:
		var v:float=clampf(s.run/seconds,0,1)
		gauges[n][0].text=("%03d km/h"%roundi(3.6*span*6*v*(1-v)/seconds))
		gauges[n][1].text=("HOLD" if held else ("STOP" if waiting_here else "CLEAR"))
		var rider:=int(game.cinema.following.get("ticket",false) and game.cinema.following.get("node")==n)
		gauges[n][2].text="%d %s"%[s.onboard+rider,"t" if goods else "PAX"]
	var where:String=a.title if waiting_here else b.title
	var label:String=("Held at " if held else ("At " if waiting_here else "To "))+where+" • "+str(int(s.onboard))+(" goods" if goods else " riders")
	for key in actors:
		if actors[key].node==n:actors[key].activity=label

func interchange(count:int) -> void:
	if count<=0:return
	var connecting:=mini(count/2,12) if transfer else 0
	if transfer and connecting>0:
		data.pending=mini(48,int(data.get("pending",0))+connecting)
		data.walk=0.0
		data.last="Transfer to "+transfer.title+" • "+str(connecting)
	else:
		data.last="Bus connection • "+str(count)
	data.bus_load=mini(20,int(data.get("bus_load",0))+count-connecting)

func blocked(x:float) -> bool:
	if metro or not head:return false
	for n in [head.train,head.freight]:
		if is_instance_valid(n) and absf(n.global_position.x-x)<29:return true
	return false

func animate(dt:float) -> void:
	if not head:return
	for n in cabs:cabs[n].visible=game.cinema.onboard and game.cinema.following.get("node")==n
	if self==head and train:
		drive(data.local,false,dt)
		if freight:drive(data.haul,true,dt)
	if transfer and data.get("pending",0)>0:
		data.walk+=dt
		if not connector:
			connector=build_node()
			for i in 4:links.append(person(Vector3(i*.47-.7,0,0),i+21,0,false,connector))
		connector.visible=true
		var rate:=clampf(data.walk/7,0,1)
		connector.position=Vector3(22,.16,-4)+(transfer.position-position)*rate
		connector.rotation.y=PI if transfer.position.z>position.z else 0
		for i in links.size():
			links[i].visible=i<data.pending
			links[i].pose(data.walk*9,1)
		if rate>=1:
			transfer.data.waiting=mini(48,transfer.data.waiting+data.pending)
			data.transfers+=data.pending
			data.pending=0
			connector.visible=false
	var phase:=fmod(float(data.elapsed),23.0)
	var stopped:=phase>=8 and phase<14
	bus.position=Vector3(-37+23*smoothstep(0,8,phase)+51*smoothstep(14,23,phase),.14,-11.5)
	bus.rotation.y=-PI/2
	if stopped and not bus_stop:
		sound("Bus_Air_Release",bus.position)
		sound("Bus_Door_Open",bus.position)
		data.waiting=mini(48,data.waiting+mini(14,ceili(game.life.population*.065)+game.life.trade.visitors))
		earn(int(data.get("bus_load",0)),int(data.get("bus_load",0)),"bus transfers")
		data.bus_load=0
	elif not stopped and bus_stop:sound("Bus_Door_Close",bus.position)
	if phase>=7 and phase-dt<7:sound("Bus_Stop_Bell",bus.position)
	if phase>=18 and phase-dt<18:sound("Bus_Bus_Pass",bus.position)
	bus_stop=stopped
	for i in queue.get_child_count():queue.get_child(i).visible=i<data.waiting
	var here:bool=not head.train or absf(head.train.global_position.x-position.x)<19
	if head.train:
		var trip:Dictionary=head.data.local
		var remaining:=int(trip.dwell)
		platform_board.text="BOARD %02ds"%remaining if ready_to_board() else ("M1" if metro else "C1")+" • "+str(int(data.waiting))
	lamp.visible=not here
	lamp_red.visible=here
	state=("Standby branch" if data.get("standby",false) else "Build another stop") if not head.train else ("At platform" if here else "Line clear")
	if metro:return
	blade.rotation.y=-.2 if data.mode else 0
	var danger:=blocked(position.x+31)
	if danger and not closed:sound("Rail_Crossing_Sequence" if here else "Rail_Crossing_Bell",gate.position)
	closed=danger
	var angle:=move_toward(gate.rotation.z,0 if closed else 1.43,dt*4.8)
	gate.rotation.z=angle
	gate2.rotation=Vector3(0,PI,angle)
	if closed:
		loop("cross","Rail_Level_Crossing",gate,.34)
		state="Crossing closed"
	if not closed and angle>1.35 or truck.position.z<11:truck.position.z-=dt*9
	if truck.position.z< -16:truck.position.z=16

func mix() -> String:
	return "Rail_Subway_Platform" if metro else "Rail_Station_Concourse"

func action() -> void:
	data.mode=1-int(data.mode)
	if metro:sound("Rail_Track_Joint")
	else:sound("Actions_Set_Track_Switch",blade.position)

func detail() -> String:
	var info:="%s • %d waiting • %d departures\n%d transfers • %d goods • %s"%[state,data.waiting,data.departures,data.transfers,data.cargo,data.get("last","")]
	if head and head.train:
		var trip:Dictionary=head.data.local
		var index:=int(trip.index)
		var here=stations[index]
		var dest=stations[index+int(trip.dir)]
		if trip.dwell>0:info+="\nBoarding at %s • %ds"%[here.title,ceili(trip.dwell)]
		else:info+="\nNext stop • "+dest.title
		info+=" • %d aboard • %d named"%( [int(trip.onboard)+head.riders,head.riders] )
	return info
func control() -> String:
	if metro:return "Release metro" if data.mode else "Hold metro"
	return "Open freight line" if data.mode else "Hold at depot"


func ready_to_board() -> bool:
	return head and head.train and head.data.local.dwell>0 and stations[int(head.data.local.index)]==self

func board_local() -> void:
	if not ready_to_board():return
	for a in head.actors.values():
		if a.node==head.train:
			ops.enter_ride(a,true)
			game.cinema.following.ticket=true
			earn(1,3,"ticket")
			break


# Preserve straight platforms and freight sidings on both approaches.
static func alignment(a:Vector3,b:Vector3,x:float) -> float:
	if a.x>b.x:return alignment(b,a,x)
	if a.z==b.z or b.x-a.x<=80:return a.z
	return lerpf(a.z,b.z,smoothstep(a.x+40,b.x-40,x))

func track_section(a:Vector3,b:Vector3,spur:=false) -> void:
	var segments:=maxi(1,roundi((b.x-a.x)/8))
	var prev:=a
	for i in range(1,segments+1-(5 if spur else 0)):
		var x:=lerpf(a.x,b.x,float(i)/segments)
		var next:=Vector3(x,a.y,alignment(a,b,x))
		var delta:=next-prev
		var point:=(next+prev)*.5-position
		var angle:=-rad_to_deg(atan2(delta.z,delta.x))
		for lane in ([0] if metro else [0,7]):
			var segment:=part("Track",point+Vector3(0,0,lane),angle,network)
			segment.scale.x=delta.length()/8+.001
		if i%2==1:
			if not metro:part("Gantry",point,angle,network)
			elif not stations.any(func(st):return absf(st.position.x-position.x-point.x)<43):part("Tunnel",point,angle,network)
		ops.line_paths.append(Rect2(Vector2(prev.x,minf(prev.z,next.z)-3),Vector2(delta.x,absf(delta.z)+(6 if metro else 13))))
		prev=next

