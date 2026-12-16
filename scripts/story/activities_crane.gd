extends Control
## The load inherits some of the trolley's velocity. Its center must land on
## the last container. A near-perfect release snaps the stack back into line.
signal changed
signal finished
const LIMIT=8
const WIDTH=68.
const HEIGHT=16.
const BASE=188.
const SKY=Color("163449")
const STEEL=Color("527383")
const BRASS=Color("ffcb7c")
const PAINT=[Color("52cebb"),Color("f7b15e"),Color("83bafa"),Color("fd8576")]
var run: Dictionary
var status: Label
var button: Button

var drop_prompt=""
func setup(data:Dictionary, line:Label, trigger:Button):
	run=data
	status=line
	button=trigger
	drop_prompt=trigger.text
	custom_minimum_size=Vector2(300,212)
	mouse_filter=MOUSE_FILTER_IGNORE
	refresh()

func refresh():
	button.text="Lowering…" if run.has("drop") else drop_prompt
	status.text="%d / 8    •    %d pts    •    %s"%[run.tried,run.points,run.get("result","Aim for the barge")]
	queue_redraw()

func support() -> Vector2:
	var count=run.stack.size()
	return Vector2(float(run.stack.back()) if count else 150.,BASE-count*HEIGHT)

func rate() -> float:
	return 1.45+.15*run.tried

func load_x() -> float:
	return 150.+110.*sin(run.phase)

func release():
	if run.has("drop") or run.tried>=LIMIT:return
	run.drop={"x":load_x(),"y":27.,"vx":110.*rate()*cos(run.phase)*.14,"vy":0.}
	refresh()
	changed.emit()

func _process(delta:float):
	if not is_visible_in_tree() or run.tried>=LIMIT:return
	run.phase+=delta*rate()
	if run.has("drop"):
		var d=run.drop
		d.x+=d.vx*delta
		d.y+=d.vy*delta+370.*delta*delta
		d.vy+=740.*delta
		if d.y+HEIGHT>=support().y:land(d.x)
	queue_redraw()

func land(x:float):
	var off=absf(x-support().x)
	run.erase("drop")
	run.tried+=1
	if off>WIDTH*.5:
		run.result="Miss"
	else:
		var clean=off<=6.
		run.stack.append(support().x if clean else x)
		run.points+=100 if clean else 60
		run.result="Flush +100" if clean else "Landed +60"
	refresh()
	if run.tried==LIMIT:finished.emit()
	else:changed.emit()

func crate(x:float,y:float,index:int):
	var rect=Rect2(x-WIDTH*.5,y,WIDTH,HEIGHT)
	var color=PAINT[index%PAINT.size()]
	draw_rect(rect.grow(-.5),color)
	for i in 8:
		var a=rect.position+Vector2(6.+8.*i,3.)
		draw_line(a,a+Vector2(0,10.),color.darkened(.27),2.)

func _draw():
	if run.is_empty():return
	draw_set_transform(Vector2.ZERO,0.,size/Vector2(300.,212.))
	draw_rect(Rect2(0,0,300,212),SKY)
	draw_circle(Vector2(250,56),13.,Color("eec883"))
	for i in 13:
		var top=133.-sin(float(i)*17.)*29.
		draw_rect(Rect2(i*24,top,23,190.-top),Color("234558"))
		for j in 3:draw_rect(Rect2(i*24+4+j*6,top+5,3,4),STEEL)
	draw_rect(Rect2(0,190,300,22),Color("226678"))
	for i in 16:
		draw_rect(Rect2(i*20+sin(run.phase+i)*4,194+(i%3)*6,13,2),STEEL)
	draw_colored_polygon([Vector2(90,188),Vector2(210,188),Vector2(200,201),Vector2(100,201)],Color("0c2336"))
	draw_rect(Rect2(98,186,104,4),BRASS)
	for i in run.stack.size():crate(run.stack[i],BASE-(i+1)*HEIGHT,i)
	if run.tried>=LIMIT:return
	var target=support()
	draw_rect(Rect2(target.x-WIDTH*.5,target.y-3,WIDTH,3),Color("84f9c5"))
	draw_rect(Rect2(target.x-6,target.y-4,12,4),Color.WHITE)
	var x=load_x()
	draw_rect(Rect2(0,5,300,5),STEEL)
	draw_rect(Rect2(x-12,3,24,11),BRASS)
	for side in [-1,1]:draw_line(Vector2(x,14),Vector2(x+side*23,27),BRASS,1.5)
	if run.has("drop"):crate(run.drop.x,run.drop.y,run.stack.size())
	else:
		draw_dashed_line(Vector2(x,43),Vector2(x,target.y),Color("a1cad190"),1.5,4.)
		crate(x,27.,run.stack.size())
