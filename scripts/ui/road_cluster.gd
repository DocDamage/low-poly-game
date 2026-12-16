extends Control
## Live driving instruments. Road speed uses the same metres/second as the tires.
var hud
func setup(parent):
	hud=parent
	parent.add_child(self)
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_preset(PRESET_BOTTOM_RIGHT)
	position=parent.size-Vector2(244,148)
	size=Vector2(220,124)
	hide()

func _process(_dt):
	visible=hud.m.cinema.mode=="Drive" and hud.ed.world.city.get("citizen",false) and not hud.phone.visible and not hud.atlas.visible and not hud.creator.visible
	if visible:queue_redraw()

func label(x,y,word,pts,color):
	draw_string(get_theme_default_font(),Vector2(x,y),word,HORIZONTAL_ALIGNMENT_LEFT,-1,pts,color)

func _draw():
	var cam=hud.m.cinema
	var fuel=clampf(hud.m.life.trade.player().get("fuel",100.),0.,100.)
	var speed=absf(cam.speed)*3.6
	var mint=Color("38d6c5")
	var ivory=Color("f4efe6")
	var gold=Color("ebc477")
	var alert=Color("ff7465")
	draw_style_box(UITheme.box(Color("0b1521ef"),Color("41576a"),14),Rect2(Vector2.ZERO,size))
	for i in 26:
		draw_rect(Rect2(19+i*7,14,5,7), (mint if i<22 else gold) if speed>i*4.5 else Color("304457"))
	label(17,71,"%03d"%roundi(speed),47,ivory)
	label(113,69,"KM/H",13,mint)
	label(169,68,"R" if cam.speed<-.1 else ("N" if speed<.36 else "D"),24,gold)
	label(18,96,"FUEL   %d%%"%fuel,12,alert if fuel<15 else ivory)
	var lights=hud.m.story_pad.lights_on() if cam.pad.modern else cam.night
	label(115,96,"LIGHTS   ON" if lights else "LIGHTS   OFF",12,mint if lights else Color("a1b6c8"))
	var turn=hud.m.story_pad.signal_side
	if turn and Time.get_ticks_msec()%700<350:label(135,47,"←" if turn<0 else "→",23,mint)
	draw_rect(Rect2(18,105,182,4),Color("304457"))
	draw_rect(Rect2(18,105,1.82*fuel,4),alert if fuel<15 else gold)
