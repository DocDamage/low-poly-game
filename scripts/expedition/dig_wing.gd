extends Node3D
## Pump Room diggings: a bounded block of real voxel rock south of the cave's
## Pump Room (data/advanced/voxel_wing.json). The player walks in it as a
## CharacterBody3D on the voxel collision and digs it away with the lamp
## pick. The authored cave is never edited; this is a separate volume
## reached through the gate on the Pump Room wall.
##
## Voxel Tools is an optional GDExtension: available() is false without it and
## the gate stays sealed. Nothing here is a fake dig; digs report "accepted",
## never tonnes or pay (see scripts/world/advanced/voxel_edit.gd).

const VoxelEdit = preload("res://scripts/world/advanced/voxel_edit.gd")
const Stone = preload("res://scripts/expedition/cave_mesh.gd")
const CONFIG := "res://data/advanced/voxel_wing.json"
const STORE := "user://avalon/pump_room_wing.sqlite"
const LAYER := 1 << 5          # wing collision only; the city and cave never use it
const START := Vector3(0.0, 0.0, 6.0)   # chamber centre offset from the gate, voxel-local
const GRAVITY := 16.0

var cfg := {}
var box := AABB()
var terrain: Node3D
var edit := VoxelEdit.new()
var body: CharacterBody3D
var camera: Camera3D
var heading := PI
var pitch := 0.0
var exited := false
var hint := ""
var swings := 0
var ready_frames := 0
var store := STORE
var entry := Vector3.ZERO     # voxel-local point the player arrives at and leaves from
var resume_at := Vector3.INF  # saved position inside the wing, used once the rock has loaded
var pick_radius := 1.2        # from voxel_wing.json "pick"
var pick_reach := 3.6


static func available() -> bool:
	return VoxelEdit.available() and ClassDB.class_exists("VoxelTerrain") \
		and ClassDB.class_exists("VoxelGeneratorFlat") and ClassDB.class_exists("VoxelStreamSQLite") \
		and ClassDB.class_exists("VoxelMesherTransvoxel")


static func config() -> Dictionary:
	var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(CONFIG))
	return d if d is Dictionary else {}


static func v3(a: Array) -> Vector3:
	return Vector3(a[0], a[1], a[2])


## Builds the wing as a child of the cave node (cave chart coordinates).
## `path` lets tests use their own store.
func setup(path := STORE) -> bool:
	cfg = config()
	if cfg.is_empty() or not available():
		return false
	store = path
	pick_radius = clampf(float(cfg.get("pick", {}).get("radius", pick_radius)), VoxelEdit.MIN_RADIUS, VoxelEdit.MAX_RADIUS)
	pick_reach = float(cfg.get("pick", {}).get("reach", pick_reach))
	box = AABB(v3(cfg.bounds.min), v3(cfg.bounds.size))
	position += box.position
	var gate := v3(cfg.gate) - box.position
	entry = Vector3(gate.x, gate.y - 1.6, 0.0) + START
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(store).get_base_dir())
	terrain = ClassDB.instantiate("VoxelTerrain")
	var gen: Object = ClassDB.instantiate("VoxelGeneratorFlat")
	gen.set("channel", ClassDB.class_get_integer_constant("VoxelBuffer", "CHANNEL_SDF"))
	gen.set("height", box.size.y)          # solid rock up to the wing ceiling
	terrain.set("generator", gen)
	terrain.set("mesher", ClassDB.instantiate("VoxelMesherTransvoxel"))
	var stream: Object = ClassDB.instantiate("VoxelStreamSQLite")
	stream.set("database_path", ProjectSettings.globalize_path(store))
	terrain.set("stream", stream)
	terrain.set("bounds", AABB(Vector3.ZERO, box.size))
	terrain.set("max_view_distance", 64)
	terrain.set("generate_collisions", true)
	terrain.set("collision_layer", LAYER)
	terrain.set("collision_mask", 0)
	terrain.set("material_override", _rock())
	add_child(terrain)
	var viewer: Node3D = ClassDB.instantiate("VoxelViewer")
	viewer.set("view_distance", 64)
	terrain.add_child(viewer)
	viewer.position = box.size * 0.5
	var forbidden: Array[AABB] = []
	if not edit.setup(terrain, AABB(Vector3.ZERO, box.size), forbidden):
		return false
	body = CharacterBody3D.new()
	body.collision_layer = 0
	body.collision_mask = LAYER
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	capsule.height = 1.7
	shape.shape = capsule
	shape.position.y = 0.85
	body.add_child(shape)
	body.position = entry + Vector3.DOWN * 1.4
	add_child(body)
	camera = Camera3D.new()
	camera.near = 0.05
	camera.far = 80.0
	camera.fov = 77.0
	var air := Environment.new()
	air.background_mode = Environment.BG_COLOR
	air.background_color = Color("0b0f15")
	air.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	air.ambient_light_color = Color("3a4252")
	air.ambient_light_energy = 0.55
	camera.environment = air
	body.add_child(camera)
	camera.position.y = 1.62
	var lamp := SpotLight3D.new()
	lamp.spot_range = 28.0
	lamp.spot_angle = 52.0
	lamp.spot_angle_attenuation = 1.8
	lamp.spot_attenuation = 0.8
	lamp.light_energy = 3.2
	lamp.light_color = Color("ffe9c4")
	camera.add_child(lamp)
	body.set_physics_process(false)
	return true


## Banded quarry rock. (VoxelLodTerrain stops loading blocks once given a material,
## which is why the wing uses the plain VoxelTerrain.)
func _rock() -> Material:
	var shader := Shader.new()
	shader.code = """
shader_type spatial;
render_mode cull_back;
varying vec3 world;
float hash(vec3 p) { return fract(sin(dot(floor(p), vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	// faceted like the authored cave: flat normals from screen derivatives
	NORMAL = -normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	float y = world.y + 1.6 * sin(world.x * .21) + .9 * sin(world.z * .17);
	float layer = fract(y * .55);
	vec3 shale = vec3(.24, .22, .21);
	vec3 ochre = vec3(.55, .40, .24);
	vec3 iron = vec3(.47, .25, .16);
	vec3 c = layer < .45 ? shale : (layer < .8 ? ochre : iron);
	c *= .82 + .3 * hash(world * 1.7);
	float vein = smoothstep(.93, .97, hash(world * .6 + vec3(3.1)));
	ALBEDO = mix(c, vec3(.86, .80, .64), vein * .7);
	ROUGHNESS = .92;
}
"""
	var m := ShaderMaterial.new()
	m.shader = shader
	return m


## Opens the first chamber once the rock around the entry is loaded. Carving
## an already open chamber changes nothing, so it is safe on every visit.
func _open_chamber() -> bool:
	var area := AABB(entry - Vector3.ONE * 5.0, Vector3.ONE * 10.0)
	if not edit.tool.call("is_area_editable", area):
		return false
	edit.tool.call("do_sphere", entry, 3.2)
	edit.tool.call("do_sphere", entry + Vector3(0, -0.8, -2.6), 2.4)
	edit.tool.call("do_sphere", entry + Vector3(0, -0.8, 2.4), 2.4)
	return true


func loaded() -> bool:
	return ready_frames > 0


## One frame of walking, looking and digging; inputs come from expedition.gd.
func step(dt: float, axis: Vector2, jump: bool, sprint: bool, use: bool, look: Vector2) -> void:
	if exited or not is_instance_valid(body):
		return
	if not loaded():
		hint = "Pump Room diggings   •   lamps warming up"
		if _open_chamber():
			ready_frames = 1
			body.position = resume_at if resume_at != Vector3.INF else entry + Vector3.DOWN * 1.4
		return
	ready_frames += 1
	heading = wrapf(heading - look.x, -PI, PI)
	pitch = clampf(pitch - look.y, -1.45, 1.45)
	body.rotation = Vector3(0, heading, 0)
	camera.rotation = Vector3(pitch, 0, 0)
	var basis := Basis(Vector3.UP, heading)
	var move := basis * Vector3(axis.x, 0, axis.y) * (6.0 if sprint else 3.6)
	body.velocity.x = move.x
	body.velocity.z = move.z
	body.velocity.y -= GRAVITY * dt
	if jump and body.is_on_floor():
		body.velocity.y = 4.6
	body.move_and_slide()
	var near_gate := body.position.distance_to(entry + Vector3.DOWN * 1.4) < 2.6
	if use:
		if near_gate:
			exited = true
			return
		dig()
	hint = ("Pump Room diggings   •   E / D-pad right to climb back to the Pump Room" if near_gate
		else "Pump Room diggings   •   E / D-pad right to swing the pick   •   %d swings" % swings)


## Swings the pick at the rock the lamp is pointing at. True if rock was removed.
func dig() -> bool:
	var from := camera.global_position
	var to := from - camera.global_transform.basis.z * pick_reach
	var query := PhysicsRayQueryParameters3D.create(from, to, LAYER)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return false
	if not edit.scoop(hit.position, pick_radius):
		return false
	swings += 1
	return true


func snapshot() -> Dictionary:
	if not is_instance_valid(body):
		return {}
	return {"x": body.position.x, "y": body.position.y, "z": body.position.z, "heading": heading, "pitch": pitch}


func restore(data: Dictionary) -> void:
	if data.is_empty() or not is_instance_valid(body):
		return
	heading = float(data.get("heading", heading))
	pitch = float(data.get("pitch", 0.0))
	var p := Vector3(float(data.get("x", 0)), float(data.get("y", 0)), float(data.get("z", 0)))
	if AABB(Vector3.ZERO, box.size).grow(-1.0).has_point(p):
		resume_at = p


## Writes dug rock to the store. -1 failure, 0 pending, 1 written.
func save_started() -> bool:
	return edit.begin_save()


func save_state() -> int:
	return edit.poll_save()
