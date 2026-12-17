extends Node3D
## Runs one mission at a time. A step completes when the matching event arrives.

const JOBS: Dictionary = preload("res://book.gd").JOBS
var world: Node3D
var now := {}
var step := 0
var mark := Vector3.INF
var post := MeshInstance3D.new()


func _ready() -> void:
	world.sys.uses.kinds.jobs = func(_q): return ["Read the job board", open]
	world.sys.uses.kinds.radio = func(_q): return ["Answer the radio", open]
	world.sys.uses.happened.connect(heard)
	var c := CylinderMesh.new()
	c.top_radius = .5
	c.bottom_radius = .5
	c.height = 60
	post.mesh = c
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(1, .78, .3, .28)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.no_depth_test = true
	post.material_override = m
	post.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	post.visible = false
	add_child(post)


func open() -> void:
	var rows := []
	for j in JOBS[world.site]:
		var done: bool = world.site + j[0] in world.ledger.d.done
		rows.append(["%s    %s    $%d%s" % [j[1], j[3], j[2], "    done" if done else ""], [["Again" if done else "Take it", begin.bind(j[0])]]])
	world.hud.panel("Jobs", rows)


func begin(id: String) -> void:
	for j in JOBS[world.site]:
		if j[0] == id:
			now = {"id": id, "title": j[1], "pay": j[2], "steps": j[4]}
	step = 0
	world.hud.close()
	world.synth.play("chime", -14)
	if id == "outage" or id == "leak":
		world.sys.events.start(id)
	_point()


func where(w: Variant) -> Vector3:
	if w is Array:
		return world.v3(w)
	match w:
		"truck": return world.sys.fleet.role("drive").filter(func(e): return e.asset == "haul_truck_240t")[0].node.global_position
		"digger": return world.sys.fleet.role("excavator")[0].node.global_position
		"tram": return world.sys.trains.tram.post()
		"climb": return world.v3(world.lay.climbs[-1 if world.site == "dam" else 0].at)
		"lift": return Vector3(world.lay.lifts[0].at[0], 180, -world.lay.lifts[0].at[1])
		"hikers": return world.sys.events.HIKERS
		"leak": return world.sys.events.spot
		"intake": return Vector3(-141, 150, 23)
	for q in world.lay.uses:
		if q.use == w:
			return world.v3(q.at)
	return Vector3.INF


func _point() -> void:
	mark = where(now.steps[step][3]) if now else Vector3.INF


func heard(n: String, q: Dictionary) -> void:
	if now.is_empty():
		return
	var s: Array = now.steps[step]
	if n != s[1]:
		return
	for k in s[2]:
		if q.get(k) != s[2][k]:
			return
	step += 1
	world.synth.play("coin", -12)
	if step >= now.steps.size():
		world.ledger.finish(world.site + now.id, now.pay, now.title)
		world.hud.warn("Done: %s    +$%d" % [now.title, now.pay], 6)
		world.synth.play("fanfare", -12)
		now = {}
	_point()


func _process(_dt: float) -> void:
	var t := ""
	if now:
		t = "%s\n%d/%d  %s" % [now.title, step + 1, now.steps.size(), now.steps[step][0]]
		if mark != Vector3.INF:
			t += "    %.0f m" % mark.distance_to(world.player.focus())
	elif world.sys.races.now:
		t = world.sys.races.text()
	world.hud.task.text = t
	post.visible = mark != Vector3.INF and not now.is_empty() and not world.photo and mark.distance_to(world.player.focus()) > 6.0
	if post.visible:
		post.position = mark + Vector3.UP * 30
