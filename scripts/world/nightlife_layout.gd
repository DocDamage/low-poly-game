extends RefCounted
## Add the existing Mirage Mile landmark once to the verified empty stock parcel.
## Leave handmade maps, edited parcels, submerged land and moved landmarks alone.
const LANDMARK="avalon_Mile"
const ASSET="@site/Landmark/Mile"
const PLOT=Rect2(1301,-375,146,64)
const POSITION=[1374,0,-343]
const SIZE=[52,21.8097496032715,134]
const ANCHORS={"avalon_Pearl":[1366,0,-612],"avalon_Flush":[1550,0,-334],"avalon_Cactus":[1656,0,-334],"avalon_Dice":[1762,0,-334]}

static func point(v:Array)->Vector2:return Vector2(float(v[0]),float(v[2]))
static func box(o:Dictionary)->Rect2:
	var a:Variant=o.get("asset",{})
	if not a is Dictionary:return Rect2()
	var size:Array=a.get("size",[])
	var at:Array=o.get("position",[])
	var scale:Array=o.get("scale",[1,1,1])
	var rotation:Array=o.get("rotation_deg",[0,0,0])
	if size.size()!=3 or at.size()!=3 or scale.size()!=3 or rotation.size()!=3:return Rect2()
	var w:=absf(float(size[0])*float(scale[0]))
	var h:=absf(float(size[2])*float(scale[2]))
	var ang:=deg_to_rad(float(rotation[1]))
	var dims:=Vector2(absf(cos(ang))*w+absf(sin(ang))*h,absf(sin(ang))*w+absf(cos(ang))*h)
	return Rect2(point(at)-dims*.5,dims)

static func place(data:Dictionary,asset_available:bool)->bool:
	var city:Dictionary=data.get("city",{})
	if not asset_available or not city.get("avalon",false) or int(city.get("layout_revision",0))!=4 or city.get("nightlife_layout",0)!=0:return false
	if data.get("terrain",{}).has("heights"):return false
	var found:Dictionary={}
	for o in data.get("objects",[]):
		var a:Variant=o.get("asset",{})
		if not a is Dictionary:return false
		if o.get("uid","")==LANDMARK or a.get("id","")==ASSET:
			city.nightlife_layout=1
			return false
		if ANCHORS.has(o.get("uid","")):
			if o.get("position",[]).size()!=3 or point(o.position)!=point(ANCHORS[o.uid]) or absf(float(o.position[1])-float(ANCHORS[o.uid][1]))>.01 or a.get("id","")!="@site/Landmark/"+str(o.uid).trim_prefix("avalon_"):return false
			found[o.uid]=true
		if o.get("layer","")=="vehicle":continue
		var b:=box(o)
		if b.has_area() and PLOT.intersects(b,true):return false
		if not b.has_area() and o.get("position",[]).size()==3 and PLOT.has_point(point(o.position)):return false
	if found.size()!=ANCHORS.size():return false
	# Conservative exclusion around every existing road segment (including sidewalks).
	for path in city.get("paths",[]):
		var points:Array=path.get("points",[])
		for i in range(1,points.size()):
			var a:=Vector2(float(points[i-1][0]),float(points[i-1][1]))
			var b:=Vector2(float(points[i][0]),float(points[i][1]))
			var bounds:=Rect2(a,Vector2.ZERO).expand(b).grow(20.)
			if PLOT.intersects(bounds,true):return false
	for site in city.get("operations",{}).get("sites",[]):
		if site.get("at",[]).size()==3 and PLOT.grow(30.).has_point(point(site.at)):return false
	var water:Dictionary=data.get("water",{})
	var span:=float(water.get("span",0.))
	var image:=Image.new()
	if span<=0 or image.load_png_from_buffer(Marshalls.base64_to_raw(water.get("mask","")))!=OK:return false
	var dims:=Vector2(image.get_size())
	var start:=((PLOT.position/span+Vector2(.5,.5))*dims).floor()
	var end:=((PLOT.end/span+Vector2(.5,.5))*dims).ceil()
	if start.x<0 or start.y<0 or end.x>=dims.x or end.y>=dims.y:return false
	for y in range(int(start.y),int(end.y)+1):
		for x in range(int(start.x),int(end.x)+1):
			if image.get_pixel(x,y).r>.5:return false
	data.objects.append({"uid":LANDMARK,"asset":{"id":ASSET,"source":"","group":"","name":"Mirage Mile","pack":"City landmarks","size":SIZE.duplicate()},"position":POSITION.duplicate(),"rotation_deg":[0,90,0],"scale":[1,1,1],"layer":"structure","placement":{"mode":"ground"},"use":"Business","district":"Neon Mile"})
	city.nightlife_layout=1
	return true
