extends Node3D
const STYLES=["Opal","TwinTube","Chandelier","Deco","HighBay","Clinical","Halo","Track","Lantern","RicePaper","Sputnik","Enamel"]
const THEMES={"Warehouse":4,"Hospital":5,"Medical":5,"Pulse":5,"Neuro":5,"Recovery":0,"School":1,"Office":1,"Cinema":3,"Restaurant":11,"Pearl":6,"Cosmos":10,"Mile":6,"Flush":2,"Dice":3,"Cactus":10,"Louvre":7,"Fossil":7,"Himeji":9,"Khufu":8,"Westminster":2,"Cache":4,"Hydro":4}
static func fitting(parent:Node3D,at:Vector3,id:String,variant:int,scale_factor:float):
	var lamp:=MeshInstance3D.new()
	var style:int=THEMES.get(id,posmod(id.hash()+variant,STYLES.size()))
	lamp.mesh=load("res://scenes/shows/"+STYLES[style]+".res")
	lamp.position=at
	lamp.scale=Vector3.ONE*scale_factor
	lamp.visibility_range_end=65
	parent.add_child(lamp)
static func projection(mode:int)->ShaderMaterial:
	var surfaces:=preload("res://scripts/world/broadcast.gd").surfaces
	if surfaces.has(mode):return surfaces[mode]
	var m:=ShaderMaterial.new()
	surfaces[mode]=m
	m.shader=preload("res://scripts/world/marquee.gdshader")
	m.set_shader_parameter("mode",mode)
	m.set_shader_parameter("stars",preload("res://scenes/collection/Observatory.png"))
	m.set_shader_parameter("saturn",preload("res://scenes/collection/PIA01364.jpg"))
	m.set_shader_parameter("jupiter",preload("res://scenes/collection/PIA00343.jpg"))
	return m
static func display(model:MeshInstance3D,key:String,inside:=false):
	if key not in ["Pearl","Mile","Dice","Flush","Cactus"]:return
	for i in model.mesh.get_surface_count():
		var mat:=model.mesh.surface_get_material(i) as StandardMaterial3D
		if mat and (mat.resource_name=="display" or (mat.albedo_color.r>.94 and mat.albedo_color.g<.04 and mat.albedo_color.b>.55)):
			model.set_surface_override_material(i,projection((4 if inside else 1) if key=="Pearl" else ((3 if inside else 5) if key=="Mile" else 2)))
static func outfit(room:Node3D,key:String,plan:Dictionary,index:int,model:MeshInstance3D):
	display(model,key,true)
	if key=="Cosmos" and index==1:
		var dome:=MeshInstance3D.new()
		dome.mesh=preload("res://scenes/shows/SkyShell.res")
		dome.material_override=projection(0)
		dome.scale=Vector3.ONE*19.72
		dome.position.y=plan.height-.1
		room.add_child(dome)
	if not plan.get("roof",false) or key=="Mile" or (key=="Pearl" and index==1):return
	var count:=ceili(plan.depth/7.)
	for i in count:
		for side in [-1,1]:
			fitting(room,Vector3(side*plan.width*.21,plan.height-.12,plan.depth*((i+.5)/count-.5)),key,index,clampf((plan.height-2.35)*.67,.45,1.85))
var people:=[]
var balls:=[]
var time:=0.
func buskers():
	var spot:=OmniLight3D.new()
	spot.light_color=Color("ffd0a6")
	spot.light_energy=2.7
	spot.omni_range=6.
	spot.position=Vector3(0,2.9,2.)
	add_child(spot)
	for i in 3:
		var artist=preload("res://scripts/world/resident.gd").new()
		artist.build(i+8,false,{},"")
		add_child(artist)
		artist.position.x=(i-1)*1.85
		artist.rotation.y=PI
		people.append(artist)
		var ball:=MeshInstance3D.new()
		ball.mesh=preload("res://scenes/shows/Juggle.res")
		var m:=StandardMaterial3D.new()
		m.emission_enabled=true
		m.emission=[Color.GOLD,Color.CYAN,Color.HOT_PINK][i]
		ball.material_override=m
		add_child(ball)
		balls.append(ball)
func _process(dt:float):
	time+=dt
	for i in people.size():
		var body=people[i]
		var beat:=time*5.4+i*PI
		body.pose(beat,.24 if i==1 else .87)
		if i!=1:
			body.position.x=(i-1)*1.85+.35*sin(beat*.5)
			body.rotation.y=PI+.54*cos(beat*.5)
		for s in 2:
			body.arms[s].rotation.x=(.68+.24*sin(time*PI/.36+s*PI)) if i==1 else 1.7+1.3*sin(beat+s*PI)
			body.elbows[s].rotation.x=.94
		var u:=fposmod(time/1.08+i/3.,2.)
		var v:=fmod(u,1.)
		balls[i].position=Vector3(lerpf(-.33,.33,v)*(1 if u<1 else -1),1.15+4.6*v*(1-v),.48)
