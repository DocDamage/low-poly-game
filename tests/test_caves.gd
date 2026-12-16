extends SceneTree
## Play every surveyed passage, in both directions, using only the game motor.
const Cave = preload("res://scripts/expedition/cave_world.gd")
const Chart = preload("res://scripts/expedition/cave_chart.gd")
var failures := 0
var checked := 0
var loaded := {}
var c

func _initialize():
	run.call_deferred()

func check(ok: bool, label: String):
	checked += 1
	if ok: return
	failures += 1
	printerr("FAIL ",label,"   ",c.snapshot(),"   ",c.hint)

func create(index: int, state := {}):
	var item := Cave.new()
	root.add_child(item)
	item.position = Vector3(0.,-1200.,0.)
	item.setup(index,state)
	return item

func run():
	var start := Time.get_ticks_msec()
	c = create(0)
	var total := 0.
	for path in c.chart.paths: total += path.length
	print("Cave construction ", Time.get_ticks_msec()-start, " ms, ",roundi(total)," m excluding chambers.")
	check(total > 7000.,"kilometres of passages")
	check(c.camera.current and c.camera.global_position.y < -1100., "offset camera")
	check(c.guide("echo_vault").contains("Fossil Hall"), "first route")
	check(c.guide("unknown") == "", "unknown guide target")
	c.step(.01,Vector2.ZERO,false,false,false,Vector2(1.,.4))
	check(c.pitch < -.39,"look down")
	for index in 3:
		c._restore({"room":Chart.GATES[index]})
		c.step(.1,Vector2.ZERO,false,false,false,Vector2.ZERO)
		check(c.landmark == Chart.GATES[index] and not c.exited,"gate requires deliberate exit")
		c.step(.1,Vector2.ZERO,false,false,true,Vector2.ZERO)
		check(c.exited and c.exit_index==index,"correct surface")
		c.exited = false
	for key in c.chart.paths.size():
		walk(key,false)
		walk(key,true)
	check(loaded.has("rope") and loaded.has("climb"),"restore both special modes")
	for pair in [["west_gate","bell_pit"],["quarry_gate","pump_room"],["quarry_gate","deep_station"],
		["east_gate","echo_vault"],["bell_pit","salt_steps"],["mirror_pool","deep_station"]]:
		guide_run(pair[0],pair[1])
	for id in ["bell_pit","pump_room","deep_station","echo_vault"]:
		var p: Vector3 = c.stone.features[id]
		p += p.direction_to(Chart.center(id))*2.6
		c._restore({"room":id,"x":p.x,"z":p.z})
		c.step(.01,Vector2.ZERO,false,false,false,Vector2.ZERO)
		check(c.landmark==id,"interaction at clue "+id)
	for key in [1,2]: reverse_from_wall(key)
	c.free()
	print("Caves • ",checked," checks • ",failures," failures")
	quit(failures)

func walk(key: int, reverse: bool):
	var edge: Dictionary = c.chart.paths[key]
	var origin: String = edge.b if reverse else edge.a
	var dest: String = edge.a if reverse else edge.b
	c.passage = -1
	c.clipped = 0
	c._restore({"room":origin})
	c.step(.02,Vector2.ZERO,false,false,false,Vector2.ZERO)
	c.orient(dest)
	var rate := 30. if reverse else 15.
	var blocked := false
	var held := false
	var contact := false
	for j in int(rate*120.):
		c.orient(dest)
		var use := false
		var jump := false
		if c.passage != -1:
			if c.passage != key: break
			if absf(c.side) > Chart.width(edge,c.along)-.6: break
			var lip: int = edge.lip
			if lip >= 0:
				var start: float = edge.metres[lip+1 if reverse else lip]
				if is_equal_approx(c.along,start) and not c.clipped:
					blocked = true
					use = edge.kind=="rope"
					jump = not use
				if c.clipped:
					contact = true
					jump = edge.kind=="climb"
					if absf(c.along-start)>5. and not held:
						held = true
						var old: Vector3 = c.feet
						c.step(.4,Vector2.ZERO,false,true,false,Vector2.ZERO)
						check(c.feet.distance_to(old)<.01,"brake")
						if not loaded.has(edge.kind):
							loaded[edge.kind] = true
							var copy = create(2,JSON.parse_string(JSON.stringify(c.snapshot())))
							check(copy.feet.distance_to(old)<.01 and copy.clipped==c.clipped,"restore "+edge.kind)
							copy.free()
		c.step(1./rate,Vector2.UP,jump,true,use,Vector2.ZERO)
		if c.landmark == dest: break
	check(c.landmark == dest,"walk %s to %s" % [origin,dest])
	if edge.lip >= 0:
		check(blocked and contact and held,"stop, attach and traverse "+edge.kind)
	check(not c.guide("exit").is_empty(),"nearest exit")

func guide_run(origin: String, dest: String):
	c.passage = -1
	c.clipped = 0
	c._restore({"room":origin})
	c.step(.02,Vector2.ZERO,false,false,false,Vector2.ZERO)
	for tick in 2000:
		c.orient(dest)
		var jump := false
		var clip := false
		if c.passage>=0:
			var path: Dictionary = c.chart.paths[c.passage]
			if c._near_pitch(path) or c.clipped:
				jump = path.kind=="climb"
				clip = path.kind=="rope" and not c.clipped
		c.step(.15,Vector2.UP,jump,true,clip,Vector2.ZERO)
		if c.landmark==dest: break
	check(c.landmark==dest,"guide "+origin+" to "+dest)

func reverse_from_wall(key: int):
	var path: Dictionary = c.chart.paths[key]
	var from: float = path.metres[path.lip]
	var grab: bool = path.kind=="climb"
	c._restore({"passage":key,"along":from-1.4})
	c.orient(path.b)
	c.step(1.6,Vector2.UP,grab,false,not grab,Vector2.ZERO)
	check(c.clipped==1 and c.along>from+2.,"clip in early and traverse")
	if grab:
		c.step(.35,Vector2.RIGHT,true,false,false,Vector2.ZERO)
		check(c.side>.84,"shimmy toward camera right")
	c.step(4.,Vector2.DOWN,grab,false,false,Vector2.ZERO)
	check(c.clipped==0 and c.along<from,"return to original ledge")
