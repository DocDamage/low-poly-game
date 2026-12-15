extends RefCounted
## A single helical stair links the landings. Rotations, not elapsed time,
## determine height so the player can pause, reverse or look around freely.
const RADIUS:=2.2
const OFFSET:=4.5
const HALF:=.96
const LANDING:=.36
var base:Transform3D
var heights:Array[float]=[]
var order:Array[int]=[]
var turns:Array[int]=[]
var steps:Array[int]=[]
var progress:=0.0
var node:Node3D
var batches:Dictionary={}

func configure(key:String,levels:Array,origin:Transform3D,scale_y:float):
	base=origin
	for i in levels.size():order.append(i)
	order.sort_custom(func(a,b):return levels[a].elevation<levels[b].elevation)
	turns.append(0)
	for n in order.size():
		var h:float=levels[order[n]].elevation*scale_y
		if n>0:
			h=maxf(h,heights.back()+2.56)
			var rise:float=h-heights.back()
			var count:=ceili(rise/.174)
			if key=="Eiffel":count=[327,347,991][n-1]
			if key=="Pisa":count=36 if n<7 else 35
			steps.append(count)
			turns.append(turns.back()+maxi(1,roundi(rise/4.55)))
		heights.append(h)
	node=Node3D.new()
	node.name="Stairwell"
	for j in steps.size():flight(j)
	for j in order.size():
		var h:=heights[j]
		part("44505e",Vector3(0,h-.1,-3.7),Vector3(2.45,.19,1.8))
		for s in [-1,1]:
			part("d39e54",Vector3(s*1.13,h+.53,-3.73),Vector3(.09,1.06,1.65))
		var label:=Label3D.new()
		label.position=Vector3(0,h+2.28,-4.1)
		label.font_size=48
		label.pixel_size=.0034
		label.outline_size=10
		label.text="%02d   %s"%[order[j]+1,levels[order[j]].title]
		label.modulate=Color("ffdaad")
		node.add_child(label)
		var sign:=Label3D.new()
		sign.position=Vector3(0,h+1.6,-1.15)
		sign.rotation.y=PI
		sign.font_size=48
		sign.pixel_size=.0039
		sign.outline_size=14
		sign.text=("← UP    " if j<steps.size() else "")+("DOWN →" if j>0 else "")
		node.add_child(sign)
	var total:float=heights.back()-heights.front()+2.8
	part("273647",Vector3(0,heights.front()+total/2,0),Vector3(1.44,total,1.44))
	for color in batches:
		var data: Array=batches[color]
		var asset:String={"c6bba5":"Tread","d79c54":"Tread","bf8240":"Handrail","344455":"Spindle"}.get(color,"Landing")
		var mesh:Mesh=load("res://scenes/fixtures/"+asset+".res")
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=Color(color)
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=mesh
		mm.instance_count=data.size()
		for i in data.size():mm.set_instance_transform(i,data[i])
		var model:=MultiMeshInstance3D.new()
		model.multimesh=mm
		if asset!="Tread" or color=="d79c54":model.material_override=mat
		node.add_child(model)
	batches.clear()

func part(color:String,pos:Vector3,size:Vector3,angle:=0.0):
	batches.get_or_add(color,[]).append(Transform3D(Basis(Vector3.UP,-angle)*Basis.from_scale(size),pos))

func flight(i:int):
	var rise:=heights[i+1]-heights[i]
	var span:float=TAU*(turns[i+1]-turns[i])-2*LANDING
	var inc:=span/steps[i]
	var run:=rise/steps[i]
	for k in steps[i]:
		var a:=LANDING+inc*(k+.5)
		var y:=heights[i]+run*(k+.5)
		var radial:=Vector3(sin(a),0,-cos(a))
		part("c6bba5" if k%5 else "d79c54",radial*RADIUS+Vector3.UP*(y-.105),Vector3(inc*3.35,.21,2.04),a)
		for side in [-1,1]:
			var r:float=RADIUS+side*HALF
			part("344455",radial*r+Vector3.UP*(y+.54),Vector3(.067,1.11,.067),a)
			var mid:=a+inc*.5
			var length:=Vector2(2*r*sin(inc*.5),run).length()
			var tilt:=atan2(run,2*r*sin(inc*.5))
			var rail:=Basis(Vector3.UP,-mid)*Basis(Vector3.BACK,tilt)
			var center:=Vector3(sin(mid),0,-cos(mid))*r*cos(inc*.5)+Vector3.UP*(y+run*.5+1.08)
			batches.get_or_add("bf8240",[]).append(Transform3D(rail*Basis.from_scale(Vector3(length+.04,.11,.11)),center))
	for j in (2 if i==0 else 1):
		var y:=heights[i+1-j]
		part("78838c",Vector3(0,y-.11,-RADIUS),Vector3(2.21,.22,2.07))
		part("354556",Vector3(0,y+.51,-1.2),Vector3(.94,1.03,.09))

func floor_transform(index:int,depth:float)->Transform3D:
	return base.translated_local(Vector3(0,heights[order.find(index)],-OFFSET-depth*.5))

func local_point(world:Vector3)->Vector3:
	return base.affine_inverse()*world

func in_stair(p:Vector3)->bool:
	return p.z>=-OFFSET-.68 and (absf(p.x)<.91 and p.z<=-2.12 or (Vector2(p.x,p.z).length()>=1.5 and Vector2(p.x,p.z).length()<=2.94))

func reset(index:int):
	progress=turns[order.find(index)]*TAU

func height()->float:
	for i in steps.size():
		if progress<=turns[i+1]*TAU:
			var start:float=turns[i]*TAU+LANDING
			var end:float=turns[i+1]*TAU-LANDING
			return lerpf(heights[i],heights[i+1],clampf((progress-start)/(end-start),0,1))
	return heights.back()

func advance(prev:Vector3,next:Vector3,index:int)->Vector3:
	var a:=local_point(prev)
	var b:=local_point(next)
	if not in_stair(b):return prev
	var angle:=atan2(b.x,-b.z)
	var prev_angle:=atan2(a.x,-a.z)
	var candidate:=progress+wrapf(angle-prev_angle,-PI,PI)
	if a.z< -2.95:candidate=TAU*turns[order.find(index)]+angle
	if candidate< -LANDING or candidate>TAU*turns.back()+LANDING:return prev
	if b.z< -2.95 and absf(candidate-TAU*turns[order.find(index)])>LANDING:return prev
	progress=candidate
	b.y=height()
	return base*b

func nearest()->int:
	var idx:=0
	for i in turns.size():
		if absf(progress-turns[i]*TAU)<absf(progress-turns[idx]*TAU):idx=i
	return order[idx]
