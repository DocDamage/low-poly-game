extends SceneTree
## Plan A4 Godot round trip: load the original and the staged GLB through
## GLTFDocument and compare mesh bounds, surface count and node identity.
## Run: godot --headless --path . --script tools/asset_pipeline/roundtrip.gd -- <original.glb> <staged.glb>
## Prints ROUNDTRIP_PASS / ROUNDTRIP_FAIL; never writes or promotes anything.

const TOLERANCE := 0.02

func load_scene(path: String) -> Node:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(path, state) != OK:
		return null
	return doc.generate_scene(state)

func summary(node: Node) -> Dictionary:
	var info := {"surfaces": 0, "meshes": [], "aabb": AABB(), "first": true}
	_walk(node, Transform3D.IDENTITY, info)
	return info

func _walk(node: Node, xf: Transform3D, info: Dictionary) -> void:
	var here: Transform3D = xf * (node as Node3D).transform if node is Node3D else xf
	if node is MeshInstance3D and node.mesh:
		info["surfaces"] += node.mesh.get_surface_count()
		info["meshes"].append(String(node.name))
		var box: AABB = here * node.mesh.get_aabb()
		info["aabb"] = box if info["first"] else info["aabb"].merge(box)
		info["first"] = false
	for child in node.get_children():
		_walk(child, here, info)

func close(a: Vector3, b: Vector3) -> bool:
	return (a - b).abs().x <= TOLERANCE and (a - b).abs().y <= TOLERANCE and (a - b).abs().z <= TOLERANCE

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("usage: -- <original.glb> <staged.glb>")
		quit(2)
		return
	var a := load_scene(args[0])
	var b := load_scene(args[1])
	if a == null or b == null:
		print("ROUNDTRIP_FAIL could not import")
		quit(1)
		return
	var sa := summary(a)
	var sb := summary(b)
	var checks := {
		"surface count": sa["surfaces"] == sb["surfaces"],
		"mesh nodes": sa["meshes"] == sb["meshes"],
		"bounds position": close(sa["aabb"].position, sb["aabb"].position),
		"bounds size": close(sa["aabb"].size, sb["aabb"].size),
	}
	var ok := true
	for k in checks:
		print("PASS " if checks[k] else "FAIL ", k)
		ok = ok and checks[k]
	print("  original ", sa["meshes"], " ", sa["surfaces"], " surfaces ", sa["aabb"])
	print("  staged   ", sb["meshes"], " ", sb["surfaces"], " surfaces ", sb["aabb"])
	a.free()
	b.free()
	print("ROUNDTRIP_PASS" if ok else "ROUNDTRIP_FAIL")
	quit(0 if ok else 1)
