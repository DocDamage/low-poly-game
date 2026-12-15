extends Node3D
## Pier District's north riverbank. Points are in world metres.
const Street=preload("res://scripts/world/high_street.gd")
const ORIGIN=Vector3(113,0,-343)
const NAMES=["Bramble","Dawn","Juniper","Reed","Willow","Ash","Pip","Hazel","Acorn","Rust","Birch","Slate","Ember","Honey","Skip","Pepper","Chestnut","Maple","Clover","Poppy","Olive","Patches","Scout","Otis","Frost","Atlas","Sunny"]
const NEWCOMERS=["Bear","Kangaroo","Rat","Horse","Cow","Goat","Pig","Cat","Tabby","Pinscher","Bulldog","Malamute","Shepherd","Labrador"]
const DOGS=["Malamute","Bulldog","Pinscher","Shepherd","Labrador"]
const PASTURE=Vector3(88,0,-319)
var friend_id:=-1
var trick:=0
const TRICKS=["Sit","Play_Bow","Shake","Bark","Jump","Lie_Down","Sniff","Trot"]
const GEAR=["Camera","Comet rifle","Nova shotgun"]
var cam
var herd:=[]
var cover:=[]
var banks:=[]
var foods:=[]
var rng:=RandomNumberGenerator.new()
var time:=0.
var ai:=0.
var away:={}
var slot:=0
var cooldown:=0.
var message:=""
var until:=0.
var gear:MeshInstance3D
var album:CanvasLayer
var page:=0
var photos:=[]
var busy:=false


func ground(p:Vector3)->Vector3:
	p.y=cam.ed.world.terrain.height_at(Vector2(p.x,p.z))
	return p

func setup(owner_cam):
	cam=owner_cam
	rng.seed=4973
	for i in 10:
		var p:=Vector3(135,0,-379+i*10)
		while p.x<185 and not cam.ed.world.water.has_water_cell(Vector2(p.x,p.z)):p.x+=.5
		if p.x<185:banks.append(ground(p-Vector3.RIGHT*1.26))
	for i in 88:
		var p:=ground(ORIGIN+Vector3(rng.randf_range(-43,25),0,rng.randf_range(-42,40)))
		if absf(p.x-113)<5 and absf(p.z+343)<14:continue
		if i%3==0:
			cover.append(p)
			Street.part(self,"FieldBriar",p).scale=Vector3.ONE*rng.randf_range(1.1,1.8)
		else:
			Street.part(self,"FieldFir",p).scale=Vector3.ONE*rng.randf_range(.61,1.85)
			foods.append(p+Vector3.RIGHT*1.45)
	for i in NAMES.size():
		var species:="Deer" if i<6 else ("Squirrel" if i<11 else "Wolf")
		if i>=13:species=NEWCOMERS[i-13]
		var body:Node3D=load("res://scenes/fauna/"+species+".scn").instantiate()
		add_child(body)
		var nest:Vector3=cover[(i*7)%cover.size()]
		body.position=ground(ORIGIN+Vector3(rng.randf_range(-28,19),0,rng.randf_range(-26,24)))
		if i==0:body.position=ground(ORIGIN+Vector3(0,0,-9))
		if i>=11:body.position=ground(ORIGIN+Vector3(-34,0,-25+i%2*45))
		if i in [13,14,15]:
			body.position=ground(ORIGIN+Vector3(-14+13*(i-13),0,-21))
		if i>=16:
			nest=ground(PASTURE+Vector3((i-16)%4*4-6,0,(i-16)/4*5-10))
			body.position=nest
		if species=="Labrador":body.scale*=.62
		body.rotation.y=1.13+i
		body.scale*=rng.randf_range(.9,1.08)
		var player:AnimationPlayer=body.find_child("AnimationPlayer",true,false)
		player.play("Idle")
		player.seek(rng.randf()*player.current_animation_length,true)
		herd.append({"body":body,"kind":species,"id":i,"player":player,"home":nest,
			"nature":["bold","wary","curious","solitary"][i%4],"task":"watching","goal":body.position,
			"timer":6. if i==0 else rng.randf_range(1.,4.),"thirst":rng.randf()*.73,"hunger":rng.randf()*.78,
			"speed":0.,"fear":0.,"delay":0.})
	meadow()
	read_album()

func near_by()->bool:
	return cam.current.distance_to(ORIGIN)<82.

func travel():
	if not away.is_empty():
		cam.current=away.point
		cam.heading=away.heading
		cam.pitch=away.pitch
		away.clear()
		stow()
	else:
		away={"point":cam.current,"heading":cam.heading,"pitch":cam.pitch}
		cam.current=ground(ORIGIN)
		cam.heading=0.
		cam.pitch=-.077

		equip(0)
	cam.descent=0.
	cam.velocity=Vector3.ZERO
	cam.avatar.rotation.y=cam.heading
	cam.door_uid=""
	cam.door_timer=0.

func nearest(a,predators:bool,radius:float)->Dictionary:
	var result:={}
	for b in herd:
		if b.id>=16 or b.kind=="Bear":continue
		if a.id==b.id or b.delay>0 or (b.kind=="Wolf")!=predators:continue
		if b.task=="hiding" or (not predators and b.kind=="Squirrel" and a.hunger<.85):continue
		var dist:float=a.body.position.distance_to(b.body.position)
		if dist<radius:
			radius=dist
			result=b
	return result

func target_point(points:Array,p:Vector3)->Vector3:
	var pick:Vector3=points[0]
	for q in points:
		if p.distance_squared_to(q)<p.distance_squared_to(pick):pick=q
	return pick

func plan(a,task:String,goal:Vector3,speed:float,seconds:float):
	a.task=task
	a.goal=ground(goal)
	a.speed=speed
	a.timer=seconds

func vanish(a):
	a.delay=75.+a.id*1.7
	a.body.hide()
	a.player.pause()

func decide(a,dt:float):
	var pos:Vector3=a.body.position
	var wolf:bool=a.kind=="Wolf"
	a.thirst+=dt*(.012+.002*(a.id%4))
	a.hunger+=dt*(.009+.002*(a.id%5))
	a.timer-=dt
	a.fear=maxf(0.,a.fear-dt)
	var alarm:float={"wary":10.,"bold":4.2,"curious":5.4,"solitary":8.}[a.nature]
	if cam.crouch:alarm*=.45
	if cam.velocity.length()>4:alarm*=1.45
	var danger:Dictionary={} if wolf else nearest(a,true,8.5)
	if not danger.is_empty() or pos.distance_to(cam.current)<alarm:
		if a.task!="hiding":
			var threat:Vector3=cam.current if danger.is_empty() else danger.body.position
			var refuge:=target_point(cover,pos+(pos-threat).normalized()*12.)
			plan(a,"fleeing",refuge,5.4 if a.kind=="Deer" else 3.8,4.)
			a.fear=4.
	if a.task=="fleeing" and pos.distance_to(a.goal)<.25:
		plan(a,"hiding",pos,0.,5.)
	if a.task=="hiding" and a.timer>0:return
	if wolf and a.hunger>.57 and a.fear<=0 and a.task!="feeding":
		var prey:=nearest(a,false,26.)
		if not prey.is_empty():
			var distance:=pos.distance_to(prey.body.position)
			if distance<1.4:
				vanish(prey)
				a.hunger=0.
				plan(a,"pouncing",pos,0.,.78)
			else:
				plan(a,"chasing" if distance<11 else "stalking",prey.body.position,6.9 if distance<11 else 2.,2.)
			return
	if a.task=="pouncing" and a.timer<=0:
		plan(a,"feeding",pos,0.,5.)
		return
	if a.speed>0 and pos.distance_to(a.goal)<.16:
		if a.task=="seeking water":
			a.thirst=0.
			plan(a,"drinking",pos,0.,4.)
			a.body.rotation.y=PI*.5
		elif a.task=="foraging":
			a.hunger=0.
			plan(a,"grazing",pos,0.,5.)
		elif a.task=="returning":
			plan(a,"resting",pos,0.,9.)
		else:plan(a,"watching",pos,0.,rng.randf_range(1.,4.))
	if a.timer>0:return
	var hour:float=cam.hour
	var sleeping:bool=(hour<6 or hour>19) if a.kind=="Squirrel" else (hour>10 and hour<16 if wolf else hour>22 or hour<4)
	if a.thirst>.77 and not banks.is_empty():
		plan(a,"seeking water",target_point(banks,pos),1.72,55.)
	elif not wolf and a.hunger>.53:
		plan(a,"foraging",target_point(foods,pos+Vector3(rng.randf_range(-9,9),0,rng.randf_range(-9,9))),1.22,21.)
	elif sleeping and rng.randf()<.7:
		plan(a,"returning",a.home,1.24,55.)
	elif a.nature=="curious" and pos.distance_to(cam.current)<14 and pos.distance_to(cam.current)>8:
		plan(a,"investigating",pos.move_toward(cam.current,2.),.92,4.)
	else:
		plan(a,"roaming",foods[rng.randi_range(0,foods.size()-1)],1.47 if wolf else 1.13,14.)

func tick(dt:float):
	if album:return
	if not near_by():
		if gear:stow()
		if not visible:return
	elif not gear:equip(slot)
	time+=dt
	cooldown=maxf(0.,cooldown-dt)
	ai+=dt
	for a in herd:
		var body:Node3D=a.body
		if a.delay>0:
			a.delay-=dt
			if a.delay<=0:
				body.position=a.home
				body.show()
				a.hunger=.18
				plan(a,"watching",a.home,0.,4.)
				a.player.play("Idle")
			continue
		if ai>=.18:
			if a.id>=16:pasture_ai(a,ai)
			else:decide(a,ai)
		var clip:="Idle"
		if a.speed>0:
			var delta:Vector3=a.goal-body.position
			if delta.length()>.03:
				body.rotation.y=lerp_angle(body.rotation.y,atan2(delta.x,delta.z),1.-exp(-dt*10.))
				var next:=ground(body.position.move_toward(a.goal,a.speed*dt))
				if cam.ed.world.water.has_water_cell(Vector2(next.x,next.z)):a.timer=0.
				else:body.position=next
				clip="Run" if a.speed>3 else "Walk"
		elif a.task in ["grazing","feeding","drinking"]:clip="Eating"
		elif a.task=="pouncing":clip="Attack_1"
		elif a.task=="resting":clip="Idle3"
		elif a.task=="watching" and a.id%2:clip="Idle2"
		if a.id>=16:
			clip=a.task if a.speed==0 else ("Run" if a.speed>3 else ("Trot" if a.speed>1.8 and a.kind in DOGS else "Walk"))
		if not a.player.has_animation(clip):clip="Idle"
		if a.player.current_animation!=clip:a.player.play(clip,.18)
	if ai>=.18:ai=0.

func stow():
	if gear:
		gear.queue_free()
		gear=null

func equip(index:int):
	stow()
	slot=index
	gear=Street.part(self,["FieldCamera","CometRifle","NovaShotgun"][slot],Vector3.ZERO)
	gear.visible=false
	until=0.

func view():
	if not gear:return
	if cam.angling and cam.angling.active():
		gear.hide()
		return
	gear.show()
	var avatar=cam.avatar
	var camera:Camera3D=cam.ed.rig.camera
	gear.visible=slot>0 or avatar.visible
	if avatar.visible:
		avatar.rotation.y=cam.heading
		avatar.perform("photo" if slot==0 else "spell",time,cooldown)
		gear.global_transform=avatar.chest.global_transform.translated_local(Vector3(0,.585,-.325) if slot==0 else Vector3(.17,.43+.04*sin(time*3.),-.65))
	else:
		gear.global_transform=camera.global_transform.translated_local(Vector3(.31,-.235+.019*sin(time*3.),-.61))
	gear.rotate_object_local(Vector3.FORWARD,cooldown*1.7 if slot else 0.)

func subject()->Dictionary:
	var camera:Camera3D=cam.ed.rig.camera
	var center:=camera.get_viewport().get_visible_rect().size*.5
	var best:float=center.y*[.55,.23,.55][slot]
	var found:={}
	for a in herd:
		if a.delay>0 or a.task=="hiding" or (a.id>=16 and slot!=0):continue
		var p:Vector3=a.body.position+Vector3.UP*float({"Squirrel":.21,"Rat":.10,"Cat":.23,"Tabby":.24,"Pig":.43,"Goat":.53,"Malamute":.46,"Shepherd":.45,"Labrador":.44,"Bulldog":.27,"Pinscher":.23}.get(a.kind,.91))
		if camera.is_position_behind(p) or cam.current.distance_to(p)>[55.,45.,16.][slot]:continue
		var dist:=camera.unproject_position(p).distance_to(center)
		if dist>=best:continue
		var hidden:=false
		for tree in get_children():
			if tree is MeshInstance3D and tree!=gear and tree.position.distance_to(p)>1.:
				var q:=Geometry3D.get_closest_point_to_segment(tree.position+Vector3.UP,p,camera.global_position)
				if q.y<tree.position.y+tree.mesh.get_aabb().end.y*tree.scale.y and Vector2(q.x-tree.position.x,q.z-tree.position.z).length()<.38*tree.scale.x:
					hidden=true
					break
		if hidden:continue
		best=dist
		found=a
	return found

func caption(a:Dictionary)->String:
	return "%s • %s %s • %s"%[NAMES[a.id],a.nature,a.kind,a.task]

func hint()->String:
	var pad:bool=cam.pad.active
	if not gear:return "D-pad ↑ River Trail   ← album   LB pasture" if pad else "H River Trail   U pasture   J album"
	var buttons:="LB/RB gear   ↓ use   ← album   ↑ return   Y dogs" if pad else "1–3 gear   Click use   K dog   I trick   U pasture   J album   H return"
	var mark:=subject()
	var status:="River Trail"
	if until>time:status=message
	elif not mark.is_empty():status=caption(mark)
	else:
		var dist:=INF
		for a in herd:
			if a.delay<=0 and a.body.position.distance_to(cam.current)<dist:
				dist=a.body.position.distance_to(cam.current)
				var edge:Vector3=cam.ed.rig.camera.to_local(a.body.position)
				status="%s tracks • %dm %s"%[a.kind,roundi(dist),("behind" if edge.z>0 else ("left" if edge.x<0 else "right"))]
	return GEAR[slot]+"   •   "+status+"   •   "+buttons

func use():
	if busy or cooldown>0 or not gear:return
	var a:=subject()
	until=time+2.1
	if slot==0:
		busy=true
		var title:="River Trail" if a.is_empty() else caption(a)
		cam.pad.pulse(.18,.08)
		var picture:Image=cam.ed.rig.camera.get_viewport().get_texture().get_image()
		if picture and not picture.is_empty():
			var filename:="field_%d.jpg"%int(Time.get_unix_time_from_system()*1000000.)
			if picture.save_jpg("user://"+filename,.94)==OK:
				photos.push_front({"file":filename,"label":title,"date":Time.get_datetime_string_from_system(false,true)})
				var file:=FileAccess.open("user://river_album.json",FileAccess.WRITE)
				if file:
					file.store_string(JSON.stringify(photos))
					message="Photo saved • "+title
				else:message="Album unavailable"
			else:message="Photo could not be saved"
		busy=false
		cooldown=.36
		return
	cooldown=.56 if slot==1 else .89
	cam.pad.pulse(.36,.12)
	if a.is_empty():
		message="No wildlife in focus"
		return
	var player:Dictionary=cam.main.life.trade.player()
	var logbook:Dictionary=player.get_or_add("river_hunts",{})
	logbook[a.kind]=int(logbook.get(a.kind,0))+1
	message="%s • %s hunts %d"%[GEAR[slot],a.kind,logbook[a.kind]]
	cam.main.life.trade.log_event(message)
	cam.ed.history.mark_dirty()
	var ring:=MeshInstance3D.new()
	var fx:=SphereMesh.new()
	fx.radius=.48
	fx.height=.96
	ring.mesh=fx
	var glow:=StandardMaterial3D.new()
	glow.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.albedo_color=Color("67f5ffa8" if slot==1 else "ff855ba8")
	ring.material_override=glow
	add_child(ring)
	ring.position=a.body.position+Vector3.UP*.62
	var tween:=ring.create_tween().set_parallel()
	tween.tween_property(ring,"scale",Vector3.ONE*(1.6 if slot==1 else 3.),.44)
	tween.tween_property(glow,"albedo_color:a",0.,.44)
	tween.chain().tween_callback(ring.queue_free)
	vanish(a)
	for b in herd:
		if b.id<16 and b.delay<=0 and b.body.position.distance_to(ring.position)<14:
			plan(b,"fleeing",b.home,4.8,6.)

func read_album():
	if FileAccess.file_exists("user://river_album.json"):
		var entries=JSON.parse_string(FileAccess.get_file_as_string("user://river_album.json"))
		if entries is Array:photos=entries

func close_album():
	if album:
		album.queue_free()
		album=null

func display(step:int):
	close_album()
	album=CanvasLayer.new()
	album.layer=95
	cam.main.add_child(album)
	var shade:=ColorRect.new()
	shade.color=Color("102b2cf8")
	album.add_child(shade)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box:=VBoxContainer.new()
	shade.add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT,Control.PRESET_MODE_MINSIZE,26)
	var title:=Label.new()
	title.text="RIVER TRAIL   /   FIELD NOTES"
	title.add_theme_color_override("font_color",Color("f6d397"))
	title.add_theme_font_size_override("font_size",24)
	box.add_child(title)
	var photo:=TextureRect.new()
	photo.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	photo.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	photo.size_flags_vertical=Control.SIZE_EXPAND_FILL
	box.add_child(photo)
	var label:=Label.new()
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.text="No photos yet. Visit River Trail and use the camera."
	if not photos.is_empty():
		page=posmod(page+step,photos.size())
		var entry:Dictionary=photos[page]
		var pic:=Image.load_from_file("user://"+str(entry.file).get_file())
		if pic:photo.texture=ImageTexture.create_from_image(pic)
		label.text="%02d / %02d     %s     %s"%[page+1,photos.size(),entry.label,entry.date]
	box.add_child(label)
	var footer:=Label.new()
	var counts:Dictionary=cam.main.life.trade.player().get("river_hunts",{})
	footer.text="Hunts    Deer %d    Wolf %d    Squirrel %d              "%[counts.get("Deer",0),counts.get("Wolf",0),counts.get("Squirrel",0)]+("LB / RB browse    B close" if cam.pad.active else "← / → browse    J close")
	footer.add_theme_color_override("font_color",Color("9fd4bc"))
	box.add_child(footer)

func handle(e:InputEvent)->bool:
	if album:
		if e is InputEventKey and e.pressed:
			if e.keycode in [KEY_ESCAPE,KEY_J]:close_album()
			elif e.keycode in [KEY_LEFT,KEY_RIGHT]:display(1 if e.keycode==KEY_RIGHT else -1)
		return true
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_H:travel()
			KEY_U:visit_pasture()
			KEY_I:
				if friend_id<0:return false
				dog_trick()
			KEY_K:
				if not near_by():return false
				call_dog()
			KEY_J:
				page=0
				display(0)
			KEY_1,KEY_2,KEY_3:
				if not near_by():return false
				equip(e.keycode-KEY_1)
			KEY_LEFT,KEY_RIGHT:
				if not gear:return false
				equip(posmod(slot+(1 if e.keycode==KEY_RIGHT else -1),3))
			KEY_P:use()
			_:return false
		return true
	if gear and e is InputEventMouseButton and e.pressed and e.button_index==MOUSE_BUTTON_LEFT:
		use()
		return true
	return false


func meadow():
	# Follow the painted terrain and leave the lake cells open.
	var turf:=SurfaceTool.new()
	turf.begin(Mesh.PRIMITIVE_TRIANGLES)
	var noise:=FastNoiseLite.new()
	noise.frequency=.083
	noise.seed=491
	var grass:=MultiMesh.new()
	grass.transform_format=MultiMesh.TRANSFORM_3D
	grass.mesh=load("res://scenes/street/FieldRush.res")
	grass.instance_count=3000
	var n:=0
	for x in range(52,182,2):
		for z in range(-404,-282,2):
			var at:=Vector2(x,z)
			var dist:=at.distance_to(Vector2(110,-343))
			if dist>53.+4.*noise.get_noise_2dv(at):continue
			if cam.ed.world.water.has_water_cell(at):continue
			if absf(x-113+3.*sin(z*.11))>1.85 and n<grass.instance_count and rng.randf()<.76:
				var pt:=ground(Vector3(x+rng.randf_range(-1.,1.),0,z+rng.randf_range(-1.,1.)))
				grass.set_instance_transform(n,Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*rng.randf_range(.56,1.6)),pt))
				n+=1
			for corner in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,-1),Vector2(1,1),Vector2(-1,1)]:
				var q:Vector2=at+corner
				var pos:=ground(Vector3(q.x,0.,q.y))
				if cam.ed.world.water.has_water_cell(q):pos.y-=.66
				var shade:=Color("487539").lerp(Color("94ad54"),.46+noise.get_noise_2dv(q))
				var trail_edge:=absf(q.x-113.+3.*sin(q.y*.11))
				turf.set_color(shade.lerp(Color("bc9962"),1.-smoothstep(.62,2.6,trail_edge)))
				turf.add_vertex(pos+Vector3.UP*.036)
	grass.visible_instance_count=n
	var tufts:=MultiMeshInstance3D.new()
	tufts.multimesh=grass
	add_child(tufts)
	turf.generate_normals()
	var lawn:=MeshInstance3D.new()
	lawn.mesh=turf.commit()
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	lawn.material_override=mat
	add_child(lawn)
	for p in banks:Street.part(self,"FieldStone",ground(p+Vector3(0,0,2.)),rng.randf()*TAU)

func visit_pasture():
	if away.is_empty():travel()
	cam.current=ground(PASTURE+Vector3(0,0,7))
	cam.heading=0.
	cam.pitch=-.12
	cam.velocity=Vector3.ZERO
	cam.avatar.rotation.y=0.
	equip(0)
	message="Meadow Farm • "+("Y call dog   B trick" if cam.pad.active else "K call dog   I trick")
	until=time+4.

func call_dog():
	var first:=herd.size()-DOGS.size()
	friend_id=first if friend_id<0 else friend_id+1
	trick=0
	if friend_id>=herd.size():
		friend_id=-1
		message="Dogs back to pasture"
	else:
		var dog:Dictionary=herd[friend_id]
		dog.timer=0.
		dog.task="Idle"
		message=NAMES[friend_id]+" • "+dog.kind+("   B trick" if cam.pad.active else "   I trick")
	until=time+3.

func dog_trick():
	var dog:Dictionary=herd[friend_id]
	var clip:String=TRICKS[trick]
	trick=(trick+1)%TRICKS.size()
	var pos:Vector3=dog.body.position
	if pos.distance_to(cam.current)>4.5:
		trick=0
		message="Waiting for "+NAMES[friend_id]
	else:
		plan(dog,clip,pos,0.,dog.player.get_animation(clip).length)
		message=NAMES[friend_id]+" • "+clip.replace("_"," ")
	until=time+2.6

func pasture_ai(a:Dictionary,dt:float):
	var pos:Vector3=a.body.position
	var dog:bool=a.kind in DOGS
	var companion:bool=a.id==friend_id and near_by()
	a.timer-=dt
	if companion:
		var anchor:Vector3=ground(cam.current+Basis(Vector3.UP,cam.heading)*Vector3(1.45,0,-2.1))
		if cam.ed.world.water.has_water_cell(Vector2(anchor.x,anchor.z)):anchor=cam.current
		var d:=pos.distance_to(anchor)
		if d>.85 or (a.speed>0 and d>.26):
			plan(a,"following",anchor,5.2 if d>5. else (2.42 if d>1.75 else 1.2),1.)
			return
		var facing:Vector3=cam.current-pos
		a.body.rotation.y=atan2(facing.x,facing.z)
	if a.speed>0 and pos.distance_to(a.goal)<.28:a.timer=0.
	if a.timer>0:return
	if a.task=="Sit" or a.task=="Lie_Down":
		plan(a,"Sit_Idle" if a.task=="Sit" else "Lie_Idle",pos,0.,rng.randf_range(3.,7.))
		return
	if not companion and (a.home.distance_to(pos)>4. or (a.speed==0 and rng.randf()<.68)):
		var pt:Vector3=a.home+Vector3(rng.randf_range(-1.58,1.58),0,rng.randf_range(-1.6,1.6))
		plan(a,"roaming",pt,2.21 if dog and rng.randf()<.42 else (1.06 if dog else .57),14.)
	else:
		var options:=["Idle","Sniff","Shake","Play_Bow","Sit","Lie_Down"] if dog else ["Idle","Look","Eating"]
		var clip:String=options[rng.randi_range(0,options.size()-1)]
		plan(a,clip,pos,0.,a.player.get_animation(clip).length)

