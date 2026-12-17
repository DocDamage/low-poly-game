extends Control
## Draw in a common logical canvas so the same instruments work in windowed and full-screen modes.
const REEF_FACTS=[
	"Blue tang • grazes algae and helps maintain reef habitat.",
	"Sea turtle • breathes air and must return to the surface.",
	"Lionfish • venomous spines deter many predators.",
	"Shark • a cartilage skeleton is lighter than bone.",
	"Parrotfish • grazes reef surfaces; some species produce sand."
]
const Habitat=preload("res://scripts/world/living_exhibits.gd")
var exhibit_view:SubViewport
var exhibits:Array=[]
var sky_field:Sprite2D
const LIST=preload("res://scripts/world/attraction_list.gd").LIST
const ART=preload("res://scripts/world/collection.gd").ART
const SKY=[
	["Saturn","PIA01364",Vector2(-210,-55)],
	["Mars","PIA00407",Vector2(230,125)],
	["Neptune","PIA01492",Vector2(460,-235)],
	["Jupiter","PIA00343",Vector2(-480,210)],
	["Io","PIA00010",Vector2(0,380)],
	["Earth & Moon","PIA00342",Vector2(-400,-360)]
]
const WHITE=Color("f7f2e6")
const GOLD=Color("ffce7b")
const TEAL=Color("72e2c5")
const DIM=Color("abc4d1")
const PANEL=Color("183444")
const NIGHT=Color("091c29")
const MID=Vector2(560,315)
var cam
var layer:CanvasLayer
var key:String
var mode:String
var title:String
var tags:PackedStringArray
var elapsed:=0.
var zoom:=1.
var pan:=Vector2.ZERO
var cursor:=0
var chosen:=[]
var values:=[]
var goals:=[]
var progress:=0
var solved:=false
var feedback:=""
var next_sound:=0.
var replay:=-1
var tick:=0.
var preview:Texture2D
var textures:Dictionary={}
var old_fov:float
var shot_pending:=false
const Fossils=preload("res://scripts/world/fossils.gd")
var guide:RefCounted
var answer:=0
var archive:RefCounted
func browse(space:bool):
	archive=preload("res://scripts/world/reading_room.gd").new()
	archive.setup(space)
	if sky_field:sky_field.hide()
	queue_redraw()

var canvas_scale:=1.
var offset:=Vector2.ZERO
var round_no:=0
var rng:=RandomNumberGenerator.new()

func open(owner_cam,override_key:=""):
	cam=owner_cam
	key=cam.fitout.key if override_key=="" else override_key
	var entry:Array=LIST[key]
	mode=entry[0]
	title=entry[1]
	tags=entry[2].split("|")
	old_fov=cam.ed.rig.camera.fov
	layer=CanvasLayer.new()
	layer.layer=110
	cam.main.add_child(layer)
	layer.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	if mode in ["garden","reef","sport"]:prepare_exhibits()
	if mode=="scope":
		var blackout:=ColorRect.new()
		blackout.color=Color.BLACK
		blackout.show_behind_parent=true
		blackout.mouse_filter=Control.MOUSE_FILTER_IGNORE
		add_child(blackout)
		blackout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sky_field=Sprite2D.new()
		sky_field.texture=preload("res://scenes/collection/Observatory.png")
		sky_field.show_behind_parent=true
		add_child(sky_field)
		var mask:=ShaderMaterial.new()
		mask.shader=preload("res://scripts/world/sky_plate.gdshader")
		for item in SKY:
			var plate:=Sprite2D.new()
			plate.texture=texture(item[1])
			plate.material=mask
			plate.position=item[2]
			plate.scale=Vector2.ONE*minf(122./plate.texture.get_width(),112./plate.texture.get_height())
			sky_field.add_child(plate)
	preview=load("res://scenes/landmarks/"+key+".png")
	start_round()
	if mode=="library":browse(false)

func prepare_exhibits():
	exhibit_view=SubViewport.new()
	exhibit_view.size=Vector2i(962,378)
	exhibit_view.own_world_3d=true
	exhibit_view.transparent_bg=true
	exhibit_view.msaa_3d=Viewport.MSAA_4X
	exhibit_view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	add_child(exhibit_view)
	var view:=Camera3D.new()
	exhibit_view.add_child(view)
	view.position=Vector3(0,0,12)
	view.projection=Camera3D.PROJECTION_ORTHOGONAL
	view.size=3.78
	view.environment=Environment.new()
	view.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	view.environment.ambient_light_color=Color("deefff")
	view.environment.ambient_light_energy=.88
	var sun:=DirectionalLight3D.new()
	exhibit_view.add_child(sun)
	sun.rotation_degrees=Vector3(-32,-27,0)
	sun.light_energy=1.16
	if mode=="sport":
		var prop:=MeshInstance3D.new()
		var sport:String={"Bowl":"Football","Flight":"Airliner","Ice":"Puck","Colosseum":"Discus"}[key]
		prop.mesh=load("res://scenes/fixtures/"+sport+".res")
		exhibit_view.add_child(prop)
		exhibits.append(prop)
		return
	if mode=="reef":
		var reef:=MeshInstance3D.new()
		reef.mesh=preload("res://scenes/fixtures/Reef.res")
		exhibit_view.add_child(reef)
		reef.position=Vector3(0,-2.13,-1)
	var ids:Array=Habitat.FEED if mode=="reef" else Habitat.BLOOMS
	for i in ids.size():
		var obj:=Habitat.specimen(exhibit_view,ids[i],Vector3.ZERO,1.14 if mode=="reef" else 1.55,true)
		exhibits.append(obj)

func pose_exhibits():
	for i in exhibits.size():
		var obj:Node3D=exhibits[i]
		if not obj:continue
		if mode=="sport":
			obj.position=Vector3((meter()-.5)*6.2,.17,0)
			obj.scale=Vector3.ONE*(.77 if key=="Flight" else .58)
			obj.rotation=Vector3(1.37 if key=="Flight" else .88,0,elapsed*2. if key=="Bowl" else 0.)
		elif mode=="reef":
			var p:=fish(i)
			obj.position=Vector3((p.x-560.)*.01,(308.-p.y)*.01,i*.56)
			obj.rotation.y=atan2(.24,cos(elapsed*(.77+i*.07)+i*1.91))+.07*sin(elapsed*4.+i)
			obj.rotation.x=.22 if i==1 else .07
		else:
			var growth:=.46+.54*float(values[i])/float(goals[i])
			obj.position=Vector3((i-1)*2.65,-.28+.32*growth,0)
			obj.rotation=Vector3(.38,.22*sin(elapsed*.61+i),0)
			obj.scale=Vector3.ONE*growth

func start_round():
	rng.seed=key.hash()+round_no*9949
	progress=0
	feedback=""
	pan=Vector2.ZERO
	cursor=0
	zoom=1
	chosen=[]
	values=[]
	goals=[]
	solved=false
	elapsed=0
	tick=0
	match mode:
		"reels":
			for i in 3:goals.append(rng.randi_range(0,4))
		"fossil":
			guide=preload("res://scripts/world/reading_room.gd").new()
			guide.setup(false)
			var best:=INF
			for i in 6:
				var cost:float=cam.current.distance_to(cam.room.to_global(cam.fitout.props.stations[i]))
				if cost<best:
					best=cost
					cursor=cam.fitout.index*6+i
			if not guide.data.is_empty():Fossils.plate(guide,cursor)
		"art":
			cursor=cam.fitout.props.nearest_art(cam)
			if round_no==0:
				for pick in cam.main.life.trade.player().get("curated",{}).get(key,[]):chosen.append(int(pick))
			if key=="Forma" and cam.fitout.props.pictures.is_empty():cursor=12
		"restore":
			values=range(9)
			for i in range(8,0,-1):
				var j:=rng.randi_range(0,i-1)
				var temp=values[i]
				values[i]=values[j]
				values[j]=temp
		"music":
			for i in 5:goals.append(rng.randi_range(0,4))
			replay=0
			next_sound=.35
		"balance","budget":
			values=[3,3,3]
			for i in 3:goals.append(rng.randi_range(1,5))
			if goals==values:goals[0]=1
		"match":
			values=[2,3,1,0]
			for i in rng.randi_range(0,3):values.append(values.pop_front())
		"route":
			# Rotate each two-ended tile to connect inlet and outlet.
			goals=[10,10,12,6,10,9,3,10,10]
			for v in goals:
				var tile:int=v
				for r in rng.randi_range(1,3):tile=rotate_tile(tile)
				values.append(tile)
		"garden":
			values=[0,0,0]
			for i in 3:goals.append(rng.randi_range(2,5))
		"camera":
			cam.room.hide()
			cam.fitout.cutaway(false)
			cam.avatar.hide()
			cam.orbit_angle=0.
			point_camera()

func close():
	if mode=="art":cam.fitout.props.hang_selection(key)
	if mode=="camera":
		cam.ed.rig.camera.fov=old_fov
		cam.room.show()
		cam.fitout.cutaway(true)
	layer.hide()
	layer.queue_free()
	cam.activity=null

func finish():
	if solved:return
	solved=true
	var player:Dictionary=cam.main.life.trade.player()
	var book:Dictionary=player.get_or_add("activities",{})
	book[key]=int(book.get(key,0))+1
	var venue=cam.ed.world.get_object(cam.room_uid) if cam.room else null
	if venue and venue.visible and not venue.missing:
		preload("res://scripts/meridian/nightlife.gd").credit(player,venue.uid,key,venue.asset_id)
	var city: Dictionary=cam.ed.world.city
	if city.get("avalon",false):
		var sim:=preload("res://scripts/meridian/city_state.gd").state(city)
		preload("res://scripts/meridian/city_programs.gd").activity(sim,key,int(city.get("day",0)))
		var music:=preload("res://scripts/meridian/music_career.gd").record(sim,cam.room_uid,key,int(city.get("day",0)),cam.hour)
		if music=="show":
			preload("res://scripts/meridian/city_programs.gd").credit(sim,"music:show",cam.room_uid,int(city.get("day",0)))
			cam.main.life.trade.log_event("Booked recital completed",cam.room_uid)
	if mode=="art":player.get_or_add("curated",{})[key]=chosen.duplicate()
	cam.room_action=title+" completed"
	cam.main.life.trade.log_event(cam.room_action,cam.room_uid)
	cam.ed.history.mark_dirty()

func texture(id)->Texture2D:
	var path:="res://scenes/collection/"+str(id)+".jpg"
	if not textures.has(path):textures[path]=load(path)
	return textures[path]

func target()->int:
	for i in SKY.size():
		if SKY[i][0]==tags[mini(progress,2)]:return i
	return 0

func point_camera():
	preload("res://scripts/world/landmarks.gd").outdoor(cam.ed.rig.camera,cam.fitout.site,cursor+1,cam.orbit_angle)
	cam.ed.rig.camera.fov=clampf(old_fov/zoom,18.,95.)

func capture():
	if shot_pending:return
	shot_pending=true
	var view:=cursor
	await RenderingServer.frame_post_draw
	if not is_inside_tree() or cam.activity!=self:return
	var pic:Image=cam.ed.rig.camera.get_viewport().get_texture().get_image()
	var folder:=OS.get_user_data_dir()+"/Postcards"
	DirAccess.make_dir_recursive_absolute(folder)
	var path:=folder+"/"+key+"-"+str(view+1)+"-"+str(Time.get_ticks_usec())+".png"
	if pic.save_png(path)==OK:
		if view not in chosen:chosen.append(view)
		feedback="Postcard saved  •  "+tags[view]
		if chosen.size()==3:finish()
	else:feedback="Could not save postcard"
	shot_pending=false

func rotate_tile(bits:int)->int:
	return ((bits<<1)&15)|(bits>>3)

func linked()->bool:
	var cell:=0
	var incoming:=8
	var visited:=[]
	while cell>=0 and cell<9 and cell not in visited:
		visited.append(cell)
		if not (int(values[cell])&incoming):return false
		match int(values[cell])^incoming:
			1:cell-=3;incoming=4
			2:
				if cell%3==2:return cell==8 and visited.size()==9
				cell+=1
				incoming=8
			4:cell+=3;incoming=1
			8:
				if cell%3==0:return false
				cell-=1
				incoming=2
	return false

func tone(i:int):
	var wave:=AudioStreamWAV.new()
	wave.format=AudioStreamWAV.FORMAT_16_BITS
	wave.mix_rate=22050
	var data:=PackedByteArray()
	data.resize(22050)
	var freq:float=[261.63,293.66,329.63,392.,440.][i]
	for n in 11025:
		var t:=float(n)/22050.
		var a:=t*TAU*freq
		var amp:=minf(1.,t*80.)*exp(-8.*t)*(1.-2*t)
		var over:=.33*sin(a*(2.76 if key in ["Pisa","Duomo","Harvest"] else 2.))
		data.encode_s16(n*2,roundi((sin(a)+over)*amp*9200))
	wave.data=data
	var player:=AudioStreamPlayer.new()
	add_child(player)
	player.stream=wave
	player.finished.connect(player.queue_free)
	player.play()
	cursor=i
	tick=.28

func meter()->float:
	return .5+.48*sin(elapsed*(1.65+progress*.39)+float(key.hash()%17))

func centre()->float:
	return [.32,.72,.47][mini(2,progress)]

func fish(i:int)->Vector2:
	return Vector2(560+sin(elapsed*(.77+i*.07)+i*1.91)*345,192+i*62+sin(elapsed*1.53+i)*16)

func reel(i:int)->int:
	return (floori(elapsed*(1.55+i*.36))+2*i)%5

func activate():
	if solved and mode not in ["art","camera","scope","music","library","fossil"]:return
	feedback=""
	match mode:
		"reels":
			if reel(progress)==goals[progress]:
				values.append(goals[progress])
				progress+=1
				if progress==3:finish()
			else:feedback="Watch for "+tags[goals[progress]]+" and try again"
		"fossil":
			if Fossils.GROUPS[answer]==Fossils.CASES[cursor][1]:
				if cursor not in chosen:chosen.append(cursor)
				feedback="Recorded   •   "+Fossils.CASES[cursor][4]
				if chosen.size()>=6:finish()
			else:feedback="Study the skull and limbs, then try another group"
		"scope":
			if zoom<1.9:feedback="Magnify to at least 2×"
			elif pan.distance_to(SKY[target()][2])*zoom>38:feedback="Centre "+tags[mini(2,progress)]+" in the crosshair"
			elif not solved:
				feedback=tags[progress]+" logged"
				progress+=1
				if progress==3:finish()
		"art":
			if cursor in chosen:chosen.erase(cursor)
			elif chosen.size()<3:chosen.append(cursor)
			if chosen.size()==3 and not solved:finish()
			elif solved:
				cam.main.life.trade.player().curated[key]=chosen.duplicate()
				cam.ed.history.mark_dirty()
		"camera":capture()
		"balance","budget":
			if values==goals:finish()
			else:feedback="Match each allocation to its requested amount"
		"garden":
			var diff:float=absf(meter()-.5)
			if diff<.17:
				values[cursor]=mini(goals[cursor],values[cursor]+1)
				if values==goals:finish()
				elif values[cursor]==goals[cursor]:cursor=(cursor+1)%3
			else:feedback="Water when the drop is in the green zone"
		"match":
			if values[cursor]==progress:
				progress+=1
				if progress==4:finish()
			else:feedback="Check the request and choose a different item"
		"restore":
			if chosen.is_empty():chosen=[cursor]
			else:
				var tmp=values[cursor]
				values[cursor]=values[chosen[0]]
				values[chosen[0]]=tmp
				chosen=[]
				if values==range(9):finish()
		"route":
			values[cursor]=rotate_tile(values[cursor])
			if linked():finish()
		"sport":
			if absf(meter()-centre())<.095:
				progress+=1
				feedback="On target"
				if progress>=3:finish()
			else:feedback="Missed • try again"
		"reef":
			for i in 5:
				if i not in chosen and fish(i).distance_to(MID+pan)<60:
					chosen.append(i)
					feedback=REEF_FACTS[i]
					if chosen.size()==5:finish()
					return
			feedback="Aim for an animal without a green ring"

func note(i:int):
	if replay>=0:return
	tone(i)
	if solved:return
	if goals[progress]==i:
		progress+=1
		feedback=""
		if progress==5:finish()
	else:
		feedback="Try again  •  H replays the melody"
		progress=0

func change_zoom(factor:float):
	zoom=clampf(zoom*factor,1.,5.)
	if mode=="camera":point_camera()
	if mode=="scope":feedback=""
	if mode=="art" and zoom==1.:pan=Vector2.ZERO

func move_cursor(dx:int,dy:int):
	match mode:
		"fossil":
			answer=posmod(answer+dy,3)
			feedback=""
			if dx:
				cursor=posmod(cursor+dx,18)
				if not guide.data.is_empty():Fossils.plate(guide,cursor)
				zoom=1.
				pan=Vector2.ZERO
		"scope":pan+=Vector2(dx,dy)*16/zoom
		"reef":pan+=Vector2(dx,dy)*24
		"art":
			cursor=posmod(cursor+dx,ART.size())
			pan=Vector2.ZERO
			zoom=1.
		"camera":
			cursor=posmod(cursor+dx,3)
			point_camera()
		"restore","route":cursor=posmod(cursor+dx+3*dy,9)
		"garden":cursor=posmod(cursor+dx,3)
		"balance","budget":
			cursor=posmod(cursor+dx,3)
			values[cursor]=clampi(values[cursor]-dy,0,6)
		"match":cursor=posmod(cursor+dx,4)

func handle(e:InputEvent):
	if archive:
		archive.handle(self,e)
		return
	if mode=="scope" and e is InputEventKey and e.pressed and not e.echo and e.keycode in [KEY_TAB,KEY_D]:
		browse(true)
		return
	if e is InputEventMouseMotion:
		match mode:
			"scope":
				pan+=e.relative*.58/zoom
				feedback=""
			"art","fossil":
				if zoom>1:pan+=e.relative/zoom
			"reef":pan+=e.relative
			"camera":
				cam.orbit_angle-=e.relative.x*.005
				point_camera()
		pan=pan.clamp(Vector2(-740,-500),Vector2(740,500))
		if mode=="reef":pan=pan.clamp(Vector2(-450,-165),Vector2(450,165))
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index==MOUSE_BUTTON_WHEEL_UP:change_zoom(1.25)
		elif e.button_index==MOUSE_BUTTON_WHEEL_DOWN:change_zoom(.8)
		elif e.button_index==MOUSE_BUTTON_LEFT:activate()
	elif e is InputEventKey and e.pressed:
		if e.echo and e.keycode not in [KEY_LEFT,KEY_RIGHT,KEY_UP,KEY_DOWN]:return
		match e.keycode:
			KEY_ESCAPE,KEY_X:close()
			KEY_R:
				round_no+=1
				start_round()
			KEY_SPACE,KEY_ENTER,KEY_E:activate()
			KEY_LEFT,KEY_A:move_cursor(-1,0)
			KEY_RIGHT,KEY_D:move_cursor(1,0)
			KEY_UP,KEY_W:move_cursor(0,-1)
			KEY_DOWN,KEY_S:move_cursor(0,1)
			KEY_EQUAL,KEY_PLUS,KEY_KP_ADD:change_zoom(1.25)
			KEY_MINUS,KEY_KP_SUBTRACT:change_zoom(.8)
			KEY_H:
				if mode=="music":
					progress=0
					replay=0
					next_sound=elapsed+.2
			KEY_1,KEY_2,KEY_3,KEY_4,KEY_5:
				if mode=="music":note(e.keycode-KEY_1)
				if mode=="camera" and e.keycode<=KEY_3:
					cursor=e.keycode-KEY_1
					point_camera()

func _process(dt:float):
	elapsed+=dt
	if exhibit_view:pose_exhibits()
	tick=maxf(tick-dt,0.)
	if mode=="music" and replay>=0 and elapsed>=next_sound:
		tone(goals[replay])
		next_sound=elapsed+.56
		replay+=1
		if replay==5:replay=-1
	queue_redraw()

func box(x:float,y:float,w:float,h:float,c:Color):
	draw_rect(Rect2(x,y,w,h),c)
func words(s:String,x:float,y:float,pt:=21,col:=WHITE,limit:=1040.):
	var f:=ThemeDB.fallback_font
	var actual:=mini(pt,floori(pt*limit/maxf(1.,f.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,pt).x)))
	draw_string(f,Vector2(x-limit/2,y),s,HORIZONTAL_ALIGNMENT_CENTER,limit,actual,col)
func picture(tex:Texture2D,c:Vector2,dim:Vector2,factor:=1.):
	var extent:=tex.get_size()
	extent*=minf(dim.x/extent.x,dim.y/extent.y)*factor
	draw_texture_rect(tex,Rect2(c-extent/2,extent),false)

func _draw():
	if not cam:return
	canvas_scale=minf(size.x/1120.,size.y/650.)
	offset=(size-Vector2(1120,650)*canvas_scale)*.5
	if mode not in ["camera","scope"]:draw_rect(Rect2(Vector2.ZERO,size),NIGHT)
	draw_set_transform(offset,0,Vector2.ONE*canvas_scale)
	if archive:
		archive.draw(self)
		return
	var help:=""
	var caption:=""
	match mode:
		"reels":
			for i in 3:
				var x:=315+245*i
				box(x-111,153,222,265,PANEL)
				words(tags[goals[i]],x,199,24,GOLD)
				var v:int=values[i] if i<progress else reel(i)
				words(tags[(v+4)%5],x,255,18,DIM)
				box(x-101,275,202,72,NIGHT)
				words(tags[v],x,323,33,TEAL if i<progress else WHITE)
				words(tags[(v+1)%5],x,382,18,DIM)
				if i==progress:draw_rect(Rect2(x-111,153,222,265),GOLD,false,3.)
			caption="Reels locked   %d / 3"%progress
			help="Space stops the highlighted reel when it matches the gold word     •     Free play"
		"fossil":
			if guide.photo:picture(guide.photo,MID+pan*zoom,Vector2(833,366),zoom)
			var item:Array=Fossils.CASES[cursor]
			words("PLATE  %02d"%[cursor+1],93,157,18,TEAL,150)
			words("W. D. Matthew" if item[2]=="19302" else "H. N. Hutchinson",100,183,15,DIM,161)
			words("%d / 18 logged"%chosen.size(),1012,163,17,TEAL)
			caption=item[0]+"   •   "+Fossils.GROUPS[answer]+("   ✓" if cursor in chosen else "")
			help="← → Specimen     ↑ ↓ Group     Space classify six     Wheel zoom     L Library after exit"
		"scope":
			sky_field.position=offset+(MID-pan*zoom)*canvas_scale
			sky_field.scale=Vector2.ONE*zoom*canvas_scale
			for i in SKY.size():
				var item:Array=SKY[i]
				var c:Vector2=MID+(item[2]-pan)*zoom
				if c.distance_to(MID)>800:continue
				var baseline:=c.y+56*zoom+17
				if baseline>492:baseline=c.y-56*zoom-8
				if baseline>126 and baseline<493 and (baseline>184 or absf(c.x-560.)<365.):
					words(item[0],c.x,baseline,15,TEAL)
			draw_arc(MID,222,0,TAU,144,Color("506679"),1.5,true)
			draw_arc(MID,38,0,TAU,64,GOLD,1.5,true)
			for i in 4:
				var dir:=Vector2.RIGHT.rotated(i*PI/2)
				draw_line(MID+dir*20,MID+dir*53,GOLD,2)
			var aim:Vector2=SKY[target()][2]-pan
			if aim.length()*zoom>54:
				var dir:=aim.normalized()
				var tip:=MID+dir*192
				draw_colored_polygon(PackedVector2Array([tip,tip-dir.rotated(.45)*21,tip-dir.rotated(-.45)*21]),GOLD)
			words("NASA / JPL",104,147,16,DIM)
			words(SKY[target()][1],104,171,14,DIM)
			words("%.1f×"%zoom,1022,147,24,TEAL)
			caption=("Free observation" if solved else "Find "+tags[progress]+"   •   "+str(progress)+"/3 logged")
			help="Tab Deep Field & galaxies     Mouse aim     Wheel zoom     Space log at 2×"
		"art":
			var art:Dictionary=ART[cursor]
			picture(texture(art.id),MID+pan*zoom,Vector2(910,376),zoom)
			caption=art.title+"   •   "+art.artist+"   •   "+art.date
			words("The Met   /   Open Access",145,131,15,DIM,215)
			words("%02d / %02d"%[cursor+1,ART.size()],1017,131,17,GOLD)
			words(("★  Selected" if cursor in chosen else "Selection  %d/3"%chosen.size()),1006,477,17,TEAL)
			help="← → Browse     Wheel zoom     Mouse pan     Space add or remove     Select three"
		"camera":
			for dx in [-1,1]:
				for dy in [-1,1]:
					var p:=MID+Vector2(dx*414,dy*158)
					draw_line(p,p-Vector2(dx*44,0),WHITE,3)
					draw_line(p,p-Vector2(0,dy*44),WHITE,3)
			caption="%s   •   %d/3 postcards"%[tags[cursor],chosen.size()]
			help="1–3 Choose view     Mouse orbit     Wheel zoom     Space save photo"
		"restore","route":
			var origin:=Vector2(380,133)
			for i in 9:
				var p:=origin+Vector2(i%3,i/3)*120
				draw_rect(Rect2(p,Vector2(116,116)),PANEL)
				if mode=="restore":
					var part:int=values[i]
					var tile:=preview.get_size()/3
					draw_texture_rect_region(preview,Rect2(p,Vector2(116,116)),Rect2(tile*Vector2(part%3,part/3),tile))
					box(p.x+5,p.y+5,22,22,NIGHT)
					words(str(part+1),p.x+16,p.y+22,15,TEAL if part==i else WHITE,22)
				else:
					for k in 4:
						if int(values[i])&(1<<k):
							var d:=Vector2.UP.rotated(k*PI/2)
							draw_line(p+Vector2(58,58),p+Vector2(58,58)+d*61,TEAL,13)
					draw_circle(p+Vector2(58,58),15,GOLD)
				if i==cursor or i in chosen:draw_rect(Rect2(p,Vector2(116,116)),GOLD if i==cursor else TEAL,false,4)
			if mode=="restore":
				picture(preview,Vector2(194,311),Vector2(221,221))
				caption=tags[0]+"   •   Restore the original view"
				help="Arrows move     Space pick one tile, then another to swap"
			else:
				words(tags[0]+"  →",277,198,22,GOLD,180)
				words("→  "+tags[1],838,440,22,GOLD,180)
				caption="Connect both ends using all nine tiles"
				help="Arrows move     Space rotate a connection"
		"music":
			for i in 5:
				var x:=240+i*130
				box(x,216,116,208,TEAL if tick>0 and i==cursor else WHITE)
				words(str(i+1),x+58,389,28,NIGHT)
				words(["C","D","E","G","A"][i],x+58,283,18,PANEL)
				draw_circle(Vector2(x+58,169),10,GOLD if i<progress else PANEL)
			caption=tags[0]+"   •   "+("Listen" if replay>=0 else "Your turn")
			help="1–5 Play notes     Repeat the five notes     H hear again"
		"balance","budget","garden":
			for i in 3:
				var x:=295+i*265
				box(x-106,145,212,285,PANEL)
				words(tags[i],x,189,21,WHITE,188)
				if mode=="garden":
					if values[i]==goals[i]:words("✓",x+76,408,21,TEAL,32)
				else:
					for k in 6:box(x-59,355-25*k,118,18,TEAL if k<values[i] else NIGHT)
					box(x-71,351-25*(goals[i]-1),142,3,GOLD)
				words("%d / %d"%[values[i],goals[i]],x,411,20,GOLD)
				if cursor==i:draw_rect(Rect2(x-106,145,212,285),GOLD,false,3)
			if mode=="garden":
				draw_texture(exhibit_view.get_texture(),Vector2(79,119))
				box(290,464,540,9,PANEL)
				box(468,464,184,9,TEAL)
				draw_circle(Vector2(290+540*meter(),468),12,GOLD)
				caption="Give each plant its water quota"
				help="← → Choose plant     Space water in the green zone"
			else:
				caption="Allocate %d units across the three requests"%int(goals[0]+goals[1]+goals[2])
				help="← → Choose     ↑ ↓ Adjust     Space submit"
		"match":
			var request:=tags[mini(progress,3)].split(":")
			words("Request from "+request[0],560,182,28,WHITE)
			for i in 4:
				var x:=260+i*200
				var item:=tags[values[i]].split(":")
				box(x-90,236,180,142,TEAL if cursor==i else PANEL)
				words("✓" if values[i]<progress else item[1],x,317,22,NIGHT if cursor==i else WHITE,157)
			caption="%d / 4 requests filled"%progress
			help="← → Select the item that fits the request     Space deliver"
		"sport":
			var goal:=250+620*centre()
			box(196,159,728,263,Color("235a56") if key=="Bowl" else PANEL)
			for j in range(11):box(250+j*62,187,2,201,DIM)
			box(goal-59,180,118,218,TEAL)
			draw_texture(exhibit_view.get_texture(),Vector2(79,119))
			words("▼",goal,166,24,GOLD)
			caption="%d / 3 on target"%progress
			help="Space   •   "+tags[0]+" in the green zone"
		"reef":
			box(79,119,962,378,Color("0e4560"))
			draw_texture(exhibit_view.get_texture(),Vector2(79,119))
			for i in 5:
				var p:=fish(i)
				if i in chosen:draw_arc(p,57,0,TAU,56,TEAL,3)
			draw_arc(MID+pan,29,0,TAU,48,WHITE,2)
			caption="%d / 5 reef animals fed"%chosen.size()
			help="Aim with mouse     Space feed each animal once"
	box(-offset.x/canvas_scale,-offset.y/canvas_scale,size.x/canvas_scale,109+offset.y/canvas_scale,NIGHT)
	box(-offset.x/canvas_scale,505,size.x/canvas_scale,145+offset.y/canvas_scale,NIGHT)
	words(cam.room_name.to_upper(),560,38,16,TEAL)
	words(title,560,81,30)
	var controller=cam.pad.active and cam.pad.modern
	if controller:
		help=cam.pad.words(help.replace("Space","A").replace("Mouse","RS").replace("mouse","RS").replace("Wheel","LB / RB").replace("Tab","Y").replace("1–3","← →").replace("L Library","LT + RB Library"))
		if mode=="music":help=cam.pad.words("← ↑ → ↓ A play notes 1–5    Y replay")
	words(cam.pad.words("B CLOSE") if controller else "X   CLOSE",1023,46,16,DIM)
	words(cam.pad.words("X RESTART") if controller else "R   RESTART",104,46,16,DIM)
	words(caption,560,542,21,GOLD)
	words(help,560,585,18)
	words(((cam.pad.words("✓  Activity recorded   •   B return") if controller else "✓  Activity recorded   •   X return") if solved and not (mode=="reef" and feedback!="") else feedback),560,621,17,TEAL)

