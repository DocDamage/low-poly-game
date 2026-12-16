extends RefCounted
const INK=Color("0b1e2c")
const PAGE=Color("f5ecd7")
const GOLD=Color("ffcc79")
const ICE=Color("85dccc")
const MID=Vector2(560,325)
var zip:=ZIPReader.new()
var page_root:=""
var data:Dictionary={}
var index:=0
var page:=-1
var pages:Array=[]
var sky:=false
var point:=-1
var factor:=1.
var offset:=Vector2.ZERO
var photo:Texture2D
var font_size:=21
var marks:=ConfigFile.new()
var key:=""
var cache:={}
var turns:=0
var turn=preload("res://scripts/quad/campus/page_turn.gd").new()
const MARKS="user://reading-room.cfg"
func setup(space:bool):
	sky=space
	var folder:=OS.get_executable_path().get_base_dir()
	if OS.has_feature("editor"):folder=ProjectSettings.globalize_path("res://build")
	page_root=folder.path_join("Collections/Pages")
	if zip.open(folder.path_join("Collections/Reading.zip"))!=OK:return
	data=JSON.parse_string(zip.read_file("index.json").get_string_from_utf8())
	marks.load(MARKS)
	if sky:field(0)
	else:index=clampi(marks.get_value("reader","title",0),0,data.books.size()-1)

func image(path:String):
	var pic:=Image.new()
	var bytes:=zip.read_file(path)
	var code:=pic.load_png_from_buffer(bytes) if path.ends_with(".png") else pic.load_jpg_from_buffer(bytes)
	if code==OK:
		pic.generate_mipmaps()
		photo=ImageTexture.create_from_image(pic)

func field(i:int):
	index=posmod(i,data.sky.size())
	point=-1
	factor=1.
	offset=Vector2.ZERO
	photo=null
	image(data.sky[index].file)

func aim(step:int):
	if index!=0:field(0)
	var list:Array=data.sky[0].points
	point=posmod(point+step,list.size())
	var p:Array=list[point]
	factor=22.
	offset=(photo.get_size()*.5-Vector2(p[0],p[1]))*fit()*factor

func fit()->float:
	return minf(1088./photo.get_width(),492./photo.get_height())

func line_width(word:String)->float:
	if not cache.has(word):cache[word]=ThemeDB.fallback_font.get_string_size(word,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x
	return cache[word]

func read(rebuild:=false):
	key=data.books[index].key
	var layout:=page_root.path_join(key+".pages")
	if not rebuild and font_size==21 and FileAccess.file_exists(layout):
		var input:=FileAccess.open_compressed(layout,FileAccess.READ)
		if input:
			var saved=input.get_var(false)
			if saved is Array and saved.size()>0:
				pages=saved
				go(marks.get_value("page",key,0))
				return
	var parts:Array=JSON.parse_string(zip.read_file(key+"/text.json").get_string_from_utf8())
	pages.clear()
	cache.clear()
	var lines:=PackedStringArray()
	var limit:=floori(462./(font_size+7))
	for raw in parts:
		var para:String=raw
		if para.begins_with("@") and zip.file_exists(key+"/"+para.substr(1)):
			if lines.size():pages.append(lines);lines=PackedStringArray()
			pages.append(para.substr(1))
			continue
		var row:="    "
		var width:=line_width(row)
		for token in para.split(" ",false):
			var word:String=token
			while word.length()>0:
				var part:=word
				if part.length()>36 and line_width(part)>836:
					part=word.left(28)
				var w:=line_width(part+" ")
				if width+w>849:
					lines.append(row)
					row=""
					width=0
				row+=part+" "
				width+=w
				word=word.substr(part.length())
		lines.append(row)
		while lines.size()>=limit:
			pages.append(lines.slice(0,limit))
			lines=lines.slice(limit)
	if lines.size():pages.append(lines)
	if rebuild:
		DirAccess.make_dir_recursive_absolute(page_root)
		var output:=FileAccess.open_compressed(layout,FileAccess.WRITE)
		output.store_var(pages)
		output.close()
	cache.clear()
	go(marks.get_value("page",key,0))

func go(i:int):
	page=clampi(i,0,pages.size()-1)
	photo=null
	offset=Vector2.ZERO
	factor=1.
	if pages[page] is String:image(key+"/"+pages[page])
	marks.set_value("reader","title",index)
	marks.set_value("page",key,page)
	marks.save(MARKS)

func handle(a,e:InputEvent):
	if e is InputEventMouseMotion:
		if photo and factor>1.:
			offset+=e.relative/maxf(.01,a.canvas_scale)
			bound()
		return
	var k:=0
	if e is InputEventKey and e.pressed:k=e.keycode
	elif e is InputEventMouseButton and e.pressed:
		match e.button_index:
			MOUSE_BUTTON_WHEEL_UP:k=KEY_EQUAL if photo else KEY_UP
			MOUSE_BUTTON_WHEEL_DOWN:k=KEY_MINUS if photo else KEY_DOWN
			MOUSE_BUTTON_LEFT:k=KEY_ENTER
	if not k:return
	if k in [KEY_ESCAPE,KEY_X,KEY_L,KEY_TAB]:
		if not sky and page>=0 and k in [KEY_ESCAPE,KEY_TAB]:
			photo=null
			page=-1
			turn.leaf=null
		elif sky and k in [KEY_ESCAPE,KEY_TAB]:
			a.sky_field.show()
			a.archive=null
		else:a.close()
		return
	if data.is_empty():return
	if photo and k in [KEY_EQUAL,KEY_PLUS,KEY_MINUS,KEY_KP_ADD,KEY_KP_SUBTRACT,KEY_R]:
		var old:=factor
		factor=1. if k==KEY_R else clampf(factor*(.8 if k in [KEY_MINUS,KEY_KP_SUBTRACT] else 1.25),1.,64.)
		offset*=factor/old
		bound()
		return
	var step:=int(k in [KEY_RIGHT,KEY_DOWN,KEY_ENTER,KEY_SPACE,KEY_PAGEDOWN])-int(k in [KEY_LEFT,KEY_UP,KEY_PAGEUP])
	if sky:
		if k in [KEY_UP,KEY_DOWN,KEY_SPACE,KEY_ENTER]:aim(-1 if k==KEY_UP else 1)
		elif step:field(index+step)
		elif k==KEY_HOME:field(0)
	elif page<0:
		if k in [KEY_SPACE,KEY_ENTER]:read()
		elif k==KEY_HOME:index=0
		elif k==KEY_END:index=data.books.size()-1
		elif step:index=posmod(index+step*(8 if k in [KEY_LEFT,KEY_RIGHT,KEY_PAGEUP,KEY_PAGEDOWN] else 1),data.books.size())
	else:
		var previous_page=page
		if k==KEY_HOME:go(0)
		elif k==KEY_END:go(pages.size()-1)
		elif k==KEY_I:
			for j in range(1,pages.size()+1):
				var i:=posmod(page+j,pages.size())
				if pages[i] is String:go(i);break
		elif k in [KEY_EQUAL,KEY_MINUS]:
			var fraction:=float(page)/pages.size()
			font_size=clampi(font_size+(2 if k==KEY_EQUAL else -2),17,29)
			read()
			go(roundi(pages.size()*fraction))
		elif step:
			var before:=page
			go(page+step*(10 if k in [KEY_PAGEUP,KEY_PAGEDOWN] else 1))
			if before!=page:turns+=1
			if turns>=3 and a.mode=="library":a.finish()

		turn.start(a,previous_page,page)

func bound():
	var span:Vector2=(photo.get_size()*fit()*factor*.5-Vector2(200,115)).max(Vector2.ZERO)
	offset=offset.clamp(-span,span)
	if factor==1.:offset=Vector2.ZERO

func draw(a):
	var controls=a.cam.pad
	var pad=controls.modern and controls.active
	a.draw_rect(Rect2(-a.offset/a.canvas_scale,a.size/a.canvas_scale),INK)
	if data.is_empty():
		a.words("Collections/Reading.zip is missing. Press X to leave.",560,325,23)
		return
	if page<0 and not sky:
		a.words("CIVIC LIBRARY     /     %d VOLUMES"%data.books.size(),300,52,24,GOLD)
		a.words("PROJECT GUTENBERG     •     OFFLINE",873,51,15,ICE)
		var start:int=index-index%8
		for i in range(start,mini(start+8,data.books.size())):
			var book:Dictionary=data.books[i]
			var y:=110+(i-start)*56
			if i==index:a.box(45,y-30,1030,52,Color("245360"))
			a.words("%02d"%(i+1),88,y,18,GOLD)
			a.words(book.title.split(" / ")[0].left(74),504,y,20,PAGE,742)
			a.words(book.group,972,y,16,ICE,176)
		var active:Dictionary=data.books[index]
		a.words("%s    •    %d images    •    Resume at page %d"%[active.author,active.images,1+int(marks.get_value("page",active.key,0))],560,565,18,GOLD,1020)
		a.words(controls.words("↑ ↓ Select     ← → Shelf     A Open     B Leave") if pad else "↑ ↓ Select     ← → Shelf     Enter Open     X Leave",560,614,18)
		return
	if photo:
		var dims:=photo.get_size()*fit()*factor
		a.draw_texture_rect(photo,Rect2(MID+offset-dims*.5,dims),false)
	else:
		a.box(86,77,948,494,PAGE)
		var y:=105
		for line in pages[page]:
			a.draw_string(ThemeDB.fallback_font,Vector2(129,y),line,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,INK)
			y+=font_size+7
	if not sky and page>=0:turn.draw(a,Rect2(86,77,948,494),a.offset,a.canvas_scale)
	a.box(-a.offset.x/a.canvas_scale,-a.offset.y/a.canvas_scale,a.size.x/a.canvas_scale,76+a.offset.y/a.canvas_scale,INK)
	a.box(-a.offset.x/a.canvas_scale,574,a.size.x/a.canvas_scale,76+a.offset.y/a.canvas_scale,INK)
	if sky:
		var item:Dictionary=data.sky[index]
		a.words("HUBBLE  /  %02d"%[index+1],112,45,17,ICE)
		a.words("Hubble Ultra Deep Field" if index==0 else item.title,548,45,23,PAGE,662)
		a.words(("Field %02d   "%[point+1] if point>=0 else "")+"%.1f×"%factor,972,45,19,GOLD)
		a.words(item.credit,560,595,14,ICE,1020)
		a.words(controls.words("← → Images   ↑ ↓ Galaxies   LB / RB zoom   RS pan   X fit   Y telescope   B back") if pad else "← → Images    ↑ ↓ Deep Field galaxies    Wheel Zoom    Mouse Pan    R Fit    Tab Telescope    X Leave",560,628,17)
	else:
		a.words(data.books[index].title.split(" / ")[0].left(80),454,45,22,PAGE,780)
		a.words("%d / %d"%[page+1,pages.size()],971,45,18,GOLD)
		a.words(controls.words("← → Page    L3 Illustration    LB / RB size    Y Shelves    B Back") if pad else "← → Turn page    PgUp/Dn Skip 10    I Next illustration    +/− Size    Tab Shelves    X Leave",560,614,18)
