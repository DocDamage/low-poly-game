extends Node3D
## The outdoor water and the exhibits share catalog entries, materials and forward axes.
const FISH="Low Poly Fish Pack 40/Fish_"
const OCEAN="Ocean Animals/"
const PARK="@local/HanX Park::"
const FEED=[FISH+"Blue_Tang",OCEAN+"turtle",FISH+"Lionfish",OCEAN+"shark",FISH+"Parrotfish"]
const BLOOMS=[PARK+"Flowers_Tulips",PARK+"Bush_Flowering",PARK+"Flower_Bed"]
const SCHOOL=["Blue_Tang","Parrotfish","Triggerfish","Lionfish","Napoleonfish","Snapper","Grouper","Sardine"]
const PELAGIC=["hammerhead shark","shark","squid","turtle","swordfish","baracuda"]
var swimmers:Array=[]
var clock:=0.
var species:Dictionary={}
var flowers:=0

static func id_for(source:String)->String:
	return source if source.begins_with("@local/") else source+"::file"

static func specimen(parent:Node,source:String,point:Vector3,length:float,centre:=false)->Node3D:
	var id:=id_for(source)
	var entry:=Catalog.get_asset(id)
	if entry.is_empty() or not AssetCache.load_now(id):return null
	var obj:=AssetCache.instantiate(id)
	if not obj:return null
	var dim:=WBUtil.arr_to_vec3(entry.size)
	var scale_factor:=length/maxf(.001,dim[dim.max_axis_index()])
	var pivot:=Node3D.new()
	parent.add_child(pivot)
	pivot.position=point
	pivot.set_meta("source",id)
	pivot.add_child(obj)
	obj.scale=Vector3.ONE*scale_factor
	if centre:obj.position.y=-dim.y*scale_factor*.5
	if not source.begins_with("@local/"):
		obj.basis=Basis.looking_at(Vector3.RIGHT,Vector3.UP)*Basis.looking_at(WaterMap.forward_of(entry),Vector3.UP).inverse()*obj.basis
	return pivot

func populate(plan:Dictionary):
	for zone in plan.live:
		for s in [-1,1]:
			var at:=Vector3(s*plan.width*.29,0,zone[1])
			match zone[0]:
				"tank","reef":tank(at,plan.width,zone[2],s,zone[0]=="reef")
				"pool":
					for i in 6:
						animal(OCEAN+("sea urchin" if i%2 else "lobster"),at+Vector3(sin(i*5)*1.8,.53,(i-2.5)*1.29),.51 if i%2 else 1.14)
				_:garden(at,zone[0],zone[2],s,plan.height)
	set_process(not swimmers.is_empty())

func plant(id:String,pos:Vector3,length:float,angle:float):
	var node:=specimen(self,id,pos,length)
	if node:
		node.rotation.y=angle
		if id in BLOOMS:flowers+=1

func garden(at:Vector3,kind:String,depth:float,s:int,h:float):
	var forest:=kind=="forest"
	for i in 4:
		var p:=at+Vector3(s*sin(i)*1.46,0,-.252*depth*(i-1.5))
		var extent:=minf(depth*.21,3.15 if forest else 2.65)
		plant(PARK+"Ground_Grass_Flowers",p+Vector3.UP*.024,extent,0)
		if forest or i in [1,3]:
			plant(PARK+("Tree_Palm" if forest else "Tree_Cherry_Blossom"),p+Vector3(s*.24,.03,0),minf(h*.83,6.2 if forest else 4.6),i*1.7)
			plant(PARK+"Fern",p+Vector3(s*.53,.08,.36),.7,i)
		plant(BLOOMS[posmod(i+s,3)],p+Vector3(-s*.32,.06,0),extent*.71,i*.3)
		for j in [-1,1]:
			plant(PARK+"Flowers_Tulips",p+Vector3(-s*extent*.32,.075,j*extent*.31),extent*.32,j*i)
			plant(PARK+"Fern",p+Vector3(s*extent*.27,.05,j*extent*.24),extent*.52,i+j)
			plant(PARK+"Flower_Bed",p+Vector3(-s*extent*.49,.04,j*extent*.23),extent*.46,PI*.5)
		if kind in ["court","pond"]:
			plant(PARK+"Lily_Pads",Vector3(s*2.9,.22,p.z),.9,i*.7)

func animal(source:String,pos:Vector3,length:float,moving:=false)->Node3D:
	var node:=specimen(self,source,pos,length,moving)
	if node:species[source]=true
	return node

func tank(at:Vector3,width:float,depth:float,s:int,reef:bool):
	var half:=depth*.38
	var glass:=MeshInstance3D.new()
	glass.mesh=preload("res://scenes/fixtures/Pane.res")
	glass.scale=Vector3(.025,3.8,depth*.77)
	var mat:=StandardMaterial3D.new()
	mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color=Color(.12,.75,.88,.13)
	mat.roughness=.18
	mat.cull_mode=BaseMaterial3D.CULL_BACK
	glass.material_override=mat
	glass.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	glass.position=at-Vector3.RIGHT*s*width*.123+Vector3.UP*2.
	add_child(glass)
	for i in 3:
		var lamp:=OmniLight3D.new()
		add_child(lamp)
		lamp.position=at+Vector3(-s*.9,3.35,(i-1)*half*.61)
		lamp.light_color=Color("92edff")
		lamp.omni_range=6.5
		lamp.light_energy=3.1
	for j in 26:
		var base:=at+Vector3(s*width*.07*sin(j),.26,-.35*depth*sin(j*14))
		plant(PARK+("Rock_Small" if j%3==0 else "Fern"),base,.73+(j%6)*.15,j*1.7)
	for i in 7:
		var p:=at+Vector3(sin(i*4)*1.37,.26,(i-3)*half*.26)
		animal(OCEAN+("sea urchin" if i%3 else "lobster"),p,.51 if i%3 else 1.07)
		plant(PARK+"Rock_Small",p+Vector3(.53,0,.51),.62,i)
	for i in (15 if depth>18 else 9):
		var big:=i<3
		var source:String=OCEAN+PELAGIC[i+(3 if s>0 else 0)] if big else FISH+SCHOOL[posmod(i+2*s,SCHOOL.size())]
		var length:float=(1.64 if reef or depth<15 else 2.52) if big else .55+.14*(i%4)
		var node:=animal(source,at,length,true)
		if not node:continue
		var centre:=at+Vector3(s*(.54 if big else -.63),1.14+(i%3)*.88,0)
		var lane:=Vector2(.49 if not big else .69,half-length*.64-.65-(i%4)*.35)
		swimmers.append([node,centre,lane,i*2.4+s*.31,(1.14 if big else .86)/lane.y*(1. if i%2 else -1.)])
	animate()

func animate():
	for item in swimmers:
		var t:float=item[3]+clock*item[4]
		var lane:Vector2=item[2]
		var node:Node3D=item[0]
		node.position=item[1]+Vector3(cos(t)*lane.x,.14*sin(t*1.7+clock*.43),sin(t)*lane.y)
		var tangent:=Vector2(-sin(t)*lane.x,cos(t)*lane.y)*float(item[4])
		node.rotation.y=-tangent.angle()+.055*sin(clock*4.+t)

func _process(delta:float):
	if not is_visible_in_tree():return
	clock+=delta
	animate()
