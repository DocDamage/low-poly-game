extends Control
## The finder is drawn on the HUD, outside the camera's 3D viewport. Only
## the small JPEG print travels in the save file. Keep one best print per site.
const Book=preload("res://scripts/story/avalon_book.gd")
const ROLLS=[
	["Fairhaven","Exchange","Union"],
	["Council","Lyric","Fern"],
	["Quad","Stacks","Eddie’s"]
]
const FOCUS_TIME=.5
const SITES={"Quad":"avalon_Quad","Council":"avalon_Capitol","Lyric":"avalon_Lyric"}
var camera: Camera3D
var shutter="Q"
var focus=0.
var angle=180.
var point=Vector2.ZERO
var direction=""
var location=""

func setup(hud):
	mouse_filter=MOUSE_FILTER_IGNORE
	hud.add_child(self)
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	hide()

func reset():
	location=""
	focus=0.
	hide()

func aim(story, place:String, delta:float):
	if story is Node:shutter=story.cam.pad.prompt("Q ").strip_edges()
	if place!=location:
		focus=0.
		location=place
	camera=story.hud.ed.rig.camera
	var site=story.hud.ed.world.get_object(SITES.get(place,Book.ROOMS.get(place,"")))
	if not site:
		reset()
		return
	var subject:Vector3=site.position+Vector3.UP*site.size.y*site.scale.y*.38
	var local=camera.to_local(subject).normalized()
	angle=rad_to_deg(local.angle_to(Vector3.FORWARD))
	if absf(local.x)>absf(local.y) or local.z>=0:
		direction="Turn right" if local.x>0 else "Turn left"
	else:direction="Look up" if local.y>0 else "Look down"
	if local.z<0:point=camera.unproject_position(subject)/camera.get_viewport().get_visible_rect().size
	else:point=Vector2(-1,-1)
	focus=minf(FOCUS_TIME,focus+delta) if angle<=8. else 0.
	show()
	queue_redraw()

func hint() -> String:
	if angle>8.:return "%s   •   %d° off center"%[direction,roundi(angle)]
	if focus<FOCUS_TIME:return "Hold the dot in the ring"
	return shutter+"   •   Take photo   /   %d pts"%score()

func score() -> int:
	return roundi(100.-angle*6.)

func _draw():
	var center=size*.5
	var focal=size.y*.5/tan(deg_to_rad(camera.fov*.5))
	var r=focal*tan(deg_to_rad(8.))
	var ready=focus>=FOCUS_TIME
	var tint=Color("76ffbf") if ready else Color("ffcb77")
	for i in 4:
		var side=Vector2.from_angle(PI*.5*i+PI*.25)*sqrt(2.)
		var corner=center+side*r*1.2
		var path=[corner-Vector2.RIGHT*side.x*22,corner,corner-Vector2.DOWN*side.y*22]
		draw_polyline(path,Color("0d1924"),5.,true)
		draw_polyline(path,tint,2.,true)
	draw_arc(center,r,0.,TAU,72,Color("ffffff78"),1.5,true)
	if focus>0:draw_arc(center,r,-PI*.5,TAU*focus/FOCUS_TIME-PI*.5,72,tint,4.,true)
	draw_circle(center,3.,Color.WHITE)
	draw_circle(point*size,8.,Color("142735"))
	draw_circle(point*size,5.,tint)

func capture() -> String:
	if DisplayServer.get_name()=="headless":return ""
	var img=camera.get_viewport().get_texture().get_image()
	if not img or img.is_empty():return ""
	img.resize(420,maxi(1,roundi(420.*img.get_height()/img.get_width())),Image.INTERPOLATE_LANCZOS)
	return Marshalls.raw_to_base64(img.save_jpg_to_buffer(.86))

static func album(phone, prints:Dictionary):
	phone.note("CONTACT SHEET    /    %d of 9"%prints.size(),true)
	for place in prints:
		var frame=prints[place]
		if frame.jpg!="":
			var img=Image.new()
			if img.load_jpg_from_buffer(Marshalls.base64_to_raw(frame.jpg))==OK:
				var photo=TextureRect.new()
				photo.texture=ImageTexture.create_from_image(img)
				photo.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
				photo.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				photo.custom_minimum_size.y=145.
				phone.rows.add_child(photo)
		phone.note("%s   /   %s   •   Day %d   •   %d pts"%[place,frame.era,frame.day,frame.score])
