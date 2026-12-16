extends RefCounted
const One=preload("res://scripts/meridian/chapter_one.gd")
const Two=preload("res://scripts/meridian/chapter_two.gd")
const Three=preload("res://scripts/meridian/chapter_three.gd")

static func row(id: String, route: String = "independent") -> Array:
	var scene:=One.row(id)
	if not scene.is_empty():return scene
	scene=Two.row(id,route)
	if not scene.is_empty():return scene
	return Three.row(id,route)
