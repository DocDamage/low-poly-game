extends Control
## Channel 3½: the player goes on air. Three formats, each on its own set in the Dead Air Building:
## Talk of the Town (pick a guest, three rounds of warm, weird or hard questions),
## A Word From Our Sponsors (assemble a local commercial from a hook, a claim and a slogan) and
## Live at Eleven (a minute of live news: hit the director's camera cues). Viewers become pay,
## the best audience is kept, and aired shows rerun on the city's screens. 1 2 3 choose, Esc leaves.
const Life=preload("res://scripts/world/citizen_life.gd")
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const Quarter=preload("res://scripts/quad/parks/elsewhere.gd")
const Broadcast=preload("res://scripts/world/broadcast.gd")
const FORMATS:=[["talk","Talk of the Town","interview a guest"],["ads","A Word From Our Sponsors","make a local commercial"],["live","Live at Eleven","read the news live"]]
## Round questions: warm, weird, hard.
const QUESTIONS:=[
	["So, how are you finding New Avalon?","If you were a sandwich, which part would you be?","Why should anyone at home trust you?"],
	["Who's the most important person in your life?","Have you ever been mistaken for furniture?","What's the worst thing you've ever done?"],
	["Any message for the folks at home?","Describe your ideal Tuesday using only one noise.","Isn't it true you only came on for the free coffee?"]]
## id, name, who they are, favourite (0 warm, 1 weird, 2 hard), answers [round][kind].
const HUMANS:=[
	["gary","Gary Lumpkin","grew a marrow the size of a canoe",0,[
		["Honestly? It's the soil. The soil here wants to be famous.","The crust. Holds everything together, nobody thanks it.","Because I've never lied about a vegetable. Not once."],
		["Marjorie. She's the marrow. My wife says that's not funny.","Once. I was sitting very still at a garden show.","I entered a shop-bought cucumber in 1998. I think about it daily."],
		["Water your marrows. Talk to them. Don't tell them about soup.","Fwoomp.","The coffee is a factor. Marjorie is the main factor."]]],
	["dot","Dot Halverson","retiring after forty years as a crossing guard",1,[
		["Slowly, and with a big round sign. That's how I find everything.","The bit that falls out. Free spirit.","Forty years, not one child lost. A few hats. No children."],
		["The lollipop sign. We've been through a lot together.","Yes. A man tried to put his umbrella in me. I was standing still.","I once waved a parade through a red light. It was a very good parade."],
		["Look both ways. Then look a third way. You never know.","Weeeeeeee.","I came for the coffee and I'm staying for the coffee."]]],
	["crisp","Dean Ottoline Crisp","dean of admissions at Fail University",2,[
		["Very well, thank you. Enrolment is up, standards are ... present.","Whichever part has the highest tuition.","Because I have a certificate saying so. We print them ourselves."],
		["The bursar. Without the bursar, there is no me. Or roof.","Twice, at faculty meetings. I didn't correct them.","I rejected someone for being too qualified. They now run the coffee cart. It's excellent."],
		["Apply now. Late fees are also accepted.","Ka-ching.","The coffee is a teaching tool. I'm teaching myself to drink it."]]],
	["penny","Councillor Penny Wise","chair of the city budget committee",2,[
		["Fiscally. I find it fiscally.","The receipt. I keep all of them.","Every penny counts twice. I count it the second time myself."],
		["My accountant. My other accountant is jealous.","Only by people who wanted to put their feet up on a budget.","I once approved a bridge to nowhere. Nowhere is lovely now, by the way."],
		["The new pothole is on schedule. Please enjoy it responsibly.","Tsk.","The coffee is in the budget. Line forty-seven. I checked."]]]]
## Commercials: sponsor, product, hooks, claims, slogans. Each option's score is in SCORES.
const SPONSORS:=[
	["Lumpkin's Marrow Emporium","marrows",
		["Tired of normal-sized vegetables?","Is your garden too quiet?","Hey you! Yes, you with the soup!"],
		["Our marrows are grown to seat four.","Each one comes with a certificate of largeness.","Now available in canoe."],
		["Lumpkin's: go big or go home with a marrow.","Lumpkin's: we're not compensating.","Lumpkin's: it's a vegetable, technically."]],
	["Spore & Sons","welcome loaves",
		["Is your bread too still?","Ever wanted a loaf that waves back?","From a bakery near you, if you live in Little Elsewhere!"],
		["Baked on four worlds, rising on all of them.","Our loaves glow for up to six days.","Gluten-free, gravity-optional, mostly bread."],
		["Spore & Sons: bread that's been places.","Spore & Sons: you knead us.","Spore & Sons: it's fine, it's meant to do that."]],
	["Fail University Night School","night classes",
		["Never finished school? Neither did we!","Do you have evenings and regrets?","Ask yourself: am I learning right now?"],
		["Degrees in under one evening.","Our lecturers are almost all awake.","Graduates report a strong sense of having been there."],
		["Fail University: it's never too late to start failing.","Fail University: accredited by someone.","Fail University: we'll take anyone. Seriously."]],
	["Pre-Owned Weather","second-hand weather",
		["Bored of your forecast?","Remember last Tuesday's drizzle? It's back!","Has your sky let you down?"],
		["Every cloud is checked by a qualified Mossling.","Light rain, one careful owner.","Sunshine, slightly faded, priced to move."],
		["Pre-Owned Weather: why buy new?","Pre-Owned Weather: sold as seen.","Pre-Owned Weather: no refunds, no thunder, no promises."]],
	["Penny Wise for Council","re-election",
		["Do you like roads?","Have you heard of pennies?","A message about your money, which is my money."],
		["Penny Wise has saved the city eleven dollars.","Every pothole fixed under budget, eventually.","Penny Wise once found a pound on the bus. She handed it in."],
		["Penny Wise: every penny counts twice.","Penny Wise: she's already counting.","Penny Wise: vote early, vote frugally."]],
	["Dead Air Mattress Co.","mattresses",
		["Can't sleep? Watch this ad!","Is your mattress too loud?","This commercial will be very quiet. Shh."],
		["Our mattresses are tested by Stiltlings, who sleep standing up.","So silent, even the springs don't know.","Now with 40 percent more air than air."],
		["Dead Air Mattress: we have nothing to say.","Dead Air Mattress: ...","Dead Air Mattress: tune out tonight."]]]
## Per sponsor, points for options 1 2 3 in each slot (some combinations land better than others).
const SCORES:=[[[3,2,1],[1,2,3],[2,3,1]],[[2,3,1],[1,3,2],[3,1,2]],[[3,1,2],[2,1,3],[3,2,1]],[[1,3,2],[3,2,1],[2,3,1]],[[1,2,3],[3,1,2],[1,3,2]],[[2,1,3],[2,3,1],[1,2,3]]]
const HEADLINES:=[
	"Local man grows marrow the size of a canoe; canoe club concerned.",
	"Little Elsewhere's Pre-Owned Weather sells out of drizzle.",
	"Fail University announces a new course in finishing courses.",
	"Council approves pothole; pothole declines comment.",
	"Harbour seagull elected to nothing, campaigns anyway.",
	"Crossing guard Dot Halverson retires; traffic stops in tribute.",
	"Floating rock garden pushed 'by accident'; rocks fine.",
	"Overdue Island tour truck spots something big. Again.",
	"Office of Arrivals extends opening hours to 'whenever'.",
	"Channel 3½ celebrates three and a half years on air."]
var cam
var channel
var layer:CanvasLayer
var info:Label
var caption:Label
var on_air:=false
var stage:="menu"
var format:=""
var step:=0
var viewers:=0.
var choices:=[]
var guest:=[]
var guest_body
var host_body
var actors:=[]
var picks:=[]
var sponsor:=0
var timer:=0.
var cue:=-1
var cue_left:=0.
var hits:=0
var misses:=0
var headline:=0
var shot:=0
var message:=""
var message_time:=0.
var old_fov:=70.
var old_rain:=0.
var old_weather:=true

func open(owner_cam,owner_channel)->void:
	cam=owner_cam
	channel=owner_channel
	if cam.activity:cam.activity.close()
	old_fov=cam.ed.rig.camera.fov
	layer=CanvasLayer.new()
	layer.layer=110
	cam.main.add_child(layer)
	layer.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	info=Label.new()
	add_child(info)
	info.position=Vector2(28,108)
	info.add_theme_font_size_override("font_size",18)
	info.add_theme_stylebox_override("normal",UITheme.box(Color("101a29ed"),Color("ff5fa2"),8,10))
	caption=Label.new()
	add_child(caption)
	caption.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	caption.grow_horizontal=Control.GROW_DIRECTION_BOTH
	caption.offset_top=-150
	caption.offset_bottom=-70
	caption.custom_minimum_size=Vector2(880,0)
	caption.offset_left=-440
	caption.offset_right=440
	caption.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size",20)
	caption.add_theme_stylebox_override("normal",UITheme.box(Color("1e2430f0"),Color("ffd257"),6,12))
	caption.hide()
	cam.activity=self
	if cam.avatar:cam.avatar.hide()
	# Indoors: whatever the sky is doing stays outside.
	old_rain=float(cam.ed.world.water.settings.rain)
	old_weather=bool(cam.weather)
	cam.weather=false
	cam.ed.world.water.settings.rain=0.
	cam.ed.world.water_view.settings_changed()
	menu()

func book()->Dictionary:
	return channel.book()

func player()->Dictionary:
	return channel.player()

func say(text:String,seconds:=4.)->void:
	message=text
	message_time=seconds

func line(text:String)->void:
	caption.text=text
	caption.visible=text!=""

# --- staging -------------------------------------------------------------------------------------
func set_mark(key:String,name:String)->Array:
	return channel.layout().sets[key][name]

func place_actors(key:String)->void:
	clear_actors()
	var host_mark:Array=set_mark(key,"host")
	host_body=cam.main.life._person(37,false,player())
	channel.add_child(host_body)
	host_body.position=Vector3(host_mark[0],host_mark[1],host_mark[2])
	host_body.rotation.y=0.
	actors.append(host_body)
	if key=="talk" and guest.size()>0:
		var g:Array=set_mark(key,"guest")
		var at:=Vector3(g[0],g[1],g[2]-.2)
		if guest[0]=="alien":
			Animal.prepare()
			guest_body=Animal.new().spawn(channel,guest[3],at,700)
			guest_body.position=at
			guest_body.rotation.y=PI
		else:
			guest_body=cam.main.life._person(500+int(guest[4]),false,{})
			channel.add_child(guest_body)
			guest_body.position=at
			if guest_body.has_method("sit"):guest_body.sit()
		actors.append(guest_body)
	if key=="live":
		var g2:Array=set_mark(key,"guest")
		var co:=cam.main.life._person(612,false,{}) as Node3D
		channel.add_child(co)
		co.position=Vector3(g2[0],g2[1],g2[2])
		actors.append(co)

func clear_actors()->void:
	for a in actors:
		if is_instance_valid(a):a.queue_free()
	actors.clear()
	guest_body=null
	host_body=null

## Shot 0 is the set's own camera mark, 1 a close-up on the host, 2 the wide from the back of the studio.
func frame(key:String,dt:float)->void:
	var eye:Vector3
	var look:Vector3
	var c:Array=set_mark(key,"cam")
	var l:Array=set_mark(key,"look")
	var h:Array=set_mark(key,"host")
	match shot:
		1:
			eye=Vector3(h[0]-.6,1.75,h[2]-3.2)
			look=Vector3(h[0],1.45,h[2])
		2:
			eye=Vector3(c[0]*.4,4.2,-8.5)
			look=Vector3(l[0],1.4,l[2])
		_:
			eye=Vector3(c[0],c[1],c[2])
			look=Vector3(l[0],l[1],l[2])
	var camera:Camera3D=cam.ed.rig.camera
	camera.near=.08
	var basis:=Basis.looking_at(look-eye,Vector3.UP)
	camera.global_transform=channel.global_transform*Transform3D(basis,eye)
	camera.fov=48.
	cam.ed.rig.target=camera.global_position-camera.global_basis.z*10.
	cam.ed.rig._cur_target=cam.ed.rig.target

# --- menu ----------------------------------------------------------------------------------------
func menu()->void:
	stage="menu"
	on_air=false
	format=""
	clear_actors()
	line("")
	choices=FORMATS
	shot=2

func guests()->Array:
	var out:=[]
	var quarter:Dictionary=player().get("elsewhere",{})
	for row in Quarter.RESIDENTS:
		if row[0] in quarter.get("met",[]):
			out.append(["alien",row[0],row[1],row[2],out.size(),row])
	for i in HUMANS.size():
		out.append(["human",HUMANS[i][0],HUMANS[i][1],HUMANS[i][2],i,HUMANS[i]])
	return out

func choose(i:int)->void:
	match stage:
		"menu":
			if i>=FORMATS.size():return
			format=FORMATS[i][0]
			viewers=40.+randf()*20.
			step=0
			picks.clear()
			shot=0
			if format=="talk":
				stage="guest"
				choices=guests()
			elif format=="ads":
				stage="sponsor"
				var pool:=[]
				for k in SPONSORS.size():pool.append(k)
				pool.shuffle()
				choices=[]
				for k in 3:choices.append([pool[k],SPONSORS[pool[k]][0],SPONSORS[pool[k]][1]])
				place_actors("ads")
			else:
				start_live()
		"guest":
			if i>=choices.size():return
			guest=choices[i]
			place_actors("talk")
			on_air=true
			stage="talk"
			line("Welcome to Talk of the Town! My guest tonight: "+String(guest[2])+".")
			show_questions()
		"talk":
			if i>2:return
			answer(i)
		"sponsor":
			if i>=choices.size():return
			sponsor=int(choices[i][0])
			stage="ad"
			on_air=true
			step=0
			ad_choices()
		"ad":
			if i>2:return
			picks.append(i)
			viewers+=float(SCORES[sponsor][step][i])*22.+randf()*10.
			step+=1
			if step<3:ad_choices()
			else:air_ad()
		"done":
			menu()

func show_questions()->void:
	choices=[]
	for k in 3:choices.append([k,["Warm","Weird","Hard"][k],QUESTIONS[step][k]])

func answer(kind:int)->void:
	var reply:String
	var favourite:int
	if guest[0]=="alien":
		var row:Array=guest[5]
		reply=String(row[5][(step+kind)%3])
		favourite=hash(String(guest[1]))%3
	else:
		reply=String(guest[5][4][step][kind])
		favourite=int(guest[5][3])
	var gain:=90. if kind==favourite else 45. if (kind+1)%3==favourite else 12.+randf()*50.
	viewers+=gain+randf()*15.
	shot=(shot+1)%3
	var mood:=" (the audience loves it)" if gain>=90. else " (polite laughter)" if gain>=45. else " (a long pause)"
	react("Laugh" if gain>=90. else "Nod" if gain>=45. else "Facepalm",1.8)
	line("You: \""+String(QUESTIONS[step][kind])+"\"\n"+String(guest[2])+": \""+reply+"\""+mood)
	step+=1
	if step<3:show_questions()
	else:end_show("Talk of the Town with "+String(guest[2]))

func ad_choices()->void:
	var s:Array=SPONSORS[sponsor]
	choices=[]
	var slot:Array=s[2+step]
	for k in 3:choices.append([k,["Hook","Claim","Slogan"][step],slot[k]])
	if step==0:line("A word from our sponsors: "+String(s[0])+". Pick the opening line.")

func air_ad()->void:
	var s:Array=SPONSORS[sponsor]
	var script:=String(s[2][picks[0]])+"  "+String(s[3][picks[1]])+"  "+String(s[4][picks[2]])
	shot=1
	react("Thumbs_Up",1.6)
	line("ON AIR  •  "+script)
	end_show(String(s[0])+" commercial",script)

func start_live()->void:
	stage="live"
	on_air=true
	place_actors("live")
	timer=60.
	cue=-1
	cue_left=1.5
	hits=0
	misses=0
	headline=randi()%HEADLINES.size()
	choices=[]
	line("Good evening, this is Live at Eleven.  "+HEADLINES[headline])

func live_tick(dt:float)->void:
	timer-=dt
	cue_left-=dt
	if cue_left<=0.:
		if cue>=0:
			misses+=1
			viewers=maxf(10.,viewers-8.)
			say("Missed the cue   •   dead air!",1.4)
		cue=randi()%3
		cue_left=2.4
		headline=(headline+1)%HEADLINES.size()
		line(HEADLINES[headline])
	if timer<=0.:
		viewers+=hits*24.
		end_show("Live at Eleven",HEADLINES[headline])

func live_press(i:int)->void:
	if cue<0:return
	if i==cue:
		hits+=1
		shot=i
		viewers+=6.
		say("Camera %d   •   clean cut"%(i+1),1.)
		react("Point",.9)
	else:
		misses+=1
		viewers=maxf(10.,viewers-6.)
		say("Wrong camera   •   the director sighs",1.2)
		react("Shrug",1.2)
	cue=-1
	cue_left=.8+randf()*.8

func end_show(title:String,detail:="")->void:
	stage="done"
	on_air=false
	var audience:=int(round_to(viewers*(1.+.15*int(book().aired))))
	var pay:=maxi(10,audience/4)
	var b:=book()
	b.aired=int(b.aired)+1
	var record:=audience>int(b.best)
	b.best=maxi(int(b.best),audience)
	b.shows.append([format,title,audience])
	if b.shows.size()>12:b.shows.pop_front()
	Life.post(cam.ed.world.city,player(),pay,"Channel 3½ • "+title)
	if channel.host.hud.ed.history:channel.host.hud.ed.history.mark_dirty()
	if channel.host.tale.active():channel.host.tale.dirty()
	Broadcast.aired.append(["CHANNEL 3½",title.to_upper(),(detail if detail!="" else "Watched by %s viewers"%channel.comma(audience)).left(60)])
	if Broadcast.aired.size()>6:Broadcast.aired.pop_front()
	choices=[]
	say("That's a wrap   •   %s viewers   •   +$%d%s"%[channel.comma(audience),pay,"   •   station record!" if record else ""],8.)

func round_to(v:float)->float:
	return roundf(v/5.)*5.

# --- input and frame -----------------------------------------------------------------------------
func handle(e:InputEvent)->void:
	var code:=-1
	if e is InputEventKey and e.pressed and not e.echo:code=e.keycode
	elif e is InputEventJoypadButton and e.pressed:
		code={JOY_BUTTON_A:KEY_1,JOY_BUTTON_X:KEY_2,JOY_BUTTON_Y:KEY_3,JOY_BUTTON_B:KEY_ESCAPE,JOY_BUTTON_START:KEY_E}.get(e.button_index,-1)
	if code==-1:return
	match code:
		KEY_1,KEY_KP_1:pick(0)
		KEY_2,KEY_KP_2:pick(1)
		KEY_3,KEY_KP_3:pick(2)
		KEY_4,KEY_KP_4:pick(3)
		KEY_5,KEY_KP_5:pick(4)
		KEY_6,KEY_KP_6:pick(5)
		KEY_7,KEY_KP_7:pick(6)
		KEY_8,KEY_KP_8:pick(7)
		KEY_9,KEY_KP_9:pick(8)
		KEY_E,KEY_ENTER:
			if stage=="done":menu()
		KEY_ESCAPE,KEY_Q:
			if stage=="menu":close()
			elif stage=="live":end_show("Live at Eleven (cut short)")
			else:menu()

func pick(i:int)->void:
	if stage=="live":live_press(i)
	else:choose(i)

## The host (the player) performs for each segment (docs/player-character-combat-decisions.md:
## full performance on set and on the monitors). Reactions come through react().
const HOST_CLIPS:={"talk":"Talk_Calm","ad":"Present_Gesture","live":"Present_News","done":"Bow"}

func react(kind:String,seconds:=-1.)->void:
	if is_instance_valid(host_body):PlayerMotion.of(host_body).gesture(kind,seconds)

func _process(dt:float)->void:
	if not is_inside_tree() or cam.activity!=self or not is_instance_valid(channel):return
	if stage=="live":live_tick(dt)
	if is_instance_valid(host_body):PlayerMotion.of(host_body).clip(dt,String(HOST_CLIPS.get(stage,"Idle")))
	for a in actors:
		if not is_instance_valid(a):continue
		if a.has_method("approach"):a.pose("look",dt,.26)
	var key:=format if format!="" else "talk"
	frame(key,dt)
	message_time-=dt
	var pad:bool=cam.pad.active
	var head:="CHANNEL 3½"+("   •   ON AIR" if on_air else "")
	var body:=""
	match stage:
		"menu":body="What are we making tonight?"
		"guest":body="Book a guest"+("" if guests().size()>HUMANS.size() else "   •   meet residents in Little Elsewhere to book them")
		"talk":body="Round %d / 3   •   %s viewers"%[step+1,channel.comma(int(viewers))]
		"sponsor":body="Pick a sponsor"
		"ad":body="%s   •   step %d / 3"%[SPONSORS[sponsor][0],step+1]
		"live":body="%d s   •   %d clean cuts   •   %s viewers"%[ceili(maxf(0.,timer)),hits,channel.comma(int(viewers))]+("\nDIRECTOR: \"CAMERA %d!\""%(cue+1) if cue>=0 else "\nStand by ...")
		"done":body="E / Enter: back to the menu"
	var lines:=[head,body]
	for i in choices.size():
		var c:Array=choices[i]
		var label:String
		match stage:
			"menu":label="%s   •   %s"%[c[1],c[2]]
			"guest":label="%s   •   %s"%[c[2],("resident, "+String(c[3])) if c[0]=="alien" else String(c[3])]
			"sponsor":label="%s   •   %s"%[c[1],c[2]]
			_:label="%s   •   %s"%[c[1],c[2]]
		lines.append("%s  %s"%[["A","X","Y"][i] if pad and i<3 else str(i+1),label])
	lines.append(("B" if pad else "Esc")+"  "+("leave the studio" if stage=="menu" else "end the show" if stage=="live" else "back"))
	if message_time>0.:lines.append(message)
	info.text="\n".join(lines)

func close()->void:
	clear_actors()
	on_air=false
	if cam.activity==self:cam.activity=null
	var camera:Camera3D=cam.ed.rig.camera
	camera.fov=old_fov
	cam.ed.world.water.settings.rain=old_rain
	cam.ed.world.water_view.settings_changed()
	cam.weather=old_weather
	if cam.avatar and cam.mode=="Walk":cam.avatar.show()
	if cam.get("parkour"):cam.parkour.reset()
	cam.velocity=Vector3.ZERO
	if layer:
		layer.hide()
		layer.queue_free()
