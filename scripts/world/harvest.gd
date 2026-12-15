extends Node3D
## Beds belong to the venue's saved trade book. A cast lasts for this visit.
const Street=preload("res://scripts/world/high_street.gd")
const CROPS=["Carrot","Tomato","Corn"]
const FISH=["Perch","Trout","Koi"]
const DELAY=[8.,12.,16.]
const YIELD_COUNT=[3,5,7]
var farm:bool
var stock:Dictionary
var plots:Array
var shoots:=[]
var tags:=[]
var school:=[]
var rod:MeshInstance3D
var bobber:MeshInstance3D
var line:MeshInstance3D
var elapsed:=0.
var bite:=-1.
var landing:=0.
var hooked_at:=Vector3.ZERO
var cast_time:=0.
var tug:=0.
var species:=0
var pulls:=0
var focus:=-1
var can:MeshInstance3D
var pour:=0.
var wet_bed:=0

func setup(fit,garden:bool):
	farm=garden
	stock=fit.life.trade.book(fit.site_id)
	if farm:
		plots=stock.get_or_add("beds",[{}, {}, {}])
		for i in 3:
			var z:=2.68-i*2.1
			var bed=fit.fern_model("GrowBed",Vector3(-3.3,0,z))
			fit.block(-3.3,z,2.55,1.58)
			shoots.append(Street.part(bed,"GrowSprouts",Vector3(0,.65,0)))
			var tag:=Label3D.new()
			tag.position=Vector3(.88,1.45,0)
			tag.billboard=BaseMaterial3D.BILLBOARD_ENABLED
			tag.font_size=36
			tag.pixel_size=.003
			tag.outline_size=9
			bed.add_child(tag)
			tags.append(tag)
			update_bed(i)
		can=fit.fern_model("GardenCan",Vector3(-1.55,0,3.99),PI)
		fit.block(-1.55,3.99,.5,.5)
		fit.fern_model("GardenSacks",Vector3(-4.95,0,4.95))
		fit.block(-4.95,4.95,1.18,.77)
		fit.fern_model("GardenTools",Vector3(-5.54,.14,-.12),PI/2)
		fit.floor_mesh.material_override.albedo_color=Color("a88562")
		return
	var pool:MeshInstance3D=fit.fern_model("AnglerPool",Vector3(0,0,-3.78))
	for surface in pool.mesh.get_surface_count():
		var source:Material=pool.mesh.surface_get_material(surface)
		if source.resource_name=="Lagoon":
			var water:StandardMaterial3D=source.duplicate()
			water.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
			water.albedo_color.a=.39
			pool.set_surface_override_material(surface,water)
	fit.block(0,-3.78,4.12,2.67)
	fit.fern_model("AnglerCooler",Vector3(-1.42,0,-1.89))
	fit.block(-1.42,-1.89,.87,.6)
	fit.fern_model("AnglerBait",Vector3(-1.42,.55,-1.89))
	rod=fit.fern_model("AnglerRod",Vector3(.63,.85,-2.41))
	bobber=fit.fern_model("AnglerFloat",Vector3(0,.795,-3.72))
	line=fit.box(0,0,0,.009,1.,.009,Color("f9f3cd"))
	bobber.hide()
	line.hide()
	for kind in FISH:school.append(fit.fern_model("Angler"+kind,Vector3.ZERO))

func update_bed(i:int):
	var data:Dictionary=plots[i]
	var plant:MeshInstance3D=shoots[i]
	plant.visible=not data.is_empty()
	if data.is_empty():
		tags[i].text="Bed %d • Empty"%(i+1)
		return
	var crop:=int(data.seed)
	var watered:bool=data.has("left")
	var size_factor:float=1.-float(data.get("left",DELAY[crop]))/DELAY[crop]
	var key:String=CROPS[crop] if size_factor>.35 else "Sprouts"
	var path:="res://scenes/street/Grow"+key+".res"
	if plant.mesh.resource_path!=path:plant.mesh=load(path)
	plant.scale.y=.4+.6*size_factor
	var status:="Water me"
	if watered:status="%ds"%ceili(data.left) if data.left>0 else "Ready!"
	var title:="%s • %s"%[CROPS[crop],status]
	if tags[i].text!=title:tags[i].text=title

func location(cam)->int:
	var p:Vector3=cam.room.to_local(cam.current)
	if not farm:return 0 if absf(p.x)<1.67 and p.z<-.55 and p.z> -2.46 else -1
	var index:=clampi(roundi((2.68-p.z)/2.1),0,2)
	if p.x<-.56 and absf(p.z-(2.68-index*2.1))<1.05:return index
	return -1

func prompt(cam)->String:
	var i:=location(cam)
	if i<0:return "check stock • Walk to the beds on the left" if farm else "check stock • Walk to the pool at the back"
	if farm:
		var data:Dictionary=plots[i]
		if data.is_empty():return "plant "+CROPS[cam.choice]+" • 1–3 seeds"
		var name_text:String=CROPS[int(data.seed)]
		if not data.has("left"):return "water "+name_text
		if data.left>0:return "inspect • %s growing • %ds"%[name_text,ceili(data.left)]
		return "harvest "+name_text
	if landing>0:return "landing "+FISH[species]
	if bite<0:return "cast • Watch for the float to dip"
	if bite>0:return "cancel cast • Wait for a bite"
	return "REEL!  •  %d/%d pulls"%[pulls,2+species]

func use(cam):
	if landing>0:return
	var i:=location(cam)
	cam.room_action=""
	if i<0:
		cam.room_action="%d produce in stock"%stock.produce if farm else "%d fish in stock"%stock.fish
	elif farm:
		var data:Dictionary=plots[i]
		if data.is_empty():
			data.seed=cam.choice
		elif not data.has("left"):
			data.left=DELAY[int(data.seed)]
			wet_bed=i
			pour=1.
		elif data.left<=0:
			var crop:=int(data.seed)
			if deliver(cam,CROPS[crop],"produce",YIELD_COUNT[crop]):data.clear()
		else:cam.room_action="Bed %d • watered"%(i+1)
		update_bed(i)
	elif bite<0:
		cast_time=elapsed
		bite=randf_range(1.8,4.6)
		species=randi_range(0,2)
		pulls=0
		bobber.show()
		line.show()
	elif bite>0:
		reset_cast()
		cam.room_action="Line withdrawn"
	else:
		tug=.33
		pulls+=1
		cam.pad.pulse(.24,.12)
		if pulls==2+species:
			if deliver(cam,FISH[species],"fish",1+species):
				landing=1.18
				hooked_at=school[species].position
			reset_cast()

func deliver(cam,label:String,item:String,amount:int)->bool:
	if stock[item]+amount>96:
		cam.room_action="Stock full • Await collection"
		return false
	stock[item]+=amount
	var pay:=amount*(2 if farm else 4)
	var trade=cam.main.life.trade
	var wallet:Dictionary=trade.player()
	if cam.ed.world.city.has("life_version"):
		var job="Farming" if farm else "Fishing"
		if wallet.get("career","")==job:
			pay=preload("res://scripts/world/citizen_life.gd").pay(cam.main,job,pay)
		else:preload("res://scripts/world/citizen_life.gd").post(cam.ed.world.city,wallet,pay,label)
		stock.cost+=pay
	else:wallet.cash+=pay
	var record:Dictionary=wallet.get_or_add("harvest_log",{})
	record[label]=int(record.get(label,0))+1
	cam.room_action="%s • +%d %s • +$%d"%[label,amount,item,pay]
	trade.log_event(cam.room_name+" • "+cam.room_action,cam.room_uid)
	cam.pad.pulse(.42,.21)
	cam.main.soundscape.play("Actions_Load_Cargo",cam.current)
	return true

func reset_cast():
	bite=-1.
	bobber.hide()
	line.hide()

func tick(cam,dt:float):
	elapsed+=dt
	var here:=location(cam)
	if here!=focus:
		focus=here
		cam.room_action=""
	if farm:
		if pour>0:
			pour=maxf(0.,pour-dt)
			can.position=Vector3(-2.48,1.28,2.68-2.1*wet_bed) if pour>0 else Vector3(-1.55,0,3.99)
			can.rotation.z=-sin(PI*pour)*1.08
		for i in 3:
			var data:Dictionary=plots[i]
			if data.get("left",0.)>0:
				data.left=maxf(0.,data.left-dt)
				update_bed(i)
		return
	landing=maxf(0.,landing-dt)
	for i in 3:
		var a:=elapsed*.79+i*TAU/3
		var target:=Vector3(1.31*sin(a),.599+.044*sin(a*3.),-3.78+.81*cos(a))
		if i==species and bite>=0:
			target=target.lerp(Vector3(bobber.position.x,.625,bobber.position.z),1.-smoothstep(0.,1.32,bite))
		var fish:MeshInstance3D=school[i]
		fish.rotation=Vector3(0,atan2(.81*sin(a),1.31*cos(a)),0)
		if i==species and landing>0:
			var progress:=1.-landing/1.18
			target=hooked_at.lerp(Vector3(-.76,.79,-2.36),progress)
			target.y+=sin(progress*PI)*.97
			fish.rotation=Vector3(.25*sin(elapsed*22.),PI+.31*sin(elapsed*15.),.65-progress*1.3)
			fish.scale=Vector3.ONE*smoothstep(0.,.18,landing)
		else:fish.scale=Vector3.ONE
		fish.position=target
	if bite<0:return
	if here<0:
		reset_cast()
		return
	advance_bite(cam,dt)
	if bite<0:return
	bobber.position=Vector3(.36+.11*sin(elapsed*2.),.798+.023*sin(elapsed*4.),-3.95+pulls*.28)
	if bite==0:bobber.position.y-=.14+.045*sin(elapsed*19.)
	var flight:=clampf((elapsed-cast_time)/.79,0.,1.)
	bobber.position=Vector3(.49,1.51,-2.33).lerp(bobber.position,flight)+Vector3.UP*sin(PI*flight)*.75
	update_line()

func update_line():
	var tip:=rod.transform*Vector3(0,1.02,-1.31)
	var end:=bobber.position+Vector3.UP*.28
	line.position=(tip+end)*.5
	line.basis=Basis(Quaternion(Vector3.UP,tip.direction_to(end))).scaled_local(Vector3(.009,tip.distance_to(end),.009))

var window:=0.

func animate(cam,dt:float):
	if farm or (bite<0 and landing<=0):
		if cam.gesture>0:
			cam.gesture=maxf(0.,cam.gesture-dt)
			cam.avatar.perform("water" if farm else "reach",1.-cam.gesture,0.)
		if not farm:
			line.hide()
			bobber.hide()
			rod.position=Vector3(.63,.85,-2.41)
			rod.rotation=Vector3.ZERO
		return
	var swing:=sin(PI*clampf((elapsed-cast_time)/.61,0.,1.))+.44*sin(PI*tug/.33)
	if landing>0:swing=.75*sin(landing/1.18*PI)
	var angler=cam.avatar
	angler.rotation.y=0.
	angler.perform("fish",elapsed,swing)
	rod.position=to_local(angler.elbows[1].to_global(Vector3(0,-.25,0))) if angler.visible else to_local(cam.current)+Vector3(.29,1.12,-.48)
	rod.rotation=Vector3(-.36+.95*swing+.045*sin(elapsed*5.),atan2(rod.position.x-.36,2.),0.)
	if landing>0:
		bobber.position=school[species].position+Vector3.UP*.09
		line.visible=landing>.15
		bobber.visible=line.visible
	elif bite>=0:line.show()
	update_line()

func advance_bite(cam,dt:float):
	if bite>0:
		bite=maxf(0.,bite-dt)
		if bite==0:
			cam.pad.pulse(.77,.27)
			window=2.7
	else:
		window-=dt
		if window<=0:
			reset_cast()
			cam.room_action="It got away!"
			return
	tug=maxf(0.,tug-dt)
