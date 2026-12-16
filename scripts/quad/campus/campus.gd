extends Node3D
# Map coordinates in metres east and south of Cross Green. Entrances face south.
const MAP=preload("res://scripts/quad/sites.gd").HALLS
const HISTORY={
	0:"Sterling Memorial Library • 1930 • Look for the long approach across Cross Campus.",
	1:"Beinecke Rare Book Library • 1963 • Pale marble panels soften light for the collections.",
	2:"Harkness Tower • 1921 • The 216-foot tower houses a 54-bell carillon.",
	3:"Connecticut Hall • 1750–52 • This survivor of Old Brick Row is Yale’s oldest building.",
	4:"Phelps Gate • Approach Old Campus through the gateway from the New Haven Green side.",
	11:"Branford and Saybrook • 1921 • A memorial quadrangle became residential colleges.",
	12:"Morse and Ezra Stiles • 1962 • Saarinen broke away from regular Gothic courtyards.",
	14:"Ingalls Rink • 1958 • The high curved roof inspired the nickname The Whale.",
	15:"Kline Biology Tower • 1965 • A landmark at the top of Science Hill.",
	20:"Sterling Divinity Quadrangle • 1932 • A campus within a campus."
}
var life=preload("res://scripts/quad/campus/campus_life.gd").new()
var chart=preload("res://scripts/quad/campus/quad_map.gd").new()
var school=preload("res://scripts/quad/campus/term.gd").new()
var comics=preload("res://scripts/quad/campus/comics.gd").new()
var turn=preload("res://scripts/quad/campus/page_turn.gd").new()
var catalog=false
var catalog_index=0
const COLORS=["Claret","Teal","Navy","Hide"]
var tour
var campus=Node3D.new()
var interior
var here=-1
var floor_id=0
var selected=0
var pos=Vector3(0,0,214)
var yaw=0.
var pitch=-.08
var reader=preload("res://scripts/world/reading_room.gd").new()
var books=[]
var display
var chosen=-1
var paper
var age=0.
var message=""
var map_open=false
var board
var room_kind=""
var direction=1

func setup(host,_n,_g):
	tour=host
	add_child(comics)
	comics.tour=tour
	add_child(campus)
	reader.setup(false)
	tour.part("Green",Vector3.ZERO,campus)
	for i in MAP.size():
		var d=MAP[i]
		tour.part("Hall"+str(d[1]),Vector3(d[2],0,d[3]),campus)
		plaque(campus,d[0],Vector3(d[2],4.66,d[3]+10.91),.007)
	for x in [-153,-91,-47,47,91,153]:
		for y in range(-195,200,27):tour.part("Elm",Vector3(x,0,y),campus)
	life.setup(self)
	chart.setup(self)
	school.setup(self)
	board=Label.new()
	tour.add_child(board)
	board.position=Vector2(32,86)
	board.add_theme_stylebox_override("normal",UITheme.box(Color("132839ed"),Color("c1a367"),9,15))
	board.hide()
	paper=Control.new()
	tour.add_child(paper)
	paper.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	paper.mouse_filter=Control.MOUSE_FILTER_IGNORE
	paper.draw.connect(draw_page)

func plaque(parent,s,p,k):
	var l=Label3D.new()
	parent.add_child(l)
	l.text=s
	l.font_size=62
	l.pixel_size=k
	l.position=p
	l.modulate=Color("fff1b8")
	l.outline_size=10
	return l

func door(i):return Vector3(MAP[i][2],0,MAP[i][3]+12.1)

func enter(i,f):
	here=i
	message=""
	catalog=false
	floor_id=f
	campus.hide()
	if interior:interior.queue_free()
	interior=Node3D.new()
	add_child(interior)
	room_kind=MAP[i][4+f]
	tour.part("Seminar" if room_kind=="Administration" else room_kind,Vector3.ZERO,interior)
	pos=Vector3(0,0,5.72)
	yaw=0.
	pitch=-.11
	if room_kind=="Administration":tour.part("Registrar",Vector3.ZERO,interior)
	elif room_kind in ["Seminar","Laboratory"]:
		var index=(school.LABS if room_kind=="Laboratory" else school.HALLS).find([i,f])
		tour.part("LectureSlate"+str(index if index>=0 else (i+f)%6),Vector3.ZERO,interior)
	for s in [-1,1]:
		var light=OmniLight3D.new()
		light.position=Vector3(s*4,4,0)
		light.light_color=Color("fff0c7")
		light.omni_range=14
		light.light_energy=2.
		interior.add_child(light)
	books.clear()
	if room_kind=="Library":comics.mount(interior,true)
	if room_kind=="Library" and reader.data.has("books"):
		for j in reader.data.books.size():
			var vol=Node3D.new()
			interior.add_child(vol)
			var row=int(j/10)
			vol.position=Vector3((-4.5 if row<4 else 4.5)+(j%10-4.5)*.32,1.48,4.5-(row%4)*3+.56)
			vol.rotation.y=PI/2
			var key=COLORS[j%4]
			tour.part(key,Vector3.ZERO,vol)
			var cover=tour.part(key+"Cover",Vector3(0,0,.072),vol)
			var title=reader.data.books[j].title.get_slice(";",0).left(54)
			var face=plaque(cover,title,Vector3(.17,0,.015),.00029)
			face.width=892
			face.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
			var spine=Node3D.new()
			vol.add_child(spine)
			spine.position=Vector3(-.023,0,0)
			spine.rotation.y=-PI/2
			var number=plaque(spine,"%02d"%(j+1),Vector3(0,.219,.003),.00041)
			number.outline_size=6
			var book=reader.data.books[j]
			var main_title=book.title.split(" / ")[0].split(";")[0]
			for row_id in 2:
				var line=main_title if row_id==0 else book.author
				var label=plaque(spine,line,Vector3(-.026 if row_id==0 else .032,0,0),.00065)
				label.rotation.z=-PI/2
				label.pixel_size=minf(.00072 if row_id==0 else .00052,.372/maxf(1.,ThemeDB.fallback_font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,62).x))
				label.modulate=Color("fff7cf") if row_id==0 else Color("ffde88")
				label.outline_size=5
			books.append([vol,cover,vol.transform])
	school.arrange()

func leave():
	interior.queue_free()
	interior=null
	campus.show()
	pos=door(here)
	yaw=PI
	here=-1
	school.arrange()
	books.clear()
	room_kind=""

func nearest():
	var best=4.
	var result=-1
	for i in MAP.size():
		if pos.distance_to(door(i))<best:
			result=i
			best=pos.distance_to(door(i))
	return result

func nearby_book():
	var best=2.42
	var found=-1
	for i in books.size():
		var v=books[i][0].position-pos-Vector3.UP*1.5
		if v.length()<best and v.normalized().dot(-tour.camera.basis.z)>.37:
			best=v.length()
			found=i
	return found

func pull(i):
	chosen=i
	display=books[i]
	age=0.
	reader.index=i
	reader.read()
	paper.queue_redraw()

func close_book():
	turn.leaf=null
	display[0].transform=display[2]
	display[1].rotation.y=0.
	chosen=-1
	paper.queue_redraw()

func draw_page():
	if chosen<0 or age<1.45:return
	var size=paper.size
	var zoom=minf(size.x/1110.,(size.y-175.)/535.)
	paper.draw_set_transform(size*.5-Vector2(0,18),0.,Vector2.ONE*zoom)
	for i in 4:
		paper.draw_rect(Rect2(-505+i*2,-264+i*3,1010-i*4,528-i*3),Color(["56311e","99743b","cdbb95","fbf2da"][i]))
	paper.draw_rect(Rect2(-490,-253,17,507),Color("d8c5a1"))
	paper.draw_line(Vector2(-454,-245),Vector2(-454,243),Color("a97246"),2.)
	if reader.photo:
		var r=reader.photo.get_size()
		r*=minf(856./r.x,464./r.y)
		paper.draw_texture_rect(reader.photo,Rect2(-r*.5,r),false)
	else:
		var y=-211.
		for line in reader.pages[reader.page]:
			paper.draw_string(ThemeDB.fallback_font,Vector2(-426,y),line,HORIZONTAL_ALIGNMENT_LEFT,880,21,Color("382924"))
			y+=28.

	turn.draw(paper,Rect2(-497,-252,995,512),size*.5-Vector2(0,18),zoom)

func by_rack():
	return room_kind=="Library" and comics.books.size()>0 and absf(pos.x)<1.86 and pos.z>1.6 and pos.z<6.4

func button(k,pressed):
	if comics.state!="idle":
		comics.button(k,pressed)
		return
	if not pressed:return
	if chosen>=0:
		if k in [KEY_F,KEY_E]:close_book()
		elif age>=1.45:
			if k in [KEY_RIGHT,KEY_SPACE,KEY_LEFT,KEY_UP,KEY_DOWN,KEY_Q,KEY_SHIFT]:
				var before=reader.page
				reader.go(reader.page+{KEY_RIGHT:1,KEY_SPACE:1,KEY_LEFT:-1,KEY_UP:-10,KEY_DOWN:10,KEY_Q:-1,KEY_SHIFT:1}[k])
				turn.start(paper,before,reader.page)
				paper.queue_redraw()
		return
	if school.open:
		school.button(k)
		return
	if life.menu:
		life.use(k)
		return
	if k==KEY_TAB and not catalog and not map_open:
		school.open=true
		return
	if books and here>=0 and k==KEY_Q:
		catalog=not catalog
		return
	if catalog:
		if k in [KEY_UP,KEY_DOWN,KEY_RIGHT,KEY_LEFT]:
			catalog_index=posmod(catalog_index+{KEY_UP:-1,KEY_DOWN:1,KEY_RIGHT:10,KEY_LEFT:-10}[k],books.size())
		if k in [KEY_SPACE,KEY_E]:
			catalog=false
			pos=books[catalog_index][0].position+Vector3(0,-1.48,1.24)
			yaw=0.
			pitch=-.14
		elif k==KEY_F:catalog=false
		return
	if here<0:
		if k==KEY_R:map_open=not map_open
		elif map_open:
			if k in [KEY_UP,KEY_DOWN]:selected=posmod(selected+(1 if k==KEY_DOWN else -1),MAP.size())
			if k==KEY_F:map_open=false
			if k==KEY_Q or k in [KEY_E,KEY_SPACE] and life.relay>=0:
				school.follow=-1
				chart.set_goal(selected)
				map_open=false
			elif k in [KEY_E,KEY_SPACE]:
				pos=door(selected)
				yaw=0.
				map_open=false
				school.follow=-1
				chart.set_goal(-1)
		elif k==KEY_Q:
			life.cursor=0
			life.menu="guide"
		elif k in [KEY_E,KEY_SPACE]:
			if life.booth>=0:life.booth_use()
			elif nearest()>=0:enter(nearest(),0)
			elif life.nearby>=0:life.talk()
	elif k==KEY_F:leave()
	elif k==KEY_R:enter(here,(floor_id+1)%(MAP[here].size()-4))
	elif k in [KEY_SPACE,KEY_E]:
		if by_rack():comics.open_rack()
		elif nearby_book()>=0:pull(nearby_book())
		elif room_kind=="Administration":
			school.chosen=0
			school.service_open=true
			school.open=true
		elif room_kind in life.TASKS:life.start(room_kind)
		elif life.nearby>=0:life.talk()
		else:message="Face a numbered book to read"

func controller(e):
	if e is InputEventJoypadButton and e.button_index in [JOY_BUTTON_BACK,JOY_BUTTON_TOUCHPAD,JOY_BUTTON_LEFT_STICK]:
		button(KEY_TAB,e.pressed)
		return true
	return false

func look(v):
	if comics.state!="idle":
		comics.look(v)
		return
	if chosen>=0 or map_open or catalog or life.menu or school.open:return
	yaw-=v.x
	pitch=clampf(pitch-v.y,-1.2,1.14)

func clear(p):
	if here<0:
		if absf(p.x)>155 or absf(p.z)>221:return false
		if absf(p.z-203)<2.74 and absf(p.x)>4.48:return false
		if life.blocked(p):return false
		for d in MAP:
			if absf(p.x-d[2])<16.6 and absf(p.z-d[3])<10.86:return false
	else:
		if room_kind=="Library" and comics.books and absf(p.x)<1.77 and absf(p.z-1.3)<.68:return false
		if absf(p.x)>8.48 or absf(p.z)>7.12:return false
		for j in 4:
			if absf(p.z-(-4.5+3*j))<(1.22 if room_kind!="Library" else .81) and absf(absf(p.x)-4.5)<(3.95 if room_kind=="Dorm" else 2.7):return false
	return true

func step(dt,move):
	chart.update()
	school.tick(dt)
	if school.open:return
	life.tick(dt)
	if life.menu:
		life.display()
		return
	if comics.state!="idle":
		comics.step(dt,move)
		return
	if chosen>=0:
		age+=dt
		var dest=tour.camera.transform*Transform3D(Basis.IDENTITY,Vector3(-.17,0,-.64))
		var start=display[2]
		var lifted=start.translated(Vector3.BACK*.55)
		display[0].transform=start.interpolate_with(lifted,smoothstep(0,.32,age)) if age<.32 else lifted.interpolate_with(dest,smoothstep(.32,.95,age))
		display[1].rotation.y=-PI*smoothstep(1.,1.55,age)
		if age<1.58:paper.queue_redraw()
		var b=reader.data.books[chosen]
		tour.hud(b.title.left(68)+"   •   "+b.author.left(42),"%d / %d   •   Left / right pages • Up / down skip 10 • F / B shelve"%[reader.page+1,reader.pages.size()])
		return
	board.visible=map_open or catalog
	if catalog:
		var list=["STACK DIRECTORY    /    Author and title"]
		for offset in range(-5,6):
			var i=posmod(catalog_index+offset,books.size())
			var b=reader.data.books[i]
			list.append((" ▶ " if offset==0 else "    ")+"%02d   %s    •    %s"%[i+1,b.title.left(49),b.author.left(25)])
		board.text="\n".join(list)
		tour.hud("Library    •    "+str(books.size())+" volumes","Arrows browse • E / X find on shelf • Q / LB close")
		return
	if map_open:
		var lines=["FAIL UNIVERSITY    /    Mint = occupied    •    Gold = clubs"]
		for j in range(-5,6):
			var idx=posmod(selected+j,MAP.size())
			lines.append((" › " if j==0 else "    ")+("%02d    "%(idx+1))+MAP[idx][0]+("    •    "+str(school.count[idx]) if school.live(idx) else ""))
		board.text="\n".join(lines)
		tour.hud("Campus directory",HISTORY.get(selected,"")+"   •   Up/down select • Q / LB GPS • E / X shuttle • R / Y back")
		return
	var basis=Basis(Vector3.UP,yaw)
	var delta=basis*Vector3(move.x,0,move.y)*dt*(10. if tour.down(KEY_SHIFT) else 3.8)
	for axis in [0,2]:
		var p=pos
		p[axis]+=delta[axis]
		if clear(p):pos=p
	tour.camera.transform=Transform3D(basis*Basis(Vector3.RIGHT,pitch),pos+Vector3.UP*1.65)
	if here<0:
		var id=nearest()
		var action="E / X enter "+MAP[id][0] if id>=0 else life.status()
		tour.hud("FAIL UNIVERSITY    /    "+school.time_text()+"    •    "+action,"Y / R   Map    •    Q / LB   Clubs    •    View / Tab   Timetable    •    RB / Shift   Run")
	else:
		if by_rack():
			tour.hud("Sunday Comics    /    "+str(comics.books.size())+" editions","E / X browse comics    •    Q / LB book catalog    •    R / Y floor    •    F / B outside")
			return
		var i=nearby_book()
		tour.hud(MAP[here][0]+"    /    "+room_kind+"    •    Level "+str(floor_id+1)+("    •    "+school.caption if school.caption else ""),("Q / LB catalog   •   " if books else "")+("E / X pull "+reader.data.books[i].title.left(42) if i>=0 else "E / X   "+life.EVENTS.get(room_kind,"Administration")+"    •    Tab / View timetable")+"   •   R / Y floor   •   F / B outside")
