extends "res://tests/test_avalon_story.gd"
## Use the same time, location, economy and story fixtures as the chapter
## regression. Send actual pad events for leads, field controls and replies.
func tap(button):
	for down in [true,false]:
		var event=InputEventJoypadButton.new()
		event.device=77
		event.button_index=button
		event.pressed=down
		Input.parse_input_event(event)
		Input.flush_buffered_events()

func investigate():
	if phone.visible:tap(JOY_BUTTON_Y)
	tap(JOY_BUTTON_X)

func choose(index):
	var items=m.story_pad.controls(phone.movie)
	if index<0:index+=items.size()
	var current=items.find(root.gui_get_focus_owner())
	check(current>=0 and index<items.size(),"focus for "+s.beat().id)
	if current<0 or index>=items.size():return
	for k in posmod(index-current,items.size()):tap(JOY_BUTTON_RIGHT_SHOULDER)
	check(root.gui_get_focus_owner()==items[index],"select button "+str(index))
	tap(JOY_BUTTON_A)

func solve(kit):
	match kit.kind:
		"ask":choose(int(kit.question[5]))
		"trace":
			for i in kit.sequence.size():
				if kit.sequence[i]:choose(i)
			choose(-1)
		"recall":
			kit._process(10.)
			for note in kit.sequence:choose(note)
		_:
			for i in absi(kit.target.x):choose(0 if kit.target.x<0 else 1)
			for i in absi(kit.target.y):choose(2 if kit.target.y<0 else 3)
			choose(-1)
