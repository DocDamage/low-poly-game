extends Node3D
const Sites=preload("res://scripts/quad/sites.gd")
var loaded={}
var midway
var phone
var game
var prompt
var source

func person(id,outfit):
	var body=phone.main.life._person(id,false,outfit)
	game.add_child(body)
	return body

func part(parent,key,at=Vector3.ZERO):
	var m=MeshInstance3D.new()
	m.mesh=load("res://scripts/quad/outing.gd").model(key)
	parent.add_child(m)
	m.position=at

func mount(id):
	var root=Node3D.new()
	root.name=id
	add_child(root)
	root.transform=Sites.pose(id)
	loaded[id]=root
	part(root,id+"Walk")
	match id:
		"campus":
			part(root,"Green")
			for d in Sites.HALLS:part(root,"Hall"+str(d[1]),Vector3(d[2],0,d[3]))
			for x in [-153,-91,-47,47,91,153]:
				for z in range(-195,200,27):part(root,"Elm",Vector3(x,0,z))
		"golf":
			part(root,"FirstTee")
			part(root,"Clubhouse")
			part(root,"Flagstick",Vector3(13,.09,-350))
		"hoops":part(root,"Park")
		"skate":
			var park=load("res://data/locations/Kickturn.glb").instantiate()
			root.add_child(park)
			for obj in park.get_children():
				if str(obj.name) in ["Deck0","Deck1","Deck2","Print0","Print1","Print2","Print3","Trucks","Axle"]:obj.hide()
		"dizzy":
			midway=load("res://scripts/quad/parks/dizzy.gd").new()
			root.add_child(midway)
			game=midway
			midway.setup(self,0,0,true)
		"billa":
			var island=load("res://data/locations/Billa.glb").instantiate()
			root.add_child(island)
			for key in ["Pacific","LagoonShelf","Canoe","MountOverdraft"]:island.find_child(key,true,false).hide()
	var sign=Label3D.new()
	root.add_child(sign)
	sign.position=Vector3(Sites.GATE[id].x,3.8,Sites.GATE[id].y)
	sign.text=Sites.TITLE[id].to_upper()
	sign.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	sign.visibility_range_end=75
	sign.font_size=74
	sign.outline_size=15
	sign.pixel_size=.007

func sync(cam,dt,playing=""):
	phone=cam.main.hud.phone
	var world=cam.ed.world
	var point=Vector2(cam.current.x,cam.current.z)
	var enabled=cam.mode in ["Walk","Drive"] and not cam.room and world.city.get("avalon",false)
	if source!=world:
		for n in loaded.values():n.queue_free()
		loaded.clear()
		source=world
	for id in Sites.ORIGIN:
		var radius=980 if id=="dizzy" else 740 if id in ["billa","golf","campus"] else 490
		var wanted=enabled and point.distance_to(Sites.ORIGIN[id])<radius+(80 if loaded.has(id) else 0)
		if wanted and not loaded.has(id):mount(id)
		if not wanted and loaded.has(id):
			loaded[id].queue_free()
			loaded.erase(id)
		if loaded.has(id):loaded[id].visible=playing!=id
	var cut=Sites.ORIGIN.skate if (loaded.has("skate") or playing=="skate") else Vector2(99999,99999)
	world.grid_view._ground_mat.set_shader_parameter("skate_center",cut)
	if loaded.has("dizzy") and playing!="dizzy":
		midway.at=Vector2(Sites.ORIGIN.dizzy.x-point.x,point.y-Sites.ORIGIN.dizzy.y)
		midway.park_time+=dt
		midway.animate_rides(dt)
		midway.people()
	if not prompt:
		prompt=Label.new()
		add_child(prompt)
		prompt.position=Vector2(28,108)
		prompt.add_theme_font_size_override("font_size",18)
		prompt.add_theme_stylebox_override("normal",UITheme.box(Color("101a29ed"),Color("61cbae"),8,10))
	var near=Sites.nearby(point) if enabled and cam.mode=="Walk" and not playing and not phone.visible else ""
	prompt.visible=near!=""
	if near:prompt.text="Interact    /    "+Sites.TITLE[near]

func use(cam):
	var key=Sites.nearby(Vector2(cam.current.x,cam.current.z))
	if not key:return false
	if key in ["hoops","golf"]:
		phone.open("Field trips")
	else:load("res://scripts/quad/outing.gd").start(phone,key,-1,0)
	return true
