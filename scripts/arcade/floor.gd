extends RefCounted
## Real attract screens, rendered once per visit from the same game Controls
## used for play. They do not tick or affect the live cabinet scores.
const Games=preload("res://scripts/leisure/catalog.gd").GAMES
const Palette=preload("res://scripts/arcade/lobby.gd").NEON
const Shapes=preload("res://scripts/story/paradise_props.gd")

static func center(i:int) -> Vector3:
	return Vector3(-4.62 if i<4 else 4.62,0.,3.23-2.17*(i%4))

static func nearest(local:Vector3) -> String:
	for i in Games.size():
		var d=local-center(i)
		if absf(d.z)<.99 and absf(d.x)<2.06:return Games.keys()[i]
	return ""

static func build(fit):
	for i in Games.size():
		var spot=center(i)
		var cabinet=Node3D.new()
		cabinet.name="Cabinet_"+Games.keys()[i]
		fit.room.add_child(cabinet)
		cabinet.position=spot
		cabinet.rotation.y=PI*.5 if i<4 else -PI*.5
		fit.block(spot.x,spot.z,1.23,1.46)
		var paint=Palette[i]
		var dark="1b2038"
		var solid=Shapes.new()
		var trim=Shapes.new()
		solid.panel(Vector3(0,.52,0),Vector3(1.38,1.04,1.05),dark,.085)
		solid.panel(Vector3(0,1.51,-.182),Vector3(1.36,1.02,.76),"15132a",.063)
		solid.panel(Vector3(0,1.026,.311),Vector3(1.44,.112,.69),"35304a",.07)
		solid.panel(Vector3(0,2.105,-.018),Vector3(1.456,.33,1.087),dark,.054)
		trim.panel(Vector3(0,2.259,.536),Vector3(1.35,.02,.014),paint)
		trim.panel(Vector3(0,.938,.596),Vector3(1.38,.034,.032),paint)
		for side in [-1,1]:
			solid.panel(Vector3(.677*side,1.516,-.142),Vector3(.078,.95,.91),dark)
			trim.panel(Vector3(.677*side,1.516,.32),Vector3(.032,.95,.018),paint)
			trim.panel(Vector3(.563*side,.49,.536),Vector3(.036,.745,.021),paint)
			solid.panel(Vector3(.079*side,.59,.54),Vector3(.126,.255,.083),"060b14")
			trim.panel(Vector3(.079*side,.68,.59),Vector3(.07,.052,.014),"ff924c")
		solid.drum(Vector3(-.336,1.17,.424),.029,.18,"e7e4d4")
		trim.drum(Vector3(-.336,1.261,.424),.069,.102,paint)
		for j in 3:
			trim.drum(Vector3(.103+.135*j,1.107,.482-.047*j),.052,.045,paint if j else "fff6da")
		solid.bake(cabinet)
		trim.bake(cabinet,false)
		var title=Label3D.new()
		title.text=Games.values()[i].TITLE
		title.modulate=Color(paint)
		title.font_size=48
		title.pixel_size=.00275
		title.outline_size=4
		title.position=Vector3(0,2.092,.531)
		cabinet.add_child(title)
		_screen(cabinet,Games.values()[i])
	for side in [-1,1]:
		fit.lamp(side*3.73,2.7,0,Color("ff4895" if side>0 else "46ddeb"),1.86,5.48)

class Attract extends SubViewport:
	func text(_hint,_status):pass
	func result(_score,_summary,_won):pass

static func _screen(cabinet,game):
	var screen=Attract.new()
	screen.size=Vector2i(720,480)
	screen.disable_3d=true
	screen.render_target_update_mode=SubViewport.UPDATE_ONCE
	cabinet.add_child(screen)
	var board=game.new()
	screen.add_child(board)
	board.size=screen.size
	board.setup(screen)
	board.set_process(false)
	var display=MeshInstance3D.new()
	display.mesh=QuadMesh.new()
	display.mesh.size=Vector2(1.145,.763)
	display.position=Vector3(0,1.55,.247)
	display.rotation.x=-.08
	var material=StandardMaterial3D.new()
	material.albedo_texture=screen.get_texture()
	material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	display.material_override=material
	cabinet.add_child(display)
