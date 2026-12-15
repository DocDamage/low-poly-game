extends RefCounted
# A journey keeps its original citizen, destination and follow target through each leg.
var life
var stops:=[]
var parking:={}
var rejected:=0
func reset(sim) -> void:
	life=sim
	stops.clear()
	parking.clear()
	rejected=0
	for site in life.get_tree().current_scene.ops.sites.values():
		if site.kind in ["Rail","Metro"] and site.head and site.head.train:
			site.head.riders=0
			stops.append(site)

func drive(home:String,work:String) -> bool:
	if work=="" or not life.locations.has(work):return false
	var destination:PlacedObject=life.w.get_object(work)
	if destination.position.distance_to(life.w.get_object(home).position)<30:return false
	var spaces:=maxi(1,life.capacity(destination,26)/4)
	for route in life.ed.avenues.routes:
		if route.options.parking and route.line[route.line.size()/2].distance_to(destination.position)<55:spaces+=6
	if parking.get(work,0)>=spaces:
		rejected+=1
		return false
	parking[work]=int(parking.get(work,0))+1
	return true

func plan(a:Dictionary) -> void:
	if stops.size()<2 or not a.ped or not a.has("home") or a.get("bus_trip",false):return
	if a.destination!=a.work and a.destination!=a.home:return
	var start:Vector3=life.walk.get_point_position(a.a)
	var finish:Vector3=life.walk.get_point_position(life.locations[a.destination])
	var best:=start.distance_to(finish)
	if best<70:return
	var legs:=[]
	for first in stops:
		if not is_instance_valid(first):continue
		var access:=start.distance_to(first.position)
		if access>95:continue
		for last in stops:
			if first==last:continue
			var exit:=finish.distance_to(last.position)
			if exit>95:continue
			var score:float=access+exit+first.position.distance_to(last.position)*.17+22
			if score>=best or a.profile.cash<3:continue
			if first.head==last.head:
				legs=[[first,last]]
				best=score
			elif a.profile.cash>=6:
				for hub in first.stations:
					if hub==first or not hub.transfer or hub.transfer==last or hub.transfer.head!=last.head:continue
					var via:float=score+hub.position.distance_to(hub.transfer.position)+26
					if via<best:
						best=via
						legs=[[first,hub],[hub.transfer,last]]
	if legs.is_empty():return
	var entry:int=life.walk.get_closest_point(legs[0][0].position)
	var end:int=life.walk.get_closest_point(legs[-1][1].position)
	var approach:PackedInt64Array=life.walk.get_id_path(a.a,entry)
	var exit_path:PackedInt64Array=life.walk.get_id_path(end,life.locations[a.destination])
	if approach.is_empty() or exit_path.is_empty():return
	a.rail={"legs":legs,"phase":"approach","access":approach,"exit":exit_path,"i":0,"end":end}
	a.activity="Walking to "+legs[0][0].title

func step(a:Dictionary,dt:float) -> void:
	var trip:Dictionary=a.rail
	var first=trip.legs[0][0]
	var last=trip.legs[0][1]
	if not is_instance_valid(first) or not is_instance_valid(last):
		a.erase("rail")
		a.node.show()
		return
	var train=first.head.train
	var target:Vector3=first.position+Vector3((a.index%10-5)*1.2,1.38,-4.8)
	match trip.phase:
		"approach","transfer","exit":
			var path:PackedInt64Array=trip.access if trip.phase=="approach" else trip.exit
			if trip.phase!="transfer" and trip.i<path.size():
				target=life.walk.get_point_position(path[trip.i])+Vector3.UP*.16
			var diff:Vector3=target-a.node.position
			a.node.position=a.node.position.move_toward(target,dt*2.1)
			if diff.length()>.16:
				a.node.rotation.y=atan2(-diff.x,-diff.z)
				a.stride+=dt*9
				a.node.pose(a.stride,1)
				return
			if trip.phase!="transfer" and trip.i<path.size():
				trip.i+=1
				if trip.phase=="exit" and trip.i>=path.size():
					a.erase("rail")
					a.a=life.locations[a.destination]
					a.traveled=true
					life._arrive(a)
				return
			a.node.pose(0,0)
			a.activity="Waiting at "+first.title
			trip.phase="wait"
		"wait":
			if not first.ready_to_board():return
			var s:Dictionary=first.head.data.local
			if signi(first.stations.find(last)-first.stations.find(first))!=int(s.dir):return
			if first.head.riders>=36 or a.profile.cash<3:
				if a.profile.cash<3:a.erase("rail")
				return
			first.head.riders+=1
			a.profile.cash-=3
			a.activity="On "+first.kind+" to "+last.title
			trip.phase="ride"
			a.node.hide()
		"ride":
			a.node.global_position=train.global_position+Vector3.UP*1.5
			a.node.rotation.y=train.global_rotation.y
			if not last.ready_to_board():return
			first.head.riders=maxi(0,first.head.riders-1)
			last.earn(1,3,"fares")
			a.node.show()
			a.node.position=last.position+Vector3(0,1.38,-4.8)
			life.trade.remember(a.profile,first.title+" → "+last.title)
			if trip.legs.size()>1:
				trip.legs.pop_front()
				trip.phase="transfer"
				last.data.transfers+=1
				a.activity="Changing to "+trip.legs[0][0].kind
			else:
				trip.phase="exit"
				trip.i=0
				a.activity="Walking from "+last.title
