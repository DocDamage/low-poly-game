extends Node3D
## The surface game owns input, UI, timers and exit handling. All positions
## in here are relative to this node, even when the city shifts its origin.
const Chart = preload("res://scripts/expedition/cave_chart.gd")
const Stone = preload("res://scripts/expedition/cave_mesh.gd")
const MARGIN := .65
const REACH := 5.
var camera: Camera3D
var chart := Chart.new()
var stone
var hint := ""
var landmark := ""
var exited := false
var exit_index := 0
var entry_index := 0
var room := ""
var passage := -1
var along := 0.
var side := 0.
var feet := Vector3.ZERO
var heading := 0.
var pitch := 0.
var clipped := 0
var wait_release := false
var approach := Vector3.ZERO
var gait := 0.
var hop := 0.
var jump_speed := 0.
var last_jump := false
var wing_state := {}   # set by expedition.gd while the player is in the Pump Room diggings
## The player's body, seen over the shoulder (docs/player-character-combat-decisions.md:
## the cave is third person). Null keeps the old first-person view.
var body: Node3D
var third_person := true
var _facing := 0.
var _dt := 0.
var _last_feet := Vector3.ZERO
const BOOM := 2.3
## The player's palette shader (scripts/world/wardrobe.gdshader) lit like the cave rock
## (scripts/expedition/cave_mesh.gd HEADLIGHT): a lamp at the eye plus a faint blue fill.
const BODY_HEADLAMP := """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
uniform vec4 skin : source_color;
uniform vec4 hair : source_color;
uniform vec4 coat : source_color;
uniform vec4 pants : source_color;
uniform vec4 trim : source_color;
uniform vec4 iris : source_color;
uniform vec4 knit : source_color;
uniform vec4 whiskers : source_color;
void vertex(){
	if(COLOR.a < 0.5){
		int slot = int(round(COLOR.r * 10.0));
		vec3 tone = slot == 1 ? skin.rgb : (slot == 2 ? hair.rgb : (slot == 3 ? coat.rgb : (slot == 4 ? pants.rgb : trim.rgb)));
		if(slot==6) tone=iris.rgb;
		if(slot==7) tone=knit.rgb;
		if(slot==8) tone=whiskers.rgb;
		if(slot==9) tone=skin.rgb*vec3(1.0,.63,.61);
		COLOR = vec4(tone * COLOR.g * COLOR.g, 1.);
	} else {
		COLOR.rgb = pow(COLOR.rgb,vec3(2.2));
	}
}
void fragment(){
	vec3 n = normalize(NORMAL);
	vec3 view = normalize(-VERTEX);
	float d = length(VERTEX);
	float power = (.55 + 1.6 * smoothstep(.4, .95, view.z)) * max(.25, abs(dot(n, view))) / (1. + .006 * d * d);
	float sky = abs(dot(n, normalize(vec3(.33, .74, .61))));
	vec3 c = COLOR.rgb * (vec3(.19,.24,.34) * (.6 + sky) + vec3(1.,.915,.71) * power);
	ALBEDO = OUTPUT_IS_SRGB ? pow(c, vec3(.454545)) : c;
}
"""
const SHOULDER := .34

## Shows the player's body in the cave on the cave's render layer.
func show_body(actor: Node3D):
	body = actor
	if body.get_parent(): body.reparent(self, false)
	else: add_child(body)
	for m: VisualInstance3D in body.find_children("*", "VisualInstance3D", true, false):
		m.layers = Stone.MASK
	# The cave is unlit: its rock fakes a headlamp from the eye. Give the body the same light.
	var lit := Shader.new()
	lit.code = BODY_HEADLAMP
	for m: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		var mat := m.material_override as ShaderMaterial
		if mat:
			var copy := mat.duplicate() as ShaderMaterial
			copy.shader = lit
			m.material_override = copy
	_facing = heading
	_last_feet = feet
	PlayerMotion.of(body)

func setup(entry: int, saved: Dictionary = {}):
	entry_index = clampi(int(saved.get("entry",entry)),0,2)
	exit_index = entry_index
	camera = Camera3D.new()
	camera.cull_mask = Stone.MASK
	camera.far = 96.
	camera.near = .061
	camera.fov = 77.
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("192331")
	camera.environment = air
	add_child(camera)
	stone = Stone.new(self)
	room = Chart.GATES[entry_index]
	feet = Chart.center(room)
	var toward := Chart.direction(room,chart.exits[room].keys()[0])
	heading = atan2(-toward.x,-toward.z)
	_restore(saved)
	_refresh()
	camera.make_current()

func snapshot() -> Dictionary:
	return {"entry":entry_index, "room":room, "passage":passage, "along":along,
		"side":side, "x":feet.x, "z":feet.z, "heading":heading, "pitch":pitch, "clipped":clipped}.merged(
		{"wing":wing_state} if not wing_state.is_empty() else {})

func _restore(data: Dictionary):
	if data.is_empty(): return
	wait_release = false
	approach = Vector3.ZERO
	var key := int(data.get("passage",-1))
	if key >= 0 and key < chart.paths.size():
		passage = key
		room = ""
		var edge: Dictionary = chart.paths[key]
		along = clampf(float(data.get("along",0.)),0.,edge.length)
		_set_side(edge,float(data.get("side",0.)))
		if edge.lip >= 0 and along >= edge.metres[edge.lip] and along <= edge.metres[edge.lip+1]:
			clipped = clampi(int(data.get("clipped",0)),-1,1)
			if not clipped and along > edge.metres[edge.lip] and along < edge.metres[edge.lip+1]:
				clipped = 1
		feet = Chart.at(edge,along,side)
	elif Chart.ROOMS.has(data.get("room","")):
		room = data.room
		feet = Chart.center(room)
		var p := Vector3(float(data.get("x",feet.x)),feet.y,float(data.get("z",feet.z)))
		if p.distance_to(feet) < Chart.radius(room) + 1.: _in_room(p)
	heading = float(data.get("heading",heading))
	pitch = clampf(float(data.get("pitch",0.)),-1.45,1.45)

func _forward() -> Vector3:
	return Vector3(-sin(heading),0.,-cos(heading))

func step(dt: float, axis: Vector2, jump_held: bool, sprint: bool, interact: bool, look: Vector2):
	if exited: return
	heading = wrapf(heading-look.x,-PI,PI)
	pitch = clampf(pitch-look.y,-1.45,1.45)
	if interact and landmark in Chart.GATES:
		exit_index = Chart.GATES.find(landmark)
		exited = true
		return
	if not jump_held: wait_release = false
	var stick := axis.limit_length()
	var forward := _forward()
	var move := (forward.cross(Vector3.UP)*stick.x-forward*stick.y) * (8.6 if sprint else 4.2)
	var pressed := jump_held and not last_jump
	last_jump = jump_held
	var remaining := dt
	while remaining > 0.:
		var t := minf(remaining,1./45.)
		remaining -= t
		var was := feet
		if passage == -1:
			_in_room(feet + move*t)
		else:
			_in_tunnel(t,move,stick,interact,jump_held)
		if pressed and not clipped and hop <= 0. and not wait_release:
			jump_speed = 4.9
		if clipped:
			jump_speed = 0.
			hop = 0.
		elif jump_speed > 0. or hop > 0.:
			jump_speed -= 16.*t
			hop = maxf(0.,hop+jump_speed*t)
		gait += feet.distance_to(was)*1.84
		pressed = false
		interact = false
	_dt = dt
	_refresh()

func _in_room(p: Vector3):
	var c := Chart.center(room)
	var r := Chart.radius(room)
	for barrier: Vector3 in stone.barriers[room]:
		var delta := Chart.flat(p-barrier)
		if delta.length() < barrier.y+.35:
			var penetration := barrier.y+.35-delta.length()
			if delta.is_zero_approx(): delta = Chart.flat(c-barrier)
			p += delta.normalized()*penetration
	var offset := p-c
	if offset.length() > r-1.35:
		for target in chart.exits[room]:
			var v := Chart.direction(room,target)
			var lateral := v.cross(Vector3.UP).dot(offset)
			if absf(lateral) <= Chart.MOUTH-MARGIN and offset.dot(v)>0.:
				feet = p
				if offset.dot(v) >= r:
					passage = chart.exits[room][target]
					var edge: Dictionary = chart.paths[passage]
					var normal: bool = room == edge.a
					room = ""
					along = offset.dot(v)-r if normal else edge.length-(offset.dot(v)-r)
					side = lateral if normal else -lateral
					feet = Chart.at(edge,along,side)
				return
		offset = offset.limit_length(r-1.35)
	feet = c + offset

func _set_side(edge: Dictionary, value: float):
	var bound := Chart.width(edge,along) - MARGIN
	side = clampf(value,-bound,bound)

func _near_pitch(edge: Dictionary) -> int:
	if edge.lip == -1: return 0
	var a: float = edge.metres[edge.lip]
	var b: float = edge.metres[edge.lip+1]
	var direction := 0
	if along <= a and along >= a-2.6: direction = 1
	if along >= b and along <= b+2.6: direction = -1
	if direction:
		# Suppress the prompt for the anchor just behind a dismount.
		var axis := Chart.flat(edge.points[edge.lip+1]-edge.points[edge.lip]).normalized()
		if _forward().dot(axis)*direction >= -.26: return direction
	return 0

func _in_tunnel(t: float, move: Vector3, stick: Vector2, use: bool, grab: bool):
	var edge: Dictionary = chart.paths[passage]
	var near := _near_pitch(edge)
	var rope: bool = edge.kind == "rope"
	if not clipped and near and ((rope and use) or (not rope and grab and not wait_release)):
		clipped = near
		along = edge.metres[edge.lip if near==1 else edge.lip+1]
		if rope: side = 0.
		approach = feet - Chart.at(edge,along,side)
	if clipped:
		if approach.length_squared()>.00001:
			approach = approach.move_toward(Vector3.ZERO, t*8.)
			feet = Chart.at(edge,along,side) + approach
			return
		_on_line(edge,t,stick,grab)
		feet = Chart.at(edge,along,side)
		return
	var section := Chart.section(edge,along)
	if section == edge.lip: section += 1
	var v := Chart.flat(edge.points[section+1]-edge.points[section]).normalized()
	var s := along + move.dot(v)*t
	if edge.lip >= 0:
		var a: float = edge.metres[edge.lip]
		var b: float = edge.metres[edge.lip+1]
		if along <= a: s = minf(a,s)
		elif along >= b: s = maxf(b,s)
	along = clampf(s,0.,edge.length)
	_set_side(edge,side+move.dot(v.cross(Vector3.UP))*t)
	feet = Chart.at(edge,along,side)
	if s < 0. or s > edge.length:
		room = edge.a if s < 0. else edge.b
		passage = -1
		_in_room(feet + v * (s-along))
		side = 0.
		along = 0.

func _on_line(edge: Dictionary, dt: float, stick: Vector2, grab: bool):
	var rope: bool = edge.kind=="rope"
	var a: float = edge.metres[edge.lip]
	var b: float = edge.metres[edge.lip+1]
	if not rope:
		if not grab: return
		var screen_right := _forward().cross(Vector3.UP)
		var flip := -1. if screen_right.dot(edge.sides[edge.lip]) < 0. else 1.
		_set_side(edge,side+stick.x*dt*2.8*flip)
	if absf(stick.y)<.08: return
	var descending: bool = (clipped*stick.y < 0.) == edge.top_a
	var rate := (6.35 if descending else 3.8) if rope else (3.45 if descending else 2.75)
	along -= stick.y * clipped * dt * rate
	if along <= a or along >= b:
		along = a-.42 if along <= a else b+.42
		clipped = 0
		wait_release = true

func _refresh():
	camera.position = feet + Vector3.UP*(1.65+hop+sin(gait)*.031)
	camera.rotation = Vector3(pitch,heading,0.)
	if body: _show_body()
	landmark = ""
	if passage == -1:
		if feet.distance_to(Chart.center(room)) <= REACH or feet.distance_to(stone.features[room]) < 4.2:
			landmark = room
		if landmark in Chart.GATES:
			hint = "%s   •   E / D-pad right to surface" % Chart.title(room)
		elif landmark != "":
			hint = "%s   •   Follow a signed passage" % Chart.title(room)
		else:
			hint = "%s   •   Survey mark %d m" % [Chart.title(room),ceili(feet.distance_to(Chart.center(room)))]
		return
	var edge: Dictionary = chart.paths[passage]
	var near := _near_pitch(edge)
	if clipped or near:
		var forward := clipped if clipped else near
		var descent: bool = (forward > 0) == edge.top_a
		var verb := "Rappel" if descent else "Rope ascent"
		var face_top: float = edge.points[edge.lip].y
		var face_base: float = edge.points[edge.lip+1].y
		var distance := absf(feet.y-(face_base if forward>0 else face_top))
		if edge.kind=="climb":
			verb = "Downclimb" if descent else "Climb"
			hint = "%s %d m   •   Hold Space / X + forward   •   Strafe to traverse" % [verb, ceili(distance)]
		elif clipped:
			hint = "%s %d m   •   Forward / back on line   •   Release stick to brake" % [verb, ceili(distance)]
		else:
			hint = "%s %d m   •   E / D-pad right to clip in" % [verb, ceili(distance)]
	else:
		var i := Chart.section(edge,along)
		var next: String = edge.b if _forward().dot(edge.points[i+1]-edge.points[i])>0. else edge.a
		var left: float = edge.length-along if next==edge.b else along
		hint = "%s   •   %d m   /   Depth %d m" % [Chart.title(next),ceili(left+Chart.radius(next)),roundi(absf(feet.y))]

func _show_body():
	var moved := Chart.flat(feet - _last_feet)
	var speed := moved.length() / maxf(.0001, _dt)
	_last_feet = feet
	if clipped:
		var edge: Dictionary = chart.paths[passage]
		var wall := Chart.flat(edge.points[edge.lip+1]-edge.points[edge.lip])
		if wall.length() > .01: _facing = lerp_angle(_facing, atan2(-wall.x, -wall.z), 1. - exp(-_dt * 14.))
	elif speed > .2:
		_facing = lerp_angle(_facing, atan2(-moved.x, -moved.z), 1. - exp(-_dt * 14.))
	body.position = feet + Vector3.UP * hop
	body.rotation = Vector3(0, _facing, 0)
	if _dt > 0.:
		PlayerMotion.of(body).ground(_dt, {"speed": speed, "running": speed > 6., "state": "climb" if clipped else ("air" if hop > 0. else "ground"),
			"vertical": jump_speed, "climb_rate": speed})
	body.visible = third_person
	if not third_person: return
	# Over the shoulder; the boom shortens so the eye stays inside this room or tunnel.
	var view := Basis.from_euler(Vector3(pitch, heading, 0.))
	var eye := feet + Vector3.UP * (1.62 + hop)
	var offset := view.z * BOOM + view.x * SHOULDER + Vector3.UP * .18
	var d := 1.
	while d > .25 and not _inside(eye + offset * d): d -= .08
	camera.position = eye + offset * maxf(d, 0.)
	body.visible = d > .35

## True when a point lies inside the walkable space around the player.
func _inside(p: Vector3) -> bool:
	if p.y < feet.y + .4 or p.y > feet.y + 3.1: return false
	if passage == -1:
		return Chart.flat(p - Chart.center(room)).length() < Chart.radius(room) - .5
	var edge: Dictionary = chart.paths[passage]
	var best := INF
	var step := -3.
	while step <= 3.:
		var a := clampf(along + step, 0., edge.length)
		var centre := Chart.at(edge, a, 0.)
		best = minf(best, Chart.flat(p - centre).length() - (Chart.width(edge, a) - .3))
		step += .5
	return best < 0.

func _route(id: String) -> Dictionary:
	if id == "exit":
		var best := INF
		for gate in Chart.GATES:
			var route := _route(gate)
			if route.length < best:
				id = gate
				best = route.length
	if not Chart.ROOMS.has(id): return {}
	if passage == -1:
		var next: String = id if room == id else chart.first[room][id]
		var center := Chart.center(room)
		var left: float = chart.distances[room][id]
		var goal := center
		if next != room:
			goal += Chart.direction(room,next)*Chart.radius(room)
			left -= Chart.radius(room)
			# Approach the center when crossing a junction from the far side.
			if feet.distance_to(center)>4. and (feet-center).dot(goal-center)<0.:
				left += Chart.radius(room)
				goal = center
		return {"next":next,"length":left+feet.distance_to(goal),"goal":goal}
	var edge: Dictionary = chart.paths[passage]
	var via_a: float = along+Chart.radius(edge.a)+chart.distances[edge.a][id]
	var via_b: float = edge.length-along+Chart.radius(edge.b)+chart.distances[edge.b][id]
	var end: String = edge.a if via_a<via_b else edge.b
	var seek := along + (-6. if via_a<via_b else 6.)
	var mark := Chart.at(edge,clampf(seek,0.,edge.length))
	if seek < 0. or seek > edge.length: mark = Chart.center(end)
	return {"next":end,"length":minf(via_a,via_b),"goal":mark,"dir":-1 if via_a<via_b else 1}

func orient(id: String):
	var route := _route(id)
	if route.is_empty(): return
	var face := Chart.flat(route.goal-feet)
	if clipped:
		var edge: Dictionary = chart.paths[passage]
		var down: bool = (route.dir==1)==edge.top_a
		var outward: Vector3 = Chart.flat(edge.points[edge.lip+1]-edge.points[edge.lip])
		face = outward * route.dir
		pitch = -.93 if down else .85
	else:
		pitch = -.065
	if face.length()>.01: heading = atan2(-face.x,-face.z)
	_refresh()

func guide(id: String) -> String:
	var route := _route(id)
	if route.is_empty(): return ""
	var goal := Chart.flat(route.goal-feet).normalized()
	var angle := rad_to_deg(_forward().signed_angle_to(goal,Vector3.UP))
	var turn := "Ahead"
	if absf(angle)>16.: turn = ("Left " if angle>0. else "Right ") + str(roundi(absf(angle)))+"°"
	if absf(angle)>158.: turn = "Turn back"
	if clipped: turn = "Forward" if route.dir == clipped else "Reverse"
	if landmark == route.next: return Chart.title(route.next)+"   •   Here"
	return "%s   •   %s   /   %d m total" % [turn, Chart.title(route.next),ceili(route.length)]
