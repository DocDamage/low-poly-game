extends Node3D
## A meeting on one stretch of pavement. Local Z follows the pavement.
## Nobody waits for the player. The pair can resolve things themselves.
signal resolved
enum Phase { APPROACH, TALK, REPLY, LEAVE, DONE }
const LINE_TIME := 3.6
const SCENES := {
	"van": {
		"action":"Help push the van out of the mud", "memory":"You freed a delivery van from the mud",
		"lines":[
			"I pulled over for a delivery. Now I’m stuck.",
			"Your back wheel’s sunk right into the mud.",
			"Got a board we could put under it?",
			"I’ve got a bit of packing wood. There.",
			"Could use one more pair of hands!"
		],
		"helped":"That did it! Thanks for getting me back on solid ground.",
		"friendly":"We’re clear! I owe you lunch.",
		"quiet":"That board did the trick. What a mess."
	},
	"mud": {
		"action":"Help push the flower cart", "memory":"You helped free the flower cart",
		"lines":[
			"My boot’s stuck. So’s the wheel.",
			"Hold still. I’ll get the pots off.",
			"Careful with that one! It’s my last dahlia.",
			"Can you rock the cart back a little?",
			"On three. One… two…"
		],
		"helped":"There we go! Thanks for the extra push.",
		"friendly":"We did it! Take the dahlia. Go on.",
		"quiet":"It’s out! That’s my last trip today."
	},
	"noise": {
		"action":"Suggest quiet hours", "memory":"You helped us agree on quiet hours",
		"lines":[
			"Do you have to move furniture at dawn?",
			"That’s my kitchen chair. I work early.",
			"Well, your kitchen’s over my bedroom.",
			"I can’t eat breakfast standing up!",
			"I’d settle for one morning of sleep."
		],
		"helped":"All right. After eight. I’ll put felt on the feet.",
		"friendly":"I’ve got a spare rug. Let’s try that.",
		"quiet":"We’ll take it up at the tenants’ meeting."
	},
	"garden": {
		"action":"Offer to water the garden", "memory":"You joined the garden rota",
		"lines":[
			"Know who planted beans in the alley?",
			"Me. You can pick some when they’re ready.",
			"Can my dad grow tomatoes there too?",
			"Sure, if we can take turns watering.",
			"I’m away every other weekend."
		],
		"helped":"You’ll take weekends? That’s the whole week covered!",
		"friendly":"Bring your dad over. I’ll find him a patch.",
		"quiet":"Let’s see if we can get a rain barrel first."
	},
	"parcel": {
		"action":"Suggest checking the return label", "memory":"You solved the parcel mix-up",
		"lines":[
			"You took my parcel off the step.",
			"That box has my flat number on it!",
			"Fourteen B? I’m fourteen B.",
			"Same here. Next block over.",
			"Are you expecting a pair of yellow boots?"
		],
		"helped":"The label says cobbler. They’re yours. Sorry!",
		"friendly":"I’ll bring it straight over. Want a hand?",
		"quiet":"Let’s sort it out at the post office."
	},
	"picnic": {
		"action":"Recommend the harbor", "memory":"You suggested a picnic by the harbor",
		"lines":[
			"Where’s a good spot to eat outside?",
			"Last time we went to the park.",
			"And a squirrel ran off with my lunch.",
			"You did leave it on a tree stump.",
			"No trees this time. Please."
		],
		"helped":"The harbor! I’ll keep an eye on the gulls.",
		"friendly":"Let’s eat on my steps. I’ll make tea.",
		"quiet":"Maybe indoors is safer after all."
	}
}

var phase := Phase.APPROACH
var elapsed := 0.
var clock := 0.
var kind := ""
var pair := []
var bodies := []
var on_route := false
var helped := false
var friendly := false
var cart: Node3D
var van: Node3D
var shoulder := Vector3.ZERO
var wheels := []
var marker := Label3D.new()

func setup(life, topic:String, neighbors:Array, site:Dictionary) -> void:
	kind = topic
	pair = neighbors
	on_route = site.is_empty()
	if on_route:
		position = pair[0].node.position.lerp(pair[1].node.position,.5)
		phase = Phase.TALK
		for person in pair:
			person.street_chat = true
			bodies.append(person.node)
	else:
		position = site.at
		rotation.y = atan2(site.axis.x, site.axis.z)
		for person in pair:
			var body = life._person(person.index)
			add_child(body)
			bodies.append(body)
			body.position.z = 5. if bodies.size() == 1 else -5.
	if kind == "mud":
		_flower_cart()
		bodies[0].position.z = 1.
	elif kind == "van":
		van = life._model("van",4.4)
		add_child(van)
		shoulder = to_local(site.shoulder)
		for side in [-1.,1.]:
			var rut := _disc(self,.5,.045,shoulder + Vector3(.78 * side,.025,1.25),"604131")
			rut.scale.z = 1.85
		bodies[0].position = shoulder + Vector3(.52 * signf(shoulder.x),0,2.74)
		bodies[1].position.z = 5.
	marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	marker.font_size = 44
	marker.pixel_size = .009
	marker.outline_size = 10
	marker.modulate = Color("92f4d6")
	marker.outline_modulate = Color("122a34")
	marker.visibility_range_end = 34.
	marker.text = "Stuck!" if van or cart else "•••"
	add_child(marker)
	tick(0., Vector3.INF)

func release() -> void:
	if on_route:
		for person in pair:person.erase("street_chat")

func speaker() -> int:
	if phase == Phase.REPLY and kind in ["noise","garden","parcel"]:return 1
	return floori(elapsed / LINE_TIME) % 2 if phase == Phase.TALK else 0

func line() -> String:
	var script:Dictionary = SCENES[kind]
	if phase == Phase.TALK:
		return script.lines[floori(elapsed / LINE_TIME)]
	if phase == Phase.REPLY:
		return script.helped if helped else (script.friendly if friendly else script.quiet)
	return ""

func resolve(with_player:bool) -> void:
	if phase != Phase.TALK:return
	helped = with_player
	# An outgoing bystander or neighbors who have met before offer more help.
	var p:Dictionary = pair[1].profile
	friendly = helped or p.trait == "Outgoing" or p.get("last_neighbor","") == pair[0].title or p.get("friend",-1) == pair[0].index
	phase = Phase.REPLY
	elapsed = 0.
	resolved.emit()

func tick(dt:float, player:Vector3) -> void:
	clock += dt
	elapsed += dt
	match phase:
		Phase.APPROACH:
			if elapsed >= 3.8:
				phase = Phase.TALK
				elapsed = 0.
		Phase.TALK:
			if elapsed >= LINE_TIME * SCENES[kind].lines.size():resolve(false)
		Phase.REPLY:
			if elapsed >= 4.6:
				phase = Phase.DONE if on_route else Phase.LEAVE
				elapsed = 0.
		Phase.LEAVE:
			if elapsed >= 4.:phase = Phase.DONE
	var slide := 0.
	if cart or van:
		if phase == Phase.REPLY:slide = smoothstep(0.,1.6,elapsed)
		elif phase >= Phase.LEAVE:slide = 1.
	if van:
		# Keep the entire recovery on the checked shoulder, off the traffic graph.
		van.position = shoulder + Vector3(0,-.17 * (1. - slide),-3.15 * slide)
		van.rotation.z = .09 * signf(shoulder.x) * (1. - slide)
		van.rotation.x = .026 * sin(clock * 5.) if phase == Phase.TALK else 0.
	if cart:
		cart.position.y = -.1 * (1. - slide)
		cart.rotation.z = .17 * (1. - slide)
		cart.position.z = -.95 * slide
		if phase == Phase.TALK:cart.rotation.x = .045 * sin(clock * 5.)
		else:cart.rotation.x = 0.
		if phase == Phase.LEAVE:cart.position.z -= elapsed * .77
		for wheel in wheels:wheel.rotation.x = cart.position.z / .2
	for i in 2:
		var body = bodies[i]
		var side := 1. if i == 0 else -1.
		var target := Vector3(0,0,side)
		var pace := 1.15
		if on_route:
			target = body.position
		elif cart:
			target.z -= slide * .95
			if phase == Phase.LEAVE:
				target.z -= elapsed * .77
				pace = .77
		elif van:
			target = van.position + Vector3(.52 * side * signf(shoulder.x),0,2.74)
			target.y = shoulder.y
			if phase == Phase.REPLY:pace = 3.1
			if phase == Phase.LEAVE:target = Vector3(0.,0.,4.7 + side * .55)
		elif phase == Phase.LEAVE:
			target.z *= 5.3
		var step:Vector3 = target - body.position
		var walking := step.length() > .005
		var facing := step if walking else Vector3.FORWARD * side
		if on_route or (van and not walking):facing = bodies[1-i].position - body.position
		if van and not walking and phase == Phase.TALK and i != speaker():
			facing = van.position - body.position
		if not walking and helped and phase == Phase.REPLY and player.is_finite():
			facing = (player if on_route else to_local(player)) - body.position
		var yaw := atan2(-facing.x,-facing.z)
		body.rotation.y = lerp_angle(body.rotation.y, yaw, 1. if dt == 0. else 1. - exp(-dt * 8.))
		body.position = body.position.move_toward(target, dt * pace)
		body.pose(clock * 6.8 * pace, .88 if walking else 0.)
		if van and phase == Phase.REPLY and elapsed < 1.6:
			body.perform("water",.5,0.)
		elif cart and i == 0 and (phase != Phase.REPLY or elapsed < 1.6):
			body.perform("water", .47 + .16 * sin(clock * 5.), 0.)
		elif not walking:
			if phase == Phase.REPLY and (friendly or i == 1):
				body.perform("wave",clampf(elapsed / 2.7,0.,1.),0.)
			elif phase == Phase.TALK and i == speaker():
				var beat := fmod(elapsed, LINE_TIME) / LINE_TIME
				body.perform("reach",fmod(beat * (2. if kind in ["noise","parcel"] else 1.),1.),0.)
	marker.global_position = bodies[speaker()].global_position + Vector3.UP * 2.24
	if player.is_finite():marker.pixel_size = clampf(player.distance_to(marker.global_position) * .00053,.0025,.009)
	if phase == Phase.REPLY:marker.text = "•••"
	marker.visible = phase < Phase.LEAVE

func _mesh(parent:Node3D, shape:Mesh, at:Vector3, tint:String) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = shape
	n.position = at
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(tint)
	n.material_override = material
	parent.add_child(n)
	return n

func _box(size:Vector3, at:Vector3, tint:String) -> void:
	var box := BoxMesh.new()
	box.size = size
	_mesh(cart,box,at,tint)

func _disc(parent:Node3D, radius:float, depth:float, at:Vector3, tint:String) -> MeshInstance3D:
	var disc := CylinderMesh.new()
	disc.radial_segments = 10
	disc.top_radius = radius
	disc.bottom_radius = radius
	disc.height = depth
	return _mesh(parent,disc,at,tint)

func _flower_cart() -> void:
	# The muddy ruts stay behind as the freed cart rolls away.
	for i in 3:
		var mud := _disc(self,.52,.035,Vector3((i - 1) * .18,.018,(i - 1) * .37),"664333")
		mud.scale.z = .76
	cart = Node3D.new()
	add_child(cart)
	_box(Vector3(.72,.12,.86),Vector3(0,.37,0),"307467")
	for side in [-1.,1.]:
		_box(Vector3(.055,.34,.86),Vector3(side * .34,.52,0),"4fa891")
		_box(Vector3(.64,.3,.04),Vector3(0,.51,side * .41),"e2a357")
		_box(Vector3(.05,.05,1.1),Vector3(side * .28,.66,.21),"305350")
		var wheel := _disc(cart,.2,.088,Vector3(side * .39,.2,0),"293743")
		wheel.rotation.z = PI * .5
		wheels.append(wheel)
		_disc(wheel,.10,.091,Vector3.ZERO,"dcac71")
		_disc(wheel,.026,.095,Vector3(.056,0,0),"765936")
	for i in 4:
		var x := -.15 if i % 2 == 0 else .15
		var z := -.18 if i < 2 else .18
		var y := .91 + .055 * (i % 3)
		_disc(cart,.128,.28,Vector3(x,.57,z),"c97346")
		_box(Vector3(.028,.35,.028),Vector3(x,y - .18,z),"4e8249")
		_box(Vector3(.18,.04,.075),Vector3(x,y - .13,z),"94bc5d")
		var flower := SphereMesh.new()
		flower.radial_segments = 7
		flower.rings = 3
		_mesh(cart,flower,Vector3(x,y,z),["ed6362","ffd86c","fbe6bc","c1699e"][i]).scale = Vector3.ONE * .21
