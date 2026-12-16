extends RefCounted
# Shop tenant, company, trade, tool, workpiece, ad, scope of work
const LIST=[
 ["28","Breakwater Salvage","Debris removal","Salvage","Skip","Sorted salvage and site clearance","clearing rubble"],
 ["4","True North Concrete","Concrete finishers","Trowel","Sheet","Level slabs and smooth foundations","finishing concrete"],
 ["9","Arc & Anchor","Structural welders","Welder","Plate","Steel frames and joint repairs","welding the frame"],
 ["31","Knock on Wood","Carpenters","Hammer","Bench","Framing, decks and timber repairs","framing walls"],
 ["19","Pipe Dreams","Plumbers","Torch","Pipe","Water lines and leak repairs","joining water lines"],
 ["22","Watt Next","Electricians","Screwdriver","Switchboard","Rewiring and panel upgrades","fitting panels"],
 ["18","Breeze Works","HVAC installers","Driver","Plate","Air systems and ventilation","installing duct supports"],
 ["8","Topside Roofing","Roofers","Hammer","Bench","Storm damage and roof restoration","fastening roof battens"],
 ["5","Off the Wall","Drywall installers","Driver","Sheet","Sheetrock hanging and repairs","installing sheetrock"],
 ["12","Seam Team","Plasterers","Trowel","Sheet","Taping, plaster and skim coats","finishing seams"],
 ["3","Coat of Arms","Painters","Roller","Sheet","Custom finishes and fresh color","painting walls"],
 ["13","Built In","Finish installers","Driver","Sheet","Fittings and interior trim","fitting trim"]
]
static func tenant(uid):
	for i in LIST.size():
		if uid=="high_"+LIST[i][0]:return i
	return -1

static func jobs(cam):
	var list=cam.arcade_pulse.jobs.duplicate() if cam.arcade_pulse else []
	if cam.main.life.calls:list.append_array(cam.main.life.calls.orders)
	return list

static func account(world,i):
	return world.city.get_or_add("contractors",{}).get_or_add(LIST[i][1],{"completed":0,"fees":0,"last":""})

static func ad(cam,i):
	var f=LIST[i]
	var status="Office open • 07–17" if cam.hour>=7 and cam.hour<17 else "Office closed • opens 07"
	for j in jobs(cam):
		if j.get("called"):
			if i==j.index:return j.note
			continue
		if j.transit and i==0:return "Crew van en route to "+j.address
		if j.site and i in j.crew:
			return "%s at %s • %d%% rebuilt"%[f[6].capitalize(),j.address,int(100*j.work/96.)]
	return f[5]+" • "+status

static func directory(phone):
	phone.note("LOCAL CONTRACTORS   /   Offices 07–17",true)
	for j in jobs(phone.cam):
		if j.get("called"):phone.note(j.note,true)
		else:phone.note(j.address+" • "+("Crew en route" if j.transit else "Awaiting dispatch" if not j.site else "Rebuilding %d%%"%int(100*j.work/96.)),true)
		if phone.hud.ed.world.get_object(j.obj.uid):phone.action("Route to worksite",phone.navigate.bind(j.obj.uid))
	for i in LIST.size():
		var f=LIST[i]
		var uid="high_"+f[0]
		var o=phone.hud.ed.world.get_object(uid)
		if not o or not o.visible:continue
		phone.note(f[1]+"   /   "+f[2],true)
		phone.note(ad(phone.cam,i))
		var stats=account(phone.hud.ed.world,i)
		if stats.completed:phone.note("%d contracts • $%d billed • Last job at %s"%[stats.completed,stats.fees,stats.last])
		phone.action("Office • "+phone.main.life.title(o),phone.navigate.bind(uid))
