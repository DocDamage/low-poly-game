extends RefCounted
## Everything uses local metres, with the entrance at +Z. Furniture footprints
## come from the same model bounds as the builder's placement preview.
const Street=preload("res://scripts/world/high_street.gd")
var site_id:=""
var room:Node3D
var life
var obstacles:Array[Rect2]=[]
# Preserve the existing floor plan for NPCs and placement. Only objects
# whose heights are known can support a player or be vaulted.
var tops:Dictionary={}
const LIMIT:=5.48
const PADDING:=.23
const CEILING:=4.
var floor_mesh:MeshInstance3D
var base_color:Color
var models:=0
var wood:=Color("865036")
var ink:=Color("23343a")
var brass:=Color("dc984a")
var cream:=Color("fff1d2")
var teal:=Color("256d70")
var white:=Color("f0f2ee")

func block(x:float,z:float,w:float,d:float,top:=0.) -> void:
	var rect:=Rect2(x-w/2,z-d/2,w,d).grow(PADDING)
	obstacles.append(rect)
	if top>0.:tops[rect]=top

func clear(p:Vector3, camera:=false) -> bool:
	if maxf(absf(p.x),absf(p.z))>LIMIT:
		return false
	for area in obstacles:
		if camera and p.y>room.position.y+tops.get(area,CEILING)+.15:continue
		if area.has_point(Vector2(p.x,p.z)):
			return false
	return true

func box(x,y,z,w,h,d,col:Color,lit:=false) -> MeshInstance3D:
	return life._box(room,Vector3(w,h,d),Vector3(x,y,z),col,lit)

func prop(key,x,y,z,yaw:=0.0,scale:=1.0,solid:=false) -> float:
	var id:String="Zone_ (1)::Vung1_Item_%03d"%key if key is int else key
	if id.begins_with("Fab/"):
		id="@local/Isometric Interiors::"+id.trim_prefix("Fab/")
	elif id.begins_with("HanX "):
		id="@local/"+id
	var e:=Catalog.get_asset(id)
	if e.is_empty() or not AssetCache.load_now(id):
		return y
	var obj:=AssetCache.instantiate(id)
	if not obj:
		return y
	models+=1
	obj.position=Vector3(x,y,z)
	obj.rotation_degrees.y=yaw
	obj.scale=Vector3.ONE*scale
	room.add_child(obj)
	var dim:=WBUtil.arr_to_vec3(e.size)*scale
	if solid:
		var bounds:=Basis(Vector3.UP,deg_to_rad(yaw))
		var ext:=bounds.x.abs()*dim.x+bounds.z.abs()*dim.z
		block(x,z,ext.x,ext.z,y+dim.y)
	return y+dim.y

func text(value:String,x,y,z,size:float,color:Color,angle:=0.0) -> void:
	var label:=Label3D.new()
	label.text=value
	label.font_size=60
	label.pixel_size=size/60.0
	label.outline_size=0
	label.position=Vector3(x,y,z)
	label.rotation_degrees.y=angle
	label.modulate=color
	room.add_child(label)

func lamp(x,y,z,tint:Color,power:float,radius:float) -> void:
	var l:=OmniLight3D.new()
	l.position=Vector3(x,y,z)
	l.light_color=tint
	l.light_energy=power
	l.omni_range=radius
	l.omni_attenuation=0.68
	room.add_child(l)

func build(target:Node3D,sim,kind:String,title:String,theme:String,plan:=0) -> void:
	room=target
	life=sim
	var clinic:=kind=="Hospital"
	var food:=kind=="Restaurant"
	var home:=kind=="Homes"
	var accent:=Color("94402b") if food else (Color("3a747d") if clinic else (Color("386258") if home else Color("305675")))
	var wall:=Color("dcebf0") if clinic else Color("f7e6c9")
	if food or kind in Street.GOODS:
		accent=Street.palette(theme if food else kind,title)[0]
		wall=accent.lerp(cream,.88)
	base_color=Color("bcd0d5") if clinic else (Color("986041") if food else Color("ce9968"))
	if kind=="Dispensary":
		accent=Color(Street.shop(title)[4])
		wall=Color("e8e3cc")
		base_color=Color(Street.shop(title)[5])
	if food:
		base_color=Color("d4b899") if theme in ["Burgers","Donuts","Ice cream"] else accent.lerp(wood,.66)
	if kind in Venues.SPECIALTIES:
		accent=swatch(kind)
		base_color=[Color("ac805b"),Color("aaa39b"),Color("875b44"),Color("dcc19e")][kind.hash()%4]
		wall=accent.lerp(cream,0.87)
	floor_mesh=box(0,-0.1,0,12,0.2,12,base_color)
	for i in range(-11,12):
		var line:=base_color.darkened(0.19)
		box(i*0.5,0.002,0,0.012,0.004,12,line)
		if clinic:
			box(0,0.002,i*0.5,12,0.004,0.012,line)
		else:
			for j in range(-2,2):
				box(i*0.5+0.25,0.003,j*3+(i%3)*0.65,0.49,0.004,0.012,line)
	box(0,4.1,0,12,0.2,12,wall)
	for side in [-1,1]:
		box(0,2,side*6,12,4,0.18,wall)
		box(0,0.5,side*5.88,12,1,0.1,accent)
		box(0,1.03,side*5.81,12,0.08,0.14,white if clinic else wood)
		box(0,0.1,side*5.8,12,0.2,0.1,ink)
		box(side*5.92,0.55,0,0.2,1.1,12,accent)
		box(side*5.92,3.62,0,0.2,0.76,12,wall)
		for z in [-4.9,0,4.9]:
			box(side*5.92,2.16,z,0.2,2.18,2.04,wall)
		for z in [-2.46,2.46]:
			var x:float=side*5.81
			box(x,1.1,z,0.46,0.12,3.18,cream)
			box(x,3.23,z,0.3,0.14,3.18,ink)
			for offset in [-1.49,0,1.49]:
				box(x,2.17,z+offset,0.13,2.16,0.08,ink)
			box(x,2.74,z,0.13,0.06,3,ink)
			prop(102,x-side*0.05,1.17,z+0.86,0,1.6)
		var vista:=MeshInstance3D.new()
		vista.mesh=preload("res://scenes/coast/Vista.res")
		vista.position=Vector3(side*9.5,-.21,0)
		vista.rotation.y=-side*PI*.5
		room.add_child(vista)
		for z in [-5.45,-0.08,5.45]:
			box(side*5.74,2,z,0.22,4,0.22,accent)
	# Hang the collection on the entrance wall clear of the door and fascia.
	var gallery=load("res://scripts/world/exhibit_props.gd").new()
	gallery.room=room
	for side in [-1,1]:
		var work:int=posmod((title+kind+theme+str(plan)+str(side)).hash(),gallery.ART.size())
		gallery.frame(Vector3(side*3.48,2.86,5.83),PI,work,false)
		for j in 3:
			var z:float=[-4.65,0.,4.65][j]
			gallery.frame(Vector3(side*5.66,2.51,z),-side*PI*.5,(work+3+j)%gallery.ART.size(),false)
			room.get_child(-1).scale=Vector3.ONE*.43
		if not food and kind!="Cinema":
			gallery.frame(Vector3(side*4.58,2.96,-5.66),0.,(work+7)%gallery.ART.size(),false)
			room.get_child(-1).scale=Vector3.ONE*.48
	# Door and transom, visible on the walk back to the entrance.
	Street.part(room,"Portal",Vector3(0,0,5.64),PI)
	Street.part(room,"Door",Vector3(.56,.06,5.62),PI)
	text("EXIT",0,2.72,5.61,0.21,teal,180)
	for z in [-3,2]:
		if home:preload("res://scripts/world/showroom.gd").fitting(room,Vector3(0,4,z),kind,(title+theme+str(plan)).hash(),1.)
		lamp(0,3.45,z,Color("edfaff") if clinic else Color("ffe0b1"),1.22,9)
	match kind:

		"Restaurant": restaurant(title,theme)
		"School": classroom()
		"Hospital": hospital()
		"Homes": apartment(plan)
		_:
			fit_business(kind,title)
	if kind!="Cinema":
		gallery.life=life
		var seed_id:=(title+theme+site_id).hash()
		for i in 4:
			var x:float=[-4.35,4.35,-3.35,3.35][i]
			var z:=4.84 if i<2 else 3.86
			if not gallery.vacant(self,x,z,1.18,1.12):continue
			if (seed_id+i)%3==0:gallery.sculpture(self,x,z,seed_id+i)
			else:
				var item:String=["Fab/Pot_Flower_2","Fab/Lamp_1B","Fab/Drawer_1B","Fab/Chair_1A"][(seed_id+i)%4]
				var top:=prop(item,x,0,z,180.,.72,true)
				if top>0 and item=="Fab/Drawer_1B":prop("Fab/Books_1",x,top,z,0.,.75)

func restaurant(title:String,theme:String) -> void:
	var sushi:=theme=="Sushi"
	var bakery:=theme in ["Bakery","Coffee","Donuts"]
	var dish:String={"Burgers":"Zone_ (32)::Vung32_Item_031","Donuts":"bread_pack::_806_1217","Ice cream":"Zone_ (32)::Vung32_Item_039","Coffee":"bread_pack::_2563_3933","Pizza":"Zone_ (32)::Vung32_Item_007","Noodles":"Zone_ (32)::Vung32_Item_043","Bakery":"bread_pack::_2154_3315"}.get(theme,"Food pack 3::cluster:Material2.022#11")
	var facade:Color={"Burgers":Color("be3327"),"Ice cream":Color("dc7789"),"Coffee":Color("176354"),"Donuts":Color("b64d84"),"Pizza":Color("22604d"),"Noodles":Color("853428")}.get(theme,wood)
	for i in range(-11,12):
		box(i*0.5,3.91,0,0.105,0.17,11.8,wood)
	for i in range(-20,21):
		box(i*0.26,1.95,-5.74,0.19,3.9,0.13,facade if i%2 else facade.lightened(0.21))
	Street.menu(room,Vector3(0,3.02,-5.38),theme,title)
	display_goods(theme,title)
	for side in [-1,1]:
		prop(34,side*5.03,0,-4.9,0,1.32,true)
		Street.print_sign(room,Vector3(side*4.28,2.94,-5.37),Street.artwork(theme,title if side<0 else ""),1.87,1.03)
		prop(62,side*3.57,1.68,-5.41,0,0.74)
		for i in 3:
			var x:float=side*(0.5+i*1.05)
			var y:=prop(11,x,0,-5.13)
			prop([90,140,274][i] if side==1 else [280,273,281][i],x,y,-5.08)
	box(0,0.52,-3.32,8.6,1.04,0.84,ink)
	block(0,-3.32,8.6,1.05,1.13)
	for i in range(-22,23):
		box(i*0.189,0.55,-2.88,0.14,0.88,0.05,wood)
	box(0,1.06,-3.32,8.92,0.14,1.12,Color("d89c62"))
	box(0,0.94,-2.82,8.66,0.036,0.03,Color("ffb74d"),true)
	for x in [-3.7,3.7]:
		prop(269,x,0,-2.25,0,1,true)
		prop(75,x,1.14,-3.16,0,1.7)
	for x in [-2.55,-1.65,-0.75,0.15]:
		var y:=prop(312,x,1.14,-3.16,0,1.55)
		life.decorate(room,dish,Vector3(x,y,-3.15),0.43)
	prop(23,2.42,1.14,-3.24,155,1.35)
	prop(295,1.42,1.14,-3.2,0,1.2)
	var clerk:Node3D=life._person(title.hash()%101,false,{},"chef")
	room.add_child(clerk)
	clerk.position=Vector3(0.83,0,-4.18)
	clerk.rotation.y=PI
	for x in [-2.8,-1.4,1.4,2.8]:
		preload("res://scripts/world/showroom.gd").fitting(room,Vector3(x,4,-3.18),theme,title.hash(),1.)
		lamp(x,2.63,-3.18,Color("ffbd72"),0.82,3.4)
	for x in [-3,3]:
		for z in [-1,2]:
			var top:=prop(190,x,0,z,0,0.84)
			block(x,z,2.94,1.08,top)
			for side in [-1,1]:
				prop(158,x+side*1.3,0,z,-side*90)
				prop(69,x+side*0.68,top,z,0,2.0)
				prop(323,x+side*0.69,top,z+0.26,0,1.18)
				for k in 2:
					box(x+side*0.68,top+0.015,z-0.19-k*0.04,0.25,0.018,0.016,ink)
			prop(102,x,top,z,0,1.18)
			prop(169,x,2.5,z,0,1.22)
			lamp(x,2.36,z,Color("ffca85"),0.96,3.3)
	prop("HanX Shop::Vending_Machine",5.04,0,-2.21,-65,0.94,true)
	prop("HanX Shop::Pastry_Display" if bakery else "HanX Shop::Fridge_Drinks",-5.11,0,-2.13,75,0.92,true)
	if bakery:
		prop("HanX Shop::Bread_Rack",5.24,0,0.25,-90,0.92,true)
	elif theme=="Ice cream":
		prop("HanX Shop::Ice_Cream_Cart",4.97,0,0.3,-90,0.78,true)
	elif theme=="Burgers":
		prop(258,5.11,0,0.33,-90,1.1,true)
	for x in [-3.6,3.6]:
		prop(63,x,0,5.28,180,1.3,true)
		prop(207,x,1.46,5.69,180)
		prop(124,x,0.79,5.28,0,1.7)

func classroom() -> void:
	for x in [-3,0,3]:
		for z in [-3,1.6]:
			preload("res://scripts/world/showroom.gd").fitting(room,Vector3(x,4,z),"School",0,1.)
	box(0,2.18,-5.7,5.6,2.35,0.22,wood)
	box(0,2.18,-5.55,5.4,2.16,0.09,Color("174c42"))
	box(0,1.09,-5.41,5.56,0.08,0.28,wood)
	text("HARBOR   /   MATHS",0,2.86,-5.47,0.26,cream)
	text("3 boats  ×  8 fish  =  24 fish",-0.54,2.25,-5.47,0.22,white)
	text("24  ÷  6 tables  =  ?",-0.79,1.69,-5.47,0.23,Color("ffdf7a"))
	for i in 3:
		box(-1.7+i*0.22,1.16,-5.36,0.16,0.05,0.05,white)
		for j in 4:
			box(1.37+j*0.23,1.66+i*0.245,-5.45,0.16,0.15,0.02,cream if i%2 else brass)
	prop(225,0,3.47,-5.7,0,1.35)
	prop(309,-4.12,1.4,-5.69,0,2.0)
	prop(91,3.99,0,-4.86,-15,1.1,true)
	prop("HanX School::Lockers",5.39,0,0,-90,1.05,true)
	prop("HanX School::Whiteboard_Mobile",-5.37,0,-2.96,90,0.83,true)
	prop("HanX School::Globe",0.99,prop(252,0.99,0,-3.95,0,1.07,true),-3.95,0,1.82)
	prop(34,-5,0,-4.86,0,1.4,true)
	var desk:=prop(190,-1.46,0,-3.76,0,1.1,true)
	prop(220,-1.68,0,-4.78,0,1,true)
	prop(23,-1.15,desk,-3.72,163,1.3)
	prop(179,-2.45,desk,-3.8,0,0.8)
	prop(72,-1.96,desk,-3.75)
	prop("Zone_ (12)::Vung12_Item_322",-0.53,desk,-3.75,25)
	for row in 3:
		var z:float=-1.55+row*1.91
		for x in [-3.92,-1.43,1.43,3.92]:
			var top:=prop(7,x,0,z)
			block(x,z+0.32,1.6,1.49,top)
			prop(220,x,0,z+0.78,180)
			prop(17,x-0.55,top,z-0.12,0,1.1)
			if (row+int(x))%3!=0:
				prop("HanX School::Backpack",x+0.57,0,z+0.63,-15+20*row)
				prop("HanX School::Book_Stack",x+0.54,top,z-0.17,25)
			if (row+int(x))%2==0:
				prop(67,x+0.12,top,z,180,1.1)
			else:
				prop(265,x+0.3,top,z,20*row)
				box(x-0.14,top+0.01,z,0.32,0.016,0.42,white)
	for i in 4:
		prop(129,-4.72+i*0.89,0,5.47,180,1.33,true)
	prop("Zone_ (26)::Vung26_Item_012",3.3,0,5.47,180,1.1,true)
	prop(269,3.3,0,4.5,0,0.82,true)
	prop(223,3.3,1.8,5.7,180)
	prop(119,-3.5,0.01,4.22,0,1.1)
	prop(173,-4.7,2.4,5.4)
	for i in 3:
		prop(336,2.7+i*0.16,1.44,5.45,180)

func hospital() -> void:
	for x in [-3,0,3]:
		for z in [-3,1,4.5]:
			preload("res://scripts/world/showroom.gd").fitting(room,Vector3(x,4,z),"Hospital",0,1.)
	box(0,2.68,-5.66,7.46,1.25,0.19,teal)
	box(-2.87,2.66,-5.53,0.7,0.19,0.05,white)
	box(-2.87,2.66,-5.53,0.19,0.7,0.05,white)
	text("HARBOR   CLINIC",0.45,2.75,-5.53,0.4,white)
	text("RECEPTION     /     01",0.45,2.32,-5.53,0.17,cream)
	box(0,0.55,-3.44,5.45,1.1,0.86,teal)
	box(0,1.14,-3.44,5.63,0.1,1,white)
	block(0,-3.44,5.6,1)
	for i in 3:
		box(0,0.24+i*0.11,-2.99,5.45,0.035,0.04,white)
	prop(48,-1.49,1.2,-3.41,175,1.35)
	prop(29,1.94,1.2,-3.36)
	prop(138,0.6,1.2,-3.33,0,1.4)
	prop(72,-0.61,1.2,-3.43)
	prop("Zone_ (18)::Vung18_Item_157",0.05,0,-4.39,0,0.96,true)
	prop("Zone_ (18)::Vung18_Item_158",2.3,0,-2.27,-28,1,true)
	prop("Zone_ (10)::Vung10_Item_159",-3.8,0,-3.86,32,1,true)
	prop(225,4.65,2.48,-5.62,0,1.8)
	prop("HanX Shop::Vending_Machine",-5.16,0,3.27,90,1.05,true)
	prop("Fab/Pot_Flower_1",5.1,0,3.31,0,1.15,true)
	for side in [-1,1]:
		prop(11,side*4.65,0,-5.32,0,1.2,true)
		prop(102,side*4.65,1.08,-5.31,0,2.4)
		var x:float=side*3.6
		var signum:float=-side
		box(x,0.02,0.32,3.9,0.024,3.09,Color("a6ccd2"))
		# Wheeled exam trolley, rails, pillow and IV stand.
		box(x,0.31,0.35,1.45,0.5,0.68,teal)
		box(x,0.58,0.35,2.1,0.12,0.91,white)
		prop("Zone_ (17)::Vung17_Item_150",x,0.42,0.35,side*90)
		box(x,0.86,0.35,2.05,0.17,0.83,Color("639aab"))
		for rail in [-1,1]:
			box(x,0.81,0.35+rail*0.42,1.04,0.26,0.06,white)
		box(x+side*0.73,1.01,0.35,0.43,0.12,0.65,white)
		block(x,0.35,2.16,0.95)
		var pole:float=x+side*1.4
		box(pole,1.12,1.18,0.043,2.2,0.043,ink)
		box(pole,2.2,1.18,0.49,0.04,0.04,ink)
		box(pole+signum*0.19,1.96,1.18,0.21,0.38,0.09,Color("9edce1"))
		box(pole,0.08,1.18,0.52,0.11,0.45,teal)
		block(pole,1.18,0.4,0.4)
		var top:=prop(88,x+side*0.45,0,-0.78,0,1.1,true)
		prop(48,x+side*0.45,top,-0.78,0,1.5)
		text("72   ♥",x+side*0.45,top+0.38,-0.65,0.12,Color("4affaa"))
		box(x,3.32,1.86,3.7,0.06,0.06,ink)
		for j in 10:
			box(x+side*(0.71+0.097*j),1.92,1.86+0.05*(j%2),0.12,2.73,0.1,Color("64a6b2") if j%2 else Color("7bc3c4"))
		block(x+side*1.13,1.86,1.08,0.13)
		for j in 3:
			prop(220,side*(2.23+0.84*j),0,5.07,180,1,true)
		prop(34,side*4.97,0,4.9,0,1.3,true)
		prop(309,side*3.12,1.52,5.69,180,1.85)
		var low:=prop(84,side*3.17,0,3.64,0,1.15,true)
		prop(265,side*3.17,low,3.64,27)
	box(0,0.02,0.62,0.1,0.015,6.4,teal)

func apartment(plan:int) -> void:
	match plan:
		1:
			prop(82,3.5,0,-4.34,0,1.12,true)
			prop(191,3.5,0.01,-2.6)
		2:
			prop(58,2.99,0,-4.36,0,1.08,true)
			prop(189,4.42,0,-4.22,90,1,true)
		3:prop(117,3.56,0,-4.25,0,1.2,true)
		_:prop(5,3.58,0,-4.28,0,1.18,true)
	for x in [2.08,5.06]:
		var y:=prop(121,x,0,-5.27,0,1,true)
		prop("Fab/Lamp_night_1B",x,y,-5.26,0,0.72)
		lamp(x,1.21,-5.18,Color("ffbf78"),0.72,3.2)
	prop(223,3.55,1.75,-5.71,0,1.45)
	if plan!=1:prop(85,3.5,0.01,-2.24,0,1.23)
	prop(56,5.3,0,-0.1,-90,1,true)
	prop(34,4.98,0,1.27,0,1.45,true)
	for i in 3:
		prop(129,1.56+i*0.79,0,-1.55,0,1.21,true)
	prop(75,1.58,2.19,-1.55,0,1.5)
	prop("Fab/Pot_Flower_2",1.06,0,-1.46,0,0.86,true)
	prop(12,-5.06,0,-5.28,0,1.1,true)
	for i in 4:
		var x:float=-4.01+i*0.98
		var top:=prop(11,x,0,-5.32,0,1,true)
		prop([90,140,320,281][i],x,top,-5.31)
		prop(62,x,1.62,-5.53,0,1.16)
	prop(135,-0.22,0,-5.32,0,1,true)
	prop(272,-0.22,0.92,-5.32)
	preload("res://scripts/world/showroom.gd").fitting(room,Vector3(-2.5,4,-3.08),"Homes",plan,1.18)
	var table:=prop(218,-2.55,0,-3.18,0,1.16,true)
	for side in [-1,1]:
		prop(44,-2.55+side*1.02,0,-3.18,-side*90,1,true)
		prop(324,-2.55+side*0.39,table,-3.2)
	prop("bread_pack::_114_187",-2.55,table,-3.15,0,0.5)
	prop(207,-5.73,1.52,-0.04,90)
	animal_rug(Vector3(-2.88,.044,1.77),1.48)
	var cat:Node3D=load("res://scenes/fauna/"+("Tabby" if plan%2 else "Cat")+".scn").instantiate()
	room.add_child(cat)
	cat.position=Vector3(-1.79,.06,2.34)
	cat.rotation.y=.72
	cat.find_child("AnimationPlayer",true,false).play("Look")
	prop(["Fab/Couch_3B",1,187,115][plan],-2.86,0,0.16,0,1,true)
	prop("Fab/Lamp_1A",-4.76,0,0.05,0,0.97,true)
	prop(213,-4.59,0,2.54,125,1,true)
	var coffee:=prop(339,-2.74,0,1.98,0,1.25,true)
	prop(265,-2.96,coffee,1.93,25)
	prop("Fab/Cup_1",-2.43,coffee,2.02,0,0.76)
	var stand:=prop(156,-2.94,0,5.28,180,1.34,true)
	preload("res://scripts/world/screen.gd").new().mount(room,Vector3(-2.94,stand+.58,5.27),PI,1.)
	prop(27,-4.87,prop(121,-4.87,0,5.13,180,1,true),5.13,180)
	if plan!=0:
		match plan:
			1:
				prop(24,3.32,0,3.12,90,1,true)
				prop(122,4.95,0,4.37,180,1,true)
			2:
				prop(119,3.1,0.01,3.35)
				prop(213,4.32,0,4.43,205,1,true)
				prop(47,5.1,0,3.28,0,1,true)
				prop(3,2.27,0,5.28,180,1,true)
			3:
				prop(91,3.6,0,4.38,200,1.34,true)
				prop(269,3.42,0,3.38,0,1,true)
				stand_goods(2,4.3,[127,17,75])
		return
	var desk:=prop(41,3.36,0,5.16,180,1.18,true)
	prop("Fab/Computer_2",3.38,desk,5.32,180,1.1)
	prop("Fab/Computer_4B",3.38,desk,4.92,180)
	prop("Fab/Computer_5A",2.88,desk,4.92)
	prop(193,3.38,0,4.16,160,1,true)
	prop(91,4.92,0,4.13,210,1,true)
	prop(309,3.36,1.79,5.67,180,1.55)
	prop(169,-2.79,2.49,1.8,0,1.28)
	lamp(-3,2.26,1.8,Color("ffd292"),1.02,4.8)


const Venues=preload("res://scripts/world/venues.gd")
const SHOP="HanX Shop::"
const SITE="HanX Construction::"
const AUTO="HanX GasStation::"

func display_goods(kind:String,title:String) -> void:
	if kind in Street.FOOD or kind in Street.GOODS:
		Street.board(room,Vector3(-2.45,0,3.75),life.trade,site_id,kind,title)
		block(-2.45,3.75,1.5,.85)
	elif kind in Street.DIRECTORY:
		text(Street.DIRECTORY[kind],0,2.04,-5.34,.18,ink)

func fit_business(kind:String,title:String) -> void:
	if kind=="Dispensary":
		dispensary(title)
		return
	var factory:=kind in ["Warehouse","Farm","Fishery","Workshop","Power","Water","Waste","Fire station"]
	var brand:Color=Color("31445c") if factory else (Color("805435") if kind in ["Bank","Office","Hotel"] else teal)
	if kind in ["Florist","Boutique","Arcade","Pet shop"]:brand=Color("923c65")
	if kind in Venues.SPECIALTIES:brand=swatch(kind)
	if kind in Street.GOODS:Street.menu(room,Vector3(0,3.06,-5.24),kind,title)
	elif kind!="Cinema":Street.fascia(room,Vector3(0,2.95,-5.58),6.85,kind,title)
	display_goods(kind,title)
	for x in [-3,0,3]:
		for z in [-2.9,2.1]:
			if kind=="Cinema" and x==0:continue
			preload("res://scripts/world/showroom.gd").fitting(room,Vector3(x,4,z),"Warehouse" if factory else kind,title.hash(),.86)
	if factory:
		workfloor(kind)
	elif kind in Venues.SPECIALTIES:
		specialty(kind)
	elif kind in Venues.RETAIL:
		retail(kind)
	elif kind=="Office":
		office()
	elif kind in ["Cinema","Arcade","Gym"]:
		leisure(kind)
	else:
		lobby(kind)
	for s in [-1,1]:
		if factory:
			prop(AUTO+"Fire_Extinguisher",s*5.16,0,5.18,180,0.75,true)
		else:
			prop("Fab/Pot_Flower_1",s*5.14,0,5.14,180,0.95,true)

func retail(kind:String) -> void:
	prop(SHOP+"Checkout_Counter",-1.57,0,-3.62,0,0.95,true)
	prop(SHOP+"Shopping_Basket",-3.08,0,-3.23,0,1.2,true)
	var staff:Node3D=life._person(kind.hash()%80)
	room.add_child(staff)
	staff.position=Vector3(-1.45,0,-4.62)
	staff.rotation.y=PI
	match kind:
		"Market","Fuel":
			for x in [1.35,3.43]:
				prop(SHOP+"Shelf_Wall",x,0,-5.37,0,1,true)
			prop(SHOP+"Fridge_Drinks",-4.45,0,-4.92,20,1,true)
			for s in [-1,1]:
				prop(SHOP+"Shelf_Gondola",s*3,0,-1.86,90,1,true)
				prop(SHOP+"Shopping_Cart",s*3.5,0,3.84,-s*24,1,true)
				for j in 2:
					var x:float=s*3
					var z:float=0.36+j*1.5
					var y:=prop(SHOP+"Display_Table",x,0,z,0,1,true)
					for k in 2:
						var fruit:String=["Apples","Oranges","Bananas","Cabbages","Tomatoes"][(k+j*2+(2 if s>0 else 0))%5]
						prop(SHOP+"Crate_"+fruit,x-0.33+0.66*k,y,z)
			prop(SHOP+"Freezer_Chest",5.07,0,0,-90,1,true)
			prop(SHOP+"ATM" if kind=="Fuel" else SHOP+"Bread_Rack",-5.13,0,0,90,1,true)
		"Boutique":
			for x in [1.64,3.24,4.84]:
				prop("Fab/Cupboard_2_3",x,0,-5.35,0,1.2,true)
			for s in [-1,1]:
				prop(SHOP+"Mannequin",s*2.55,0,-1.22,-s*24,1,true)
				prop(137,s*4.78,0,-1.93,-s*48,1,true)
				prop(SHOP+"Dress_Form",s*2.55,0,2.61,-s*25,1,true)
				prop(119,s*2.55,0.012,0.63,0,1.28)
				for z in [-0.1,1.68,3.46]:
					prop(SHOP+"Clothing_Rack",s*4.65,0,z,90,1,true)
		"Florist":
			prop(SHOP+"Stall_Flower",2.6,0,-4.09,0,1,true)
			for s in [-1,1]:
				for i in 3:
					var z:float=-1.41+i*2.1
					var top:=prop(218,s*2.67,0,z,0,1.39,true)
					for k in 3:
						prop(SHOP+"Flower_Bucket",s*2.67+(k-1)*0.5,top,z,35*k,0.96+0.13*k)
					prop("Fab/Pot_Flower_"+str(1+i%2),s*4.9,0,z,30*i,1.22,true)
		"Electronics":
			for x in [1.65,3.84]:
				prop(15,x,1.13,-5.53,0,1.3)
				prop(156,x,0,-5.34,0,1,true)
			for s in [-1,1]:
				for i in 3:
					var z:float=-1.65+2.04*i
					var y:=prop(190,s*3.21,0,z,0,1,true)
					for k in 3:
						var model:int=[[22,48,19],[23,67,100],[145,232,245]][i][k]
						prop(model,s*3.21+0.76*(k-1),y,z,0,0.53 if model==19 else 0.94)
				prop(211,s*5.04,0,1.11,-s*90,1,true)
		"Laundry":
			for i in 4:
				prop(161,0.79+i*1.16,0,-5.11,0,1.44,true)
			for s in [-1,1]:
				for i in 5:
					prop(161,s*5.06,0,-2.35+i*1.25,-s*90,1.39,true)
				var y:=prop(190,s*2.48,0,0.12,90,1.04,true)
				prop(337,s*2.48,y,0.65,0,1.12)
				prop(138,s*2.48,y,-0.52,0,1.5)
				prop("Fab/Bench",s*2.73,0,3.63,180,0.84,true)
		"Pet shop":
			prop(SHOP+"Shelf_Wall",2.72,0,-5.31,0,1,true)
			for s in [-1,1]:
				for i in 3:
					var z:float=-1.65+2.23*i
					prop(202,s*3.56,0,z,-s*56,0.95,true)
					life.decorate(room,"list1_detailed::Prop_006",Vector3(s*2.46,0.04,z),0.64)
					prop(119,s*3.48,0.01,z,0,1.26)
		"Pharmacy":
			prop(SHOP+"Fridge_Drinks",3.89,0,-5.21,0,1,true)
			prop("Zone_ (18)::Vung18_Item_157",1.43,0,-4.11,0,1,true)
			for s in [-1,1]:
				for i in 2:
					var z:float=-1.4+i*3
					var y:=prop("Fab/Cupboard_1_1",s*2.84,0,z,90,1.3,true)
					for j in 4:
						prop(138 if j%2 else 29,s*2.84,y,z+j*0.35-0.54,0,1)
					prop(SHOP+"Shelf_Wall",s*5.16,0,z,-90*s,1,true)

func animal_rug(pos:Vector3,factor:float):
	var id:=posmod(site_id.hash(),4)
	var rug:=Street.part(room,["BearRug","CowRug","DeerRug3","FoxRug"][id],pos,PI*.5 if id%2 else 0.)
	rug.scale=Vector3.ONE*factor
	rug.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	models+=1

func office() -> void:
	animal_rug(Vector3(0,.038,1.68),1.29)
	for s in [-1,1]:
		prop(63,s*1.25,0,-5.33,0,1.18,true)
		prop(309,s*4.58,1.53,-5.61,0,1.72)
		for i in 3:
			var z:float=i*2.67-3.04
			var x:float=2.92*s
			var top:=prop("Fab/Desk_1" if i%2 else "Fab/Desk_2",x,0,z,0,1.06,true)
			prop(193,x,0,z-0.98,0,1,true)
			prop("Fab/Computer_1",x,top,z+0.18,180)
			prop("Fab/Computer_4B",x,top,z-0.19,180)
			prop(17,x-0.61,top,z)
			prop(324,x+0.6,top,z)
			prop(160,x+s*1.31,0,z,180,1,true)
			prop(72,x+s*1.31,0.93,z)
		prop(129,s*4.2,0,5.34,180,1.2,true)
		prop(34,s*4.71,0,-4.67,0,1.33,true)
	prop("HanX School::Whiteboard_Mobile",0,0,-4.16,0,1,true)

func lobby(kind:String) -> void:
	box(0,0.57,-3.48,6,1.14,0.87,wood)
	box(0,1.16,-3.48,6.23,0.12,1.02,cream)
	block(0,-3.48,6.2,1)
	for x in [-1.94,0,1.94]:
		prop(48,x,1.22,-3.42,180)
		prop(220,x,0,-4.64,0,1,true)
		prop(336,x+0.54,1.22,-3.47)
	for s in [-1,1]:
		prop(309,s*4.65,1.42,-5.63,0,1.68)
		prop("Fab/Bench",s*3.07,0,2.8,180,1.07,true)
		prop(34,s*4.91,0,-4.75,0,1.29,true)
		match kind:
			"Hotel":
				prop("Fab/Couch_1A",s*4.56,0,-0.56,-90*s,1,true)
				prop(85,s*3.15,0.02,-0.61,90,1.23)
				prop(84,s*2.49,0,-0.52,90,1,true)
				prop("Fab/Lamp_1B",s*4.75,0,1.27,0,0.97,true)
			"Bank":
				for j in 3:
					prop(SHOP+"ATM",s*4.91,0,-1.93+j*1.43,-s*90,1.2,true)
					box(s*1.6,0.55,j*1.14-1.53,0.06,1.1,0.06,brass)
				box(s*1.6,0.94,-0.39,0.042,0.08,2.3,Color("b64b45"))
			_:
				prop(SHOP+"Vending_Machine",s*5.06,0,-0.24,-90*s,1,true)
				prop(330,s*3.16,0,0.01,180,1,true)
				prop(225,s*4.83,2.74,-5.66,0,1.5)

func leisure(kind:String) -> void:
	if kind=="Arcade" and life.w.city.has("story") and life.w.city.get("story_enabled",true):
		preload("res://scripts/arcade/floor.gd").build(self)
		return
	for s in [-1,1]:
		for j in 3:
			var z:float=-2.85+j*2.81
			if kind=="Arcade":
				prop([211,230,101][j],s*4.43,0,z,-90*s,1.09,true)
				prop(122 if j!=1 else 49,s*2.23,0,z,180,0.8,true)
				lamp(s*3,2.3,z,Color("ff4dba") if s>0 else Color("578dff"),1.52,3.46)
			elif kind=="Gym":
				prop(282,s*3.65,0,z,90,1,true)
				prop(139,s*1.87,0.01,z)
			else:
				prop("Fab/Couch_3B",s*2.81,0,z+0.92,180,1,true)
	if kind=="Cinema":
		preload("res://scripts/world/screen.gd").new().mount(room,Vector3(0,2.15,-5.35),0.,2.92)
	if kind=="Arcade":prop(258,0,0,-4.76,0,1.18,true)


func workfloor(kind:String) -> void:
	floor_mesh.material_override.albedo_color=Color("747c7e")
	for s in [-1,1]:
		box(s*1.48,0.013,0,0.08,0.015,11.5,Color("ffd142"))
		for j in 6:
			box(s*1.79,0.02,-4.12+1.66*j,0.35,0.016,0.12,white)
		match kind:
			"Warehouse":
				for j in 3:
					var z:float=-3.81+2.55*j
					prop(SITE+"Pallet_Empty",s*4.44,0,z,90,1.4,true)
					for i in 3:prop(SHOP+"Cardboard_Boxes",s*4.44,0.21+i*0.66,z,i*90,1.1)
					prop(SHOP+"Crate_Stack",s*2.65,0,z,90,1,true)
				if s>0:prop(SITE+"Forklift",3.37,0,2.95,-24,0.79,true)
				else:prop(SITE+"Pallet_Bricks",-3.51,0,3.27,0,1.18,true)
			"Farm","Fishery":
				var farm:=kind=="Farm"
				if s<0:
					var activity=preload("res://scripts/world/harvest.gd").new()
					activity.name="Harvest"
					room.add_child(activity)
					activity.setup(self,farm)
				prop(SHOP+"Stall_Vegetable" if farm else SHOP+"Freezer_Chest",s*3.34,0,-4,0,1,true)
				for j in 3:
					var z:float=-1.52+j*2.1
					if farm and s<0:continue
					var y:=prop(190,s*3.41,0,z,0,1.18,true)
					for i in 3:
						var x:float=s*3.41+0.8*(i-1)
						if farm:
							prop(SHOP+["Crate_Apples","Crate_Cabbages","Crate_Tomatoes","Crate_Oranges"][(j+i)%4],x,y,z,0,1.14)
						else:
							fern_model(["AnglerPerch","AnglerTrout","AnglerKoi"][(j+i)%3],Vector3(x,y+.17,z),.57)
				prop(SITE+"Wheelbarrow" if farm else AUTO+"Ice_Chest",s*3.8,0,4.36,90,0.9,true)
			"Workshop","Fire station":
				prop(AUTO+"Workbench",s*3.52,0,-4.81,0,1,true)
				prop(AUTO+"Tire_Rack",s*5.13,0,-2.3,-90*s,1,true)
				prop(AUTO+"Tool_Chest",s*4.88,0,0,-90*s,1.2,true)
				prop(AUTO+"Floor_Jack",s*3,0,-2.53,0,1,true)
				if kind=="Fire station" and s<0:
					prop("HanX Traffic::Truck_Fire",-3.44,0,1.37,0,0.67,true)
				else:
					prop(AUTO+"Car_Coupe",s*3.27,0,1.43,0,0.87,true)
				prop(SITE+"Tool_Box",s*3.72,0,4.31,0,1,true)
			_:
				prop(SITE+"Sign_Safety_Board",s*4.37,0,-4.95,0,0.94,true)
				for j in 3:
					var z:float=-2.53+j*2.55
					var unit:String={"Water":"IBC_Tank","Power":"Generator","Waste":"Big_Bag"}[kind]
					prop(SITE+unit,s*3.88,0,z,90,1.34,true)
					prop(SITE+("Cable_Reel" if kind=="Power" else "Barrel"),s*2.29,0,z,0,0.81,true)
				prop(SITE+"Barrier_Plastic_Red",s*3.46,0,4.4,0,1,true)
	if kind in ["Power","Waste","Water"]:
		var y:=prop(41,0,0,-4.82,0,1.27,true)
		prop(22,0,y,-4.71,0,1.36)
		prop(SITE+"Hard_Hat",0.77,y,-4.73)


func swatch(kind:String) -> Color:
	return Color(["325977","1d6055","883759","593e76","a54e2a","2f4747"][kind.hash()%6])

func stand_goods(x:float,z:float,items:Array,width:=2.05) -> void:
	box(x,0.39,z,width-0.15,0.78,0.78,wood)
	box(x,0.8,z,width,0.09,0.95,cream)
	box(x,0.63,z+0.4,width-0.28,0.04,0.03,brass)
	block(x,z,width,0.95,.845)
	for i in items.size():
		var px:=x+width*((i+0.5)/items.size()-0.5)
		prop(items[i],px,0.85,z,0,1.12)

func specialty(kind:String) -> void:
	var tone:=swatch(kind)
	if Venues.SERVICES.has(kind):
		stand_goods(0,-3.57,[75,23,179],2.53)
		prop(225,0,1.55,-5.69)
	else:
		prop(SHOP+"Checkout_Counter",0,0,-3.57,0,1,true)
	var clerk:Node3D=life._person(90+Venues.SPECIALTIES.find(kind))
	room.add_child(clerk)
	clerk.position=Vector3(0,0,-4.6)
	clerk.rotation.y=PI
	block(0,-4.6,0.52,0.52)
	for side in [-1,1]:
		var x:float=side*3.24
		var mirror:float=-side*90
		var left:bool=side<0
		box(x,1.42,-5.72,3.43,2.74,0.11,tone)
		box(x,2.04,-5.62,3.42,0.05,0.08,brass)
		lamp(x,2.93,-1.65,tone.lerp(white,0.74),1.2,5.2)
		match kind:
			"Bookshop":
				for i in 4:
					prop(129,x+(i-1.5)*0.79,0,-5.18,0,1.22,true)
				for i in 3:prop(152,side*4.98,0,-2.7+i*0.76,mirror,1.23,true)
				stand_goods(x,-0.35,[265,"Fab/Books_1","Fab/Books_3",265],2.52)
				prop("Fab/Carpet_2B",x,0.01,2.45)
				prop(213,x,0.06,2.45,mirror+side*32,1,true)
				prop(20,x+side,0,2.96,0,1,true)
			"Record shop":
				prop(258,x,0,-4.78,0,1.2,true)
				for i in 3:
					var z:float=-2.44+i*2.3
					stand_goods(x,z,[[27,104],[177,185],[150,171,27]][i])
					for j in 3:
						box(x+j*0.48-0.48,1.46,z-0.44,0.43,0.45,0.05,swatch(str(j+i)))
						text(["LP","45","EP"][j],x+j*0.48-0.48,1.46,z-0.4,0.12,white)
			"Photo studio":
				box(x,1.44,-4.9,3.57,2.88,0.09,Color("93c3ca") if left else Color("edb699"))
				box(x,0.02,-3.46,3.57,0.04,3,white)
				prop(269,x,0.05,-3.3,0,1,true)
				prop(234,x+side,0,-1.32,160,1.2,true)
				prop(250,x-side,0,-1.45,200,1.2,true)
				stand_goods(x,1,[178,186,71])
				prop(251,x,1.28,5.68,180,1.7)
			"Art gallery":
				prop(207 if left else 223,x,1.04,-5.6,0,1.7)
				for i in 3:
					var z:float=-3.32+i*3.23
					prop(91 if i!=1 else 61,x,0,z,-side*32,1.35,true)
					box(x,0.18,z+0.82,0.6,0.36,0.14,ink)
					text("Nº "+str(i+1+(3 if left else 0)),x,0.21,z+0.9,0.12,cream)
				prop(132,x,0,4.67,180,1,true)
			"Kitchenware","Coffee gear":
				var pots:bool=kind=="Kitchenware"
				for i in 3:
					var px:float=x+i-1
					var top:=prop(11,px,0,-5.05,0,1,true)
					prop(([272,290,274] if pots else [90,281,295])[i],px,top,-5)
					prop(62,px,1.36,-5.29)
				var items:Array=[[275,270,287],[320,328,285],[312,273,291]] if pots else [[279,280,281],[318,321,323,324],[90,296,319]]
				for i in 3:stand_goods(x,-2.69+i*2.78,items[(i+int(left))%3],2.65)
			"Furniture","Vintage":
				var antique:=kind=="Vintage"
				prop(163 if left else 207,x,1.24,-5.61,0,1.39)
				prop(115 if antique else 1,x,0,-4.68,0,1,true)
				prop(157 if antique else 85,x,0.01,-2.46,0,1.46)
				var top:=prop(339,x,0.06,-2.5,0,1,true)
				prop(27 if antique else 75,x,top,-2.5)
				prop(47,x+side*1.68,0,-4.27,0,1,true)
				prop(253,x+side,0,-1.07,mirror+side*125,1,true)
				stand_goods(x,1.49,[185,178,265] if antique else [244,255,102])
				prop(258 if antique else 2,x,0,4.8,180,1,true)
			"Game store","Computer repair":
				var games:=kind=="Game store"
				prop(230 if games else 188,x,0,-4.83,0,1.15,true)
				for i in 2:
					var z:float=-2.28+i*3.12
					var top:=prop(41,x,0,z,0,1.23,true)
					prop(22,x,top,z-0.18)
					prop(245 if games else 196,x,top,z+0.27)
					prop(193 if games else 220,x,0,z+0.89,180,1,true)
					prop(104 if games else 99,x+side*1.36,0,z,0,1,true)
				stand_goods(x,3.77,([233,248,241] if left else [232,105,246]) if games else [67,212,171])
			"Garden centre":
				for i in 4:
					prop([34,35,50,124][i],side*4.7,0,-4.5+i*2.65,0,1.55,true)
					stand_goods(side*2.45,-4.45+i*2.7,[[75,76,102],[111,123,144],[112,103,75],[123,102,111]][i])
				prop(263,x,0,4.83,0,1,true)
			"Salon":
				for i in 2:
					var z:float=-4.94+i*4.15
					box(x,1.14,z-0.31,2.96,2.28,0.12,wood)
					prop(92,x,1.04,z-0.2,0,1.3)
					stand_goods(x,z+0.23,[138,29,17])
					prop(220,x,0,z+1.38,180,1.08,true)
				prop(187,x,0,4.54,180,1,true)
			"Appliances":
				for i in 3:
					prop([89,12,60][i],x+(i-1)*1.04,0,-5,0,1,true)
					prop([59,135,161][i],x+(i-1)*1.04,0,-2.49,0,1,true)
				stand_goods(x,0.54,[140,206,120],2.84)
				prop(28,x,0,3.29,0,1.6,true)
			"Radio studio","Design studio":
				var radio:=kind=="Radio studio"
				if radio:
					for i in 15:box(x+(i-7)*0.19,1.13,-5.53,0.15,1.76,0.12,ink if i%2 else wood)
					box(x,1.7,-5.41,1.62,0.44,0.08,Color("c62e39"),true)
					text("ON AIR",x,1.7,-5.35,0.24,white)
				else:
					prop(309,x,1.13,-5.55,0,1.6)
					prop(91,x+side*1.24,0,2.6,mirror,1.23,true)
				for i in 2:
					var z:float=-3.64+i*3.35
					stand_goods(x,z,[171,204,23] if radio else [127,100,179],2.6)
					prop(220,x,0,z+0.93,180,1,true)
				prop(104 if radio else 14,x,0,3.46,0,1.3,true)
			"Sleep shop","Baby shop":
				var baby:=kind=="Baby shop"
				prop(225,x,1.49,-5.53,0,1.4)
				for i in 3:
					var z:float=-4.12+i*3.24
					prop(([189,216,189] if baby else [5,58,151])[i],x,0,z,0,1,true)
					var px:float=x+side*1.65
					var y:=prop(121,px,0,z-0.48,0,1,true)
					prop(244,px,y,z-0.48)
				prop(8,x,0,4.28,0,1,true)
			"Home cinema":
				prop(15,x,1.03,-5.54,0,1.55)
				stand_goods(x,-5,[70,210],2.68)
				for j in [-1,1]:prop(104,x+j*1.44,0,-4.31,0,1.4,true)
				prop(106,x,0.01,-2.73,0,1.55)
				prop(1,x,0,-1.22,180,1,true)
				prop(300,x,0,1.56,180,1,true)
				stand_goods(x,3.84,[105,231,245])
			"Spa":
				prop(4 if left else 40,x,0,-3.91,0,1,true)
				prop(209,x,1.38,-5.52)
				prop(119,x,0.01,-1.52)
				prop(300,x,0,0.48,0,1,true)
				prop(35,x+side*1.31,0,-0.55,0,1.56,true)
				stand_goods(x,3.07,[75,138,29])
			"Trophies":
				prop(163,x,1.06,-5.5)
				for i in 4:
					stand_goods(x,-4+i*2.46,[[173,181,197],[174,182,198],[175,176,183],[184,199,181]][i])
			"Yoga","Sporting goods":
				var studio:=kind=="Yoga"
				prop(137,x,0,-5,0,1.24,true)
				prop(35,x+side*1.4,0,-4.74,0,1.6,true)
				for i in 2:
					for j in 2:
						prop(139 if studio else 282,x+(i-0.5)*1.69,0,-2.51+j*3.46,0,1,not studio)
				if studio:prop(132,x,0,4.37,0,1,true)
				else:stand_goods(x,4,[181,175,173])
			"Lighting":
				for i in 4:
					var z:float=-4.64+i*2.6
					prop([20,47,97,195][i],x+side,0,z,0,1.15,true)
					prop(244,x,prop(131,x,0,z,0,1,true),z)
					lamp(x,1.26,z,Color("ffac65") if left else Color("9ed9ff"),0.86,2.62)

			"Lounge":
				prop(258 if left else 177,x,0,-4.68,0,1.2,true)
				prop(115,side*4.93,0,-1.76,mirror,1,true)
				var y:=prop(339,x,0,-1.76,0,1,true)
				prop(297,x,y,-1.57)
				prop(308,x,y,-1.98)
				prop(24,x,0,2.36,0,1,true)
				prop(133,x,0,4.56,180,1,true)

func fern_model(key:String,pos:Vector3,yaw:=0.) -> MeshInstance3D:
	models+=1
	return Street.part(room,key,pos,yaw)

func fern_case(x:float,z:float,angle:float,stock:int):
	var counter:=fern_model("FernCase",Vector3(x,0,z),angle)
	block(x,z,2.43 if angle==0 else 1.,1. if angle==0 else 2.43)
	for j in 8:
		var offset:=Vector3((j-3.5)*.249,.706,.18)
		var key:String=["FernPouch","FernOil","FernTins","FernJar"][j/2]+str(stock)
		fern_model(key,counter.position+counter.basis*offset,angle)
	if angle!=0.:
		for k in 3:
			var item:String=["FernGrinder","FernFlowerTray","FernTrophy"][k]
			fern_model(item,counter.position+counter.basis*Vector3((k-1)*.69,1.13,0),angle)
	lamp(x,1.42,z,Color("ffe6b4"),.48,2.5)

func dispensary(title:String):
	var brand:String=Street.shop(title)[0]
	var pine:=Color(Street.shop(title)[4])
	var gold:=Color("d9b265")
	box(0,2,-5.73,11.38,4.,.18,pine)
	for x in [-5.42,-3.29,3.29,5.42]:
		box(x,2,-5.61,.067,3.97,.07,gold)
	Street.fern_sign(room,Vector3(0,3.03,-5.39),5.35,brand+"Wordmark")
	Street.fern_sign(room,Vector3(0,1.69,-5.4),4.05,brand+"Menu")
	for side in [-1,1]:
		var sx:float=side*4.36
		fern_model("FernShelf",Vector3(sx,0,-5.38))
		block(sx,-5.19,2.3,.6)
		for tier in 5:
			for j in 7:
				var item:String=["FernOil","FernTins","FernBox","FernPouch","FernJar"][tier]
				if tier!=2:item+=str(posmod(j/3+side,3))
				fern_model(item,Vector3(sx+(j-3)*.277,.165+.45*tier,-5.13))
		fern_case(side*2.35,-2.79,0.,0 if side<0 else 1)
		fern_case(side*3.72,.31,-side*PI*.5,2 if side>0 else 0)
		for z in [-2.88,2.29,4.92]:
			var plant:String="FernSativa" if z<0 else ("FernAmethyst" if z<4 else "FernCitrus")
			fern_model(plant,Vector3(side*5.12,0,z),-side*PI*.36)
			block(side*5.12,z,.86,.86)
		prop("Fab/Couch_1A",side*3.9,0,3.67,-side*90.,.78,true)
		prop("Fab/Lamp_1B",side*4.1,0,5.,0.,.86,true)
		for z in [-3.,.32,3.74]:
			preload("res://scripts/world/showroom.gd").fitting(room,Vector3(side*2.52,3.99,z),"Restaurant",0,.79)
			lamp(side*2.52,2.91,z,Color("ffe5bd"),.86,4.)
	fern_case(0.,-2.79,0.,2)
	fern_model("FernScale",Vector3(-.52,1.13,-2.7))
	prop(23,.6,1.13,-2.75,155.,1.05)
	Street.fern_sign(room,Vector3(0,.35,-2.28),1.92,brand+"Menu")
	var seller=life._person(122)
	room.add_child(seller)
	seller.position=Vector3(.48,0,-3.94)
	seller.rotation.y=PI
	block(.48,-3.94,.53,.53)
	Street.board(room,Vector3(-1.83,0,2.72),life.trade,site_id,"Dispensary",title)
	block(-1.83,2.72,1.5,.8)
	prop("Fab/Carpet_2B",0,.01,.05,0.,1.28)

