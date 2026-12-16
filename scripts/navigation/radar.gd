extends Control
## Keep the street scale local, even for a destination across the whole city.
var atlas
var gps
var art
var elapsed=0.
var expanded=false
var local_places=[]
var bounds:Rect2

func setup(owner):
	atlas=owner
	gps=owner.gps
	art=owner.art
	mouse_filter=MOUSE_FILTER_IGNORE
	clip_contents=true
	hide()

func _process(dt):
	var cam=gps.cam
	var phone=gps.phone
	visible=atlas.available() and not cam.room and (cam.mode in ["Walk","Drive"] or phone.dispatch.riding) and phone.tale.zone==""
	if not visible:return
	elapsed+=dt
	if elapsed<.075:return
	if not gps.life.started and gps.life.dirty:gps.life.rebuild()
	gps.tick(elapsed)
	elapsed=0.
	if art.outdated():
		art.update()
		art.directory()
	var w=clampf(gps.hud.size.x*.20,214.,310.)*(1.52 if expanded else 1.)
	size=Vector2(w,roundf(w*.78))
	position=Vector2(18,gps.hud.size.y-size.y-22)
	if phone.trip and phone.trip.radar==self:
		visible=not phone.trip.game.mode
		position.y-=88
	bounds=Rect2(Vector2(13,47),size-Vector2(26,88))
	queue_redraw()

func edge(p):
	var v=p-bounds.get_center()
	var ratio=maxf(absf(v.x)/(bounds.size.x*.5),absf(v.y)/(bounds.size.y*.5))
	return bounds.get_center()+v/maxf(1.,ratio)

func _draw():
	if bounds.size.x<=0:return
	var focus=bounds.get_center()
	var driving=gps.cam.mode=="Drive" or gps.phone.dispatch.riding
	var zoom=(.72 if driving else 1.38)*(.75 if expanded else 1.)
	art.begin(self,gps.at,zoom,focus)
	art.base(true)
	local_places=art.nearby(Rect2(art.unproject(bounds.position),bounds.size/zoom))
	local_places.sort_custom(func(a,b):return a.pos.distance_squared_to(gps.at)<b.pos.distance_squared_to(gps.at))
	var used=[focus]
	if gps.marker().size():used.append(edge(art.project(gps.position(gps.marker()))))
	for mark in local_places:
		var q=art.project(mark.pos)
		if used.any(func(v):return v.distance_squared_to(q)<920):continue
		used.append(q)
		draw_circle(q,11,art.INK,true,-1,true)
		art.icon(q,mark.stop.kind,art.tint(mark.stop.kind))
		if used.size()>=(15 if expanded else 6):break
	art.route(true)
	var c=art.MINT
	var title=art.closest(gps.at)
	var dest=gps.marker()
	if dest.size() and not gps.legs.is_empty():
		var leg=gps.legs[0]
		var p=art.project(gps.position(dest))
		c=art.ROUTE if gps.stops.size() else art.tint(dest.kind)
		if gps.stops.size():art.pin(edge(p),1)
		else:art.beacon(edge(p),dest.kind)
		if leg.path.is_empty():title="No road route"
		elif leg.distance<9:title="At destination"
		elif leg.end.distance_to(gps.at)<12 and leg.goal.distance_to(leg.end)>12:title="Continue on foot"
		elif leg.start.distance_to(leg.path[0])>18:title="Join road"
		elif gps.turn!="":title=gps.turn+" in "+gps.distance(gps.turn_in)
		else:title="Continue"
		if gps.stops.is_empty() and leg.distance<9:title=dest.title
	art.player(focus)
	var w=size.x
	draw_rect(Rect2(0,0,w,33),Color("0b1521f5"))
	draw_rect(Rect2(0,size.y-29,w,29),Color("0b1521f5"))
	draw_rect(Rect2(Vector2.ZERO,size),Color("4a667b"),false,1.)
	var arrow=Vector2(19,17)
	if gps.turn!="" and title.begins_with(gps.turn):
		var s=1 if gps.turn=="Right" else -1
		art.stroke(arrow,[-5*s,6,-5*s,-3,6*s,-3,2*s,-7,6*s,-3,2*s,1],c,2.4)
	else:art.icon(arrow,"pin",c)
	art.text(Vector2(35,22),title,14,art.TEXT,true,HORIZONTAL_ALIGNMENT_LEFT,w-103)
	art.text(Vector2(0,22),gps.distance(gps.remaining) if dest.size() else "N ↑",13,c,true,HORIZONTAL_ALIGNMENT_RIGHT,w-10)
	var bottom=dest.title if dest.size() else "%d nearby  ·  Z %s"%[local_places.size(),"Shrink" if expanded else "Expand"]
	var skating=gps.phone.trip and gps.phone.trip.radar==self
	if skating and not dest.size():bottom="Street skating"
	var pad=gps.cam.pad
	if pad.active and pad.modern and not dest.size():bottom=bottom.replace("Z ","↓ ")
	if gps.status_time>0:bottom=gps.status
	art.text(Vector2(10,size.y-10),bottom,12,art.TEXT,false,HORIZONTAL_ALIGNMENT_LEFT,w-80)
	art.text(Vector2(0,size.y-10),("View" if pad.active else "Tab")+"  Park" if skating else (pad.words("View Map") if pad.active and pad.modern else "Tab  Map"),12,art.MINT,true,HORIZONTAL_ALIGNMENT_RIGHT,w-10)
