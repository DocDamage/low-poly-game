extends RefCounted
## Stream fixed Blender exhibits as the visitor approaches.
const BLACK := "152034"
# The player comes back to these same props with a new action.
const PLAQUES := {"film":"Ruth’s camera", "clock":"Mill River clock", "pet":"Pocket pigeon"}
const Art=preload("res://scripts/story/location_art.gd")
var host: Node3D
var items := {}
var last := Vector3.INF
var finished := false

func attach(parent: Node3D) -> void:
	for item in items.values():
		if is_instance_valid(item): item.queue_free()
	items.clear()
	host = parent
	last = Vector3.INF

func update(pos: Vector3, room: String, goals: Dictionary, points: Dictionary, stops: Dictionary, _count: int, finale: bool) -> void:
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
			Art.place(n,"Showmural" if finished else "Muralframe")
			if finished:continue
		else:
			Art.place(n,"Showdive" if row[1]=="D" else "Showplinth")
			Art.place(n,"Show"+row[2])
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
