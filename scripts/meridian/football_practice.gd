extends RefCounted
## Playable two-minute American-football drive at a placed stadium. Practice
## uses consistent rules and never rewrites the official Sunday ledger.
const PLAYS=["Inside run","Short pass","Deep pass","Field goal","Punt"]
static func data(sim: Dictionary) -> Dictionary:
	var d: Dictionary=sim.get_or_add("football_practice",{})
	d.get_or_add("serial",0)
	d.get_or_add("drives",{})
	d.get_or_add("history",[])
	return d

static func start(sim:Dictionary,venue:String,day:int)->bool:
	if venue=="" or not data(sim).drives.is_empty():return false
	var d:=data(sim)
	d.serial=int(d.serial)+1
	d.drives={"venue":venue,"day":day,"id":d.serial,"yard":20,"down":1,"target":30,"clock":120,"plays":0,"log":[],"result":""}
	return true

static func finish(d:Dictionary,result:String,points:int) -> void:
	var drive: Dictionary=d.drives
	drive.result=result
	drive.points=points
	d.history.push_front(drive.duplicate(true))
	if d.history.size()>20:d.history.resize(20)

static func play(sim:Dictionary,venue:String,name:String)->bool:
	var d:=data(sim)
	var a:Dictionary=d.drives
	if a.is_empty() or a.venue!=venue or a.result!="" or name not in PLAYS:return false
	var seed_value:int=int(a.day)*65537+int(a.id)*11939+int(a.plays)*2017
	var rng:=RandomNumberGenerator.new()
	rng.seed=seed_value
	var roll:=rng.randi_range(0,99)
	a.plays=int(a.plays)+1
	if name=="Punt":
		finish(d,"Punt • drive ended",0)
		return true
	if name=="Field goal":
		var distance:=117-int(a.yard)
		if distance>63:
			a.plays-=1
			return false
		var made:=roll<clampi(100-maxi(0,distance-25)*2,8,95)
		a.log.append("%d-yard field goal • %s"%[distance,"good" if made else "missed"])
		finish(d,"Field goal" if made else "Missed field goal",3 if made else 0)
		return true
	var yards:=0
	var elapsed:=0
	var turnover:=false
	match name:
		"Inside run":
			yards=rng.randi_range(-2,8) if roll<90 else 17
			elapsed=19
			turnover=roll<3
		"Short pass":
			yards=rng.randi_range(4,13) if roll>=31 else 0
			elapsed=6 if yards==0 else 12
			turnover=roll<7
		"Deep pass":
			yards=rng.randi_range(16,38) if roll>=58 else (0 if roll>=16 else -6)
			elapsed=8 if yards==0 else 16
			turnover=roll<12
	a.clock=maxi(0,int(a.clock)-elapsed)
	a.log.append("%s • %s"%[name,"turnover" if turnover else "%+d yards"%yards])
	if turnover:
		finish(d,"Turnover",0)
		return true
	a.yard=clampi(int(a.yard)+yards,0,100)
	if a.yard>=100:finish(d,"Touchdown",7)
	elif a.yard>=a.target:
		a.down=1
		a.target=mini(100,int(a.yard)+10)
	elif int(a.down)>=4:finish(d,"Turnover on downs",0)
	else:a.down=int(a.down)+1
	if a.result=="" and a.clock<=0:finish(d,"Time expired",0)
	return true

static func clear(sim:Dictionary,venue:String)->bool:
	var d:=data(sim)
	if d.drives.get("venue","")!=venue or d.drives.get("result","")=="":return false
	d.drives={}
	return true

static func abandon(sim:Dictionary)->void:
	data(sim).drives={}
