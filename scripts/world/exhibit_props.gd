extends RefCounted
const ART=preload("res://scripts/world/collection.gd").ART
const LIST=preload("res://scripts/world/attraction_list.gd").LIST
var pictures: Array=[]
var stations:Array=[]
var life
var room:Node3D
var ivory:=Color("f9ecd1")

func fixture(parent:Node3D,asset:String)->MeshInstance3D:
	var model:=MeshInstance3D.new()
	model.mesh=load("res://scenes/fixtures/"+asset+".res")
	model.name=asset
	parent.add_child(model)
	return model

func label(parent:Node3D,at:Vector3,title:String,pixels:=.0022)->Label3D:
	var tag:=Label3D.new()
	parent.add_child(tag)
	tag.position=at
	tag.text=title
	tag.pixel_size=pixels
	tag.font_size=42
	tag.outline_size=7
	tag.modulate=ivory
	tag.visibility_range_end=10
	return tag

func frame(at:Vector3,angle:float,i:int,interactive:=true):
	var mount:=Node3D.new()
	room.add_child(mount)
	mount.position=at
	mount.rotation.y=angle
	if not interactive:mount.scale=Vector3.ONE*.64
	var item:Dictionary=ART[i]
	var tex:Texture2D=load("res://scenes/collection/%d.jpg"%item.id)
	var ratio:=minf(2.97/tex.get_width(),1.77/tex.get_height())
	fixture(mount,"Gilt")
	var canvas:=Sprite3D.new()
	mount.add_child(canvas)
	canvas.position.z=.08
	canvas.texture=tex
	canvas.pixel_size=ratio
	canvas.shaded=false
	canvas.double_sided=false
	canvas.transparent=false
	if not interactive:return
	label(mount,Vector3(0,-1.23,.11),"%s   •   %s"%[item.artist,item.date]+("   [X]" if interactive else ""),.00185)
	pictures.append([mount,i,canvas,mount.get_child(-1)])

func nearest_art(cam)->int:
	var best:=INF
	var result:=0
	for entry in pictures:
		var mount:Node3D=entry[0]
		var diff:Vector3=cam.current+Vector3.UP*1.72-mount.global_position
		if diff.dot(mount.global_basis.z)<0:continue
		var cost:float=diff.length()+4*(1.-diff.normalized().dot(Basis(Vector3.UP,cam.heading).z))
		if cost<best:
			result=entry[1]
			best=cost
	return result

func install(floor_walk,cam):
	room=floor_walk.room
	life=cam.main.life
	var key:String=floor_walk.key
	var idx:int=floor_walk.index
	var plan:Dictionary=floor_walk.plan
	var activity:Array=LIST[key]
	if key in ["Stacks","Medical","Quad","Justice","Regent","Empire","Taipei","Twist","Oasis","Pear","Gaggle","Macro","Cache","Kids","Pulse","Neuro","Recovery"] and not plan.round and plan.height>3.4:
		for side in [-1,1]:
			var work:=posmod((key+str(idx)+str(side)).hash(),ART.size())
			frame(Vector3(side*plan.width*.29,1.99,plan.depth*.5-.51),PI,work,false)
	if key=="Fossil":
		var fossils=preload("res://scripts/world/fossils.gd")
		var folio=preload("res://scripts/world/reading_room.gd").new()
		folio.setup(false)
		for i in 6:
			var pos:Vector3=fossils.at(idx,i)
			var tag:=label(room,pos+Vector3(0,1.22,2.37),fossils.CASES[idx*6+i][0]+"   •   X",.004)
			tag.visibility_range_end=21
			tag.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			stations.append(pos)
			var panel:=Node3D.new()
			room.add_child(panel)
			panel.position=Vector3(signf(pos.x)*20.7,2.75,pos.z)
			panel.rotation.y=-signf(pos.x)*PI*.5
			fixture(panel,"Divider").position=Vector3(0,-2.75,-.2)
			var gilt:=fixture(panel,"Gilt")
			gilt.position.y=-.65
			if not folio.data.is_empty():
				fossils.plate(folio,idx*6+i)
				if folio.photo:
					var plate:=Sprite3D.new()
					panel.add_child(plate)
					plate.texture=folio.photo
					plate.pixel_size=minf(2.98/folio.photo.get_width(),1.81/folio.photo.get_height())
					plate.position=Vector3(0,-.65,.085)
					plate.transparent=false
					plate.shaded=false
			var nameplate:=label(panel,Vector3(0,-1.96,.08),fossils.CASES[idx*6+i][0],.004)
			nameplate.visibility_range_end=15
			label(panel,Vector3(0,-2.25,.08),fossils.CASES[idx*6+i][4],.002)
			floor_walk.block(panel.position.x,panel.position.z,.7,3.84)
		return
	if key=="Louvre" and idx==2:
		var n:=0
		for z in [21.98,17.5,13.02,-9.9,-15.5,-21.1]:
			for s in [-1,1]:
				for face in [1,-1]:
					frame(Vector3(s*6.90,1.96,z+face*.24),0. if face==1 else PI,n)
					n+=1
		return
	if key=="Forma" and idx==1:
		for s in [-1,1]:
			for j in 6:
				var z:float=-20+j*8
				var panel:=fixture(room,"Divider")
				panel.position=Vector3(s*11.59,0,z)
				panel.rotation.y=-s*PI/2
				frame(Vector3(s*11.37,1.94,z),-s*PI/2,12+j+6*int(s>0))
		return
	if activity[0]=="scope" and idx==floor_walk.levels.size()-1:
		for s in [-1,1]:
			var p:=Vector3(s*plan.width*.29,1.45,2.)
			var tag:=label(room,p+Vector3.UP*1.05,"X   •   Look through telescope")
			tag.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			stations.append(p)
		return
	if idx!=0:return
	# Keep the central path, stair door and tour positions clear.
	var anchor:=Vector3.ZERO
	for dz in [4.6,6.8,3.1,9.2,12.3]:
		for dx in [-2.45,2.45,-3.9,3.9,-5.6,5.6]:
			var point:=Vector3(dx,0,plan.depth*.5-dz)
			var free:=true
			for x in [-1.,0.,1.]:
				for z in [-.54,0.,.54]:
					if not floor_walk.clear(room.to_global(point+Vector3(x,0,z))):free=false
			if free:
				anchor=point
				break
		if anchor!=Vector3.ZERO:break
	if anchor==Vector3.ZERO:
		# Narrow passages keep their full central aisle.
		var display:=Node3D.new()
		room.add_child(display)
		var pos:=Vector3(-1.52,0,plan.depth*.5-4.6)
		if key=="Khufu":pos.x=-.76
		display.position=pos
		display.rotation.y=PI/2 if key=="Khufu" else .52
		if key!="Khufu":floor_walk.block(pos.x,pos.z,.63,.5)
		fixture(display,"Plaque" if key=="Khufu" else "Placard")
		var icon:=Sprite3D.new()
		display.add_child(icon)
		icon.texture=load("res://scenes/landmarks/"+key+".png")
		icon.pixel_size=.00119
		icon.position=Vector3(0,1.44,.068)
		label(display,Vector3(0,1.85,0),"X   •   "+activity[1],.00165)
		stations.append(pos)
		return
	var stand:=Node3D.new()
	room.add_child(stand)
	stand.position=anchor+Vector3.UP*floor_walk.grade(anchor.z)
	stand.rotation.y=.36 if anchor.x<0 else -.36
	floor_walk.block(anchor.x,anchor.z,2.03,1.38)
	stations.append(stand.position)
	var hint:=label(stand,Vector3(0,2.04,0),"X   •   "+activity[1],.00245)
	hint.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	match activity[0]:
		"music":fixture(stand,"Upright")
		"garden":
			fixture(stand,"Trough")
			var nature=preload("res://scripts/world/living_exhibits.gd")
			for i in 3:
				nature.specimen(stand,nature.BLOOMS[i],Vector3((i-1)*.56,.655,0),.62)
		"library","match":
			fixture(stand,"Clinic" if key in ["Medical","Pulse","Kids","Recovery","Neuro"] else "Archive")
		"camera","scope":fixture(stand,"Binoculars")
		"restore","art":
			fixture(stand,"Reader")
			var poster:=Sprite3D.new()
			stand.add_child(poster)
			poster.position=Vector3(0,1.4,-.15)
			poster.texture=load("res://scenes/landmarks/"+key+".png")
			poster.pixel_size=.00182
		_:fixture(stand,"Console")

var furnished:=0
# Small clusters use the same catalog entries as normal homes, shops and clinics.
func vacant(fit,x:float,z:float,w:float,d:float)->bool:
	var rect:=Rect2(x-w*.5,z-d*.5,w,d)
	for b in fit.obstacles:
		if rect.intersects(b):return false
	return true

func sculpture(fit,x:float,z:float,seed_id:int):
	var base:=Node3D.new()
	room.add_child(base)
	base.position=Vector3(x,0,z)
	var tone:=Color.from_hsv((seed_id%43)/43.,.65,.88)
	life._box(base,Vector3(.86,.72,.86),Vector3.UP*.36,Color("292832"))
	life._box(base,Vector3(.9,.055,.9),Vector3.UP*.75,Color("e6b764"))
	for i in 7:
		var ring:=MeshInstance3D.new()
		var shape:=TorusMesh.new()
		shape.outer_radius=.32+.08*sin(i*.8+seed_id%5)
		shape.inner_radius=shape.outer_radius-.083
		shape.rings=12
		shape.ring_segments=6
		ring.mesh=shape
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=tone.lerp(Color("ffd787"),i/7.)
		mat.metallic=.42
		mat.roughness=.29
		ring.material_override=mat
		ring.position=Vector3(.12*sin(i*.9),.85+i*.15,0)
		match seed_id%3:
			0:ring.rotation=Vector3(.23*i,i*.47,.12)
			1:
				ring.rotation=Vector3(.17,i*.42,.21)
				ring.scale.x=.48
			2:
				ring.position.x=.13*cos(i*PI)
				ring.rotation=Vector3(.21*i,0.,.23*i)
		base.add_child(ring)
	fit.block(x,z,.94,.94)

func dress_halls(walk):
	var plan:Dictionary=walk.plan
	if not plan.roof or plan.height<3.1 or walk.key in ["Mile","Khufu","Louvre","Forma"]:return
	var seed_id:int=(walk.key+str(walk.index)).hash()
	# Thin full-height bay dividers border the through corridors.
	var count:=0
	for b in plan.blocks:
		if absf(b[3]-.33)>.005 or b[2]<2.35:continue
		for side in [-1,1]:
			var work:=posmod(seed_id+count*5,ART.size())
			frame(Vector3(b[0],2.07,b[1]+side*.255),0. if side>0 else PI,work,false)
			label(room.get_child(-1),Vector3(0,-1.15,.12),ART[work].artist,.003)
			count+=1
		if count>=18:break
	if not plan.round:
		for side in [-1,1]:
			for j in clampi(int(plan.depth/6.),2,9):
				var z:float=(j+.5)*plan.depth/clampi(int(plan.depth/6.),2,9)-plan.depth*.5
				if not vacant(walk,side*(plan.width*.5-.85),z,.6,2.1):continue
				frame(Vector3(side*(plan.width*.5-.5),2.24,z),-side*PI*.5,posmod(seed_id+side*3+j,ART.size()),false)
	for i in clampi(int(plan.depth/13.),1,5):
		var x:float=(1 if (seed_id+i)%2 else -1)*minf(3.52,plan.width*.25)
		var z:float=plan.depth*.5-5.8-i*12.
		if absf(x)<2.7 or absf(z)>plan.depth*.5-2.:continue
		if vacant(walk,x,z,1.75,1.75) and walk.clear(room.to_global(Vector3(x,0,z))):sculpture(walk,x,z,seed_id+i)

func furnish(floor_walk):
	dress_halls(floor_walk)
	var plan:Dictionary=floor_walk.plan
	var key:String=floor_walk.key
	var idx:int=floor_walk.index
	var family: String=LIST[key][0]
	var kit:=[]
	if key in ["Regent","Oasis","Twist","Burj","Taipei","Empire","Beacon"]:
		if "suite" in plan.title.to_lower() or "Residences" in plan.title:
			kit=["WardRobe_1A","Lamp_1B","Couch_2A","Drawer_2A","Pot_Flower_1"]
		elif "Office" in plan.title or "Operations" in plan.title:
			kit=["School:Whiteboard_Mobile","School:Computer_Desk","Shop:Vending_Machine","Couch_3B"]
		else:kit=["Couch_2B","Shop:Planter_Box","Bench","Shop:Cafe_Table_Set"]
	elif key in ["Medical","Kids","Neuro","Recovery","Pulse"]:
		kit=["Couch_1B","Cupboard_2_2","Wash_Basin","School:Lockers","Shop:Vending_Machine","Drawer_1B"]
		if key=="Kids":kit.append_array(["School:Spring_Rider","School:Bookshelf"])
		if key=="Recovery":kit.append_array(["School:Track_Hurdle","School:Ball_Cart"])
	elif key in ["Bowl","Ice"]:kit=["School:Ball_Cart","School:Lockers","School:Bench_School","School:Bleachers"]
	elif key in ["Stacks","Quad","Justice","Westminster","Capitol"]:
		kit=["School:Bookshelf","School:Teacher_Desk","School:Teacher_Chair","School:Whiteboard_Mobile","School:Bookshelf","Couch_1A"]
	elif key=="Market":kit=["Shop:Stall_Fruit","Shop:Bread_Rack","Shop:Market_Cart","Shop:Pastry_Display","Shop:Checkout_Counter","Shop:Shopping_Cart"]
	elif key in ["RailHall","GrandTerminal","Flight"]:
		kit=["Shop:Vending_Machine","School:Lockers","Bench","Shop:ATM","Bench","Shop:Cafe_Counter"]
	elif key in ["GlassGarden","Baths","Lagoon","Sun"]:
		kit=["Shop:Planter_Box","Pot_Flower_2","Bench","Shop:Flower_Bucket","Shop:Planter_Box"]
		if key=="Baths":kit.append_array(["Towel_Rack","School:Lockers"])
	elif key in ["Lyric","Sydney","Cosmos","Orbit","Louvre","Forma"]:
		kit=["Bench","Pot_Flower_2","Bench","Shop:Planter_Box"]
		if key in ["Lyric","Sydney"]:kit.append_array(["Speaker","Speaker"])
	elif key in ["Cache","Byte","Frost","Gaggle","Macro","Pear","Envy","Mehta","TestLa","Amazing","Works"]:
		kit=["School:Computer_Desk","School:Whiteboard_Mobile","School:Teacher_Chair","School:Lockers","Fan","Shop:Cardboard_Boxes"]
	elif family in ["balance","route"] and key!="Wall":
		kit=["School:Lockers","Shop:Crate_Stack","School:Computer_Desk","Shop:Cardboard_Boxes"]
	if kit.is_empty() and plan.roof and key not in ["Khufu","Mile"]:
		kit=["Bench","Pot_Flower_2","Shop:Planter_Box","Bench"]
	if kit.is_empty():return
	var repeats:=clampi(ceili(plan.depth/22.),1,4)
	var original:=kit.duplicate()
	for k in range(1,repeats):kit.append_array(original)
	if plan.roof:
		kit.append_array([["Lamp_1B","Drawer_1B","Pot_Flower_2"],["School:Bookshelf","Couch_1B","Bench"],["Shop:Planter_Box","Shop:Vending_Machine","School:Lockers"]][(key.hash()+idx)%3])
	var fit=preload("res://scripts/world/interiors.gd").new()
	fit.room=room
	fit.life=life
	for j in kit.size():
		var s:float=1 if j%2==0 else -1
		var name:String=kit[j]
		var id:="HanX "+name.replace(":","::") if ":" in name else "Fab/"+name
		var asset:="@local/"+id if id.begins_with("HanX") else "@local/Isometric Interiors::"+name
		var data:=Catalog.get_asset(asset)
		if data.is_empty():continue
		var dim:=WBUtil.arr_to_vec3(data.size)
		var f:=minf(1.,3.2/maxf(.1,maxf(dim.x,dim.z)))
		var w:=dim.z*f+.25
		var d:=dim.x*f+.25
		for attempt in 25:
			var z:float=plan.depth*((float((attempt*7+j*3+idx*11)%25)/24)-.5)*.77
			var x:float=plan.width*.5-1.35-w*.5
			if plan.round:x=sqrt(maxf(0,plan.width*plan.width*.25-z*z))-2.-w*.5
			if x-w*.5<2.15:continue
			var rect:=Rect2(s*x-w*.5,z-d*.5,w,d)
			var free:=true
			for block in floor_walk.obstacles:
				if rect.intersects(block):
					free=false
					break
			if not free or not floor_walk.clear(room.to_global(Vector3(s*x,0,z))):continue
			if fit.prop(id,s*x,0,z,-90*s,f)>0:
				floor_walk.block(s*x,z,w,d)
				furnished+=1
			break

func hang_selection(key:String):
	if pictures.is_empty():return
	var picks:Array=life.trade.player().get("curated",{}).get(key,[])
	var order:=[]
	for choice in picks:
		if int(choice)>=0 and int(choice)<ART.size():order.append(int(choice))
	for j in ART.size():
		var i: int=(j+(12 if key=="Forma" else 0))%ART.size()
		if i not in order:order.append(i)
	for j in pictures.size():
		var art:Dictionary=ART[order[j]]
		var canvas:Sprite3D=pictures[j][2]
		canvas.texture=load("res://scenes/collection/%d.jpg"%art.id)
		canvas.pixel_size=minf(2.97/canvas.texture.get_width(),1.77/canvas.texture.get_height())
		var tag:Label3D=pictures[j][3]
		tag.text=("★   " if order[j] in picks else "")+"%s   •   %s   [X]"%[art.artist,art.date]
		pictures[j][1]=order[j]

