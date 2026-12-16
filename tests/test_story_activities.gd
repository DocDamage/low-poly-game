extends SceneTree
## Asset-independent exercises for Story's optional activities.
const Games=preload("res://scripts/story/activities.gd")
const Book=preload("res://scripts/story/avalon_book.gd")
const Life=preload("res://scripts/world/citizen_life.gd")
const Board=Games.Switchboard

class Phone extends Control:
	var rows=VBoxContainer.new()
	var apps=self
	var movie
	var target="prior"
	var games
	func clear_navigation():target=""
	func _ready():add_child(rows)
	func action(label,callback):
		var b=Button.new()
		b.text=label
		b.pressed.connect(callback)
		rows.add_child(b)
		return b
	func note(_text,_accent=false):pass
	func change(_message):open("Activities")
	func walk():hide()
	func open(_tab):
		for child in rows.get_children():
			rows.remove_child(child)
			child.queue_free()
		show()
		games.show_page()

class Hud extends Control:
	var ed

class Street extends Node3D:
	var mark=Node3D.new()
	func _ready():add_child(mark)
	func group(parent):
		var item=Node3D.new()
		parent.add_child(item)
		return item
	func signpost(parent,_title,_pos,_scale):
		var label=Label3D.new()
		parent.add_child(label)
		return label
	func block(_node,_dims,_pos,_color,_glow):pass
	func motor(parent):group(parent)

class Driver extends Node:
	var mode="Walk"
	var shift={}
	var current=Vector3.ZERO
	var vehicle
	var speed=0.
	var heading=0.
	var steering=0.
	var car_yaw=0.
	var room
	func enter(kind):mode=kind

var cam=Driver.new()
var camera=Camera3D.new()
var stage=Street.new()
var hud=Hud.new()
var phone=Phone.new()
var games=Games.new()
var story={"intro":true,"chapter":0,"index":1}
var world={"day":2}
var person={"cash":100,"fuel":100}
var failures=0
var dirty_calls=0
var process_priority=0
var contact="Frankie"
var side="Cab rank"
var zone=""
var driving=false

func active():return true
func state():return story
func city():return world
func player():return person
func past():return true
func dirty():dirty_calls+=1
func notify(_text):pass
func near(place,radius):return cam.current.distance_to(Book.MAP[place])<radius
func get_object(uid):
	if uid=="":return null
	return {"position":cam.current+Vector3.FORWARD*20.,"size":Vector3(5,10,5),"scale":Vector3.ONE}

func check(ok,label):
	if not ok:
		failures+=1
		printerr("FAIL ",label)

func _initialize():exercise.call_deferred()

func exercise():
	Life.begin(world,person)
	for n in [cam,camera,stage,hud]:root.add_child(n)
	hud.ed={"rig":{"camera":camera},"world":self}
	hud.add_child(phone)
	phone.games=games
	phone.add_child(games)
	games.setup(self)
	check(games.target_place()=="" and not story.has("activities"),"old saves stay untouched")
	phone.open("Activities")
	check(phone.rows.get_child_count()==11,"all eleven activity destinations")
	test_lap()
	await test_camera()
	await test_switchboard()
	await test_crane()
	check(story.chapter==0 and story.index==1 and dirty_calls>10,"independent saves")
	check(story.activities.records.size()==4,"four records")
	print("Story activity failures ",failures)
	quit(failures)

func test_lap():
	cam.current=Book.MAP["Cab rank"]
	games.start("lap")
	check(side=="" and contact=="" and phone.target=="","tracking priority")
	games.interact()
	check(cam.mode=="Drive" and games.target_place()=="East Turn","loaner at the start")
	cam.current=Book.MAP["East Turn"]
	games._process(.01)
	check(games.target_place()=="Cab rank","jump reset")
	cam.current=Book.MAP["Cab rank"]
	games.interact()
	story=JSON.parse_string(JSON.stringify(story))
	games._process(.01)
	check(games.target_place()=="Cab rank","reload restages a drive")
	for attempt in 3:
		games.interact()
		phone.show()
		games._process(120.)
		phone.hide()
		for place in Games.Circuit.COURSE:
			check(games.target_place()==place,"gate "+place)
			var dest=games.circuit.gate.position
			var seconds=cam.current.distance_to(dest)/(10. if attempt==0 else 15.)
			cam.current=dest
			games._process(seconds)
		check(games.target_place()=="" and games.record("lap").splits.size()==5,"timed finish")
		check(person.cash==(170 if attempt==0 else 200),"daily payout capped with top-up")
		if attempt<2:games.start("lap")
	check(person.transactions.size()==2 and games.record("lap").best<85.,"fastest lap and ledger")
	cam.mode="Walk"

func test_camera():
	for roll in Games.Finder.ROLLS:
		games.start("camera")
		for place in roll:
			check(games.target_place()==place,"postcard marker "+place)
			cam.current=Book.MAP[place]
			camera.global_position=cam.current+Vector3.UP*3.8
			camera.rotation.y=PI
			games._process(1.)
			games.interact()
			check(games.target_place()==place,"reject backward photo")
			camera.rotation.y=0.
			games._process(.1)
			games.interact()
			check(games.target_place()==place,"hold focus")
			games._process(.5)
			await process_frame
			games.interact()
			story=JSON.parse_string(JSON.stringify(story))
	check(games.record("camera").best==300 and person.cash==270,"three rolls, one daily payout")
	check(story.activities.prints.size()==9 and story.activities.prints.Union.era=="1928","contact sheet across saves")

func test_switchboard():
	for i in 100:
		var board=Board.layout(i)
		check(Board.powered(board).size()==16,"solvable puzzle")
		var deal=Board.deal()
		check(Board.powered(deal.tiles).size()<16 and deal.par>=10,"shuffled starting position")
	cam.current=Book.MAP["Signal box"]
	games.start("switch")
	var solved=Board.layout(43)
	var tiles=solved.duplicate()
	for i in 3:tiles[0]=Board.rotate_tile(tiles[0])
	games.run().tiles=tiles
	games.run().par=1
	story=JSON.parse_string(JSON.stringify(story))
	phone.open("Activities")
	var grid=phone.rows.find_children("*","GridContainer",false,false).front()
	await process_frame
	grid.get_child(0).pressed.emit()
	check(games.run().is_empty() and games.record("switch").best==0 and person.cash==305,"solve reloaded board at par")

func test_crane():
	cam.current=Book.MAP.Wharf
	games.start("crane")
	await process_frame
	var control=phone.rows.get_child(1)
	control.release()
	control._process(.1)
	story=JSON.parse_string(JSON.stringify(story))
	phone.open("Activities")
	control=phone.rows.get_child(1)
	for i in 40:control._process(.02)
	check(games.run().tried==1 and games.run().points==0,"miss survives reload during fall")
	for i in 7:
		var data=games.run()
		var fall=sqrt((control.support().y-43.)/370.)
		data.phase=-atan(control.rate()*.14*fall)
		control.release()
		control.release()
		for tick in 40:control._process(.02)
	check(games.run().is_empty() and games.record("crane").best==700 and person.cash==340,"seven precise releases and one miss")
	world.day+=1
	games.start("crane")
	control=phone.rows.get_child(1)
	for i in 8:control.land(150.)
	check(person.cash==375 and games.record("crane").best==800,"next-day prize and personal best")
