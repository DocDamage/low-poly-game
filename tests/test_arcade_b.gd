extends SceneTree
## Run with godot --headless --script res://tests/test_arcade_b.gd
## Clear each campaign using normal inputs, then deliberately run out of time.
const GAMES = ["maze", "tiles", "ascent", "sprint"]
const DT = 1.0/30
var finished := false
var final_score := 0
var won := false
var failures := 0
var summary := ""
var hud_ok := true

func _initialize():
	_run.call_deferred()

func text(hint: String, stats: String):
	hud_ok = hud_ok and hint.length()<=60 and stats.length()<=65 and not hint.is_empty() and not stats.is_empty()

func result(points: int, message: String, success: bool):
	if finished:
		_check(false, "Result callback fired twice")
	finished = true
	final_score = points
	summary = message
	won = success

func _check(ok: bool, label: String):
	if not ok:
		failures += 1
	print("PASS " if ok else "FAIL ",label)

func _run():
	for id in GAMES:
		for clear in [true,false]:
			var cabinet = load("res://scripts/arcade/%s.gd"%id).new()
			root.add_child(cabinet)
			finished = false
			summary = ""
			won = false
			cabinet.setup(self)
			var initial: float = cabinet.timer
			for i in 60:
				cabinet.step(DT, Vector2.ZERO,false,false,false)
			_check(cabinet.timer==initial and not finished, cabinet.TITLE+" waits for input")
			for frame in 6600:
				if clear:
					match id:
						"maze": _route(cabinet)
						"tiles": _grow(cabinet)
						"ascent": _jump(cabinet)
						"sprint": _steer(cabinet)
				elif frame == 0 or not cabinet.running:
					cabinet.step(DT,Vector2.LEFT,true,true,false)
				else:
					cabinet.step(DT,Vector2.ZERO,false,false,false)
				if finished:
					break
				if frame%120==0:
					await process_frame
			_check(finished and won==clear and not summary.is_empty(),cabinet.TITLE+" %s — "%("win" if clear else "loss")+summary)
			_check(final_score == cabinet.score and (not clear or (cabinet.stage==3 and final_score>0)), "Score %s"%final_score)
			cabinet.step(DT,Vector2.UP,true,true,false)
			cabinet.free()
	_check(hud_ok,"HUD fits the cabinet")
	quit(1 if failures else 0)

func _route(c):
	var direction := Vector2.ZERO
	if c.courier.progress==0:
		var goal: Vector2i = c.HUB if c.cargo!=c.EMPTY else c.cells.front()
		direction = Vector2(c._path(c.courier.cell,goal,0))
	var jam := false
	for g in c.guards:
		if c._position(g).distance_to(c._position(c.courier))<56:
			jam = true
	c.step(DT,direction,jam,jam,false)

# Breadth first walk to the next bare bed.
func _grow(c):
	var direction := Vector2.ZERO
	if c.jump<=0 and c.chill<=0:
		var q := [c.here]
		var first := {c.here:Vector2i.ZERO}
		for at: Vector2i in q:
			if not c.beds[at] and at!=c.here:
				direction = Vector2(first[at])
				break
			for d: Vector2i in c.DIRS:
				if c.beds.has(at+d) and not first.has(at+d):
					first[at+d]=d if at==c.here else first[at]
					q.append(at+d)
	var pulse: bool = c.cooldown<=0 and c.jump<=0
	c.step(DT,direction,pulse,pulse,false)

func _jump(c):
	var target: Vector2 = c._kite(c.high+1)
	var delta: float = target.x - c.feet.x - c.velocity.x*0.07
	c.step(DT,Vector2.RIGHT*clampf(delta/16,-1,1),c.on_kite>=0,true,false)

func _steer(c):
	var goal := 0.0
	for obj in c.objects:
		var distance: float = obj.z-c.road
		if not obj.hit and obj.id>=0 and distance<58 and distance>=-7 and absf(obj.lane)<0.5:
			goal = 0.63
	var delta: float = goal-c.lateral-c.steering*0.1
	c.step(DT,Vector2.RIGHT*clampf(delta*5.0,-1,1),false,true,false)
