extends RefCounted
## Guarded Voxel Tools edit service (plan A6). Optional extension: no static voxel
## types. scoop() reports that an edit was ACCEPTED, not how much rock was removed;
## it must never trigger payment or tonnes until a verified volume measure exists.

const MIN_RADIUS := 0.25
const MAX_RADIUS := 2.0
const COOLDOWN_MS := 250

var terrain: Node3D
var allowed: AABB
var forbidden: Array[AABB] = []
var tool: Object
var last_ms := -10000
var tracker: Object

static func available() -> bool:
	return ClassDB.class_exists("VoxelBuffer") and ClassDB.class_exists("VoxelTool")

func setup(node: Node3D, bounds: AABB, protected_boxes: Array[AABB]) -> bool:
	if not is_instance_valid(node) or not node.has_method("get_voxel_tool") or not available():
		return false
	if bounds.size.x <= 0.0 or bounds.size.y <= 0.0 or bounds.size.z <= 0.0:
		return false
	terrain = node
	allowed = bounds
	forbidden = protected_boxes
	tool = terrain.call("get_voxel_tool")
	if not is_instance_valid(tool):
		terrain = null
		return false
	tool.set("channel", ClassDB.class_get_integer_constant("VoxelBuffer", "CHANNEL_SDF"))
	tool.set("mode", ClassDB.class_get_integer_constant("VoxelTool", "MODE_REMOVE"))
	return true

## Pure bounds check, usable without the extension (voxel-local coordinates).
func permits(local: Vector3, radius: float) -> bool:
	if radius < MIN_RADIUS or radius > MAX_RADIUS:
		return false
	var reach := Vector3.ONE * (radius + 1.0)
	var box := AABB(local - reach, reach * 2.0)
	if not allowed.encloses(box):
		return false
	for protected_box in forbidden:
		if protected_box.intersects(box):
			return false
	return true

func scoop(world_point: Vector3, radius: float) -> bool:
	if not is_instance_valid(tool) or not is_instance_valid(terrain) or tracker != null:
		return false
	if Time.get_ticks_msec() - last_ms < COOLDOWN_MS:
		return false
	var local := terrain.to_local(world_point)
	if not permits(local, radius):
		return false
	var reach := Vector3.ONE * (radius + 1.0)
	if not tool.call("is_area_editable", AABB(local - reach, reach * 2.0)):
		return false
	tool.call("do_sphere", local, radius)
	last_ms = Time.get_ticks_msec()
	return true

func begin_save() -> bool:
	if not is_instance_valid(terrain) or tracker != null or not terrain.has_method("save_modified_blocks"):
		return false
	tracker = terrain.call("save_modified_blocks")
	return is_instance_valid(tracker)

## -1 failure; 0 pending; 1 complete. Commit linked gameplay metadata only on 1.
func poll_save() -> int:
	if not is_instance_valid(tracker):
		tracker = null
		return -1
	if tracker.call("is_aborted"):
		tracker = null
		return -1
	if not tracker.call("is_complete"):
		return 0
	tracker = null
	return 1
