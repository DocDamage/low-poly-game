extends Node3D
var player:=VideoStreamPlayer.new()
var screen:=MeshInstance3D.new()
var caption:=Label3D.new()
var paint:=ShaderMaterial.new()
var video:Texture2D
var folder:=""
var films:=PackedStringArray()
var index:=0
static func movie_folder()->String:
	if OS.has_feature("editor"):return ProjectSettings.globalize_path("res://build/Movies")
	return OS.get_executable_path().get_base_dir().path_join("Movies")

func mount(parent:Node3D,pos:Vector3,angle:float,amount:float):
	name="MovieScreen"
	parent.add_child(self)
	position=pos
	rotation.y=angle
	scale=Vector3.ONE*amount
	folder=movie_folder()
	if DirAccess.dir_exists_absolute(folder):
		for file in DirAccess.get_files_at(folder):
			if file.get_extension().to_lower()=="ogv":films.append(file)
	films.sort()
	add_child(player)
	player.expand=true
	player.mouse_filter=Control.MOUSE_FILTER_IGNORE
	player.finished.connect(ended)
	add_child(screen)
	screen.mesh=preload("res://scenes/shows/Television.res")
	paint.shader=preload("res://scripts/world/cinemascope.gdshader")
	paint.set_shader_parameter("playing",false)
	screen.material_override=paint
	add_child(caption)
	caption.position=Vector3(0,-.46,.047)
	caption.font_size=38
	caption.pixel_size=.00165
	caption.modulate=Color("ffde9e")
	caption.outline_size=12
	caption.text="No films in Movies" if films.is_empty() else label()
func label()->String:
	return "%d / %d    ‹  %s  ›"%[index+1,films.size(),films[index].get_basename()]
func ended():
	player.stop()
	player.paused=false
	video=null
	paint.set_shader_parameter("film",null)
	screen.scale=Vector3.ONE
	paint.set_shader_parameter("playing",false)
	caption.text=label()
func key(code:int,fast:bool=false):
	if films.is_empty():return
	if code!=KEY_M:
		var step:=10 if fast and films.size()>10 else 1
		index=posmod(index+(step if code==KEY_PERIOD else -step),films.size())
		ended()
		return
	if player.is_playing() or player.paused:
		player.paused=not player.paused
		caption.text="M  Resume   •   "+films[index].get_basename() if player.paused else ""
		return
	var movie:=VideoStreamTheora.new()
	movie.file=folder.path_join(films[index])
	player.stream=movie
	player.paused=false
	player.play()
	if not player.is_playing():
		caption.text="Unable to play "+films[index]
		return
	video=player.get_video_texture()
	paint.set_shader_parameter("film",video)
	paint.set_shader_parameter("playing",true)
	caption.text=""
func _process(_delta):
	if player.is_playing() and video and video.get_height()>0:
		var ratio:=float(video.get_width())/video.get_height()
		screen.scale.x=minf(1.,ratio*1.12/1.94)
		screen.scale.y=minf(1.,1.94/1.12/ratio)
