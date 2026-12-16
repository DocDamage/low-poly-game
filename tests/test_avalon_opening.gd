extends SceneTree
## Run without a display or the licensed meshes, radio and example city.
## The real stage builds the props and the real resident rig poses empty pivots.
const Stage=preload("res://scripts/story/avalon_stage.gd")
const View=preload("res://scripts/story/story_view.gd")

class StandIn extends "res://scripts/world/resident.gd":
	func piece(parent:Node3D,_key:String,at:Vector3) -> MeshInstance3D:
		var pivot=MeshInstance3D.new()
		parent.add_child(pivot)
		pivot.position=at
		return pivot

class Hud extends Control:
	var ed:Node3D
	var start_screen
	var neighborhood:=Control.new()

class Editor extends Node3D:
	var rig={"camera":Camera3D.new()}

class Phone extends Control:
	var movie

var stage=Stage.new()
var hud=Hud.new()
var ui=View.new()
var phone=Phone.new()
var cam={"room":Node3D.new(),"room_kind":"Homes","mode":"Walk","avatar":Node3D.new(),"vehicle":null,"activity":null}
var main
var radio:
	get:return self
var reports=[]
var preference="auto"
var opening_mix=false
var completions=[]
var errors:=0
var stopped:=0

func _person(index,child,appearance,job=""):
	var actor=StandIn.new()
	actor.build(index,child,appearance,job)
	return actor

func _box(parent,size,at,_color,_glow):
	var prop=stage.group(parent,at)
	prop.scale=size
	return prop

func state():return {"appearance":{"style":6}}
func player():return {"name":"Mira","style":6}
func personalize(words):return words.replace("{you}",player().name)
func story_report(clip):reports.append(clip)
func stop_story():stopped+=1
func play(_event,_at,_group,_level):pass
func opening_done(replay):completions.append(replay)

func _initialize():
	run.call_deferred()

func check(ok,what):
	if not ok:
		errors+=1
		printerr("FAIL ",what)

func run():
	main={"life":self,"soundscape":self}
	hud.ed=Editor.new()
	root.add_child(hud.ed)
	root.add_child(hud)
	hud.add_child(phone)
	hud.add_child(hud.neighborhood)
	hud.add_child(ui)
	hud.size=Vector2(1280,720)
	var camera:Camera3D=hud.ed.rig.camera
	hud.ed.add_child(camera)
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.near=.37
	camera.position=Vector3(3,4,5)
	camera.fov=67.
	hud.ed.add_child(stage)
	stage.story=self
	stage.life=self
	stage.goat=stage.group(stage)
	hud.ed.add_child(cam.avatar)
	hud.ed.add_child(cam.room)
	cam.room.position=Vector3.UP*1200.
	ui.setup(self)
	ui.opening()
	var movie=ui.movie
	if ResourceLoader.exists("res://data/story/opening/bwv847.ogg"):
		check(movie.mix.score.playing and opening_mix,"intro score loaded and background paused")
		if movie.mix.score.stream.resource_path.ends_with("bwv847.ogg"):
			check(absf(movie.mix.score.stream.get_length()-movie.mix.duration)<.04,"synth edit covers all cuts")
	var seen=[]
	var cues=[]
	var last_pos:=Vector3.INF
	for frame in 1400:
		if not phone.movie:break
		if movie.shot==6:hud.size=Vector2(800,450)
		var cut=movie.CUTS[movie.shot]
		if cut.id not in seen:
			seen.append(cut.id)
			if cut.id in movie.mix.TAKES:cues.append(movie.mix.played)
			await process_frame
			check(movie.titles.title.visible==(cut.id=="title"),"title timing")
			if cut.get("who","")=="{you}":check(movie.titles.speaker.text=="MIRA","custom name")
			if cut.has("line"):
				var text=movie.titles.dialogue
				check(text.position.y+text.size.y<=hud.size.y and text.position.y>=hud.size.y*.72,"caption safe area "+cut.id)
		check(camera.global_transform.is_finite() and camera.fov>=24 and camera.fov<=70,"camera "+cut.id)
		check(camera.projection==Camera3D.PROJECTION_PERSPECTIVE,"perspective")
		var subject={"rent":movie.june,"cake":movie.june,"lost":movie.hero,"driver":movie.frank,
			"denial":movie.hero,"again":movie.frank,"exposure":movie.hero}.get(cut.id)
		if subject:
			var eyes=camera.to_local(subject.head.to_global(Vector3(0,.16,-.18)))
			var height=-2.*eyes.z*tan(deg_to_rad(camera.fov*.5))
			var screen=Vector2(.5,.5)+Vector2(eyes.x*hud.size.y/hud.size.x,-eyes.y)/height
			check(eyes.z<0. and Rect2(.18,.18,.64,.49).has_point(screen),"eye framing "+cut.id)
		if cut.id in ["driver","handoff","denial"]:
			if last_pos.is_finite():check(last_pos.distance_to(movie.paper.position)<.19,"print jumps between hands")
			last_pos=movie.paper.position
		if cut.id=="print":check(movie.plate.scale.is_finite(),"photo scale")
		ui.tick(.05)
	check(seen.size()==movie.CUTS.size() and not phone.movie,"all cuts and natural completion")
	check(reports.is_empty(),"no synthesized radio clips")
	check(cues==["morning","goat","vote","june","lost","driver","denial","again","print"],"nine human take slots")
	check(not opening_mix,"release music on completion")
	check(completions==[false] and stopped==1,"finish once")
	check(camera.position==Vector3(3,4,5) and is_equal_approx(camera.near,.37) and camera.fov==67. and camera.projection==Camera3D.PROJECTION_ORTHOGONAL,"restore camera")
	check(stage.visible and cam.avatar.visible,"restore stage and avatar")
	ui.opening(true)
	# Silent PCM stands in for an actor only in this test. Exercise the actual
	# cue player and sidechain without requiring anyone's personal recordings.
	var take=AudioStreamWAV.new()
	var pcm=PackedByteArray()
	pcm.resize(22050*4)
	take.format=AudioStreamWAV.FORMAT_16_BITS
	take.mix_rate=22050
	take.data=pcm
	var mix=ui.movie.mix
	mix.takes["morning"]=take
	ui.tick(2.65)
	check(ui.shot==1 and is_equal_approx(ui.phase,.25),"carry frame remainder")
	ui.tick(.12)
	check(mix.speech.playing and mix.duck>.9,"actor cue and music duck")
	ui.movie.titles.skip_button.pressed.emit()
	ui.cancel()
	check(not mix.speech.playing and not mix.score.playing and not opening_mix,"skip stops both players")
	check(completions==[false,true] and stopped==2 and not phone.movie,"skip replay once")
	preference="off"
	ui.opening(true)
	ui.movie.mix.takes["morning"]=take
	ui.tick(2.45)
	check(not ui.movie.mix.speech.playing and not ui.movie.mix.score.playing,"respect audio preference")
	ui.clear()
	check(completions==[false,true] and stopped==3 and stage.visible,"unload without rewards")
	await process_frame
	check(hud.ed.get_child_count()==4,"no leaked sets")
	# Three rapid skip/replays finish faster than the mixer drains stopped streams.
	await create_timer(.45).timeout
	print("Opening shots ",seen.size()," • failures ",errors)
	quit(errors)
