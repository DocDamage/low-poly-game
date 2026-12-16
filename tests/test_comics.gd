extends SceneTree
var errors=0
func _initialize():
	change_scene_to_file("res://scenes/main.tscn")
	run.call_deferred()
func check(value,label):
	if not value:errors+=1
	print("PASS " if value else "FAIL ",label)
func run():
	for i in 12:await process_frame
	var m=current_scene
	var phone=m.hud.phone
	var story="--story-test" in OS.get_cmdline_user_args()
	await m.hud.start_role("Story" if story else "Citizen")
	if story:phone.tale.ui.cancel()
	for i in 8:await process_frame
	var cam=m.cinema
	cam.leave()
	cam.enter("Walk")
	var Outing=preload("res://scripts/quad/outing.gd")
	phone.open("Field trips")
	Outing.start(phone,"campus",0,0)
	var trip=phone.trip
	var g=trip.game
	g.enter(0,0)
	var c=g.comics
	check(c.books.size()==67,"archive")
	var total=0
	for book in c.books:
		total+=book.pages.size()
		check(c.zip.file_exists(book.pages[0].file) and c.zip.file_exists(book.pages[-1].file),book.id)
	check(total==1667,"all pages")
	await shot("rack")
	g.button(KEY_E,true)
	for i in 20:await process_frame
	await shot("browse")
	g.button(KEY_E,true)
	check(c.photo!=null,"open Sunday")
	g.button(KEY_R,true)
	g.button(KEY_DOWN,true)
	await shot("contents")
	g.button(KEY_E,true)
	check(c.page==1,"jump to Sunday")
	await shot("sunday")
	g.button(KEY_UP,true)
	g.step(.05,Vector2.RIGHT)
	check(c.zoom>1,"zoom")
	await shot("zoom")
	g.button(KEY_F,true)
	g.button(KEY_E,true)
	check(c.page==1,"bookmark")
	g.button(KEY_F,true)
	g.button(KEY_Q,true)
	g.button(KEY_E,true)
	g.button(KEY_RIGHT,true)
	check(c.photo and c.current().id=="ep01","episode")
	await shot("episode")
	g.button(KEY_F,true)
	for i in 3:g.button(KEY_DOWN,true)
	g.button(KEY_E,true)
	c.show_page(5)
	check(c.frames.size()==6 and c.photo,"animated panels")
	g.button(KEY_F,true)
	g.button(KEY_F,true)
	trip.finish()
	await process_frame
	var life=m.life
	var shops=m.editor.world.objects.values().filter(func(o):return life.venue(o)=="Bookshop")
	check(shops.size()>0,"city bookshops")
	print("Bookshops ",shops.size())
	if shops:
		cam.interior(shops[0])
		var t=life.trade
		var wallet=t.player()
		wallet.cash=500
		wallet.comic_collection=[]
		t.book(cam.room_uid).goods=20
		t.book(cam.room_uid).closed=false
		cam.current=cam.room.position+Vector3(3.24,0,.6)
		check(cam.at_comics(),"physical store rack")
		cam.use_room()
		c=phone.trip.game
		c.button(KEY_R,true)
		var cash=wallet.cash
		check(cash<500 and c.owned(c.current()),"purchase")
		c.button(KEY_R,true)
		check(wallet.cash==cash,"no double charge")
		phone.trip.finish()
		await process_frame
		cam.leave()
		cam.enter("Walk")
		Outing.start(phone,"comics",0,0)
		c=phone.trip.game
		c.button(KEY_E,true)
		check(c.state=="read" and c.page==1,"personal copy")
		c.button(KEY_F,true)
		c.button(KEY_Q,true)
		c.button(KEY_DOWN,true)
		c.button(KEY_E,true)
		check(c.state=="browse","unowned")
		phone.trip.finish()
	print("Comic failures ",errors)
	quit(errors)

func shot(id):
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://build/comic-"+id+".png")
