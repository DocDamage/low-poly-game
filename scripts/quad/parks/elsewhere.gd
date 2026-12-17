extends Node3D
## Little Elsewhere: the resettlement quarter south of Fairhaven. Eight alien residents walk between
## their homes, the plaza and work; six businesses sell things you will not find in town; the Office of
## Arrivals & Ongoing Paperwork hands out errands. Art: tools/blender/elsewhere.py.
## Residents speak in glyphs until you buy a phrasebook at Lost in Translation.
const Animal=preload("res://scripts/quad/wildlife/animal.gd")
const Life=preload("res://scripts/world/citizen_life.gd")
const GLYPHS:="⟟⋏⏃⍜⌇⟒⊑⍀⎍⏁⌰⋔⟊⍙⎅⟄"
## id, name, species, home, work, three lines, what they say when they sign the forms.
const RESIDENTS:=[
	["quorble","Quorble Fennimax","Stiltling","stilts","",[
		"I inspected trams on my moon for forty orbits. Here I inspect puddles. They are mostly fine.",
		"People keep asking me to change their light bulbs. I say yes. It is good to be useful.",
		"The streetlights here do not talk back. I find this restful."],"Signed in triplicate. One for each eye."],
	["ostrava","Ostrava Teel","Tablehead","pyramid","cafe",[
		"Please, put your drink on me. Where I come from it is the highest compliment.",
		"I applied for a job at the café. They made me a table. Technically that is a promotion.",
		"Your chairs look lonely. Has anyone ever sat a chair down and asked how it is?"],"I signed with a coaster. They accepted it."],
	["glimm","Glimm","Lanternback","walker","",[
		"I volunteer as a streetlight on Tuesdays. On Wednesdays I need a lie-down.",
		"If my tail goes pink, do not mention it. It makes it pinker.",
		"Your moths are very forward. On my world they would at least buy you dinner."],"There. I glowed on the dotted line."],
	["mossbright","Old Mossbright","Mossling","bubbles","",[
		"Sit still long enough and I will grow you a lawn. No charge, no refunds.",
		"Tell me something about your neighbours. I am peckish.",
		"Your grass is very shy. It only grows when nobody is watching."],"Signed. Leave it in the sun to dry."],
	["thrice","The Thrice Sisters","Chorister","shell","",[
		"We sing at the community hall on Fridays. Two of us are very good.",
		"The left one wants to say hello. The right one wants to say goodbye. Hello-bye.",
		"We moved here for the weather. We have since been told weather is sold separately."],"Three signatures, one opinion. Historic."],
	["zip","Zip","Skitter","tube","office",[
		"Your parcel arrived. You haven't ordered it yet. Take your time.",
		"I ran here from the bureau. Then I ran back to say I was coming.",
		"Fastest courier in the quarter. Second fastest is also me, a little earlier."],"Signed it before you asked. Sorry. Signed it again."],
	["abode","Humble Abode","Shellhome","basket","",[
		"I am a landlord and a tenant. The rent goes round and round.",
		"My roof leaks when I cry, so I only watch comedies.",
		"If you need a room, I have one. It is me. Mind the chimney."],"Signed as landlord. And again as tenant."],
	["facet","Facet","Prism","lattice","bureau",[
		"I translate at the bureau. Mostly I am asked what 'Sunday' means. I am still not sure.",
		"When I am happy I refract. Please use the sunglasses by the door.",
		"Your language has eleven words for being slightly late. Mine has one, and it is a colour."],"Signed in a wavelength you can see. I checked."]]
## key, sign, short label, what E does there.
const SHOPS:={
	"cafe":["GRAVITY OPTIONAL","Gravity Optional","Weightless latte  •  $6"],
	"bureau":["LOST IN TRANSLATION","Lost in Translation","Phrasebook  •  $40"],
	"weather":["PRE-OWNED WEATHER","Pre-Owned Weather","Second-hand weather  •  $15"],
	"bakery":["SPORE & SONS","Spore & Sons","Welcome loaf  •  $8"],
	"hindsight":["HINDSIGHT & CO.","Hindsight & Co.","Your past, foretold  •  $5"],
	"office":["OFFICE OF ARRIVALS\n& ONGOING PAPERWORK","Office of Arrivals","Errands"]}
## id, title, goal, reward.
const ERRANDS:=[
	["paperwork","Paperwork Pending","Get all eight residents to sign their residency forms. You'll need to understand them first.",200],
	["wagon","Welcome Wagon","Take a Spore & Sons welcome loaf to the newest arrivals at the landing pad.",60]]
## Weather stock, rotated: name, cloud, rain.
const STOCK:=[["Light drizzle, one careful owner",.75,.35],["Sunshine, slightly faded",0.,0.],["Fog, barely used",.9,0.],["Thunderstorm, sold as seen",1.,.95]]
static var plan:Dictionary
var area:="elsewhere"
var host
var cam
var residents:=[]
var rocks:=[]
var hint:=""
var focus:=""
var shown:=""
var remaining:=0.
var clock:=0.
var labels:={}
var line_index:={}
var last_hour:=-1.

static func layout()->Dictionary:
	if plan.is_empty():plan=Animal.library().elsewhere
	return plan

static func v3(row)->Vector3:
	return Vector3(row[0],row[1],row[2])

func build(root:Node3D,phone)->void:
	root.add_child(self)
	name="Elsewhere"
	host=phone
	cam=phone.cam
	Animal.prepare()
	var data:=layout()
	add_child(load("res://data/locations/Elsewhere.glb").instantiate())
	soil()
	scenery(data.lots)
	for r in data.rocks:
		var rock:=MeshInstance3D.new()
		rock.mesh=Animal.meshes["FloatRock"]
		rock.position=Vector3(r[0],r[1],r[2])
		rock.scale=Vector3.ONE*float(r[3])
		rock.set_meta("base",float(r[1]))
		add_child(rock)
		rocks.append(rock)
	for i in RESIDENTS.size():
		var row:Array=RESIDENTS[i]
		var home:Array=data.homes[row[3]]
		var at:=Vector3(home[0],0,home[1])*.86
		var body=Animal.new().spawn(self,row[2],at,200+i)
		body.set_meta("who",row[0])
		residents.append(body)
		var tag:=sign_at(row[1],Vector3.ZERO,.005,18.)
		tag.reparent(body,false)
		tag.position=Vector3(0,float(body.spec[0])*1.9+.6,0)
		labels["tag_"+row[0]]=tag

## Alien soil under the quarter: a violet heath that fades into the city's ground at the edge.
func soil()->void:
	for ring in [[172.,Color("b7b0d3")],[150.,Color("a79dcc")],[118.,Color("9a92c6")]]:
		var disc:=MeshInstance3D.new()
		var mesh:=CylinderMesh.new()
		mesh.top_radius=ring[0]
		mesh.bottom_radius=ring[0]
		mesh.height=.02
		mesh.radial_segments=56
		mesh.rings=1
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=ring[1]
		mat.roughness=1.
		mesh.material=mat
		disc.mesh=mesh
		disc.position.y=-.045+(172.-ring[0])*.00012
		disc.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(disc)

func sign_at(text:String,at:Vector3,px:float,reach:float)->Label3D:
	var sign:=Label3D.new()
	add_child(sign)
	sign.text=text
	sign.position=at
	sign.pixel_size=px
	sign.font_size=64
	sign.outline_size=12
	sign.modulate=Color("f3e9ff")
	sign.billboard=BaseMaterial3D.BILLBOARD_FIXED_Y
	sign.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	sign.visibility_range_end=reach
	labels[text]=sign
	return sign

func scenery(rows:Array)->void:
	var groups:={}
	for r in rows:
		groups.get_or_add(r[0],[]).append(Transform3D(Basis(Vector3.UP,r[4]).scaled(Vector3.ONE*r[3]),Vector3(r[1],0,r[2])))
	for key in groups:
		var batch:=MultiMeshInstance3D.new()
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=Animal.meshes[key]
		var list:Array=groups[key]
		mm.instance_count=list.size()
		for i in list.size():mm.set_instance_transform(i,list[i])
		batch.multimesh=mm
		batch.visibility_range_end=520. if key=="MushroomLamp" else 260.
		add_child(batch)

func avoid(at:Vector3,_index)->Vector3:
	return at

# --- residents -----------------------------------------------------------------------------------
func row_of(id:String)->Array:
	for row in RESIDENTS:
		if row[0]==id:return row
	return []

func tune(a)->Dictionary:
	return Animal.library().aliens.get(a.species,{})

## Each resident's day: home, along its path to the plaza, a turn at work or by the pod, and back.
func waypoints(a)->Array:
	var row:=row_of(a.get_meta("who"))
	var home:Array=layout().homes[row[3]]
	var dir:=Vector2(home[0],home[1]).normalized()
	var out:=[dir*80.,dir*43.,dir*18.]
	if row[4]!="":
		var w:Array=layout().places[row[4]]
		var spot:=Vector2(w[0],w[2])
		out.append(spot-spot.normalized()*9.)
	out.append(dir*43.)
	out.append(dir*80.)
	out.append(Vector2(home[0],home[1])*.9)
	return out

func walk(a,dt:float,visitor:Vector3)->void:
	var m:=tune(a)
	var speed:=float(m.get("speed",1.))*1.2
	var to_visitor:=Vector2(visitor.x-a.position.x,visitor.z-a.position.z)
	var action:="look"
	if to_visitor.length()<4.5:
		a.rotation.y=lerp_angle(a.rotation.y,atan2(-to_visitor.x,-to_visitor.y),1.-exp(-dt*5.))
	else:
		var stops:=waypoints(a)
		var cycle:=fposmod(clock*.035+a.seed_id*.37,float(stops.size()))
		var leg:=int(cycle)
		var pause:=fposmod(cycle,1.)>.72
		var goal:Vector2=stops[leg]
		if not pause and a.approach(Vector3(goal.x,0,goal.y),dt,speed):action="walk"
		elif pause:action="rest" if leg==stops.size()-1 else "graze" if leg==2 else "look"
	a.position.y=0.
	var rate:=clampf(speed/(float(a.spec[0])*1.91),.3,2.4) if action=="walk" else .26
	a.pose(action,dt,rate)

# --- the visitor ---------------------------------------------------------------------------------
func player()->Dictionary:
	return host.main.life.trade.player()

func book()->Dictionary:
	return player().get_or_add("elsewhere",{"phrasebook":false,"signed":[],"done":[],"active":"","loaf":false,"met":[],"weather":0,"weather_left":0.,"readings":0,"visits":0})

func met()->Array:
	return book().met

func glyphs(text:String)->String:
	var out:=""
	for i in text.length():
		var c:=text[i]
		out+=" " if c==" " else c if c in ".,?!'" else GLYPHS[(c.unicode_at(0)*7+i)%GLYPHS.length()]
	return out

func say(text:String,seconds:=4.5)->void:
	shown=text
	remaining=seconds

func pay(amount:int,label:String)->bool:
	var p:=player()
	if amount<0 and float(p.get("cash",0))<-amount:
		say("Not enough cash for that.")
		return false
	Life.post(cam.ed.world.city,p,amount,"Little Elsewhere • "+label)
	host.hud.ed.history.mark_dirty()
	if host.tale.active():host.tale.dirty()
	return true

func errand()->Array:
	for row in ERRANDS:
		if row[0]==book().active:return row
	return []

func objective()->String:
	var b:=book()
	match String(b.active):
		"paperwork":return "Paperwork Pending   •   %d / 8 signatures"%b.signed.size()+("" if b.phrasebook else "   •   buy a phrasebook first")
		"wagon":return "Welcome Wagon   •   "+("take the loaf to the landing pad" if b.loaf else "buy a welcome loaf at Spore & Sons")
	return ""

func finish_errand()->void:
	var row:=errand()
	var b:=book()
	b.done.append(row[0])
	b.active=""
	pay(int(row[3]),row[1])
	say(row[1]+" complete   •   +$%d"%row[3],5.)

# --- shops ---------------------------------------------------------------------------------------
func shop(key:String)->void:
	var b:=book()
	match key:
		"cafe":
			if not pay(-6,"Weightless latte"):return
			cam.parkour.low_gravity=60.
			player().needs.Energy=minf(100.,float(player().needs.get("Energy",50))+10.)
			say("Gravity Optional   •   one weightless latte. Jumps are lighter for a minute.")
		"bureau":
			if b.phrasebook:
				say("Facet   •   \"Tip: when a Chorister says 'we', check which of them you mean.\"")
				return
			if not pay(-40,"Phrasebook"):return
			b.phrasebook=true
			say("Lost in Translation   •   phrasebook bought. You can understand the residents now.",5.)
		"weather":
			if not pay(-15,"Second-hand weather"):return
			var item:Array=STOCK[int(b.weather)%STOCK.size()]
			b.weather=int(b.weather)+1
			cam.weather=false
			cam.cloud=float(item[1])
			cam.ed.world.water.settings.rain=float(item[2])
			cam.ed.world.water_view.settings_changed()
			cam.lighting()
			b.weather_left=2.
			last_hour=float(cam.hour)
			say("Pre-Owned Weather   •   "+String(item[0])+". Lasts about two hours. No returns.",5.)
		"bakery":
			if not pay(-8,"Welcome loaf"):return
			player().needs.Hunger=minf(100.,float(player().needs.get("Hunger",50))+30.)
			b.loaf=true
			say("Spore & Sons   •   one welcome loaf, still faintly glowing.")
		"hindsight":
			if not pay(-5,"A reading"):return
			say("Hindsight & Co.   •   "+reading(),6.)
		"office":
			office()

func reading()->String:
	var b:=book()
	var seen:int=b.met.size()
	var lines:=[
		"I see... you came here. Recently. On foot, or near enough.",
		"I see you have met %d of our residents. The cards say: more than none."%seen,
		"I see you paid me five dollars. The cards were very clear on that.",
		"I see a café, a weightless latte and a regrettable jump. Or that was someone else.",
		"I see %d errands finished. The past looks busy for you."%b.done.size()]
	var n:=int(b.get("readings",0))
	b.readings=n+1
	return lines[n%lines.size()]

func office()->void:
	var b:=book()
	if b.active!="":
		say(errand()[1]+"   •   "+objective(),5.)
		return
	for row in ERRANDS:
		if not row[0] in b.done:
			b.active=row[0]
			say("Office of Arrivals   •   "+row[1]+": "+row[2]+"   •   $%d"%row[3],6.)
			return
	say("Office of Arrivals   •   \"No more forms today. Come back when we invent some.\"")

func talk(a)->void:
	var b:=book()
	var who:String=a.get_meta("who")
	var row:=row_of(who)
	if not who in b.met:b.met.append(who)
	if b.active=="paperwork" and not who in b.signed:
		if b.phrasebook:
			b.signed.append(who)
			say(row[1]+"   •   \""+String(row[6])+"\"   •   %d / 8"%b.signed.size(),5.)
			if b.signed.size()>=RESIDENTS.size():finish_errand()
			return
		say(row[1]+"   •   "+glyphs("I have a question about this form.")+"   •   (A phrasebook from Lost in Translation would help.)",5.)
		return
	var n:int=line_index.get(who,0)
	line_index[who]=n+1
	var line:String=row[5][n%3]
	if b.phrasebook:say(row[1]+"   •   \""+line+"\"",5.5)
	else:say(row[1]+"   •   "+glyphs(line)+"   •   (You don't speak this yet.)",5.)

# --- each frame ----------------------------------------------------------------------------------
func tick(p_cam,dt:float)->void:
	cam=p_cam
	clock+=dt
	remaining=maxf(0.,remaining-dt)
	var visitor:=to_local(cam.current)
	for a in residents:walk(a,dt,visitor)
	for rock in rocks:
		rock.position.y=float(rock.get_meta("base"))+sin(clock*.6+rock.position.x)*.5
		rock.rotation.y+=dt*.05
	var b:=book()
	if float(b.get("weather_left",0.))>0.:
		if last_hour<0.:last_hour=float(cam.hour)
		b.weather_left=float(b.weather_left)-fposmod(float(cam.hour)-last_hour,24.)
		last_hour=float(cam.hour)
		if float(b.weather_left)<=0.:
			b.weather_left=0.
			cam.weather=true
	focus=""
	var here:=Vector2(visitor.x,visitor.z)
	var best:=4.
	for a in residents:
		var d:=here.distance_to(Vector2(a.position.x,a.position.z))
		if d<best:
			best=d
			focus="talk:"+String(a.get_meta("who"))
	if focus=="":
		var data:=layout()
		for key in SHOPS:
			var p:Array=data.places[key]
			var reach:=13. if key=="office" else 10.5 if key=="weather" else 8.
			if here.distance_to(Vector2(p[0],p[2]))<reach:
				focus="shop:"+key
				break
		var pad:Array=data.places.lander
		if focus=="" and b.active=="wagon" and b.loaf and here.distance_to(Vector2(pad[0],pad[2]))<11.:focus="wagon"
	var line:=""
	if focus.begins_with("talk:"):
		var row:=row_of(focus.substr(5))
		line="Talk to "+String(row[1])
		var who:=String(row[0])
		if b.active=="paperwork" and not who in b.signed:line+="   •   ask for a signature"
	elif focus.begins_with("shop:"):
		var info:Array=SHOPS[focus.substr(5)]
		line=String(info[1])+"   /   "+String(info[2])
		if focus=="shop:office":line="Office of Arrivals   /   "+("Check errand" if b.active!="" else "Ask for an errand")
	elif focus=="wagon":line="Hand over the welcome loaf"
	var goal:=objective()
	if remaining>0.:hint=shown
	elif line!="":hint=line+("   •   "+goal if goal!="" else "")
	elif goal!="" and here.length()<180.:hint=goal
	else:hint=""

func use()->bool:
	if remaining>0. and focus=="":return false
	if focus.begins_with("talk:"):
		for a in residents:
			if a.get_meta("who")==focus.substr(5):talk(a)
		return true
	if focus.begins_with("shop:"):
		shop(focus.substr(5))
		return true
	if focus=="wagon":
		book().loaf=false
		say("The newest arrivals take the loaf, sniff it, and hang it from the ceiling. That is a good sign.",5.)
		finish_errand()
		return true
	return false
