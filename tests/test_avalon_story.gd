extends SceneTree
const Book=preload("res://scripts/story/avalon_book.gd")
var failures=0
var m
var s
var phone
var cam
var ui
var d
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()

func check(ok,label):
	if not ok:
		failures+=1
		printerr("FAIL ",label)

func run():
	for i in 12:await process_frame
	m=current_scene
	phone=m.hud.phone
	s=phone.tale
	ui=s.ui
	cam=m.cinema
	await m.hud.start_role("Story")
	check(ui.mode=="intro","live opening")
	ui.cancel()
	d=s.state()
	check(d.photos.size()==1 and s.near("Fairhaven"),"intro reward")
	var spots={}
	for place in Book.MAP:
		var v=Book.MAP[place]
		if v.y>0:continue
		var clear=false
		for offset in [Vector3.ZERO,Vector3.RIGHT*4,Vector3.LEFT*4,Vector3.BACK*4,Vector3.FORWARD*4]:
			var pos=v+offset
			if m.editor.world.water.has_water_cell(Vector2(pos.x,pos.z)):continue
			if m.editor.world.query_aabb(AABB(pos-Vector3(.4,1,.4),Vector3(.8,5,.8))).any(func(o):return o.layer=="structure" and o.visible):continue
			clear=true
		check(clear,"accessible "+place)
		spots[place]=clear
	check(not s.overlapping(),"opening held at present")
	cam.hour=6.99
	s.city().day=1
	s.Life.advance(m,.02)
	s.stage.tick(.01)
	check(s.overlapping() and s.stage.vintage and s.stage.period.visible,"crossing 07:00")
	check(not s.stage.swapped.is_empty(),"traffic changed")
	s.Life.advance(m,.76)
	s.stage.tick(.01)
	check(not s.past() and s.stage.swapped.is_empty(),"traffic restored")
	for who in Book.PEOPLE:
		check(Book.address(who,12)==Book.PEOPLE[who][1] and Book.address(who,23)==Book.PEOPLE[who][0],"schedule "+who)
	for who in ["June","Ruth"]:
		s.outside(Book.MAP[Book.address(who,cam.hour)])
		phone.open("Cast")
		phone.apps.person(who)
		phone.apps.speak(who)
		choose(0)
		s.outside(Book.MAP[Book.PEOPLE[who][5]])
		phone.apps.favor(who)
		check(s.bond(who)>=2 and d.favor[who]==2,"favor "+who)
	for loc in Book.SECRETS:
		s.outside(Book.MAP[loc])
		phone.open("Mysteries")
		phone.apps.discover(loc)
	for tab in ["Home","Story","Messages","Journal","Newspaper","Election","Cast","Mysteries","Casebook","Activities"]:phone.open(tab)
	s.activities.start("switch")
	check(s.destination()==Book.MAP["Signal box"],"activity GPS")
	s.activities.cancel()
	check(s.destination()==Book.MAP.Fairhaven,"restore main GPS")
	phone.close()
	for i in 3:await process_frame
	var count=0
	var ids=[]
	var alt="--alternate" in OS.get_cmdline_user_args()
	var stay="--stay" in OS.get_cmdline_user_args()
	var preserve="--green" in OS.get_cmdline_user_args()
	var p=s.player()
	var expected=0
	for ch in Book.TITLES.size():expected+=Book.script_for(ch).size()
	var games=0
	while not d.end and count<expected:
		var b=s.beat()
		var id=b.id
		print("Investigate ",d.chapter+1," ",id)
		check(not id in ids and b.who in Book.PEOPLE,"unique "+id)
		ids.append(id)
		if b.place!="*" and s.zone=="" and id!="taxi":
			s.outside(Book.MAP[b.place] if Book.MAP[b.place].y==0 else Book.MAP.Union)
		elif s.zone!="":cam.current=Book.MAP[b.place]
		phone.open("Story")
		phone.close()
		match id:
			"job":
				investigate()
				check(phone.page=="Jobs","job gate")
				s.Life.pay(m,"Retail",60)
			"service":
				if alt:
					p.fresh_catch=["Bream","Bream"]
					p.inventory.Bream=2
					phone.sell()
					phone.sell()
					check(d.fish==2,"supply path")
				else:
					cam.interior(m.editor.world.get_object("pier_sushi"))
					p.career="Restaurant"
					phone.work("Restaurant")
					for i in 3:phone.apps.serve()
					check(d.orders>=3,"restaurant path")
			"case":
				if alt:
					s.trade().book("pier_fishing").fish=20
					p.career="Delivery"
					phone.work("Delivery")
					for loc in ["pier_fishing","pier_sushi"]:
						cam.current=m.life.graph.get_point_position(m.life.locations[loc])
						cam.speed=0.
						cam.drive_shift()
					s.outside(Book.MAP["Eddie’s"])
				else:
					var fish=load("res://scripts/world/open_fishing.gd").new()
					fish.deliver(cam,"Bream","fish",2)
					fish.free()
				check(p.inventory.has("Sealed railway case"),"case recovered")
			"verify":
				investigate()
				var field=phone.rows.find_children("*","LineEdit",false,false)[0]
				field.text=p.get("name","Alex")
				phone.rows.get_child(-1).pressed.emit()
			"radio","missing","bells":
				s.wait_dawn()
				s.stage.tick(.1)
				check(s.overlapping(),"dawn "+id)
			"taxi":
				s.outside(Book.MAP["Cab rank"])
				investigate()
				check(cam.shift.get("story",false),"passenger")
				cam.current=Book.MAP["Bell Street"]
				cam.speed=0.
				cam.drive_shift()
				check(d.get("fare",false),"address")
			"train":
				investigate()
				for z in [-103.,-176.]:
					cam.current.z=z
					s.move_special(.016)
				check(d.get("rail",false),"railway restored")
			"lease":
				if alt:
					investigate()
					for n in phone.rows.get_children():
						if n is Button and n.text=="Start tenants’ petition":n.pressed.emit()
					for key in ["Record shop","Grocer","Exchange"]:
						check(s.destination()==Book.MAP[key],"petition gps")
						s.outside(s.destination())
						investigate()
					s.outside(Book.MAP.Fern)
				else:phone.apps.buy()
			"build","future":
				if id=="build" or d.ballot=="mayor":
					investigate()
					for i in 3:
						for n in phone.rows.get_children():
							if n is Button and n.text.begins_with("Build   /"):
								n.pressed.emit()
								break
			"poll":
				investigate()
				phone.apps.ballot("green" if preserve else ("vale" if alt else "mayor"))
			"rescue":
				investigate()
				cam.current=Book.MAP["Platform 7"]
		if ui.mode!="talk":investigate()
		if b.has("game"):
			check(ui.mode=="field","opened instrument "+id)
			if ui.mode!="field":break
			if games==0:
				ui.cancel()
				check(s.beat().id==id and not d.get("solved",{}).has(id),"left puzzle without solving")
				investigate()
			var kit=ui.overlay.get_child(0)
			if games<5:await process_frame
			solve(kit)
			games+=1
			check(d.solved.get(id,false),"solved "+id)
		if s.PUZZLES.has(id):choose(s.PUZZLES[id][2])
		if ui.mode!="talk":
			check(false,"no dialogue at "+id+" • "+phone.page)
			break
		if id=="belong":check(s.ending_options().size()==4,"hidden option")
		choose((1 if stay else (0 if preserve else (2 if alt else 3))) if id=="belong" else (1 if id=="vote3" or (alt and b.has("lead") and b.options.size()) else 0))
		check(d.end or s.beat().id!=id,"advanced "+id)
		if failures>4:break
		count+=1
		if d.chapter==7 and d.index==0:
			check(s.save_slot(),"save chapter eight checkpoint")
		if count%10==0:await process_frame
	check(d.end and d.future==("green" if preserve else ("vale" if alt else "mayor")),"persistent decisions")
	check(d.belong==("present" if stay else ("home" if preserve else ("past" if alt else "bridge"))),"independent ending")
	check(d.bays.size()==3 and d.get("saved_shop",false),"restoration and business")
	check(count==expected and d.get("reports",[]).size()==Book.Cases.FILES.size(),"all cases complete")
	print("Encounters ",count," • field tasks ",games)
	if d.end:
		ui.cancel()
		check(s.save_slot(),"autosave")
		await s.reload_slot(s.AUTO)
		for i in 6:await process_frame
		check(s.state().end and s.state().evidence.size()>=90 and s.state().mysteries.size()==4 and s.state().future==d.future,"continue saved story")
		check(ui.mode=="","no intro on continue")
		check(s.state().get("reports",[]).size()==Book.Cases.FILES.size(),"casebook restored")
		check(s.state().get("allies",[]).size()==(0 if alt else 8),"choice outcomes restored")
		if stay:
			var resident=s.player()
			check(not resident.has("lease") and resident.Homes in resident.properties,"permanent home retained")
		check(s.state().buildings.size()==3,"all civic lots built")
		for prefix in ["story_green_","story_arcade_"]:
			for i in 3:
				var uid=prefix+str(i)
				check(m.editor.world.get_object(uid)!=null and m.life.locations.has(uid),"active city lot "+uid)
		audit_roads()
	print("Story failures ",failures)
	quit(failures)



func investigate():
	s.interact()

func choose(index):
	ui.answer(index)

func solve(kit):
	match kit.kind:
		"ask":kit.answer(int(kit.question[5]))
		"trace":
			for i in kit.sequence.size():
				if kit.sequence[i]:kit.flip(i)
			kit.attempt()
		"recall":
			kit._process(10.)
			for item in kit.sequence:kit.press_lamp(item)
		_:
			for i in absi(kit.target.x):kit.nudge(Vector2i(signi(kit.target.x),0))
			for i in absi(kit.target.y):kit.nudge(Vector2i(0,signi(kit.target.y)))
			kit.attempt()

func audit_roads():
	var w=m.editor.world
	var tiles=[]
	var lots=[]
	for o in w.objects.values():
		if o.layer=="road":tiles.append(w.footprint_rect(o))
		if o.layer=="structure":lots.append([o.uid,w.footprint_rect(o)])
	for rect in s.stage.occupied:lots.append(["1928 facade",rect])
	for lot in lots:
		var rect=lot[1].grow(-.03)
		for tile in tiles:
			check(not tile.intersects(rect),"road tile under "+lot[0])
		for route in m.editor.avenues.routes:
			var width=route.width*.5+(1.8 if route.options.walks else 0.)
			for v in route.line:
				var center=Vector2(v.x,v.z)
				if center.distance_to(center.clamp(rect.position,rect.end))<width:
					check(false,"avenue or sidewalk under "+lot[0])
					break
	print("Checked ",lots.size()," lots against ",tiles.size()," tiles and ",m.editor.avenues.routes.size()," avenues")
