extends Control
## Short hands-on tasks, seeded per lead. Nothing here serializes. Esc reopens the
## same puzzle later, and a solved instrument stays solved if dialogue is deferred.
const INK=Color("0e202b")
const AMBER=Color("ffc873")
const AQUA=Color("7ff3d3")
const GRID=Color("294754")
const NAMES={"print":"Register the plates","tune":"Isolate the signal","trace":"Route the lines","recall":"Repeat the sequence","ask":"Compare the evidence"}
const DIRECTIONS=["North","East","South","West"]
var story
var lead
var kind:String
var board:Control
var status:Label
var rng=RandomNumberGenerator.new()
var target=Vector2i.ZERO
var knobs=Vector2i.ZERO
var sequence=[]
var switches=[]
var entered=0
var playback=-1.
var question=[]
var first_button

func prepare(b):
	lead=b
	question=Array(b.game.split(";"))
	kind=question[0]
	rng.seed=absi(b.id.hash())
	match kind:
		"print","tune":
			target=Vector2i(rng.randi_range(-6,6),rng.randi_range(-5,5))
			if target==Vector2i.ZERO:target.x=4
		"trace":
			for i in 6:
				sequence.append(rng.randi_range(0,1))
				switches.append(0)
			if route(sequence)==route(switches):sequence[2]=1-sequence[2]
		"recall":
			for i in 4+rng.randi_range(0,2):
				sequence.append(rng.randi_range(0,3))

func open(s,b):
	story=s
	prepare(b)
	s.ui.start_scene("field")
	s.ui.overlay.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	s.ui.rectangle(self,"04131cbb")
	var center=CenterContainer.new()
	add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel=s.ui.box(center,"102532fe","498f8a",20)
	var col=VBoxContainer.new()
	panel.add_child(col)
	col.add_theme_constant_override("separation",10)
	var title=s.ui.label(col,b.title.to_upper()+"    /    "+b.place.to_upper(),14,AQUA)
	title.custom_minimum_size.x=548
	s.ui.label(col,NAMES[kind]+"   •   "+b.task,18,"fff0d7")
	var prompt={
		"print":"Move the gold impression onto the mint original. Match both crosses.",
		"tune":"Match the number of peaks with Band, then align the crests with Phase.",
		"trace":"Swap neighboring wires at the numbered switches. Connect each letter on the left to its matching socket on the right.",
		"recall":"Watch the numbered flashes and repeat them in order. Replay as often as you need.",
		"ask":question[1] if kind=="ask" else ""
	}
	var detail=s.ui.label(col,prompt[kind],16,"cfe7ee")
	detail.custom_minimum_size.x=548
	detail.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	if kind!="ask":
		board=Control.new()
		col.add_child(board)
		board.custom_minimum_size=Vector2(548,218)
		board.draw.connect(draw_board)
	var row=HBoxContainer.new()
	col.add_child(row)
	row.alignment=BoxContainer.ALIGNMENT_CENTER
	match kind:
		"tune","print":
			for i in 4:
				var label=(["Left","Right","Up","Down"] if kind=="print" else ["Band −","Band +","Phase −","Phase +"])[i]
				action(row,label,nudge.bind([Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN][i]))
		"trace":
			for i in switches.size():action(row,"   %d   "%[i+1],flip.bind(i))
		"recall":
			for i in 4:action(row,str(i+1)+"   "+DIRECTIONS[i],press_lamp.bind(i))
			action(row,"Replay",replay)
		"ask":
			for i in 3:action(row,question[2+i],answer.bind(i))
	status=s.ui.label(col,"",15,AMBER)
	status.custom_minimum_size.x=548
	status.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	var footer=HBoxContainer.new()
	col.add_child(footer)
	footer.alignment=BoxContainer.ALIGNMENT_CENTER
	action(footer,s.cam.pad.prompt("Leave   /   Esc"),s.ui.cancel)
	action(footer,"Hint",hint)
	if kind in ["tune","print","trace"]:
		action(footer,"Check alignment" if kind!="trace" else "Check route",attempt)
	if kind=="recall":replay()
	else:update_readout()
	first_button.grab_focus()

func action(parent,caption,fn):
	var button=story.hud.button(parent,caption,fn)
	button.focus_mode=Control.FOCUS_ALL
	if first_button==null:first_button=button
	return button

func finish():
	if story.ui.mode!="field" or story.beat().id!=lead.id:return
	story.state().get_or_add("solved",{})[lead.id]=true
	story.dirty()
	story.ui.close_scene()
	story.interact()

func answer(i):
	if i==int(question[5]):finish()
	else:status.text=question[6]

func nudge(v):
	knobs=(knobs+v).clamp(Vector2i(-6,-5),Vector2i(6,5))
	update_readout()

# Each column joins one adjacent pair. The solution is only the permutation at
# the sockets, so any equivalent wiring is legal.
static func route(settings):
	var current=[0,1,2,3]
	for i in settings.size():
		if settings[i]:
			var j=i%3
			var temp=current[j]
			current[j]=current[j+1]
			current[j+1]=temp
	return current

func flip(i):
	switches[i]=1-switches[i]
	update_readout()

func solved():
	if kind=="trace":return route(sequence)==route(switches)
	return knobs==target

func attempt():
	if solved():finish()
	else:hint()

func update_readout():
	if not board:
		status.text="Use what you learned at the previous stop."
		return
	board.queue_redraw()
	if kind=="recall":
		status.text="Watch    /    %d flashes"%sequence.size() if playback>=0 else "%d of %d entered"%[entered,sequence.size()]
	elif solved():status.text="Locked   •   Confirm to recover the evidence."
	elif kind=="trace":
		var correct=0
		var current=route(switches)
		var desired=route(sequence)
		for i in 4:correct+=int(current[i]==desired[i])
		status.text="%d / 4 sockets connected"%correct
	else:
		status.text="Horizontal   %+d      Vertical   %+d"%[knobs.x,knobs.y] if kind=="print" else "Band   %+d      Phase   %+d"%[knobs.x,knobs.y]

func hint():
	match kind:
		"ask":status.text=question[6]
		"recall":
			status.text="Sequence   •   "+"   ".join(sequence.map(func(i):return str(i+1)))
		"trace":
			if solved():return
			for i in 6:
				if sequence[i]!=switches[i]:
					status.text="Try switching column %d."%(i+1)
					return
		"tune","print":
			if solved():return
			if knobs.x!=target.x:status.text="Set the first pair to %+d."%target.x
			else:status.text="Set the second pair to %+d."%target.y

func replay():
	entered=0
	playback=0.
	update_readout()

func press_lamp(i):
	if playback>=0:return
	if i!=sequence[entered]:
		entered=0
		status.text="Lost the pattern. Start at the first flash or choose Replay."
		return
	entered+=1
	if entered==sequence.size():finish()
	else:update_readout()

func _process(delta):
	if playback<0:return
	playback+=delta
	if playback>=sequence.size()*.83+.4:
		playback=-1.
		update_readout()
	board.queue_redraw()

func draw_board():
	var size2=board.size
	var mid=size2*.5
	board.draw_rect(Rect2(Vector2.ZERO,size2),INK)
	for i in 26:board.draw_line(Vector2(i*22,0),Vector2(i*22,size2.y),GRID)
	for i in 10:board.draw_line(Vector2(0,i*22),Vector2(size2.x,i*22),GRID)
	match kind:
		"tune":
			for v in [target,knobs]:
				var points=PackedVector2Array()
				for i in int(size2.x):
					var a=float(i)/size2.x*TAU*(4.+v.x*.34)+v.y*.45
					points.append(Vector2(i,mid.y+sin(a)*62.+sin(a*2.)*10.))
				board.draw_polyline(points,AQUA if v==target else AMBER,3.,true)
		"print":
			for v in [target,knobs]:
				var origin=mid+Vector2(v)*10.
				var tint=AQUA if v==target else AMBER
				board.draw_rect(Rect2(origin-Vector2(125,43),Vector2(250,86)),tint,false,2.)
				for sign_value in [-1,1]:
					var point=origin+Vector2(94,21)*sign_value
					board.draw_line(point-Vector2(12,0),point+Vector2(12,0),tint,2.)
					board.draw_line(point-Vector2(0,12),point+Vector2(0,12),tint,2.)
				board.draw_string(board.get_theme_default_font(),origin+Vector2(-69,6),"AVALON   /   07",HORIZONTAL_ALIGNMENT_CENTER,138,18,tint)
		"trace":
			var colors=[AQUA,AMBER,Color("fe95ae"),Color("8fb7ff")]
			var desired=route(sequence)
			var paths=[0,1,2,3]
			var font=board.get_theme_default_font()
			for j in 4:
				board.draw_string(font,Vector2(12,53+44*j),"ABCD"[j],0,-1,18,colors[j])
				board.draw_string(font,Vector2(size2.x-26,53+44*j),"ABCD"[desired[j]],0,-1,18,colors[desired[j]])
			var w=(size2.x-72.)/6.
			for i in 6:
				var x=36.+w*i
				board.draw_string(font,Vector2(x+w*.5-4,20),str(i+1),0,-1,14,AMBER)
				var next=route(switches.slice(0,i+1))
				for j in 4:
					var lane=next.find(paths[j])
					board.draw_line(Vector2(x,47+44*j),Vector2(x+w,47+44*lane),colors[paths[j]],3.,true)
				paths=next
		"recall":
			var idx=floori((playback-.3)/.83)
			var on=sequence[idx] if idx>=0 and idx<sequence.size() and fmod(playback-.3,.83)<.59 else -1
			for i in 4:
				var point=mid+Vector2((i-1.5)*112,0)
				board.draw_circle(point,42,AMBER if on==i else GRID)
				board.draw_string(board.get_theme_default_font(),point+Vector2(-8,9),str(i+1),0,-1,26,INK if on==i else AQUA)
