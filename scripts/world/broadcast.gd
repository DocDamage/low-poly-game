extends SubViewport
## One silent channel shared by all projection surfaces.
const Street=preload("res://scripts/world/high_street.gd")
const STORES=[
	["Burgers","McDoodles"],["Coffee","Starbuoys"],["Record shop","Vinyl Countdown"],
	["Pizza","Domino Effect"],["Bookshop","Barnes & Fables"],["Donuts","Dunkin' Dodos"]
]
const NOTICES=[
	["MIRAGE MILE","Six shops along the light walk","Look for the counters under the video walls"],
	["CITY LIBRARY","Open a book anywhere","Press L indoors to browse the collection"],
	["NEON PEARL","Take the stage","Press X inside to conduct the light show"],
	["CITY GUIDE","Go upstairs","Use the stairs or Page Up at multi-storey landmarks"]
]
## Shows the player has aired on Channel 3½ (studio.gd); the city screens rerun them as notices.
static var aired:=[]
static var surfaces:={}
var player:=VideoStreamPlayer.new()
var card:=Control.new()
var art:=TextureRect.new()
var lines:=[]
var films:=[]
var remaining:=0.
var check:=0.
var active:=false
var segment:=0
var last:=[-1,-1,-1]
var game
var rng:=RandomNumberGenerator.new()

func _ready():
	size=Vector2i(960,540)
	disable_3d=true
	render_target_update_mode=UPDATE_DISABLED
	add_child(player)
	player.size=Vector2(size)
	player.expand=true
	player.volume_db=-80
	player.finished.connect(func():remaining=0.)
	add_child(card)
	card.size=Vector2(size)
	for i in 3:
		var stripe:=ColorRect.new()
		card.add_child(stripe)
		stripe.size=Vector2(960,540) if i==0 else Vector2(960,12)
		stripe.position.y=[0,38,490][i]
	card.add_child(art)
	art.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	art.size=Vector2(960,540)
	art.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	for i in 3:
		var line:=Label.new()
		card.add_child(line)
		line.position=Vector2(54,[112,202,350][i])
		lines.append(line)
	var folder:=preload("res://scripts/world/screen.gd").movie_folder()
	if DirAccess.dir_exists_absolute(folder):
		for file in DirAccess.get_files_at(folder):
			if file.get_extension().to_lower()=="ogv":films.append(folder.path_join(file))
	segment=rng.randi_range(0,2)

func nearby()->bool:
	var cam=game.cinema
	if cam.room:return cam.room_kind=="Landmark" and (cam.fitout.key in ["Pearl","Mile"] or (cam.fitout.key=="Cosmos" and cam.fitout.index==1))
	for site in get_tree().get_nodes_in_group("broadcast_sites"):
		if site.is_visible_in_tree() and site.global_position.distance_to(game.soundscape.focus)<440:return true
	return false

func _process(dt):
	check-=dt
	if check<=0:
		check=.6
		active=nearby()
		if not active:
			player.stop()
			remaining=0
			render_target_update_mode=UPDATE_DISABLED
	for surface in surfaces.values():
		if surface.get_shader_parameter("on_air")!=active:
			surface.set_shader_parameter("feed",get_texture() if active else null)
			surface.set_shader_parameter("on_air",active)
	if not active:return
	remaining-=dt
	if remaining<=0:advance()

func pick(count:int)->int:
	var index:=rng.randi_range(0,count-1)
	if last[segment]==index:index=(index+1)%count
	last[segment]=index
	return index

func advance():
	player.stop()
	segment=(segment+1)%3
	if segment==0 and films.size():
		var stream:=VideoStreamTheora.new()
		stream.file=films[pick(films.size())]
		player.stream=stream
		player.play()
		if player.is_playing():
			var dim:=player.get_video_texture().get_size()
			if dim.x>0 and dim.y>0:
				player.size=dim*minf(size.x/dim.x,size.y/dim.y)
				player.position=(Vector2(size)-player.size)*.5
			card.hide()
			render_target_update_mode=UPDATE_ALWAYS
			remaining=17.
			return
	if segment==0:segment=1
	remaining=8.
	card.show()
	render_target_update_mode=UPDATE_ONCE
	var copy:Array
	var colors:=[Color("101937"),Color("56e9df")]
	art.texture=null
	for label in lines:label.visible=segment==1
	if segment==1:
		var pool:Array=NOTICES+aired
		copy=pool[pick(pool.size())]
	else:
		var store:Array=STORES[pick(STORES.size())]
		art.texture=Street.artwork(store[0],store[1],rng.randf()<.4)
		for i in 3:card.get_child(i).color=Color("100e18")
		return
	for i in 3:
		card.get_child(i).color=colors[0 if i==0 else 1]
		var label:Label=lines[i]
		label.text=copy[i]
		var w:=ThemeDB.fallback_font.get_string_size(copy[i],HORIZONTAL_ALIGNMENT_LEFT,-1,64).x
		label.add_theme_font_size_override("font_size",mini([39,80,29][i],int(64*850/w)))
		label.modulate=colors[1] if i==0 else Color.WHITE
