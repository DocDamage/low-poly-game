extends RefCounted
# Only retain the outgoing frame for the lifetime of a turn. UVs follow the
# actual paper rectangle so type, plates and mixed-format comics turn together.
var leaf:ImageTexture
var started=0
var forward=true
const DURATION=360.

func start(canvas,old,new_page):
	if old==new_page or old<0 or DisplayServer.get_name()=="headless":return
	if leaf and Time.get_ticks_msec()-started<DURATION:
		leaf=null
		return
	var previous=canvas.get_viewport().get_texture().get_image()
	if not previous or previous.is_empty():return
	leaf=ImageTexture.create_from_image(previous)
	started=Time.get_ticks_msec()
	forward=new_page>old

func draw(canvas,rect,origin,scale):
	if not leaf:return
	var t=(Time.get_ticks_msec()-started)/DURATION
	if t>=1:
		leaf=null
		canvas.queue_redraw()
		return
	var size=canvas.get_viewport_rect().size
	var w=rect.size.x
	var h=rect.size.y
	var sign_x=1. if forward else -1.
	var edge=rect.position+Vector2(0 if forward else w,0)
	var progress=smoothstep(0.,1.,t)
	var lift=sin(PI*progress)
	var fold=w*(1.-progress)
	var skew=lift*w*.047
	var top=edge+Vector2(sign_x*(fold+skew),0)
	var bottom=edge+Vector2(sign_x*(fold-skew),h)
	var points=PackedVector2Array([edge,top,bottom,edge+Vector2(0,h)])
	var uv=PackedVector2Array()
	for v in points:uv.append((v*scale+origin)/size)
	canvas.draw_polygon(points,PackedColorArray([Color.WHITE]),uv,leaf)
	var shadow=Vector2(sign_x*w*lift*.12,0)
	var dark=Color(0,0,0,.45*lift)
	canvas.draw_polygon(PackedVector2Array([top,top+shadow,bottom+shadow,bottom]),PackedColorArray([dark,Color.TRANSPARENT,Color.TRANSPARENT,dark]))
	for j in 16:
		var vertices=PackedVector2Array()
		var colors=PackedColorArray()
		for r in [Vector2(j,0),Vector2(j+1,0),Vector2(j+1,1),Vector2(j,1)]:
			var u=r.x/16.
			var p=top.lerp(bottom,r.y)
			p.x-=sign_x*lift*w*.28*u
			p.y+=(r.y*2-1)*lift*(10*sin(u*PI)+14*u)
			vertices.append(p)
			colors.append(Color("fff6dd").darkened(.22-.18*sin(u*PI)+.075*u))
		canvas.draw_polygon(vertices,colors)
	canvas.queue_redraw()
