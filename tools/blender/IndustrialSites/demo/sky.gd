extends Node3D
## Sun, sky, weather, and the lamps nearest the camera. Time runs one game minute a second.

var world: Node3D
var sun := DirectionalLight3D.new()
var env := Environment.new()
var mat := ProceduralSkyMaterial.new()
var hour := 10.5
var rate := 1.0 / 60.0
var dust := 0.0                                             # 0 clear, 1 storm
var power := 1.0                                            # lamps dim in an outage
var dark := 0.0
var lamps := []
var floods := []
const FLOODS := {                                           # at, target, reach, half angle
	"dam": [[Vector3(-120, 16, 250), Vector3(-70, 100, 40), 330.0, 34.0], [Vector3(125, 16, 250), Vector3(110, 100, 40), 330.0, 34.0], [Vector3(60, 10, 265), Vector3(60, 90, 50), 330.0, 30.0], [Vector3(170, 40, 400), Vector3(165, 15, 320), 160.0, 48.0]],
	"quarry": [[Vector3(-60, 10, -20), Vector3(120, -140, -60), 420.0, 40.0], [Vector3(330, 10, -40), Vector3(120, -140, -40), 420.0, 40.0], [Vector3(-160, 40, 380), Vector3(-160, 0, 450), 170.0, 50.0], [Vector3(230, 42, 470), Vector3(200, 0, 540), 170.0, 50.0]]}
var tick := 0


func _ready() -> void:
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 260.0
	sun.light_angular_distance = .6
	sun.shadow_bias = .06
	add_child(sun)
	var s := Sky.new()
	s.sky_material = mat
	env.sky = s
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 2.2
	env.ssao_enabled = true
	env.ssao_intensity = 1.4
	env.glow_enabled = true
	env.glow_intensity = .45
	env.glow_hdr_threshold = 1.1
	env.fog_enabled = true
	env.fog_sky_affect = .12
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	for q in FLOODS[world.site]:
		var l := SpotLight3D.new()
		l.light_color = Color("ffe2b4")
		l.spot_range = q[2]
		l.spot_angle = q[3]
		l.spot_attenuation = .6
		l.light_energy = 14.0
		l.position = q[0]
		add_child(l)
		l.look_at_from_position(q[0], q[1])
		floods.append(l)
	for i in 22:
		var l := OmniLight3D.new()
		l.light_color = Color("ffdca8")
		l.omni_range = 13.0
		l.omni_attenuation = 1.2
		l.shadow_enabled = i < 3
		l.visible = false
		add_child(l)
		lamps.append(l)
	paint()


func _process(dt: float) -> void:
	hour = fposmod(hour + dt * rate, 24.0)
	var eye: Vector3 = world.cam.global_position
	dark = move_toward(dark, 1.0 if world.underground(eye) else 0.0, dt * 2.0)
	tick += 1
	if tick % 12 == 0:
		_lamps(eye)
	paint()


func day() -> float:
	return clampf(sin((hour - 6.0) / 12.0 * PI) * 2.2 + .12, 0.0, 1.0)


func paint() -> void:
	var d := day()
	var low := 1.0 - clampf(sin((hour - 6.0) / 12.0 * PI) * 1.6, 0.0, 1.0)
	sun.rotation = Vector3(-lerpf(.18, 1.02, 1.0 - low), deg_to_rad(38.0 + (hour - 12.0) * 9.0), 0)
	sun.light_energy = (1.55 * d + .22 * (1.0 - d)) * (1.0 - dust * .65)
	sun.light_color = Color("fff3dc").lerp(Color("ffb070"), low * d).lerp(Color("8fa8ff"), 1.0 - d)
	var top := Color("3f86c8").lerp(Color("0b1430"), 1.0 - d)
	var rim := Color("cfe3ee").lerp(Color("ffcf9a"), low * d * .8).lerp(Color("1d2a4c"), 1.0 - d)
	var sand := Color("c79a63")
	mat.sky_top_color = top.lerp(sand, dust * .85)
	mat.sky_horizon_color = rim.lerp(sand, dust)
	mat.ground_horizon_color = mat.sky_horizon_color
	mat.ground_bottom_color = Color("4b5a52") * (d * .8 + .1)
	for l in floods:
		l.visible = d < .35 and power > .5 and dark < .5
	for k in ["glass", "glow"]:                             # lit windows after dark
		var m = world.lib.mats.get(k)
		if m is StandardMaterial3D:
			m.emission_enabled = d < .5
			m.emission = Color("ffc56e")
			m.emission_energy_multiplier = (1.0 - d) * .55 * power
	var out := Color("b9cbe0").lerp(Color("31406a"), 1.0 - d)
	env.ambient_light_color = out.lerp(Color("8c8577"), dark)
	env.ambient_light_energy = lerpf(.45 * d + .45, .30 * power + .05, dark)
	env.fog_light_color = mat.sky_horizon_color
	env.fog_density = lerpf(.00016, .022, dust) * (1.0 - dark)
	var wet: bool = world.player != null and world.player.sunk > .05 and not world.photo
	if wet:
		env.fog_light_color = Color("1b6f7c").darkened(clampf(world.player.sunk / 90.0, 0, .75))
		env.fog_density = .045
		env.ambient_light_color = Color("7fd0d8")
		env.ambient_light_energy = lerpf(.6, .22, clampf(world.player.sunk / 60.0, 0, 1))


func _lamps(eye: Vector3) -> void:
	var list := []
	for q in world.lay.lights:
		var d := eye.distance_squared_to(Vector3(q[0], q[2], -q[1])) / (4.0 if q[3] else 1.0)
		if d < 3600.0:
			list.append([d, q])
	list.sort_custom(func(a, b): return a[0] < b[0])
	for i in lamps.size():
		var l: OmniLight3D = lamps[i]
		l.visible = i < list.size()
		if l.visible:
			var q: Array = list[i][1]
			l.position = Vector3(q[0], q[2], -q[1])
			l.omni_range = 34.0 if q[3] else 13.0
			l.light_energy = (2.2 if q[3] else 1.5) * power * lerpf(.75, 1.2, maxf(dark, 1.0 - day()))
