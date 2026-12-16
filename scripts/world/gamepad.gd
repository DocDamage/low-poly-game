extends RefCounted
## Standard Godot controller layout. Only one device owns play input at a time.
var modern=false
var run=false
var ps=false
var device:=-1
var active:=false
var axes:=PackedFloat32Array([0.,0.,0.,0.,0.,0.])
var held:={}
var view_index:=0
var sensitivity:=1.
var invert:=false
var rumble:=true
var deadzone:=.16

func configure():
	sensitivity=clampf(float(Settings.get_value("pad_sensitivity",1.)),.35,2.)
	invert=Settings.get_value("pad_invert",false)
	rumble=Settings.get_value("pad_rumble",true)
	deadzone=clampf(float(Settings.get_value("pad_deadzone",.16)),.06,.38)

func words(line:String)->String:
	if not ps:return line
	var codes={"A":"Cross","B":"Circle","X":"Square","Y":"Triangle","Menu":"Options","View":"Touchpad","LB":"L1","RB":"R1","LT":"L2","RT":"R2"}
	var parts=line.split(" ")
	for i in parts.size():
		if codes.has(parts[i]):parts[i]=codes[parts[i]]
	return " ".join(parts)

func prompt(line:String)->String:
	if not modern or not active:return line
	var keys={"Esc or Start":"B","Esc ":"B ","E / D-pad right":"Y","E or D-pad right":"Y","Hold Space / X":"Hold A","P →":"↑ →","P / View":"↑","G or LB":"LB","[Space]":"[A]","press Q.":"press X.","press F ":"press Y ","Q ":"X ","W power   •   S reverse   •   Space brake":"RT power   •   LT reverse   •   A brake"}
	for key in keys:line=line.replace(key,keys[key])
	if line.ends_with("Esc"):line=line.trim_suffix("Esc")+"B"
	return words(line.replace("[A]","[Cross]" if ps else "[A]").replace(" X."," Square." if ps else " X."))

func sprint()->bool:return run if modern else held.has(JOY_BUTTON_A)
func jump()->bool:return held.has(JOY_BUTTON_A if modern else JOY_BUTTON_X)
func handbrake()->bool:return held.has(JOY_BUTTON_A if modern else JOY_BUTTON_RIGHT_SHOULDER)
func reset():
	run=false
	axes.fill(0.)
	held.clear()

func connection(id:int,connected:bool):
	if not connected and device==id:
		reset()
		active=false
		device=-1

func stick(axis:int)->Vector2:
	var raw:=Vector2(axes[axis],axes[axis+1])
	var strength:=clampf((raw.length()-deadzone)/(1.-deadzone),0.,1.)
	if axis==JOY_AXIS_RIGHT_X:strength=pow(strength,1.58)
	return raw.normalized()*strength

func trigger(axis:int)->float:
	return clampf((axes[axis]-.06)/.94,0.,1.)

func pulse(amount:float,duration:float):
	if active and rumble and device in Input.get_connected_joypads():
		Input.start_joy_vibration(device,amount,.62*amount,duration)

func receive(cam,event:InputEvent)->bool:
	if event is InputEventKey and event.pressed or event is InputEventMouseMotion and event.relative.length()>1:
		active=false
	if not (event is InputEventJoypadButton or event is InputEventJoypadMotion):return false
	if cam.mode=="" and not cam.activity:
		if not (event is InputEventJoypadButton and event.pressed and event.button_index==JOY_BUTTON_START):return false
		if cam.main.hud.neighborhood.visible:return false
		device=event.device
		active=true
		reset()
		cam.enter("Walk")
		return true
	if event.device!=device:
		if event is InputEventJoypadMotion and absf(event.axis_value)<.33:return false
		if event is InputEventJoypadButton and not event.pressed:return false
		device=event.device
		reset()
	if event is InputEventJoypadMotion:
		if event.axis>=0 and event.axis<axes.size():
			axes[event.axis]=event.axis_value
			if absf(event.axis_value)>deadzone:active=true
		return true
	var button:int=event.button_index
	if not event.pressed:
		held.erase(button)
		return true
	if held.has(button):return true
	held[button]=true
	active=true
	var key:=binding(cam,button)
	if key!=KEY_NONE:
		var press:=InputEventKey.new()
		press.keycode=key
		press.pressed=true
		cam.play_input(press)
	return true

func traversal(cam,button):
	if cam.mode!="Walk" or cam.activity or trigger(JOY_AXIS_TRIGGER_LEFT)<.5 or cam.swim.active or (cam.room and cam.room_kind=="Landmark"):return KEY_NONE
	return {JOY_BUTTON_RIGHT_SHOULDER:KEY_X,JOY_BUTTON_LEFT_SHOULDER:KEY_N,JOY_BUTTON_DPAD_RIGHT:KEY_O}.get(button,KEY_NONE)

func binding(cam,button:int)->int:
	var line=traversal(cam,button)
	if line!=KEY_NONE:return line
	if cam.activity:
		return {JOY_BUTTON_A:KEY_ENTER,JOY_BUTTON_B:KEY_ESCAPE,JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_X:KEY_R,JOY_BUTTON_Y:KEY_TAB,JOY_BUTTON_LEFT_SHOULDER:KEY_MINUS,JOY_BUTTON_RIGHT_SHOULDER:KEY_EQUAL,JOY_BUTTON_DPAD_LEFT:KEY_LEFT,JOY_BUTTON_DPAD_RIGHT:KEY_RIGHT,JOY_BUTTON_DPAD_UP:KEY_UP,JOY_BUTTON_DPAD_DOWN:KEY_DOWN}.get(button,KEY_NONE)
	if button==JOY_BUTTON_START:return KEY_ESCAPE
	if cam.mode=="Drive":
		return {JOY_BUTTON_Y:KEY_F,JOY_BUTTON_BACK:KEY_V,JOY_BUTTON_RIGHT_STICK:KEY_V,JOY_BUTTON_DPAD_LEFT:KEY_COMMA,JOY_BUTTON_DPAD_RIGHT:KEY_PERIOD,JOY_BUTTON_DPAD_UP:KEY_M}.get(button,KEY_NONE)
	if button==JOY_BUTTON_B:
		if cam.trail and cam.trail.gear and cam.trail.friend_id>=0 and not cam.trail.album:return KEY_I
		return KEY_E if cam.landmark_view else KEY_ESCAPE
	if button in [JOY_BUTTON_RIGHT_STICK,JOY_BUTTON_BACK]:return KEY_V
	if button==JOY_BUTTON_DPAD_RIGHT:return KEY_E
	if cam.mode=="Follow":return KEY_E if button==JOY_BUTTON_A else KEY_NONE
	if cam.landmark_view:return KEY_E if button==JOY_BUTTON_A else KEY_NONE
	if button==JOY_BUTTON_LEFT_STICK:return KEY_C
	if button==JOY_BUTTON_X:return KEY_SPACE
	if not cam.room:
		if button==JOY_BUTTON_DPAD_LEFT and cam.main.encounters.can_interact():return KEY_T
		if cam.trail:
			if button==JOY_BUTTON_Y and cam.trail.gear:return KEY_K
			if button==JOY_BUTTON_LEFT_SHOULDER and not cam.trail.gear:return KEY_U
			var controls:={JOY_BUTTON_DPAD_UP:KEY_H,JOY_BUTTON_DPAD_LEFT:KEY_J,JOY_BUTTON_DPAD_DOWN:KEY_P,JOY_BUTTON_LEFT_SHOULDER:KEY_LEFT,JOY_BUTTON_RIGHT_SHOULDER:KEY_RIGHT}
			if button in controls:return controls[button]
		if button==JOY_BUTTON_Y:return KEY_F
		return KEY_NONE
	if button==JOY_BUTTON_DPAD_LEFT:return KEY_T
	if button==JOY_BUTTON_Y:
		if cam.room.has_node("MovieScreen"):return KEY_M
		return KEY_X if cam.room_kind=="Landmark" else KEY_L
	if button in [JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN]:
		var step:=1 if button==JOY_BUTTON_DPAD_UP else -1
		var selection:int=cam.choice
		if cam.counter():selection=cam.room.get_node("Shops").choice
		elif cam.room_kind=="Landmark":
			view_index=posmod(view_index+step,3)
			return KEY_1+view_index
		return KEY_1+posmod(selection+step,3)
	if button in [JOY_BUTTON_LEFT_SHOULDER,JOY_BUTTON_RIGHT_SHOULDER]:
		var right:=button==JOY_BUTTON_RIGHT_SHOULDER
		if cam.room.has_node("MovieScreen"):return KEY_PERIOD if right else KEY_COMMA
		if cam.room_kind=="Landmark":return KEY_PAGEUP if right else KEY_PAGEDOWN
	return KEY_NONE

func hint(cam,original:String)->String:
	if not active:return original
	if cam.tether.attached or cam.tether.ttl>0:return words(original)
	if cam.wings and cam.wings.interact()!="":return words(("Y" if modern else "→")+"  "+cam.wings.interact()+"   "+cam.room_action)
	if modern:
		if cam.mode=="Drive":
			if not cam.shift.is_empty():return original
			return words("RT gas   LT reverse   A handbrake   Y exit   B lights   L3 horn   ← hold radio")
		if cam.mode=="Follow":return words("Y use   R3 camera   B leave")
		if cam.room:
			var line=cam.room_name+"   •   Y use   B leave   ← talk   "
			if cam.room.has_node("MovieScreen"):line+="LT + LB play   LB / RB browse"
			elif cam.counter():line+="LB / RB choose"
			elif cam.room_kind=="Landmark":line+="LT + RB activity   LB / RB floors"
			else:line+="LB / RB choose   LT + RB grapple"
			return words(line+"   "+cam.room_action)
		if cam.trail and cam.trail.gear:return words("LB / RB gear   Y use   ← album   LT + Y dog   LT + RB trick   LT + LB return")
		if cam.door_uid!="":return words(original.replace("E enter","Y enter"))
		if "E board" in original:return words(original.replace("E board","Y board"))
		return words("L3 run   A jump / climb   B crouch   Y interact   X investigate   ↑ phone   View map")
	if cam.mode=="Drive":
		if not cam.shift.is_empty():return original
		return "RT gas  LT brake/reverse  RB handbrake  Y exit  R3 camera  •  "+cam.main.soundscape.radio.station.get("name","Radio off")+"  D-pad ← → tune  ↑ skip"
	if cam.mode=="Follow":return original.replace("E board","→ board").replace("V view","R3 view")
	if cam.mode!="Walk":return original
	if not cam.room:
		if cam.door_uid!="":return original.replace("E enter","→ enter")
		if "board" in original:return original.replace("E board","→ board")
		if cam.trail and cam.trail.gear:return cam.trail.hint()
		return "A sprint   X jump / hold to climb   L3 crouch   R3 view   Y vehicle   LT focus"+("   "+cam.trail.hint() if cam.trail else "")
	if cam.landmark_view:return cam.room_name+"   •   Right stick rotate    B resume"
	if cam.room_kind=="Landmark" and not cam.counter():
		return cam.room_name+"  •  → visit   Y activity   LB/RB floors   ↑↓ views   ← talk   "+cam.room_action+"  "+cam.fitout.guide(cam).replace("PgUp/Dn","LB/RB")
	return original.replace("1–3","↑↓").replace("E buy","→ buy").replace("   E ","   → ").replace("T chat","← chat").replace("T give","← give").replace("M Play / Pause    , . Browse","Y play/pause   LB/RB browse")+"  •  ← talk"


func options(parent:Node):
	var dialog:=AcceptDialog.new()
	dialog.title="Controller"
	parent.add_child(dialog)
	var rows:=VBoxContainer.new()
	dialog.add_child(rows)
	rows.add_theme_constant_override("separation",10)
	var help:=Label.new()
	help.text="Left stick   Move or steer      Right stick   Look\nR3 / View   Camera      L3   Crouch      LT   Focus\nA   Sprint      X   Jump / hold to climb      Y   Vehicle      B   Back\nD-pad   → Use     ← Talk     ↑↓ Select\nDrive   RT Gas     LT Brake     RB Handbrake\nRadio   ← → Tune     ↑ Skip\nMovies   Y Play / Pause     LB / RB Browse\nLandmarks   Y Activity     LB / RB Floors"
	rows.add_child(help)
	for option in ["sensitivity","deadzone"]:
		var key:String=option
		var bar:=HBoxContainer.new()
		rows.add_child(bar)
		var label:=Label.new()
		label.text="Look speed" if key=="sensitivity" else "Stick dead zone"
		label.custom_minimum_size.x=156
		bar.add_child(label)
		var slider:=HSlider.new()
		slider.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		slider.min_value=35 if key=="sensitivity" else 6
		slider.max_value=200 if key=="sensitivity" else 38
		slider.value=roundf(get(key)*100.)
		bar.add_child(slider)
		var amount:=Label.new()
		amount.custom_minimum_size.x=62
		amount.text="%d%%"%slider.value
		bar.add_child(amount)
		slider.value_changed.connect(func(value):
			amount.text="%d%%"%value
			set(key,value/100.)
			Settings.set_value("pad_"+key,value/100.))
	for option in ["invert","rumble"]:
		var key:String=option
		var check:=CheckBox.new()
		check.text="Invert vertical look" if key=="invert" else "Vibration"
		check.button_pressed=get(key)
		check.toggled.connect(func(on):
			set(key,on)
			Settings.set_value("pad_"+key,on))
		rows.add_child(check)
	dialog.visibility_changed.connect(func():
		if not dialog.visible:dialog.queue_free())
	UITheme.popup_fit(dialog,Vector2i(494,464))

