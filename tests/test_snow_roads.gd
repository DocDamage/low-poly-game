extends SceneTree
## Asset-independent check for the contact data read by season.gdshader.

var tracks := preload("res://scripts/world/snow_tracks.gd").new()
var material := ShaderMaterial.new()
var failed := 0


func check(ok: bool, label: String) -> void:
	if not ok:
		printerr("FAIL ", label)
		failed += 1


func stamp(x: float, z: float) -> Color:
	var pixel := (Vector2(x, z) - tracks.center) * tracks.PIXELS + Vector2.ONE * tracks.SIZE * 0.5
	return tracks.mask.get_pixelv(Vector2i(pixel.floor()))


func _initialize() -> void:
	material.shader = preload("res://scripts/world/season.gdshader")
	var uniforms := material.shader.get_shader_uniform_list()
	for param in ["track_time", "tracks", "track_region", "depth_factor", "foliage"]:
		check(uniforms.any(func(item): return item.name == param), "season shader accepts " + param)
	var camera := {"mode": "Drive", "current": Vector3.ZERO, "heading": 0.0, "shift": {}}
	var bus := Node3D.new()
	bus.rotation.y = -PI * 0.5
	bus.position = Vector3(8, 4.25, 0)
	var traffic := [{"node": bus, "length": 8.5}]
	tracks.update(0.1, Vector3.ZERO, camera, traffic, material)
	tracks.update(0.1, Vector3.ZERO, camera, traffic, material)
	check(not tracks.texture, "stationary vehicles leave no marks")

	camera.current.z = -2
	bus.position.x += 2
	tracks.update(0.1, Vector3.ZERO, camera, traffic, material)
	check(material.get_shader_parameter("tracks") == tracks.texture, "road shader uses the mask")
	for i in range(1, 20):
		var z := -i * 0.1
		check(stamp(-0.76, z).a > 0 and stamp(0.76, z).a > 0, "both player tyres interpolate")
		check(stamp(0, z).a == 0, "snow remains between tyres")
	check(stamp(9, -0.95).b == 4.25 and stamp(9, 0.95).b == 4.25, "bus tracks carry deck height")

	bus.hide()
	bus.position.x += 2
	camera.current.z = -14
	tracks.update(0.1, Vector3(19, 0, 0), camera, traffic, material)
	check(stamp(11, 0.95).a == 0 and stamp(0.76, -8).a == 0, "no hidden cars or teleport streaks")
	var old := stamp(0.76, -1)
	check(old.a > 0 and tracks.center.x > 0, "moving the camera keeps marks anchored")
	camera.mode = "Walk"
	tracks.update(tracks.LIFETIME + 1, Vector3.ZERO, camera, traffic, material)
	var now: float = material.get_shader_parameter("track_time")
	check(old.r * 64.0 + old.g < now, "the shader clock passes the fill-in time")
	tracks.update(0.1, Vector3(500, 0, 0), camera, traffic, material)
	check(not tracks.mask.get_used_rect().has_area(), "distant views do not repeat old marks")
	tracks.clear(material)
	check(not tracks.mask and not material.get_shader_parameter("tracks"), "thaw releases the mask")
	bus.free()
	print("Snowy road failures ", failed)
	quit(failed)
