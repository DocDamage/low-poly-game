extends RefCounted
# Label, preferred bait, minimum depth, maximum depth, specimen mass (kg)
const FISH=[
 ["Perch",0,.1,4.,.9],["Trout",1,.3,8.,2.5],["Koi",0,.1,2.,4.],
 ["Bluegill",0,.1,3.,.48],["Bass",1,.2,7.,4.5],["Carp",0,.2,6.,7.3],
 ["Flounder",2,1.,12.,3.6],["Mackerel",1,2.,24.,1.3],["Cod",2,3.,36.,9.],
 ["Snapper",2,2.,27.,5.9],["Tuna",3,6.,1000.,38.],["Marlin",3,9.,1000.,74.]]
const BAITS=["Worm","Spinner","Shrimp","Squid"]
const LINES=["Light","Braided","Offshore"]
var strain=0.
var required=0
var kg=0.
var level=0
var name=""
var line_id=0
var fish_id=0
var depth=0.
var release=false
var rod
var pull_timer=0.

static func settings(p):
	return p.get_or_add("tackle",{"bait":0,"line":0,"reach":0,"release":false,"records":{},"journal":[]})

static func page(p):
	var s=settings(p.main.life.trade.player())
	p.note("TACKLE BOX    /    Open water",true)
	p.note("Cast with R. Wait for the float, then tap R to reel. Let the line relax between pulls. Heavy line handles stronger runs.")
	p.action("Bait  /  "+BAITS[int(s.bait)],toggle.bind(p,"bait",4))
	p.action("Line  /  "+LINES[int(s.line)],toggle.bind(p,"line",3))
	p.action("Cast  /  "+["Near","Midwater","Long"][int(s.reach)],toggle.bind(p,"reach",3))
	p.action("Release catches  /  "+("Yes" if s.release else "No"),toggle.bind(p,"release",0))
	p.note("SPECIES    /    Personal records",true)
	for fish in FISH:
		p.note("%s   •   %s   •   %.1f m+   •   %s"%[fish[0],BAITS[fish[1]],fish[2],("%.2f kg"%s.records[fish[0]]) if s.records.has(fish[0]) else "—"])
	p.note("CATCH LOG",true)
	for entry in s.journal:p.note(entry)

static func toggle(p,k,count):
	var s=settings(p.main.life.trade.player())
	if count:s[k]=(int(s[k])+1)%count
	else:s[k]=not s[k]
	p.hud.ed.history.mark_dirty()
	p.open("Tackle")

func cast(f,cam):
	rod=f
	var s=settings(cam.main.life.trade.player())
	line_id=int(s.line)
	release=s.release
	depth=f.water.water_depth(Vector2(f.target.x,f.target.z))
	var choices=[]
	var dusk=cam.hour<7 or cam.hour>=17
	for i in FISH.size():
		var a=FISH[i]
		if depth<a[2] or depth>a[3]:continue
		var weight=6 if a[1]==s.bait else 1
		if dusk and i in [1,4,8]:weight+=3
		if cam.season==3 and i in [1,8]:weight+=4
		for j in weight:choices.append(i)
	fish_id=choices.pick_random() if choices else 0
	var spec=FISH[fish_id]
	name=spec[0]
	kg=snappedf(spec[4]*randf_range(.24,1.),.01)
	f.species=fish_id
	required=clampi(3+ceili(sqrt(kg)),4,11)
	f.bite=randf_range(2.,5.)*(.78 if s.bait==spec[1] else 1.25)*(1. if not dusk else .82)
	strain=0.
	pull_timer=0.

func hint():
	if rod.landing>0:return "Landed %s • %.2f kg"%[name,kg]
	if rod.bite>0:return "Waiting • %.1f m deep • %s line"%[depth,LINES[line_id]]
	return "%s   •   %d / %d   •   Tension %d%%   •   %.1fs"%["Ease off" if strain>.54 else "REEL",rod.pulls,required,roundi(strain*100),rod.window]

func step(dt):
	pull_timer+=dt
	strain=maxf(0.,strain-dt*(.54+.07*line_id))
	if rod.bite==0 and rod.pulls>0 and strain>0.:
		strain+=dt*.38*maxf(0,sin(pull_timer*5.+fish_id))

func reel(cam):
	rod.tug=.33
	rod.pulls+=1
	strain+=.36+.15*minf(1.,kg/10.)-.066*line_id
	if strain>1.:
		rod.reset_cast()
		cam.room_action="Line broke • space out the pulls"
		cam.pad.pulse(.81,.32)
		return
	cam.pad.pulse(strain,.11)
	rod.window=2.4
	if rod.pulls<required:return
	var s=settings(cam.main.life.trade.player())
	s.records[name]=maxf(s.records.get(name,0.),kg)
	s.journal.push_front("Day %d  %02d:00   %s   %.2f kg   /   %.1f m   %s"%[cam.ed.world.city.day+1,int(cam.hour),name,kg,depth,"released" if release else "kept"])
	if s.journal.size()>50:s.journal.pop_back()
	if release:
		cam.room_action="Released %s • %.2f kg"%[name,kg]
		cam.ed.history.mark_dirty()
	else:
		rod.deliver(cam,name,"fish",1+int(kg))
		cam.room_action+=" • %.2f kg"%kg
	rod.landing=1.18
	rod.hooked_at=rod.school[fish_id].position
	rod.reset_cast()
