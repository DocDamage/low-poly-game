extends SceneTree
## Plan A2-A7 foundation modules on the stock build (no optional extensions).
## Run: godot --headless --path . --script tests/advanced/test_advanced_foundation.gd
const Zone = preload("res://scripts/world/advanced/physics_zone.gd")
const Bridge = preload("res://scripts/world/advanced/terrain_bridge.gd")
const Voxel = preload("res://scripts/world/advanced/voxel_edit.gd")
const Fx = preload("res://scripts/world/advanced/fx_router.gd")
const Pbr = preload("res://scripts/world/advanced/material_pbr.gd")
const Flags = preload("res://scripts/world/advanced/flags.gd")

var failures := 0

func check(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
	print("PASS " if ok else "FAIL ", label)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	# Layers: gameplay bits never overlap the editor pick layer.
	var pick := 1 << (int(load("res://scripts/world/placed_object.gd").PICK_LAYER) - 1)
	check((Zone.WORLD | Zone.DYNAMIC) & pick == 0, "physics layers avoid editor pick layer")

	# Flags default off and never persist from tests.
	var all_off := true
	for key in Flags.ALL:
		all_off = all_off and not Flags.enabled(key)
	check(all_off, "advanced flags default false")

	# Terrain sampling from the real TerrainMap (cell-centre interpolation).
	var terrain := TerrainMap.new(1000.0)
	for z in TerrainMap.N:
		for x in TerrainMap.N:
			terrain.data[z * TerrainMap.N + x] = x * 0.25 - z * 0.5
	terrain.flat = false
	var bridge := Bridge.new()
	var img: Image = bridge.sample_region(terrain.height_at, Vector2(-64, 32), 8, 4.0)
	var probe := Vector2(-64, 32) + Vector2(3, 5) * 4.0
	check(img != null and absf(img.get_pixel(3, 5).r - terrain.height_at(probe)) < 0.001, "terrain sample matches TerrainMap")
	check(img != null and img.get_pixel(7, 0).r != img.get_pixel(0, 7).r, "terrain sample keeps x/z orientation")
	check(bridge.sample_region(terrain.height_at, Vector2.ZERO, 0, 1.0) == null, "terrain bad region rejected")
	check(not bridge.import_region(Node3D.new(), terrain.height_at, Vector2.ZERO, 8, 1.0), "terrain import fails closed without Terrain3D")

	# Voxel guard: absent extension fails, bounds math still enforced.
	var vox := Voxel.new()
	var empty: Array[AABB] = []
	check(not vox.setup(null, AABB(), empty), "voxel setup fails without node")
	check(not Voxel.available() or ClassDB.class_exists("VoxelTool"), "voxel availability is a ClassDB check")
	vox.allowed = AABB(Vector3.ZERO, Vector3(32, 16, 32))
	vox.forbidden = [AABB(Vector3(20, 0, 20), Vector3(4, 4, 4))]
	check(vox.permits(Vector3(8, 8, 8), 1.0), "voxel dig inside pit permitted")
	check(not vox.permits(Vector3(0.5, 8, 8), 1.0), "voxel dig at pit edge refused")
	check(not vox.permits(Vector3(21, 2, 21), 1.0), "voxel dig in protected box refused")
	check(not vox.permits(Vector3(8, 8, 8), 3.0), "voxel oversized radius refused")
	check(not vox.scoop(Vector3(8, 8, 8), 1.0), "voxel scoop refused without tool")
	check(vox.poll_save() == -1, "voxel poll without tracker fails")

	# FX router: no extension or effect => caller's native path runs.
	var fx := Fx.new()
	root.add_child(fx)
	check(not fx.register("collapse_dust", "res://missing.efkefc"), "fx register refuses missing effect")
	check(not fx.emit_at("collapse_dust", Vector3.ZERO), "fx absent defers to native")

	# collapse.gd keeps its native dust when the router has nothing.
	var collapse = preload("res://scripts/world/collapse.gd").new()
	root.add_child(collapse)
	collapse.advanced_fx = fx
	var before: int = collapse.get_child_count()
	collapse.puff(Vector3(1, 2, 3), 1.0)
	check(collapse.dust_budget == 17 and collapse.get_child_count() > before, "collapse puff native fallback intact")

	# PBR factory: opaque ORM channels and shared instances.
	var tex := ImageTexture.create_from_image(Image.create_empty(2, 2, false, Image.FORMAT_RGB8))
	var m := Pbr.build(tex, tex, tex, 2.0)
	check(m.ao_enabled and m.ao_texture_channel == BaseMaterial3D.TEXTURE_CHANNEL_RED and m.metallic_texture_channel == BaseMaterial3D.TEXTURE_CHANNEL_BLUE, "pbr orm channels")
	check(m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED and m.uv1_scale == Vector3(2, 2, 1), "pbr opaque and tiled")
	check(Pbr.shared("rust_steel", tex, tex, tex, 1.0) == Pbr.shared("rust_steel", tex, null, null, 1.0), "pbr shared per id")
	Pbr.clear_shared()

	# Physics zone: real floor, falling, settling, cap and cleanup.
	var zone := Zone.new()
	root.add_child(zone)
	check(zone.install_floor(func(_p): return 0.0, Vector2(-4, -4), 1, 1.0) == null, "zone rejects degenerate floor")
	var floor_body := zone.install_floor(func(p: Vector2): return p.x * 0.0, Vector2(-8, -8), 16, 1.0)
	check(floor_body != null and floor_body.collision_layer == Zone.WORLD, "zone floor on WORLD layer")
	var box := zone.spawn_box(Vector3(0, 3, 0), Vector3.ONE, 5.0, Vector3.ZERO)
	check(box.collision_layer & pick == 0 and box.collision_mask & pick == 0, "dynamic body ignores pick layer")
	for i in 150:
		await physics_frame
	check(absf(box.global_position.y - 0.5) < 0.1, "box falls and settles on floor (y=%.3f)" % box.global_position.y)
	while zone.spawn_box(Vector3(0, 6, 0), Vector3.ONE * 0.5, 1.0, Vector3.ZERO) != null:
		pass
	check(zone.live_count() == Zone.LIMIT, "zone cap enforced")
	zone.clear_bodies()
	await process_frame
	await process_frame
	check(zone.live_count() == 0 and zone.get_child_count() == 1, "zone bodies freed, floor kept")
	for n in [zone, fx, collapse]:
		if is_instance_valid(n):
			n.queue_free()
	await process_frame
	print("ADVANCED_FOUNDATION ", "PASS" if failures == 0 else "FAILURES %d" % failures)
	quit(1 if failures else 0)
