extends Node3D
const Street=preload("res://scripts/world/high_street.gd")
const NAMES=["Noor","Jules","Arlo","Inez","Rafi","Bee","Paz","Min","Flynn","Ida","Sol","Kit","Mae","Kai","Ren","Ana","Remy","Rosa","Jo","Lin","Ash","Eli","Morgan","Nia"]
const JOBS={
	"Dispensary":"budtender",
	"Burgers":"grill cook","Coffee":"barista","Bookshop":"bookseller","Record shop":"DJ",
	"Donuts":"baker","Bakery":"baker","Pizza":"pizza chef","School":"tutor","Office":"analyst",
	"Hospital":"nurse","Medical":"nurse","Neuro":"neurologist","Kids":"pediatrician","Pulse":"cardiologist",
	"Florist":"florist","Pet shop":"trainer","Market":"grocer","Gym":"trainer","Bank":"teller",
	"Hotel":"concierge","Cinema":"projectionist","Pearl":"lighting tech","Cosmos":"astronomer",
	"Louvre":"curator","Forma":"sculptor","Fossil":"paleontologist","Stacks":"librarian","Quad":"lecturer",
	"RailHall":"conductor","Flight":"pilot","Arcade":"game tester","Homes":"neighbor","Workshop":"mechanic",
	"Warehouse":"dispatcher","Pharmacy":"pharmacist","Salon":"stylist","Farm":"grower","Fishery":"fishmonger"
}
const TRAITS=[
	["I collect first editions. Even the terrible ones.","I left my bookmark on the train again.","Bookshop","Barnes & Fables",2],
	["I'm scoring a silent film after work.","The chase needs a double bass. Trust me.","Record shop","Vinyl Countdown",0],
	["I promised to bring breakfast for the crew.","I'll take the corner piece every time.","Donuts","Dunkin' Dodos",0],
	["I'm working a double so I can take Friday off.","My sister and I are hiking before dawn.","Coffee","Starbuoys",0],
	["My chess club meets after closing.","My opening is famous. For losing.","Burgers","McDoodles",0],
	["I run the midnight film club.","The projector is fixed. We just need snacks.","Pizza","Domino Effect",1]
]
var crew:=[]
var clock:=0.

func assign(body,finish:Vector3,kind:String,id:int,facing:=PI):
	var role:String=JOBS.get(kind,"cook" if kind in Street.FOOD else ("sales associate" if kind in Street.GOODS else "guide"))
	var tag:=Label3D.new()
	tag.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	tag.position.y=2.04
	tag.visibility_range_end=5.6
	tag.pixel_size=.0026
	tag.font_size=39
	tag.outline_size=9
	body.rotation.y=facing
	body.add_child(tag)
	var job:String=NAMES[id%NAMES.size()]+" • "+role
	var duties:=["checking orders","stocking shelves"] if kind in Street.GOODS else ["taking orders","prepping food"]
	if kind=="Dispensary":duties=["checking the register","counting sealed jars"]
	elif kind=="Farm":duties=["sorting seed packets","checking the seedlings"]
	elif kind=="Fishery":duties=["weighing the catch","packing coolers"]
	elif role in ["nurse","neurologist","cardiologist","pediatrician"]:duties=["checking charts","making rounds"]
	elif kind not in Street.FOOD and kind not in Street.GOODS:
		duties={"Homes":["planning dinner","tidying up"],"School":["grading essays","helping students"],"Cinema":["checking tickets","checking sound"],"Office":["reviewing reports","taking calls"],"Cosmos":["mapping stars","calibrating optics"]}.get(kind,["greeting visitors","checking the floor"])
	crew.append({"body":body,"route":[body.position,finish],"target":1,"wait":float(id%6),"speed":.64+(id%5)*.15,"tag":tag,"job":job,"tasks":duties,"angle":facing,"id":id,"talk":0})

func populate(fit,life,kind:String,id:int,large:bool):
	var depth:float=fit.plan.depth if large else 11.
	if large and kind in ["Khufu","Wall"]:return
	if not large:
		for staff in get_parent().get_children():
			if staff.get_script()==preload("res://scripts/world/resident.gd") and not staff.seated:
				assign(staff,staff.position,kind,posmod(id+crew.size()+201,100000),staff.rotation.y)
	var count:=clampi(int(depth/8),3,10) if large else 2
	for i in count:
		var side:=1 if (id+i)%2 else -1
		for j in 16:
			var z:=depth*(.5-(i+.5)/count)+((j%5)-2)*.47
			var x:=side*(1.48+float(j%4)*(.83 if large else .54))
			var start:=Vector3(x,0,z)
			var distance:=minf(6.,depth*.12) if large else 1.8
			var end:=start+Vector3.BACK*(distance if z<0 else -distance)
			var free:=true
			var steps:=ceili(distance/.22)
			for n in steps+1:
				var point:=start.lerp(end,float(n)/steps)
				if not fit.clear(get_parent().to_global(point) if large else point):
					free=false
					break
			if not free:continue
			var number:=posmod(id+i*17,100000)
			var local_kind:=kind if i==0 or i%3==0 else ("visitor" if i%2 else "staff")
			var body=life._person(number,false,{},"medical" if local_kind in ["Medical","Hospital","Pulse","Neuro","Kids"] else "")
			add_child(body)
			body.position=start
			assign(body,end,local_kind,number,-side*PI*.5)
			if local_kind=="visitor":
				crew[-1].job=NAMES[number%NAMES.size()]+" • "+["photographer","student","journalist","tourist"][number%4]
				crew[-1].tasks=["taking notes","looking around"]
			break

func nearest(at:Vector3)->Dictionary:
	var best:=3.4
	var result:={}
	for person in crew:
		var dist:float=person.body.position.distance_to(at)
		if dist<best:
			result=person
			best=dist
	return result

func chat(cam,person:Dictionary):
	var trait_data:Array=TRAITS[person.id%TRAITS.size()]
	var store:String=trait_data[3]
	var destination:=store+" on Mirage Mile"
	if get_tree().get_nodes_in_group("mile_sites").is_empty():
		destination=""
		for uid in cam.main.life.business:
			var shop=cam.ed.world.get_object(uid)
			if shop and cam.main.life.venue(shop)==trait_data[2] and not cam.main.life.trade.book(uid).get("closed",false):
				store=cam.main.life.title(shop)
				destination=store
				break
	var item:String=Street.items(trait_data[2],store)[trait_data[4]]
	var player:Dictionary=cam.main.life.trade.player()
	var bag:Dictionary=player.get("inventory",{})
	var favors:Dictionary=player.get_or_add("favors",{})
	var key:String=cam.room_uid+"/"+str(person.id)
	person.wait=5.
	var toward:Vector3=to_local(cam.current)-person.body.position
	person.body.rotation.y=atan2(-toward.x,-toward.z)
	if favors.has(key):cam.room_action="Thanks for the "+item+"! "+trait_data[1]
	elif person.talk==0:cam.room_action=trait_data[0]+"  •  T chat"
	elif destination=="":cam.room_action=trait_data[1]
	elif bag.get(item,0)>0:
		if person.talk<3:
			person.talk=2
			cam.room_action="T give "+item+" for $30"
		else:
			bag[item]-=1
			player.cash+=30
			favors[key]=true
			cam.room_action="Thanks!  +$30"
			cam.main.life.trade.log_event(person.job+" received "+item,cam.room_uid)
			cam.ed.history.mark_dirty()
	else:
		person.talk=1
		cam.room_action="Bring me "+item+" from "+destination+"?  $30"
	person.talk+=1

func _process(dt):
	clock+=dt
	var cam=get_tree().current_scene.cinema
	var prompt:="   [←]" if cam.pad.active else "   [T]"
	for p in crew:
		var body=p.body
		p.wait-=dt
		if p.wait>0:
			body.pose(clock,0.)
			var beat:float=clock*p.speed*3.+p.id
			match p.id%4:
				0:
					body.arms[0].rotation.x=.82+.52*sin(beat)
					body.elbows[0].rotation.x=.65
				1:
					body.arms[1].rotation.x=.41
					body.elbows[1].rotation.x=2.13
				2:
					body.chest.rotation.x=-.22
					for i in 2:
						body.arms[i].rotation.x=.78+.12*sin(beat*2.+PI*i)
						body.elbows[i].rotation.x=.59
				3:
					body.chest.rotation.y=.43*sin(beat*.4)
					body.arms[0].rotation.x=1.2
					body.elbows[0].rotation.x=.31
			var task:String=p.tasks[1-p.target]
			if p.talk>0:body.perform("wave",fposmod(clock,2.),0.)
			elif task in ["checking the seedlings","packing coolers","stocking shelves"]:body.perform("water",fposmod(beat*.23,1.),0.)
			elif task in ["checking the register","sorting seed packets","counting sealed jars","weighing the catch"]:body.perform("reach",fposmod(beat*.38,1.),0.)
			p.tag.text=p.job+"\n"+task+prompt
			continue
		p.tag.text=p.job+prompt
		var goal:Vector3=p.route[p.target]
		var diff:Vector3=goal-body.position
		if diff.length()<.035:
			p.target=1-p.target
			p.wait=3.+p.id%5
			body.rotation.y=p.angle
		else:
			body.rotation.y=atan2(-diff.x,-diff.z)
			body.position=body.position.move_toward(goal,dt*p.speed)
			body.pose(clock*7.*p.speed,.82)
