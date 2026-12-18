extends SceneTree
## Full field quest, shared save and Blender scenes without the local city art.
const Trips=preload("res://scripts/expedition/expedition.gd")
const Case=preload("res://scripts/expedition/dead_letters.gd")
const Motor=preload("res://scripts/world/parkour.gd")
const MAP="res://build/Examples/NewAvalon.world.json"

class Shell extends Control:
	var hud=self
	var ed=self
	var history=self
	var cam=self
	var tale=self
	var world=self
	var rig=self
	var pad=self
	var activities=self
	var parkour:=Motor.new()
	var swim:={"active":false,"depth":0.}
	var water:=WaterMap.new()
	var camera:=Camera3D.new()
	var avatar:=Node3D.new()
	var mode="Walk"
	var expedition
	var player_data:={"cash":0,"needs":{},"transactions":[]}
	var story:={"evidence":[],"votes":0,"index":9}
	var bonds:={}
	var kitchen:={"reserve":0,"closed":true}
	var city:={}
	var current:=Vector3.ZERO
	var start_screen
	var movie
	var trail
	var activity
	var stage
	var room
	var zone:=""
	var target:=""
	var door_uid:=""
	var contact:=""
	var side:=""
	var shift:={}
	var page:="Home"
	var buttons:={}
	var hour:=12.
	var jump_y:=0.
	var lift:=0.
	var heading:=0.
	var pitch:=0.
	var sensitivity:=1.
	var invert:=false
	var held:={}
	var velocity:=Vector3.ZERO
	var texts:=[]
	var dirty_count:=0
	func reset():held.clear()
	func foot_camera(_dt,_basis,_p,_road,_sprint):pass
	func outside(p):current=p
	func stick(_axis):return Vector2.ZERO
	func jump():return held.has(JOY_BUTTON_A)
	func sprint():return held.has(JOY_BUTTON_LEFT_STICK)
	func trade():return self
	func book(_id):return kitchen
	func past():return false
	func active():return true
	func state():return story
	func dirty():dirty_count+=1
	func player():return player_data
	func run():return {}
	func mark_dirty():pass
	func news(s):texts.append(s)
	func send(_who,words):texts.append(words)
	func adjust(who,value):bonds[who]=value
	func close():hide()
	func open(tab):
		page=tab
		show()
		buttons.clear()
		expedition.app.show(page)
	func note(words,_accent=false):texts.append(words)
	func action(words,callback):buttons[words]=callback

var failures:=0
var checks:=0
var shell:=Shell.new()
var trips:=Trips.new()

func check(test:bool,detail:String):
	checks+=1
	if not test:
		failures+=1
		printerr("FAIL ",detail)

func _initialize():
	run.call_deferred()

func press_e(t):
	var key:=InputEventKey.new()
	key.pressed=true
	key.keycode=KEY_E
	t.cave_input(key)

## Pump Room diggings: the gate prompt, entering, saving inside, reloading and climbing out.
## Without the Voxel Tools add-on the gate must stay sealed instead.
func diggings(t):
	var wing_cfg:Dictionary=t.Wing.config()
	check(not wing_cfg.is_empty(),"diggings config")
	t.enter(2,{"room":"pump_room"})
	var gate:Vector3=t.Wing.v3(wing_cfg.gate)
	var center:Vector3=t.Chart.center("pump_room")
	t.cave.feet=center+(gate-center).normalized()*(t.Chart.radius("pump_room")-1.5)
	check(t.wing_gate_near(),"diggings gate prompt in the Pump Room")
	press_e(t)
	t.step(.016)
	if not t.Wing.available():
		check(not t.wing,"diggings sealed without the add-on")
		t.surface()
		return
	check(t.wing and t.wing.camera.current,"climb down into the diggings")
	for n in 600:
		if t.wing.loaded():break
		t.step(1./60.)
		await physics_frame
	check(t.wing.loaded(),"diggings rock loads")
	for n in 30:
		t.step(1./60.)
		await physics_frame
	var saved=JSON.parse_string(JSON.stringify(t.cave.snapshot()))
	check(saved.has("wing"),"save records the diggings")
	t.release()
	await process_frame
	t.resume({"survey":saved})
	check(t.wing!=null,"reload returns to the diggings")
	for n in 600:
		if t.wing.loaded():break
		t.step(1./60.)
		await physics_frame
	t.wing.body.position=t.wing.entry+Vector3.DOWN*1.4
	t.step(1./60.)
	await physics_frame
	press_e(t)
	t.step(1./60.)
	check(not t.wing and t.cave and t.cave.camera.current and t.cave.room=="pump_room","climb back to the Pump Room")
	for n in 120:
		if t.closing.is_empty():break
		t._close_wings()
		await process_frame
	check(t.closing.is_empty(),"diggings saved and freed")
	t.surface()

func road_grid():
	var grid=preload("res://scripts/world/road_height_index.gd").new()
	var routes=[{"line":[Vector3(-24,1.2,-35),Vector3(-4,2.3,-12),Vector3(4,1.1,-3)],"width":16.},
		{"line":[Vector3(5,4.,4),Vector3(37,0.,20),Vector3(4,7.,-3)],"width":8.}]
	grid.rebuild(routes)
	for x in range(-48,48):
		for z in range(-48,48):
			var p=Vector2(x,z)
			var best=INF
			var height=null
			for route in routes:
				for v in route.line:
					var gap=p.distance_to(Vector2(v.x,v.z))
					if gap<best and gap<route.width*.5:
						best=gap
						height=v.y
			if grid.height_at(p)!=height:
				check(false,"road deck changed at "+str(p))
				return
	check(true,"9216 road, bridge and land samples agree")
	grid.rebuild([])
	check(grid.height_at(Vector2(-24,-35))==null,"no stale bridge on rebuild")

func run():
	road_grid()
	var layout=JSON.parse_string(FileAccess.get_file_as_string(MAP))
	root.add_child(shell)
	shell.add_child(shell.avatar)
	shell.add_child(shell.camera)
	shell.size=Vector2(1500,900)
	shell.city=layout.city
	shell.city.citizen=true
	shell.water.from_dict(layout.water,layout.world.size[0])
	shell.city.day=1
	shell.hide()
	trips.setup(shell)
	trips.sync()
	check(trips.enabled() and trips.lots.models.size()==7,"seven Blender models")
	for prop in trips.lots.models.values():
		var asset=prop.instantiate()
		check(asset is MeshInstance3D or asset.find_children("*","MeshInstance3D",true,false).size()>0,"imported prop geometry")
		asset.free()
	for site in trips.Scenery.DISTRICTS:
		var pos:=trips.letters.place(site,9.)
		check(not shell.water.has_water_cell(Vector2(pos.x,pos.z)) and trips.lots.road_clear(pos),"dry travel apron "+site)
	for tab in ["Expeditions","Neighborhoods","B-Sides","Dive log"]:
		shell.open(tab)
		check(not shell.buttons.is_empty(),tab+" actions")
		shell.close()
	for i in 3:
		trips.travel(Case.GATES[i])
		check(trips.gate_near()==i and trips.interact(),"approach and enter "+Case.GATES[i])
		check(trips.cave.camera.current and trips.cave.landmark==trips.Chart.GATES[i],"current camera")
		shell.open("Cave survey")
		check(shell.buttons.size()==20,"all chambers and nearest exit")
		shell.close()
		var saved=JSON.parse_string(JSON.stringify(trips.cave.snapshot()))
		trips.release()
		trips.resume({"survey":saved})
		check(trips.cave.landmark==trips.Chart.GATES[i],"gate reload")
		var key:=InputEventKey.new()
		key.pressed=true
		key.keycode=KEY_E
		trips.cave_input(key)
		trips.step(.016)
		check(not trips.cave and shell.camera.current,"return camera to street")
	await diggings(trips)
	trips.travel("New Haven Green")
	trips._process(.01)
	check(trips.interact() and trips.letters.data.opened,"postbag starts investigation")
	for i in 4:
		while not trips.letters.done(i):
			var step:=trips.letters.phase(i)
			var target:=trips.letters.objective()
			check(target.kind=="dive" and target.index==i,"dive order")
			shell.current=target.pos
			var actual:=shell.water.water_depth(Vector2(shell.current.x,shell.current.z))
			check(target.depth>=4. and target.depth<actual-.9,"target reachable above lake bed")
			check(not trips.interact(),"no dry pickup")
			shell.swim={"active":true,"depth":target.depth,"hint":"Dive"}
			trips._process(.01)
			check(trips.interact(),"dive interaction")
			shell.swim={"active":false,"depth":0.}
			check(trips.letters.resolve(target).is_empty(),"no repeated salvage")
			if trips.letters.phase(i)==step:
				quit(1)
				return
		var task:=trips.letters.objective()
		check(task.kind=="room" and task.index==i,"cave story step")
		trips.travel(task.site)
		trips.enter(Case.GATE_FOR[i],{"room":task.cave})
		trips._process(.01)
		check(trips.cave.landmark==task.cave and trips.interact(),"interact at "+task.cave)
		if i in [1,2]:
			trips.answer(2)
			check(not trips.letters.data.rooms.has(task.cave),"retry wrong answer")
			trips.interact()
			trips.answer(1 if i==1 else 0)
		check(trips.letters.data.rooms.has(task.cave),"record cave evidence")
		trips.surface()
		var record=JSON.parse_string(JSON.stringify(trips.letters.data))
		var recovered:=Case.new()
		recovered.setup(record,shell.city.expedition_sites,shell.water)
		check(recovered.objective()==trips.letters.objective(),"restore case after "+task.cave)
	var fork=trips.letters.data.duplicate(true)
	trips.travel("Wooster Square")
	check(trips.interact(),"delivery choice")
	trips.answer(0)
	check(shell.story.votes==1 and shell.bonds.get("Nia")==2,"public testimony")
	check(shell.player_data.cash==1205,"unique salvage, survey and delivery payments")
	trips.letters.apply_story(shell)
	check(shell.story.votes==1 and shell.story.index==9,"old campaign progress preserved")
	var private_route:=Case.new()
	private_route.setup(fork,shell.city.expedition_sites,shell.water)
	private_route.resolve(private_route.objective(),1)
	shell.story.erase("letters_outcome")
	private_route.apply_story(shell)
	private_route.apply_story(shell)
	check(shell.kitchen.reserve==350 and not shell.kitchen.closed and shell.bonds.get("Kit")==2,"private outcome once")
	check(private_route.objective().is_empty() and trips.letters.objective().is_empty(),"both endings")
	shell.city={}
	trips.sync()
	check(not trips.enabled(),"no leftover expedition after map change")
	shell.free()
	print("Expedition integration • ",checks," checks • failures ",failures)
	quit(failures)
