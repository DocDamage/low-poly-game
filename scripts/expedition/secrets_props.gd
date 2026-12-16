extends RefCounted
## Temporary street exhibits. One unit box and one drum share a small ink palette.
## Only build within a block, and keep a little hysteresis across its boundary.
const BLACK := "152034"
const JADE := "4ae2c5"
const PINK := "ff5180"
const GOLD := "ffbb49"
const PAPER := "fff2c7"
const BLUE := "415380"
const INKS := [PINK, GOLD, JADE, PAPER, BLUE]
# The player comes back to these same props with a new action.
const PLAQUES := {"film":"Ruth’s camera", "clock":"Mill River clock", "pet":"Pocket pigeon"}
var cube := BoxMesh.new()
var drum := CylinderMesh.new()
var paints := {}
var host: Node3D
var items := {}
var last := Vector3.INF
var finished := false

func _init():
	drum.radial_segments = 12
	drum.rings = 1
	drum.height = 1.
	drum.top_radius = .5
	drum.bottom_radius = .5

func attach(parent: Node3D) -> void:
	for item in items.values():
		if is_instance_valid(item): item.queue_free()
	items.clear()
	host = parent
	last = Vector3.INF

func update(pos: Vector3, room: String, goals: Dictionary, points: Dictionary, stops: Dictionary, count: int, finale: bool) -> void:
	if not is_instance_valid(host) or not pos.is_finite(): return
	if room != "": pos = Vector3.INF
	if last == pos or last.distance_squared_to(pos) < 4.: return
	last = pos
	for key in items.keys():
		if (key != "finale" and not goals.has(key)) or pos.distance_to(points[key]) > 108. or (key == "finale" and finished != finale):
			items[key].queue_free()
			items.erase(key)
	if room != "": return
	finished = finale
	var visible: Array = goals.keys()
	if finished: visible.append("finale")
	for key in visible:
		var row: Array = stops[key]
		if items.has(key) or row[2] == "" or pos.distance_to(points[key]) > 88.: continue
		var n := Node3D.new()
		n.name = "Bside_" + key
		host.add_child(n)
		items[key] = n
		n.position = points[key]
		if row[1] == "D":
			n.position.y -= 1.2
		else:
			n.rotation.y = atan2(-1. if "E" in row[1] else 1., -1. if "S" in row[1] else 1.)
		if key == "finale":
			_mural(n, count)
			if finished: continue
		else:
			_stand(n, row[1] == "D")
			_showpiece(n, row[2])
		var tag := Label3D.new()
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		tag.text = "B  /  " + str(PLAQUES.get(key, row[3]))
		tag.modulate = Color("ff9bba")
		tag.outline_modulate = Color(BLACK)
		tag.outline_size = 10
		tag.font_size = 36
		tag.pixel_size = .009
		tag.visibility_range_end = 36.
		tag.position.y = 2.75 if key != "finale" else 4.1
		n.add_child(tag)

func _form(n: Node3D, mesh: Mesh, p: Vector3, size: Vector3, ink: String) -> MeshInstance3D:
	if not paints.has(ink):
		var paint := StandardMaterial3D.new()
		paint.albedo_color = Color(ink)
		paint.roughness = .75
		if ink in [PINK, JADE, GOLD]:
			paint.emission_enabled = true
			paint.emission = Color(ink)
			paint.emission_energy_multiplier = .6
		paints[ink] = paint
	var piece := MeshInstance3D.new()
	piece.mesh = mesh
	piece.material_override = paints[ink]
	piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(piece)
	piece.position = p
	piece.scale = size
	return piece

func _box(n: Node3D, x: float, y: float, z: float, w: float, h: float, d: float, ink: String) -> MeshInstance3D:
	return _form(n, cube, Vector3(x,y,z), Vector3(w,h,d), ink)

func _disc(n: Node3D, x: float, y: float, z: float, width: float, thick: float, ink: String, face := true):
	var piece := _form(n, drum, Vector3(x,y,z), Vector3(width,thick,width), ink)
	if face: piece.rotation.x = PI / 2.

func _stand(n: Node3D, floating: bool):
	_disc(n, 0, .2, 0, .68, .4, BLUE, false)
	_disc(n, 0, .58, 0, .28, .64, JADE if floating else BLACK, false)
	_box(n, 0, .86, 0, 1.24, .16, .88, BLACK)
	_box(n, 0, .96, 0, 1.24, .055, .88, PINK)
	_box(n, -.45, .7, .45, .16, .39, .04, PINK).rotation.z = -.18

func _showpiece(n: Node3D, shape: String):
	match shape:
		"tv", "bars", "pc", "arcade":
			var y := 1.47 if shape != "arcade" else 1.72
			if shape == "arcade":
				_box(n, 0, 1.25, 0, 1., .55, .73, PINK)
				_box(n, 0, 2.18, .04, 1.08, .16, .74, GOLD)
				_disc(n, -.3, 1.52, .41, .1, .14, BLACK, false)
			if shape == "pc":
				_box(n, 0, 1.03, .34, .88, .07, .3, PAPER)
			_box(n, 0, y, 0, 1.04, .8, .53, PAPER if shape == "pc" else BLUE)
			_box(n, -.08, y, .269, .73, .61, .04, BLACK)
			_disc(n, .4, y + .17, .28, .12, .055, GOLD)
			_disc(n, .4, y - .1, .28, .09, .055, PINK)
			if shape == "bars":
				for i in 5: _box(n, -.32 + i*.12, y, .3, .118, .47, .025, INKS[i])
			elif shape == "tv":
				for i in 4: _box(n, -.08, y + .16 - i*.1, .299, .62 - i*.05, .035, .02, PAPER)
				for side in [-1, 1]: _box(n, .12*side, 2.03, 0, .025, .47, .03, BLACK).rotation.z = -.63*side
			else:
				for i in 3: _box(n, -.23 + i*.15, y + i*.1 - .1, .3, .12, .11, .03, JADE)
		"deck", "pie", "bell":
			if shape == "deck":
				_box(n, 0, 1.1, 0, 1.18, .22, .83, BLUE)
				_disc(n, -.16, 1.23, 0, .72, .05, BLACK, false)
				_disc(n, -.16, 1.26, 0, .25, .03, GOLD, false)
				_box(n, .26, 1.29, .03, .04, .05, .5, PAPER).rotation.y = -.4
				_box(n, .45, 1.23, .24, .12, .04, .12, PINK)
			elif shape == "pie":
				_box(n, 0, 1.06, 0, 1.07, .14, .97, PAPER)
				_box(n, 0, 1.52, -.47, 1.07, .9, .055, GOLD).rotation.x = -.14
				_disc(n, 0, 1.16, 0, .88, .095, GOLD, false)
				_disc(n, 0, 1.21, 0, .77, .044, PAPER, false)
				for i in 6: _disc(n, sin(i)*.27, 1.24, cos(i)*.27, .12, .035, BLUE, false)
			else:
				_disc(n, 0, 1.08, 0, .87, .15, BLACK, false)
				for i in 4: _disc(n, 0, 1.22 + .1*i, 0, .75 - .13*i, .1, GOLD, false)
				_disc(n, 0, 1.64, 0, .23, .13, PINK, false)
		"camera", "tape", "print":
			_box(n, 0, 1.35, 0, 1.06, .69, .22, PAPER if shape == "print" else BLACK)
			if shape == "camera":
				_box(n, 0, 1.57, .13, 1.05, .17, .13, PAPER)
				_box(n, -.31, 1.73, 0, .17, .1, .13, PINK)
				_disc(n, 0, 1.37, .22, .56, .3, BLUE)
				_disc(n, 0, 1.37, .39, .38, .07, JADE)
			elif shape == "tape":
				for x in [-.3, .3]:
					_disc(n, x, 1.3, .12, .26, .04, PAPER)
					_disc(n, x, 1.3, .15, .1, .04, BLUE)
				_box(n, 0, 1.58, .12, .93, .09, .04, GOLD)
			else:
				_box(n, 0, 1.4, .13, .94, .49, .05, BLUE)
				_disc(n, .21, 1.45, .16, .32, .04, GOLD)
				_box(n, -.18, 1.3, .19, .65, .27, .05, JADE).rotation.z = .28
		"pet", "clock":
			_disc(n, 0, 1.49, 0, 1., .23, JADE if shape == "pet" else GOLD)
			if shape == "pet":
				_box(n, 0, 1.5, .14, .7, .47, .05, BLACK)
				_box(n, 0, 1.45, .18, .38, .16, .04, PAPER)
				_box(n, .12, 1.58, .18, .14, .13, .04, PAPER)
				_box(n, .23, 1.55, .18, .08, .055, .04, PINK)
			else:
				_disc(n, 0, 1.49, .125, .84, .055, PAPER)
				_box(n, -.09, 1.56, .16, .26, .05, .05, BLACK).rotation.z = -.6
				_disc(n, 0, 1.49, .19, .095, .06, PINK)
		"mic":
			_disc(n, 0, 1.34, 0, .1, .71, BLACK, false)
			_disc(n, 0, 1.79, 0, .32, .36, GOLD, false)
			for i in 3: _disc(n, 0, 1.7 + .085*i, 0, .33, .03, BLACK, false)
		"paint":
			for i in 3:
				var x := (i - 1)*.32
				_disc(n, x, 1.29, 0, .28, .59, INKS[i], false)
				_disc(n, x, 1.61, 0, .24, .06, PAPER, false)
				_disc(n, x, 1.7, 0, .095, .12, BLACK, false)
		"coat":
			_box(n, 0, 1.48, 0, .58, .96, .26, BLUE)
			for side in [-1, 1]: _box(n, .41*side, 1.64, 0, .2, .66, .21, GOLD).rotation.z = side*.28
			for i in 3: _box(n, 0, 1.17 + .19*i, .13, .59, .055, .05, PAPER)

func _mural(n: Node3D, count: int):
	_box(n, 0, 1.8, 0, 6.4, 3.6, .32, BLACK)
	if not finished:
		_box(n, 0, 1.82, .18, 6.2, 3.37, .05, BLUE)
		for i in 5: _box(n, -2.4 + 1.2*i, 1.8, .23, .07, 3.37, .07, PINK)
		return
	_disc(n, 0, 2.2, .2, 2.25, .06, GOLD)
	for i in mini(count, 25):
		var height := .56 + .18*((i*7)%6)
		_box(n, -2.88 + .24*i, height*.5 + .18, .28, .215, height, .08, INKS[i%5])
	# Two friends frame a runner in the late afternoon sun.
	for i in 3:
		var x := -1.85 + 1.85*i
		var y := 2.34 if i == 1 else 1.68
		_disc(n, x, y + .4, .36, .36, .1, BLACK)
		_box(n, x, y - .1, .36, .48, .72, .1, BLACK)
		for side in [-1, 1]:
			_box(n, x + .4*side, y + .16, .36, .17, .7, .1, BLACK).rotation.z = -side*.84
			_box(n, x + .2*side, y - .76, .36, .2, .74, .1, BLACK).rotation.z = side*(.81 if i == 1 else .23)
