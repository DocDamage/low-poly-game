extends RefCounted
## Shared projection, cartographic layers and icon set for the chart and the radar.
const INK = Color("0b1521")
const TEXT = Color("f4efe6")
const MINT = Color("38d6c5")
const GOLD = Color("ebc477")
const ROUTE = Color("c192ff")
const SECOND = Color("a6bbcf")
const LAND = Color("25394b")
const TINT = {"home":"68f3d3","train":"38d6c5","food":"ffad89","fuel":"ffcb76","arcade":"ef9df9","star":"ffce72","plane":"8de5f8","shop":"ff7465","work":"ffcc76","story":"ebc477","pin":"c79aff","fish":"69d6d0","park":"94deab"}
var gps
var streets=[]
var blocks=[]
var expanded={}
var boroughs={}
var building_count=0
var tiles=[]
var districts={}
var spots=[]
var spatial={}

# Limit minimap queries to tiles in the current camera window.
func nearby(rect:Rect2):
	var hits=[]
	for y in range(floori(rect.position.y/128),floori(rect.end.y/128)+1):
		for x in range(floori(rect.position.x/128),floori(rect.end.x/128)+1):
			for mark in spatial.get(Vector2i(x,y),[]):
				if rect.has_point(mark.pos):hits.append(mark)
	return hits

var groves=[]
var relief=-1
var level=-1
var mask_version=-1
var chart
var water
var bleed=Vector2.ZERO
var city={}
var screen:Control
var font:Font
var bold:FontVariation
var zoom:float
var offset:Vector2
var view:Rect2

func setup(nav):
	gps=nav
	font=ThemeDB.fallback_font
	bold=FontVariation.new()
	bold.base_font=font
	bold.variation_embolden=.65

func outdated():
	var w=gps.world
	return level!=gps.life.census_version or relief!=w.terrain.version or mask_version!=w.water.version or not is_same(city,w.city)

func update():
	var w=gps.world
	if not outdated():return
	var recheck=mask_version!=w.water.version or relief!=w.terrain.version or not is_same(city,w.city)
	relief=w.terrain.version
	city=w.city
	level=gps.life.census_version
	mask_version=w.water.version
	if recheck:
		chart=null
		water=null
		var file="res://data/atlas/NewAvalon"
		if w.terrain.flat and city.get("avalon",false) and FileAccess.file_exists(file+".json") and ResourceLoader.exists(file+".png"):
			var info=JSON.parse_string(FileAccess.get_file_as_string(file+".json"))
			var hash=HashingContext.new()
			hash.start(HashingContext.HASH_SHA256)
			hash.update(w.water.mask.get_data())
			if w.world_size==Vector2.ONE*info.get("span",4000) and hash.finish().hex_encode()==info.mask:
				chart=load(file+".png")
				bleed=Vector2(info.width,info.height)
		if not chart and (not w.water.empty or not w.terrain.flat):
			# Repaint only on edits. Ground and coast share the same world span.
			var img=Image.create(1024,1024,false,Image.FORMAT_RGB8)
			var pixels=w.water.mask.get_data()
			var heights=w.terrain.data
			for y in 1024:
				for x in 1024:
					var c=LAND
					if pixels[y*1024+x]>0:c=Color("104467")
					elif not w.terrain.flat:
						var h=heights[(y>>1)*512+(x>>1)]
						c=LAND.lerp(Color("71a58e"),clampf(h*.009,0.,.9)).darkened(clampf(-h*.02,0.,.5))
						if absf(h)>1 and fposmod(h,10.)<.7:c=c.lightened(.12)
					img.set_pixel(x,y,c)
			water=ImageTexture.create_from_image(img)
	districts.clear()
	for key in city.get("district_centers",{}):
		var a=city.district_centers[key]
		districts[key]=Vector2(a[0],a[1])
	streets=[]
	for r in gps.hud.ed.avenues.routes:
		var pts=PackedVector2Array()
		for v in r.line:
			var p=gps.xy(v)
			if pts.size()>1 and absf((pts[-1]-pts[-2]).angle_to(p-pts[-1]))<.001:pts[-1]=p
			else:pts.append(p)
		if pts.size()>=2:streets.append([pts,r.width,r.options.kind==1])
	tiles=[]
	groves=[]
	blocks=[]
	building_count=0
	expanded.clear()
	boroughs.clear()
	spots=[]
	for o in w.objects.values():
		if not o.visible:continue
		if o.layer=="nature" and "tree" in o.display_name.to_lower():groves.append(gps.xy(o.position))
		if o.layer=="road":tiles.append(BuilderWorld.footprint_rect(o))
		if o.layer=="structure":
			var rect=BuilderWorld.footprint_rect(o)
			blocks.append(rect)
			building_count+=1
			if o.uid.begins_with("avalon_ext_"):
				expanded[rect]=true
				var district=o.extra.get("district","")
				if districts.has(district):boroughs[district]=boroughs.get(district,0)+1
	for site in city.get("operations",{}).get("sites",[]):
		if not gps.hud.m.ops.SITES.has(site.kind):continue
		var data=gps.hud.m.ops.SITES[site.kind]
		var extent=Vector2(data[1],data[2])
		blocks.append(Rect2(Vector2(site.at[0],site.at[2])-extent*.5,extent))

func closest(p:Vector2):
	var title=gps.world.world_name
	var near=INF
	for key in districts:
		var d=p.distance_squared_to(districts[key])
		if d<near:
			near=d
			title=key
	return title

func period_sites():
	var tale=gps.phone.tale
	if tale.active() and tale.past() and is_instance_valid(tale.stage):return tale.stage.historic_sites
	return {}

func north():
	var stage=gps.phone.tale.stage
	return stage.county if is_instance_valid(stage) else null

func directory():
	spots=[]
	var featured={}
	var county=north()
	if county:
		county.refresh()
		for id in county.paths:
			var stop=gps.point(county.paths[id][0],county.NAMES[id], "star" if id<3 else ("park" if id<5 else "plane"))
			stop.alias="race track circuit" if id<3 else ("farm" if id<5 else "military base")
			spots.append(stop)
	if preload("res://scripts/leisure/heron.gd").enabled(gps.world):
		var post=gps.point(Vector2(1400,890),"Westwatch Naval Post","fish")
		post.alias="navy fleet military harbor boats"
		spots.append(post)
	var sites=period_sites()
	for title in sites:
		spots.append(gps.point(sites[title].get_center(),title,"story"))
	for title in city.get("expedition_sites",{}):
		var coords=city.expedition_sites[title]
		spots.append(gps.point(Vector2(coords[0],coords[1]),title,"fish" if "Deep" in title or "Shore" in title else "park"))
	var home=city.get("player",{}).get("Homes","")
	var house=gps.world.get_object(home)
	if house:spots.append(gps.point(gps.xy(house.position),"Home","home",home))
	if city.get("avalon",false):
		var sites_data=preload("res://scripts/quad/sites.gd")
		for key in sites_data.ORIGIN:
			var venue=gps.point(sites_data.gate(key),sites_data.TITLE[key],"park")
			venue.alias=sites_data.TAGS[key]
			spots.append(venue)
		for row in sites_data.EXTRA_BIRDS:
			var watch=gps.point(Vector2(row[1],row[2]),"Bird feeder" if row[0]=="gardens" else "Seabird colony","park")
			watch.alias="wildlife birds nests"
			spots.append(watch)
		for row in preload("res://scripts/quad/wildlife/animal.gd").library().zoo:
			var pen=gps.point(sites_data.ORIGIN.zoo+Vector2(row[1],row[2]+24),"Zoo · "+str(row[0]).capitalize(),"park")
			pen.alias="wildlife exhibit feeding"
			spots.append(pen)
		for item in [["avalon_GrandTerminal","Union Station","train"],["high_32","Afterglow Arcade","arcade"],["pier_sushi","Eddie’s Restaurant","food"],["avalon_Lyric","Lyric Hall","star"],["avalon_Stacks","Civic Library","star"],["avalon_Market","Old Town Market","shop"],["avalon_Capitol","Council","star"]]:
			var o=gps.world.get_object(item[0])
			if o and o.visible:
				var entry=gps.point(gps.xy(o.position),item[1],item[2],item[0])
				entry["alias"]=gps.life.title(o)
				featured[o.uid]=true
				spots.append(entry)
		for item in [["Pier","Pier Seven","fish"],["Green","The Green","park"],["Beach","Silver Beach","fish"],["Jetty","Jetty","fish"],["Jump tower","Jump Tower","star"],["Climbing wall","Climbing Wall","star"],["Roof course","Rooftop Course","star"],["Cab rank","Cab Rank","work"]]:
			spots.append(gps.point(gps.xy(gps.Book.MAP[item[0]]),item[1],item[2]))
	for site in city.get("operations",{}).get("sites",[]):
		if not gps.hud.m.ops.SITES.has(site.kind):continue
		var icon={"Rail":"train","Metro":"train","Airfield":"plane","Port":"fish","Arena":"star"}.get(site.kind,"park")
		var name=gps.hud.m.ops.SITES[site.kind][0]
		var stop=gps.point(Vector2(site.at[0],site.at[2]),site.get("name",name),icon)
		stop["site"]=site.id
		stop["alias"]=name
		spots.append(stop)
	var rest=[]
	for o in gps.world.objects.values():
		if not o.visible or o.layer!="structure" or o.uid==home or featured.has(o.uid):continue
		var venue=gps.life.venue(o)
		var icon="shop"
		if "gas station" in o.display_name.to_lower():icon="fuel"
		elif venue in ["Cinema","Arcade"]:icon="arcade"
		elif venue=="Landmark":icon="star"
		elif venue=="Fishery":icon="fish"
		elif venue in ["Transit","Station"]:icon="train"
		elif gps.life.is_food(o):icon="food"
		elif venue=="Homes":icon="home"
		elif venue in ["Office","Warehouse","Workshop"]:icon="work"
		var stop=gps.building(o,icon)
		stop["category"]=venue
		rest.append(stop)
	rest.sort_custom(func(a,b):return gps.position(a).distance_squared_to(gps.at)<gps.position(b).distance_squared_to(gps.at))
	for kind in ["fuel","food","arcade","star"]:
		var idx=rest.find_custom(func(s):return s.kind==kind)
		if idx>=0:spots.insert(mini(5,spots.size()),rest.pop_at(idx))
	for key in districts:
		spots.append(gps.point(districts[key],key,"pin"))
	spots.append_array(rest)
	spatial.clear()
	for spot in spots:
		if spot.kind=="pin" or (spot.kind=="home" and spot.uid!=home):continue
		var p=gps.position(spot)
		spatial.get_or_add(Vector2i((p/128.).floor()),[]).append({"pos":p,"stop":spot})

func project(p:Vector2) -> Vector2:return offset+p*zoom
func unproject(p:Vector2) -> Vector2:return (p-offset)/zoom

func begin(canvas,center:Vector2,scale_px:float,pivot:Vector2):
	screen=canvas
	zoom=scale_px
	offset=pivot-center*zoom
	view=Rect2(unproject(Vector2.ZERO),screen.size/zoom)

func area(rect:Rect2) -> Rect2:
	return Rect2(project(rect.position),rect.size*zoom)

func leisure():
	var sites=preload("res://scripts/quad/sites.gd")
	var areas={"campus":Rect2(-155,-221,310,442),"skate":Rect2(-90,-90,180,180),"dizzy":Rect2(-158,-145,316,402),"hoops":Rect2(-22,-17,44,34),"golf":Rect2(-89,-361,178,390),"billa":Rect2(-183,-80,366,82)}
	for key in sites.WILD:areas[key]=Rect2(-sites.BOUNDS[key],sites.BOUNDS[key]*2.)
	for key in areas:
		var c=sites.ORIGIN[key]
		var lot=Rect2(c+areas[key].position,areas[key].size)
		if not view.grow(300).intersects(lot):continue
		screen.draw_rect(area(lot),Color("35685e"))
		screen.draw_rect(area(lot),Color("5d9882"),false,1.)
		var p=sites.gate(key)
		var path=PackedVector2Array([project(p)])
		match key:
			"jungle","reserve":
				var half=sites.BOUNDS[key].x*.9
				for x in [-half,0,half]:
					screen.draw_line(project(c+Vector2(x,-211)),project(c+Vector2(x,211)),Color("afc69a"),maxf(1.,4*zoom))
				for z in [-211,0,211]:
					screen.draw_line(project(c+Vector2(-half,z)),project(c+Vector2(half,z)),Color("afc69a"),maxf(1.,4*zoom))
				path.append(project(c+Vector2(0,211)))
				screen.draw_line(project(p),project(Vector2(p.x,-1530)),Color("afc69a"),maxf(1.,5*zoom))
			"zoo":
				for row in preload("res://scripts/quad/wildlife/animal.gd").library().zoo:
					screen.draw_rect(area(Rect2(c+Vector2(row[1]-19,row[2]-21),Vector2(38,42))),Color("83995e"))
				path.append(project(Vector2(-1470,p.y)))
			"coast","gardens":continue
			"campus":
				for hall in sites.HALLS:screen.draw_rect(area(Rect2(c-Vector2(hall[2]+16,hall[3]+10),Vector2(32,20))),Color("98acaf"))
				path.append(project(Vector2(p.x,-172)))
			"skate":
				screen.draw_rect(area(Rect2(c+Vector2(15,-68),Vector2(61,52))),Color("809ca6"))
				path.append(project(Vector2(p.x,-284)))
			"dizzy":
				for lane in [-66,0,66]:
					screen.draw_line(project(c+Vector2(lane,-126)),project(c+Vector2(lane,244)),Color("80a795"),maxf(1.,8.*zoom))
				path.append(project(Vector2(p.x,-284)))
			"hoops":path.append(project(Vector2(p.x,-284)))
			"golf":
				path.append(project(Vector2(p.x,910)))
				path.append(project(Vector2(-1278,910)))
			"billa":
				path.append(project(Vector2(p.x,1039)))
				path.append(project(Vector2(-1278,1039)))
		screen.draw_polyline(path,Color("c3c6ac"),maxf(1.,5.*zoom))

func base(mini=false):
	screen.draw_rect(Rect2(Vector2.ZERO,screen.size),INK)
	if chart:screen.draw_texture_rect(chart,area(Rect2(-bleed*.5,bleed)),false)
	elif water:
		var span=Vector2.ONE*gps.world.water.span
		screen.draw_texture_rect(water,area(Rect2(-span*.5,span)),false)
	else:screen.draw_rect(area(gps.world.world_rect()),LAND)
	if not mini:
		var spacing=500 if zoom<.48 else (100 if zoom<2 else 25)
		for axis in [Vector2.RIGHT,Vector2.DOWN]:
			var a=floori(view.position.dot(axis)/spacing)
			var b=ceili(view.end.dot(axis)/spacing)
			for i in range(a,b+1):
				var p=axis*(offset.dot(axis)+i*spacing*zoom)
				screen.draw_line(p,p+screen.size*(Vector2.ONE-axis),Color("b4e7ff0d"),1.)
	var county=north()
	if county:
		for id in county.paths:
			var p=county.paths[id][0]
			screen.draw_line(project(Vector2(p.x,-2290)),project(p),Color("8b9cab"),maxf(1.,10*zoom))
			if id<3:
				var line=PackedVector2Array()
				for v in county.paths[id]:line.append(project(v))
				screen.draw_polyline(line,Color("e3bc75"),maxf(1.6,14*zoom),true)
			else:screen.draw_rect(area(Rect2(p-Vector2(170,195),Vector2(340,200))),Color("556c4a" if id<5 else "566575"))
	if city.get("avalon",false):leisure()
	for pos in groves:
		if view.has_point(pos):screen.draw_circle(project(pos),clampf(zoom*4.,1.1,15.),Color("30655c"))
	for r in blocks:
		if not view.intersects(r):continue
		var rect=area(r)
		if zoom>.5:
			screen.draw_rect(Rect2(rect.position+Vector2(1,2),rect.size),Color("111d2a"))
		var new_lot=expanded.has(r)
		screen.draw_rect(rect.grow(.45 if zoom<.45 else 0.),Color("57adac" if new_lot else "637e98"))
		if zoom>1:screen.draw_rect(rect,Color("708298"),false,1)
	for lot in period_sites().values():
		if view.intersects(lot):screen.draw_rect(area(lot),Color("c69b65"))
	for r in tiles:
		if view.intersects(r):screen.draw_rect(area(r).grow(.4),Color("9eafbb"))
	var transform=Transform2D(Vector2(zoom,0),Vector2(0,zoom),offset)
	for edge in [true,false]:
		for seg in streets:
			var major=seg[2]
			var width=maxf(seg[1]*zoom,2.6 if major else 1.65)
			var tint=Color("e6c58f") if major else Color("b2c1cd")
			screen.draw_polyline(transform*seg[0],INK if edge else tint,width+(2. if edge else 0.),true)
	if not mini:
		var bounds=area(gps.world.world_rect())
		screen.draw_rect(bounds,Color("a2d5ea35"),false,1.)

func route(mini=false):
	var width=5. if mini else clampf(zoom*4.,4.,8.)
	for j in gps.legs.size():
		var leg=gps.legs[j]
		var path=leg.path
		var color=ROUTE if j==0 else Color("9980ec")
		if path.size()>1:
			var pts=Transform2D(Vector2(zoom,0),Vector2(0,zoom),offset)*path
			screen.draw_polyline(pts,Color("341e5b"),width+3.,true)
			screen.draw_polyline(pts,color,width,true)
		if path.size():
			dashes(leg.start,path[0],color)
			dashes(leg.end,leg.goal,color)


func dashes(a,b,color):
	var p=project(a)
	var q=project(b)
	if p.distance_to(q)>2:screen.draw_dashed_line(p,q,color,2.6,5.,true,true)

func text(p:Vector2,s:String,sz:int=14,tint:Color=TEXT,strong=false,align=HORIZONTAL_ALIGNMENT_LEFT,width=-1,outline=0):
	var f=bold if strong else font
	if outline:screen.draw_string_outline(f,p,s,align,width,sz,outline,INK)
	screen.draw_string(f,p,s,align,width,sz,tint)

func panel(rect:Rect2,color:Color,border=Color.TRANSPARENT,radius=12):
	var box=StyleBoxFlat.new()
	box.bg_color=color
	box.set_corner_radius_all(radius)
	box.border_color=border
	if border.a>0.:box.set_border_width_all(1)
	screen.draw_style_box(box,rect)

func tint(kind):return Color(TINT.get(kind,"92c9d9"))

func stroke(p,raw,color,width=1.8):
	var line=PackedVector2Array()
	for i in range(0,raw.size(),2):line.append(p+Vector2(raw[i],raw[i+1]))
	screen.draw_polyline(line,color,width,true)

func icon(p,kind,c):
	match kind:
		"home":
			stroke(p,[-8,0,0,-7,8,0],c)
			stroke(p,[-6,-1,-6,6,-1,6,-1,1,2,1,2,6,6,6,6,-1],c)
		"story","star":
			stroke(p,[0,-8,2,-2,8,0,2,2,0,8,-2,2,-8,0,-2,-2,0,-8],c)
		"train":
			stroke(p,[-5,4,-5,-6,5,-6,5,4,-5,4,-7,7],c)
			stroke(p,[5,4,7,7],c)
			stroke(p,[-5,0,5,0],c)
		"food":
			stroke(p,[-6,-7,-6,-1,-2,-1,-2,-7],c)
			stroke(p,[-4,-7,-4,7],c)
			stroke(p,[5,7,5,-7,2,-2,2,1,5,1],c)
		"plane":stroke(p,[0,-8,1,-3,8,2,1,1,1,5,3,7,0,6,-3,7,-1,5,-1,1,-8,2,-1,-3,0,-8],c,1.5)
		"arcade":
			stroke(p,[-8,5,-6,-5,6,-5,8,5,3,2,-3,2,-8,5],c)
			stroke(p,[-5,-1,-1,-1],c)
			stroke(p,[-3,-3,-3,1],c)
			screen.draw_circle(p+Vector2(4,-1),1.4,c)
		"fish":
			stroke(p,[-8,-4,-8,4,1,-4,5,-3,8,0,5,3,1,4,-8,-4],c)
			screen.draw_circle(p+Vector2(4,0),1.,c)
		"fuel":
			stroke(p,[-7,6,3,6,1,6,1,-7,-6,-7,-6,6],c)
			stroke(p,[-6,-1,4,-1,4,4,7,4,7,-3,4,-6],c)
		"park":
			stroke(p,[0,-8,-7,4,7,4,0,-8],c)
			stroke(p,[0,4,0,8],c)
		"pin":
			screen.draw_arc(p+Vector2.UP*2,5.,0,TAU,20,c,1.8,true)
			stroke(p,[-4,1,0,7,4,1],c)
			screen.draw_circle(p+Vector2.UP*2,1.4,c)
		_:
			stroke(p,[-6,-3,6,-3,7,6,-7,6,-6,-3],c)
			stroke(p,[-3,-2,-3,-6,3,-6,3,-2],c)
			if kind=="work":stroke(p,[-6,1,6,1],c)

func player(p:Vector2):
	screen.draw_circle(p,19.,Color("3eebd22b"),true,-1,true)
	var shape=PackedVector2Array([Vector2(0,-12),Vector2(9,9),Vector2(0,5),Vector2(-9,9)])
	for i in shape.size():shape[i]=shape[i].rotated(-gps.cam.heading)
	screen.draw_colored_polygon(Transform2D(Vector2(1.4,0),Vector2(0,1.4),p)*shape,INK)
	screen.draw_colored_polygon(Transform2D(0.,p)*shape,MINT)

func pin(p:Vector2,number:int):
	screen.draw_circle(p,14.,INK,true,-1,true)
	screen.draw_circle(p,11.5,ROUTE,true,-1,true)
	text(p+Vector2(-11,5),str(number),14,INK,true,HORIZONTAL_ALIGNMENT_CENTER,22)

func beacon(p:Vector2,kind):
	var c=tint(kind)
	screen.draw_circle(p,14.,INK,true,-1,true)
	screen.draw_circle(p,12.,c,true,-1,true)
	icon(p,kind,INK)
