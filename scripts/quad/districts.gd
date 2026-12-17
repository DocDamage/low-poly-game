extends Node3D
const Sites=preload("res://scripts/quad/sites.gd")
var loaded={}
var midway
var phone
var game
var prompt
var source
const Habitat=preload("res://scripts/quad/wildlife/habitat.gd")
var satellites={}
var sky
var wildlife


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
	if id in Sites.WILD:
		var habitat=Habitat.new()
		habitat.build(root,id,phone,sky,Sites.ORIGIN[id])
	elif not id in Sites.VENUES:part(root,id+"Walk")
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
		"isle":
			load("res://scripts/quad/parks/isle.gd").new().build(root,phone)
			return
		"elsewhere":
			load("res://scripts/quad/parks/elsewhere.gd").new().build(root,phone)
			return
		"tv":
			load("res://scripts/quad/parks/channel.gd").new().build(root,phone)
			return
		"haunt":
			load("res://scripts/quad/parks/haunt.gd").new().build(root,phone)
			return
		"billa":
			var island=load("res://data/locations/Billa.glb").instantiate()
			root.add_child(island)
			for key in ["Pacific","LagoonShelf","Canoe","MountOverdraft"]:island.find_child(key,true,false).hide()
	if id in ["jungle","reserve"]:return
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
		for n in satellites.values():n.queue_free()
		satellites.clear()
		if sky:
			sky.queue_free()
			sky=null
		source=world
	if enabled and not sky:
		sky=preload("res://scripts/quad/wildlife/flyways.gd").new()
		sky.setup(self,world)
	if sky:sky.tick(cam,dt,enabled)
	wildlife=null
	for i in Sites.EXTRA_BIRDS.size():
		var site=Sites.EXTRA_BIRDS[i]
		var center=Vector2(site[1],site[2])
		if enabled and point.distance_to(center)<180:
			if not satellites.has(i):
				var satellite=Habitat.new()
				satellite.build(self,site[0],phone,sky,center)
				satellite.position=Vector3(center.x,.065,center.y)
				satellites[i]=satellite
			satellites[i].tick(cam,dt)
			if satellites[i].hint:wildlife=satellites[i]
		elif satellites.has(i):
			satellites[i].queue_free()
			satellites.erase(i)
	for id in Sites.ORIGIN:
		var radius=840 if id in ["jungle","reserve"] else 210 if id in ["gardens","coast"] else 980 if id=="dizzy" else 1500 if id=="isle" else 420 if id=="elsewhere" else 260 if id=="tv" else 330 if id=="haunt" else 740 if id in ["billa","golf","campus"] else 490
		var wanted=enabled and point.distance_to(Sites.ORIGIN[id])<radius+(80 if loaded.has(id) else 0)
		if wanted and not loaded.has(id):mount(id)
		if not wanted and loaded.has(id):
			loaded[id].queue_free()
			loaded.erase(id)
		if loaded.has(id):
			loaded[id].visible=playing!=id
			if id in Sites.WILD:
				var habitat=loaded[id].get_node("Wildlife")
				habitat.tick(cam,dt)
				if habitat.hint:wildlife=habitat
			if id in Sites.VENUES and loaded[id].has_node(Sites.VENUES[id]):
				var venue=loaded[id].get_node(Sites.VENUES[id])
				venue.tick(cam,dt)
				if venue.hint:wildlife=venue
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
	if wildlife and cam.mode=="Walk" and not playing and not phone.visible:
		prompt.show()
		prompt.text="E  /  Interact     •     "+wildlife.hint

func use(cam):
	if is_instance_valid(wildlife) and wildlife.use():return true
	var key=Sites.nearby(Vector2(cam.current.x,cam.current.z))
	if not key or key in Sites.WILD:return false
	if key in ["hoops","golf"]:
		phone.open("Field trips")
	else:load("res://scripts/quad/outing.gd").start(phone,key,-1,0)
	return true
