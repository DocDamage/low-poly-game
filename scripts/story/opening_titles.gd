extends Control
## Full-frame grade behind the lettering, with independent safe areas for the
## player name, captions and photograph. Resize with the actual game viewport.
const GRADE = preload("res://scripts/story/opening_frame.gdshader")
const HORIZON = preload("res://scripts/story/opening_horizon.gdshader")
const CHROME = preload("res://scripts/story/opening_chrome.gdshader")
const INK = Color("0c071b")
const CREAM = Color("fff6de")
const CYAN = Color("65f9ff")
const PINK = Color("ff60a6")
var grade:=ShaderMaterial.new()
var chrome:=ShaderMaterial.new()
var horizon:=ColorRect.new()
var blue_edge:Label
var pink_edge:Label
var keyline:Label
var matte_top:=ColorRect.new()
var matte_bottom:=ColorRect.new()
var fade:=ColorRect.new()
var skip_button:=Button.new()
var line:=ColorRect.new()
var title:Label
var story:Label
var speaker:Label
var dialogue:Label
var place:Label
var mark:ColorRect

func lettering(words:String, tint:Color, weight:float, tracking:int) -> Label:
	var label:=Label.new()
	label.text=words
	var font:=FontVariation.new()
	font.base_font=ThemeDB.fallback_font
	font.variation_embolden=weight
	font.spacing_glyph=tracking
	label.add_theme_font_override("font",font)
	label.add_theme_color_override("font_color",tint)
	label.add_theme_color_override("font_outline_color",Color("061223da"))
	label.add_theme_constant_override("outline_size",4)
	label.add_theme_color_override("font_shadow_color",Color("050916a0"))
	label.add_theme_constant_override("shadow_offset_y",2)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	label.mouse_filter=MOUSE_FILTER_IGNORE
	add_child(label)
	return label

func logo(tint:Color) -> Label:
	var text:=lettering("NEW AVALON",tint,.95,2)
	text.get_theme_font("font").variation_transform=Transform2D(Vector2.RIGHT,Vector2(-.16,1),Vector2.ZERO)
	text.add_theme_color_override("font_shadow_color",Color.TRANSPARENT)
	text.add_theme_color_override("font_outline_color",tint)
	return text

func setup(skip:Callable):
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	grade.shader=GRADE
	var film:=ColorRect.new()
	film.material=grade
	mark=ColorRect.new()
	for rect in [film,horizon,matte_top,matte_bottom,mark,line]:
		add_child(rect)
		rect.mouse_filter=MOUSE_FILTER_IGNORE
		rect.color=INK
	film.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	horizon.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	horizon.color=Color.WHITE
	horizon.material=ShaderMaterial.new()
	horizon.material.shader=HORIZON
	mark.color=PINK
	mark.rotation=.23
	line.color=PINK
	blue_edge=logo(Color("13deff"))
	pink_edge=logo(Color("fb197d"))
	keyline=logo(Color("130d35"))
	title=logo(Color.WHITE)
	title.add_theme_constant_override("outline_size",0)
	chrome.shader=CHROME
	title.material=chrome
	story=lettering("SOMEWHERE BETWEEN HERE AND TOMORROW",CYAN,.52,2)
	place=lettering("",CREAM,.65,2)
	place.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	speaker=lettering("",CYAN,.72,2)
	speaker.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	dialogue=lettering("",CREAM,.37,0)
	dialogue.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	add_child(fade)
	fade.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	fade.mouse_filter=MOUSE_FILTER_IGNORE
	fade.color=INK
	skip_button.text="Skip   Esc"
	skip_button.focus_mode=FOCUS_NONE
	skip_button.flat=true
	skip_button.pressed.connect(skip)
	add_child(skip_button)
	resized.connect(layout)
	layout()

func layout():
	var u:=maxf(.38,minf(size.x/1440.,size.y/810.))
	var bar:=clampf((size.y-size.x/2.24)*.5,.04*size.y,.108*size.y)
	matte_top.size=Vector2(size.x,bar)
	matte_bottom.size=matte_top.size
	matte_bottom.position.y=size.y-bar
	skip_button.add_theme_font_size_override("font_size",maxi(13,roundi(16*u)))
	skip_button.reset_size()
	skip_button.position=Vector2(size.x*.965-skip_button.size.x,maxf(4.,(bar-skip_button.size.y)*.5))
	place.add_theme_font_size_override("font_size",maxi(13,roundi(21*u)))
	place.size=Vector2(.81*size.x,36*u)
	place.position.y=bar+size.y*.064
	mark.size=Vector2(5*u,place.size.y*.72)
	mark.position.y=place.position.y+.14*place.size.y
	speaker.add_theme_font_size_override("font_size",maxi(12,roundi(17*u)))
	dialogue.add_theme_font_size_override("font_size",maxi(15,roundi(28*u)))
	dialogue.size=Vector2(.9*size.x,0)
	dialogue.position=Vector2(.05*size.x,.948*size.y-dialogue.size.y)
	speaker.size=Vector2(size.x*.88,0)
	speaker.position=Vector2(.06*size.x,dialogue.position.y-speaker.size.y-3*u)
	horizon.material.set_shader_parameter("aspect",size.x/maxf(1.,size.y))
	for layer in [blue_edge,pink_edge,keyline,title,story]:
		layer.add_theme_font_size_override("font_size",roundi((23. if layer==story else 140.)*u))
		if layer!=title:layer.add_theme_constant_override("outline_size",maxi(2,roundi(5*u)))
		layer.size=Vector2(size.x,0)
		layer.pivot_offset=layer.size*.5
	chrome.set_shader_parameter("label_size",title.size)
	story.position.y=size.y*.57
	line.size.y=maxf(2.,3.*u)

func caption(who:String, words:String, where:String):
	speaker.text=who.to_upper()
	dialogue.text=words
	place.text=where.to_upper()
	speaker.visible=not who.is_empty()
	dialogue.visible=not words.is_empty()
	speaker.add_theme_color_override("font_color",PINK if who=="98.7 FM" else CYAN)
	place.visible=not where.is_empty()
	mark.visible=place.visible
	layout()

func title_card(t:float):
	var reveal:=smoothstep(.065,.265,t)
	var settle:=smoothstep(.095,.344,t)
	horizon.material.set_shader_parameter("progress",t)
	chrome.set_shader_parameter("gleam",lerpf(-.18,1.2,smoothstep(.26,.77,t)))
	var baseline:=size.y*(.462+.054*(1.-reveal))
	for layer in [blue_edge,pink_edge,keyline,title]:
		layer.position=Vector2(0,baseline-layer.pivot_offset.y)
		layer.modulate.a=reveal
		layer.scale=Vector2.ONE*(1.1-.1*reveal+.024*t)
	var offset:=size.y*Vector2(.003+.079*(1.-settle),.004+.017*(1.-settle))
	blue_edge.position-=offset
	pink_edge.position+=offset
	line.size.x=size.x*.41*smoothstep(.15,.4,t)
	line.position=Vector2((size.x-line.size.x)*.5,size.y*.553)
	story.modulate.a=smoothstep(.26,.47,t)

func animate(id:String, t:float, seconds:float):
	var memory:=id in ["lens","exposure"]
	var ending:=id=="title"
	for layer in [horizon,blue_edge,pink_edge,keyline,title,story,line]:
		layer.visible=ending
	if ending:title_card(t)
	if place.visible:
		var slide:=smoothstep(.02,.2,t)
		place.modulate.a=slide*(1.-smoothstep(.76,.97,t))
		place.position.x=size.x*(.038+.021*slide)
		mark.modulate.a=place.modulate.a
		mark.position.x=place.position.x-size.x*.012
	# The 1928 inserts retain their sepia stock. Keep the close-ups gentle
	# and reserve the moving tracking band for the two cab action cuts.
	var neon:=.32
	if id in ["skim","shore","brake","goat","vote","wheel","curb","title"]:neon=.96
	elif memory:neon=0.
	var tracking:=-.15
	if id in ["brake","wheel"]:tracking=lerpf(-.15,1.15,smoothstep(0.,.53,seconds))
	grade.set_shader_parameter("seconds",seconds)
	grade.set_shader_parameter("tape_position",tracking)
	grade.set_shader_parameter("neon",neon)
	var burn:=0.
	if memory:burn=smoothstep(.86,1.,t)
	if id in ["skim","title"]:burn=1.-smoothstep(0.,.4,seconds)
	grade.set_shader_parameter("exposure_burn",burn)
	grade.set_shader_parameter("memory",float(memory))
	grade.set_shader_parameter("shade",.54 if ending else (.42 if id=="print" else 0.))
	fade.color.a=1.-smoothstep(0.,.45,seconds) if id=="lens" else (smoothstep(.82,1.,t) if ending else 0.)
	skip_button.modulate.a=.82*(1.-fade.color.a)
