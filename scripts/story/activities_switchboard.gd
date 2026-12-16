extends GridContainer
## A spanning tree has exactly enough edges to reach all the lamps. Rotations
## preserve the number of ends, so lighting all 16 leaves no disconnected wire.
signal changed
signal solved

const SIDE = 4
const COUNT = SIDE*SIDE
const OFFSETS = [-SIDE,1,SIDE,-1] # N, E, S, W
var run: Dictionary
var lit: Dictionary
var status: Label

static func neighbor(index:int, direction:int) -> int:
	if direction==1 and index%SIDE==SIDE-1 or direction==3 and index%SIDE==0:return -1
	var dst:int=index+OFFSETS[direction]
	return dst if dst>=0 and dst<COUNT else -1

static func rotate_tile(mask:int) -> int:
	return ((mask<<1)&15)|(mask>>3)

static func powered(board:Array) -> Dictionary:
	var lights={0:true}
	var frontier=[0]
	while not frontier.is_empty():
		var at:int=frontier.pop_back()
		for direction in 4:
			if not int(board[at])&(1<<direction):continue
			var dst=neighbor(at,direction)
			if dst<0 or dst in lights or not int(board[dst])&(1<<((direction+2)%4)):continue
			lights[dst]=true
			frontier.append(dst)
	return lights

static func layout(seed_value:int) -> Array:
	var rng=RandomNumberGenerator.new()
	rng.seed=seed_value
	var board=[]
	board.resize(COUNT)
	board.fill(0)
	var frontier=[0]
	while not frontier.is_empty():
		var index=rng.randi_range(0,frontier.size()-1)
		var at:int=frontier[index]
		var free_ends=[]
		for direction in 4:
			var dst=neighbor(at,direction)
			if dst>=0 and board[dst]==0:free_ends.append(direction)
		if free_ends.is_empty():
			frontier.remove_at(index)
			continue
		var direction:int=free_ends[rng.randi_range(0,free_ends.size()-1)]
		var dst=neighbor(at,direction)
		board[at]|=1<<direction
		board[dst]|=1<<((direction+2)%4)
		frontier.append(dst)
	return board

static func deal() -> Dictionary:
	var board=layout(randi())
	var par=0
	for i in COUNT:
		var answer=board[i]
		for turn in randi_range(0,3):board[i]=rotate_tile(board[i])
		var mask=board[i]
		while mask!=answer:
			par+=1
			mask=rotate_tile(mask)
	if par<10:return deal()
	return {"tiles":board,"par":par,"turns":0}

func setup(data:Dictionary, line:Label):
	run=data
	status=line
	columns=SIDE
	size_flags_horizontal=Control.SIZE_SHRINK_CENTER
	for i in COUNT:
		var tile=Button.new()
		tile.custom_minimum_size=Vector2(55,47)
		tile.tooltip_text="Rotate clockwise"
		tile.pressed.connect(turn.bind(i))
		tile.draw.connect(draw_wire.bind(tile,i))
		add_child(tile)
	refresh()

func turn(index:int):
	if lit.size()==COUNT:return
	run.tiles[index]=rotate_tile(int(run.tiles[index]))
	run.turns+=1
	refresh()
	if lit.size()==COUNT:solved.emit()
	else:changed.emit()

func refresh():
	lit=powered(run.tiles)
	status.text="%d / 16 lit    •    %d turns    •    Par %d"%[lit.size(),run.turns,run.par]
	for tile in get_children():tile.queue_redraw()

func draw_wire(tile:Button, index:int):
	var center=tile.size*.5
	var tint=Color("ffd078") if index==0 else (Color("6df5c7") if index in lit else Color("89a4b8"))
	for direction in 4:
		if int(run.tiles[index])&(1<<direction):
			var endpoint=center+[Vector2.UP,Vector2.RIGHT,Vector2.DOWN,Vector2.LEFT][direction]*center
			tile.draw_line(center,endpoint,tint,5.,true)
	tile.draw_circle(center,8. if index==0 else 6.,tint)
	tile.draw_circle(center,3.,Color("18313e") if index not in lit else Color.WHITE)
