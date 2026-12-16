extends Node3D
# Newsstand shared by the university, shops and personal collection.
var tour
var zip=ZIPReader.new()
var books=[]
var shelf=[]
var cursor=0
var section=""
var rack
var copy
var screen
static var covers={}
var frames=[]
var frame=0
var timer=0.
var photo
var page=0
var turn=preload('res://scripts/quad/campus/page_turn.gd').new()
var sheet=Rect2()
var old_sheet=Rect2()
var index_cursor=0
var elapsed=0.
var zoom=1.
var pan=Vector2.ZERO
var state="idle"
var notice=""
var library=false
var vendor=""
var width=0.
var height=0.
var ink=Color("111f2d")
var cream=Color("fff2ce")
var gold=Color("ffc65b")
var teal=Color("86e1d6")

func setup(host,_n,_goal):
	tour=host
	var cam=tour.phone.cam
	if cam.room and cam.room_kind in ["Bookshop","Game store","Record shop"]:vendor=cam.room_uid
	mount(self,false)
	if books:open_rack()
	else:tour.hud("Comic archive unavailable","Install Collections/Comics.zip")

func mount(location,at_library,store=false):
	library=at_library
	if not books:
		var base=ProjectSettings.globalize_path("res://build") if OS.has_feature("editor") else OS.get_executable_path().get_base_dir()
		for path in [base,OS.get_environment("LOCALAPPDATA").path_join("New Avalon")]:
			if zip.open(path.path_join("Collections/Comics.zip"))==OK:
				books=JSON.parse_string(zip.read_file("index.json").get_string_from_utf8())
				break
		if not books:return
		if store:
			fill(location)
			return
		screen=Control.new()
		tour.add_child(screen)
		screen.mouse_filter=Control.MOUSE_FILTER_IGNORE
		screen.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		screen.draw.connect(paint)
	fill(location)

func fill(location):
	rack=MeshInstance3D.new()
	rack.mesh=load("res://scripts/quad/outing.gd").model("Newsstand")
	location.add_child(rack)
	rack.position=Vector3(0,0,1.3)
	var sign=Label3D.new()
	rack.add_child(sign)
	sign.text="S U N D A Y    /    C O M I C S"
	sign.font_size=64
	sign.pixel_size=.0028
	sign.position=Vector3(0,2.17,.208)
	sign.modulate=cream
	for i in 21:
		var b=books[int(i*books.size()/21.)]
		var sprite=face(rack,b)
		sprite.position=Vector3((i%7-3)*.399,.60+int(i/7)*.56,.285)

func image(data,small=false):
	var im=Image.new()
	var bytes=zip.read_file(data.file)
	var err=im.load_webp_from_buffer(bytes) if data.file.ends_with(".webp") else im.load_png_from_buffer(bytes) if data.file.ends_with(".png") else im.load_jpg_from_buffer(bytes)
	if err!=OK:return null
	if small:im.resize(256,360,Image.INTERPOLATE_LANCZOS)
	return ImageTexture.create_from_image(im)

func face(parent,b):
	var s=Sprite3D.new()
	parent.add_child(s)
	if not covers.has(b.id):covers[b.id]=image(b.pages[1 if b.id.begins_with("ep") else 0],true)
	s.texture=covers[b.id]
	s.pixel_size=.001333
	s.shaded=true
	return s

func player():return tour.phone.main.life.trade.player()
func owned(b):return b.id in player().get("comic_collection",[])
func allowed(b):return library or owned(b)
func current():return shelf[cursor]
func open_rack():
	for ui in [tour.info,tour.panel,tour.get_node("Reticle")]:ui.hide()
	state="browse"
	section="Owned" if not library and not vendor and player().get("comic_collection",[]) else "All"
	filter_books()
	tour.view(Vector3(0,1.45,4.3),Vector3(0,1.27,1.3))
	update_copy()

func filter_books():
	shelf=books.filter(func(b):return section=="All" or (section=="Owned" and owned(b)) or b.series==section)
	if not shelf:
		section="All"
		shelf=books
	cursor=0

func update_copy():
	if is_instance_valid(copy):copy.queue_free()
	var b=current()
	var thin=b.id.begins_with("ep")
	copy=tour.part("Issue" if thin else "Annual",Vector3.ZERO,tour.camera)
	var cover=face(copy,b)
	cover.position.z=.012 if thin else .044
	elapsed=0.
	notice=""
	place()

func place():
	var a=smoothstep(0.,.39,elapsed)
	var offset=tan(deg_to_rad(tour.camera.fov*.5))*screen.size.aspect()
	copy.position=Vector3(0,-.32,-2.48).lerp(Vector3(-.56*offset*.73,0,-.73),a)
	copy.rotation=Vector3(-.09*(1.-a),.28+.26*sin(elapsed*1.3),-.04)

func buy():
	var b=current()
	if not vendor or owned(b):return
	var trade=tour.phone.main.life.trade
	if not trade.sale(vendor,"",false,0,{},b.series+" / "+b.title):
		notice="Check shop hours, stock and wallet"
		return
	var items=player().get("comic_collection",[]).duplicate()
	items.append(b.id)
	tour.record("comic_collection",items)
	notice="Added to your collection"

func show_page(n):
	var b=current()
	var before=page
	page=clampi(n,0,b.pages.size()-1)
	frames=b.pages[page].get("frames",[])
	frame=0
	timer=0.
	photo=image(frames[0] if frames else b.pages[page])
	zoom=1.
	pan=Vector2.ZERO
	if state=="read":
		old_sheet=sheet
		turn.start(screen,before,page)
	else:turn.leaf=null
	state="read"
	copy.hide()
	var marks=player().get("comic_marks",{}).duplicate()
	marks[b.id]=page
	tour.record("comic_marks",marks)

func button(k,pressed):
	if not pressed or not books:return
	var back=k==KEY_F
	var ok=k in [KEY_SPACE,KEY_E]
	var dir={KEY_UP:-1,KEY_DOWN:1,KEY_LEFT:-10,KEY_RIGHT:10}.get(k,0)
	if state=="browse":
		if back:
			copy.queue_free()
			state="idle"
			for ui in [tour.info,tour.panel,tour.get_node("Reticle")]:ui.show()
			screen.queue_redraw()
			if not library:tour.finish()
		elif k in [KEY_Q,KEY_SHIFT]:
			var series=["All","Owned"]
			for b in books:
				if b.series not in series:series.append(b.series)
			if not player().get("comic_collection",[]):series.erase("Owned")
			section=series[posmod(series.find(section)+(1 if k==KEY_SHIFT else -1),series.size())]
			filter_books()
			update_copy()
		elif dir:
			cursor=posmod(cursor+dir,shelf.size())
			update_copy()
		elif k==KEY_R and vendor:buy()
		elif ok and allowed(current()):show_page(int(player().get("comic_marks",{}).get(current().id,0)))
	elif state=="contents":
		if back:state="read"
		elif dir:index_cursor=posmod(index_cursor+dir,current().pages.size())
		elif ok:show_page(index_cursor)
	elif state=="read":
		if back:
			photo=null
			state="browse"
			update_copy()
		elif k==KEY_R:
			state="contents"
			index_cursor=page
		elif k in [KEY_LEFT,KEY_RIGHT]:show_page(page+(1 if k==KEY_RIGHT else -1))
		elif k in [KEY_UP,KEY_DOWN,KEY_Q,KEY_SHIFT] or ok:
			zoom=clampf(zoom*(1.5 if k in [KEY_UP,KEY_SHIFT] or ok else 1./1.5),1.,9.)
			if zoom==1:pan=Vector2.ZERO

func look(v):
	if state=="read" and zoom>1:pan-=v*480.

func step(dt,move):
	if not books or state=="idle":return
	elapsed+=dt
	if state=="browse":place()
	if state=="read" and frames:
		timer+=dt*1000
		if timer>=frames[frame].ms:
			timer=0.
			frame=(frame+1)%frames.size()
			photo=image(frames[frame])
	if state=="read" and zoom>1:pan-=move*dt*680.
	screen.queue_redraw()

func rect(x,y,w,h,c):screen.draw_rect(Rect2(x,y,w,h),c)
func line(s,x,y,w,c=Color.WHITE,size=18):
	screen.draw_string(ThemeDB.fallback_font,Vector2(x,y),s,HORIZONTAL_ALIGNMENT_LEFT,w,size,c)

func paint():
	if state=="idle":return
	var scale=minf(screen.size.x/1280.,screen.size.y/720.)
	width=screen.size.x/scale
	height=screen.size.y/scale
	screen.draw_set_transform(Vector2.ZERO,0,Vector2.ONE*scale)
	var b=current()
	if state=="browse":
		var x=width*.45
		var mid=height*.5
		rect(0,height-85,x-32,85,ink)
		line("THE AVALON COLLECTION     /     "+("SINGLE ISSUE" if b.id.begins_with("ep") else "BOUND VOLUME"),27,height-52,x-64,gold,15)
		var dates=b.pages[0].label+"   —   "+b.pages[-1].label
		line(dates+"     •     "+str(int(player().get("comic_marks",{}).get(b.id,0))+1)+" / "+str(b.pages.size()),27,height-21,x-64,cream)
		rect(x-32,0,width-x+32,height,ink)
		rect(x-32,0,5,height,gold)
		line("AVALON    /    "+("LIBRARY" if library else ("COMIC SHOP" if vendor else "PERSONAL SHELF"))+"      •      "+section,x,46,660,teal,20)
		line(b.series,x,100,674,cream,33)
		line(b.title,x,137,668,gold,24)
		line(b.by,x,168,672)
		for i in range(-4,5):
			var j=cursor+i
			if j<0 or j>=shelf.size():continue
			var v=shelf[j]
			var y=mid+i*33
			if i==0:rect(x-9,y-22,668,31,gold)
			line(("%02d     "%(j+1))+v.title,x,y,456,ink if i==0 else cream)
			line("Owned" if owned(v) else v.series.left(18),x+460,y,192,ink if i==0 else teal,16)
		line(str(cursor+1)+" of "+str(shelf.size())+"     •     "+str(b.pages.size())+" pages     •     "+str(player().get("comic_collection",[]).size())+" owned",x,height-164,665,teal)
		line(b.rights,x,height-134,677,cream,14)
		var action="A / X / E   Read" if allowed(b) else "Read free at the university or buy in a bookshop"
		if vendor and not owned(b):action="Y / R   Buy $%d     •     Wallet $%d"%[tour.phone.main.life.trade.price(vendor,0),player().cash]
		line(notice if notice else action,x,height-87,675,gold,21)
		line("D-pad / arrows   Browse     •     LB RB / Q Shift   Series     •     B / F   Back",x,height-41,676)
		return
	rect(0,0,width,height,ink)
	if state=="contents":
		var x=width*.5-370
		line(b.series+"    /    Contents",x,78,806,gold,29)
		for i in range(-6,7):
			var j=index_cursor+i
			if j<0 or j>=b.pages.size():continue
			var y=height*.5+i*36
			if not i:rect(x-8,y-23,733,32,gold)
			line("%03d      %s"%[j+1,b.pages[j].label],x,y,720,ink if not i else cream,20)
		line(b.pages[index_cursor].source,x,height-79,850,cream,14)
		line("Up/down select   •   Left/right skip ten   •   A / E open   •   B / F back",x,height-44,775,teal)
		return
	if photo:
		var dims=photo.get_size()
		dims*=minf((width-32.)/dims.x,(height-104.)/dims.y)*zoom
		var edge=((dims-Vector2(width-32,height-104))*.5).max(Vector2.ZERO)
		pan=pan.clamp(-edge,edge)
		var corner=(Vector2(width,height)-dims)*.5+pan
		rect(corner.x-4,corner.y-4,dims.x+8,dims.y+8,cream)
		screen.draw_texture_rect(photo,Rect2(corner,dims),false)
		sheet=Rect2(corner,dims).intersection(Rect2(0,44,width,height-88))
		if old_sheet.has_area():turn.draw(screen,old_sheet,Vector2.ZERO,scale)
	else:line("Page unavailable",60,150,400)
	rect(0,0,width,43,ink)
	rect(0,height-43,width,43,ink)
	line(b.series+"   /   "+b.pages[page].label+"    •    "+b.by,26,29,width-340,cream)
	line("%d / %d     •     %d%%"%[page+1,b.pages.size(),roundi(zoom*100)],width-255,29,245,gold)
	line("Left/right   Turn      •      Up/down   Zoom      •      WASD / LS   Pan      •      Y / R   Contents      •      B / F   Shelve",26,height-15,width-40,teal)
