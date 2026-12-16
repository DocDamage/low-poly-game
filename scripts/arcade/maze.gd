extends Control
## A battery courier on a living circuit. Patrols switch from inspection to pursuit.
const TITLE = "RELAY RUN"
const TAG = "Maze chase"
const TIP = "Move • Bring gold cells to the hub • Space/A jams patrols"
const HUB = Vector2i(8,5)
const TRACES = [
	".................",
	".##.###.#.##..##.",
	".#....#...###..#.",
	"...##...#.....#..",
	".#..###...###.#..",
	".##...........##.",
	"...##.#...##.....",
	".#....###....##..",
	".#.##.....##...#.",
	"....#####..###.#.",
	".#..............."
]
const SOCKETS = [Vector2i(0,0), Vector2i(16,10), Vector2i(0,10), Vector2i(16,0)]
const ROUTES = [Vector2i(4,2), Vector2i(12,8), Vector2i(5,8), Vector2i(13,3)]
const DIRS = [Vector2i.LEFT, Vector2i.DOWN, Vector2i.RIGHT, Vector2i.UP]
const COLORS = [Color("ff495c"), Color("ff8050"), Color("ff59b4"), Color("bd87ff")]
const GOLD = Color("ffdb55")
const CYAN = Color("39ffd9")
const INK = Color("08122a")
const EMPTY = Vector2i(-1,-1)

var host
var ink = preload("res://scripts/arcade/b_ink.gd").new(self)
var stage := 1
var score := 0
var lives := 3
var timer := 0.0
var cooldown := 0.0
var shield := 0.0
var jam := 0.0
var clock := 0.0
var courier: Dictionary
var guards := []
var cells := []
var cargo := EMPTY
var delivered := 0
var running := false
var over := false
var queued := Vector2i.ZERO
var buffer := 0.0
var links := {}

func setup(target):
	host = target
	_start()
	_status()

func _mirror(p: Vector2i) -> Vector2i:
	return Vector2i(16-p.x if stage == 2 else p.x, 10-p.y if stage == 3 else p.y)

func _start():
	links.clear()
	for y in 11:
		for x in 17:
			if TRACES[y][x] == ".":
				links[_mirror(Vector2i(x,y))] = []
	for p: Vector2i in links:
		for d: Vector2i in DIRS:
			if links.has(p+d):
				links[p].append(d)
	timer = 56.0 - stage*4
	delivered = 0
	cells = SOCKETS.duplicate()
	if stage >= 2:
		cells.append(_mirror(Vector2i(8,0)))
	if stage == 3:
		cells.append(_mirror(Vector2i(8,10)))
	lives = mini(3,lives+1)
	_reset_patrol()

func _actor(cell: Vector2i) -> Dictionary:
	return {"cell":cell, "dir":Vector2i.ZERO, "progress":0.0}

func _reset_patrol():
	if cargo != EMPTY:
		cells.append(cargo)
	cargo = EMPTY
	courier = _actor(HUB)
	guards.clear()
	for i in stage + 1:
		guards.append(_actor(_mirror(ROUTES[i])))
	queued = Vector2i.ZERO
	buffer = 0
	cooldown = 0
	jam = 0
	shield = 1.6
	running = false

func _position(actor: Dictionary) -> Vector2:
	return _spot(actor.cell) + Vector2(actor.dir)*actor.progress*40.0

func _spot(p: Vector2i) -> Vector2:
	return Vector2(40,40) + Vector2(p)*40.0

# Each guard follows a different circuit until the player approaches.
func _path(start: Vector2i, target: Vector2i, index: int) -> Vector2i:
	var q := [start]
	var first := {start:Vector2i.ZERO}
	for at: Vector2i in q:
		if at == target:
			return first[at]
		for j in 4:
			var d: Vector2i = DIRS[(j+index)%4]
			if not links.has(at+d) or first.has(at+d):
				continue
			first[at+d] = d if at == start else first[at]
			q.append(at+d)
	return Vector2i.ZERO

func _direction(actor: Dictionary, index: int, input: Vector2i) -> Vector2i:
	var p: Vector2i = actor.cell
	if index < 0:
		if buffer > 0 and queued in links[p]:
			buffer = 0
			return queued
		if input in links[p]:
			return input
		if (input != Vector2i.ZERO or buffer > 0) and actor.dir in links[p]:
			return actor.dir
		return Vector2i.ZERO
	var target: Vector2i = courier.cell
	if (Vector2(p-target).length() > 4.0 and index > 0) or shield > 0:
		target = _mirror(SOCKETS[(index+int(clock/4.5))%4])
	if target == p:
		target = _mirror(ROUTES[(index+1)%4])
	return _path(p, target, index)

func _move(actor: Dictionary, index: int, input: Vector2i, distance: float):
	while distance > 0.00001:
		if actor.progress == 0:
			actor.dir = _direction(actor,index,input)
			if actor.dir == Vector2i.ZERO:
				break
		var n := minf(distance, 1.0-actor.progress)
		actor.progress += n
		distance -= n
		if actor.progress >= 0.999999:
			actor.cell += actor.dir
			actor.progress = 0.0
			if index < 0:
				_collect()
				if not running:
					return

func _collect():
	var at: Vector2i = courier.cell
	if at in cells and cargo == EMPTY:
		cells.erase(at)
		cargo = at
		ink.burst(_spot(at),GOLD)
	elif at == HUB and cargo != EMPTY:
		delivered += 1
		cargo = EMPTY
		score += 250 * stage
		cooldown = 0
		ink.burst(_spot(HUB),CYAN)
		if cells.is_empty():
			score += 10*ceili(timer)
			if stage == 3:
				_finish(true)
			else:
				stage += 1
				_start()

func _finish(won: bool):
	over = true
	running = false
	host.result(score, "All three grids online!" if won else "Grid %d  •  %d cells delivered" % [stage, delivered], won)

func _status():
	var hint := TIP if cargo == EMPTY else "Return to the mint hub • Delivery refills your jammer"
	var ready := "JAM READY" if cooldown <= 0 else "JAM %ds" % ceili(cooldown)
	host.text(hint, "%06d   GRID %d/3   %d/%d   LIFE %d   %ds   %s" % [
		score, stage, delivered, stage+3, lives, ceili(timer), ready])

func step(dt: float, axis: Vector2, pressed: bool, _held: bool, _secondary: bool):
	if over:
		return
	clock += dt
	ink.tick(dt)
	var input := Vector2i.ZERO
	if axis.length() > 0.25:
		if absf(axis.x) > absf(axis.y) or (absf(axis.x)==absf(axis.y) and courier.dir.x==0):
			input.x = signi(roundi(axis.normalized().x))
		else:
			input.y = signi(roundi(axis.normalized().y))
		queued = input
		buffer = 0.16 if input != courier.dir else 0.0
		running = true
	if running:
		jam = maxf(0,jam-dt)
		cooldown = maxf(0,cooldown-dt)
		shield = maxf(0,shield-dt)
		timer -= dt
		if pressed and cooldown <= 0:
			cooldown = 6.0
			jam = 2.65
			ink.burst(_position(courier),CYAN)
		if timer <= 0:
			_finish(false)
			return
		# A reversal takes effect even between intersections.
		if input != Vector2i.ZERO and input == -courier.dir and courier.progress > 0:
			courier.cell += courier.dir
			courier.dir = input
			courier.progress = 1.0-courier.progress
		_move(courier,-1,input,dt*5.9)
		buffer -= dt
		if jam <= 0 and running:
			for i in guards.size():
				_move(guards[i],i,Vector2i.ZERO,dt*(2.25+stage*0.37+0.08*i))
				if shield <= 0 and _position(guards[i]).distance_to(_position(courier)) < 23:
					ink.burst(_position(courier),COLORS[i])
					lives -= 1
					if lives == 0:
						_finish(false)
						return
					_reset_patrol()
					break
	if not over:
		_status()
		queue_redraw()

func _wall(p: Vector2, tile: Vector2i):
	ink.box(p.x-20,p.y-20,40,40,Color("132551"))
	ink.box(p.x-16,p.y-16,32,32,Color("203874"))
	for d: Vector2i in DIRS:
		var n := Vector2(d)
		var edge := p + n*18
		if links.has(tile+d):
			var tangent := n.orthogonal()*19
			draw_line(edge-tangent,edge+tangent,Color("4487ed"),2)
		else:
			draw_line(p,edge+n*3,Color("1a3166"),9)
	draw_circle(p,4,Color("122453"))
	draw_circle(p,2,Color("5373b8"))

func _battery(p: Vector2, small := false):
	var s := 0.65 if small else 1.0
	draw_set_transform(p,0,Vector2.ONE*s)
	draw_circle(Vector2.ZERO,17,Color(GOLD,0.12))
	ink.box(-4,-13,8,4,GOLD)
	ink.box(-9,-10,18,22,GOLD)
	ink.box(-7,-8,14,18,Color("c57124"))
	ink.poly([1,-7, -5,2, 0,2, -2,9, 6,-2, 1,-2],Color("fff9b4"))
	draw_set_transform(Vector2.ZERO)

func _patrol(p: Vector2, i: int):
	var color: Color = Color("7387a2") if jam>0 else COLORS[i]
	draw_set_transform(p,clock*(1+i*0.2) if jam<=0 else 0.0)
	for j in 4:
		var n := Vector2.from_angle(PI*0.5*j)
		draw_line(n*9,n*17,color,5.5)
	draw_set_transform(p)
	draw_circle(Vector2.ZERO,12,color)
	draw_circle(Vector2.ZERO,9,INK)
	if jam>0:
		draw_line(Vector2(-4,-4),Vector2(4,4),CYAN,2)
		draw_line(Vector2(-4,4),Vector2(4,-4),CYAN,2)
	else:
		draw_circle(Vector2(guards[i].dir)*2,5,color)
		draw_circle(Vector2(guards[i].dir)*3+Vector2(-1,-1),2,Color.WHITE)
	draw_set_transform(Vector2.ZERO)

func _draw():
	ink.box(0,0,720,480,INK)
	for y in 11:
		for x in 17:
			var tile := Vector2i(x,y)
			var p := _spot(tile)
			if tile in links:
				for d: Vector2i in links[tile]:
					draw_line(p,p+Vector2(d)*20,Color("162442"),2)
				draw_circle(p,2,Color("365370"))
			else:
				_wall(p,tile)
	draw_rect(Rect2(17,17,686,446),Color("368bea"),false,3)
	for i in 4:
		var x := 12+696*(i%2)
		var y := 12+456*floori(i/2.0)
		draw_circle(Vector2(x,y),6,Color("162f5e"))
		draw_circle(Vector2(x,y),3,CYAN)
	var hub := _spot(HUB)
	draw_circle(hub,21,Color(CYAN,0.2))
	draw_arc(hub,18,0,TAU,16,CYAN,3)
	for i in 4:
		var a := Vector2.from_angle(PI*i/2)
		var tip := hub + a*(20+3*sin(clock*4))
		draw_polyline(PackedVector2Array([tip+a*7+a.orthogonal()*5,tip,tip+a*7-a.orthogonal()*5]),CYAN,2)
	for at: Vector2i in cells:
		_battery(_spot(at)+Vector2.UP*sin(4*clock+at.x)*2)
	for i in guards.size():
		_patrol(_position(guards[i]),i)
	var p := _position(courier)
	if jam>0:
		draw_arc(p,18+fmod(clock*52,27),0,TAU,32,Color(CYAN,0.65),2)
	if shield>0:
		draw_circle(p,18,Color(CYAN,0.24))
	draw_set_transform(p)
	for side in [-1,1]:
		ink.box(side*7-4,7+side*2*sin(clock*18),8,6,CYAN)
		ink.box(side*12-3,-4,6,10,CYAN)
	ink.poly([-11,-8, -6,-13, 6,-13, 11,-8, 11,6, 6,10, -6,10, -11,6],Color.WHITE)
	ink.box(-9,-7,18,11,INK)
	for side in [-1,1]:
		ink.box(side*4-2+courier.dir.x*2,-4+courier.dir.y*2,4,5,CYAN)
	ink.box(-5,6,10,2,CYAN)
	draw_set_transform(Vector2.ZERO)
	if cargo != EMPTY:
		_battery(p+Vector2(0,-18),true)
	ink.sparks()
