extends RefCounted
## Advanced feature flags, stored through the existing Settings autoload.
## Every flag defaults to false; capability (is the extension loaded?) is checked
## separately by each module, so a flag alone never enables a missing plugin.

const PHYSICS_ZONES := "advanced_physics_zones"
const PBR_MATERIALS := "advanced_pbr_materials"
const TERRAIN_MIRROR := "advanced_terrain_mirror"
const VOXEL_DIG := "advanced_voxel_dig"
const EFFEKSEER_FX := "advanced_effekseer_fx"
const ALL := [PHYSICS_ZONES, PBR_MATERIALS, TERRAIN_MIRROR, VOXEL_DIG, EFFEKSEER_FX]

static func _settings() -> Node:
	var tree := Engine.get_main_loop() as SceneTree
	return tree.root.get_node_or_null("Settings") if tree else null

static func enabled(key: String) -> bool:
	var s := _settings()
	return s != null and bool(s.get_value(key, false))

## Session-only by default so tests never write the player's settings file.
static func set_enabled(key: String, on: bool, persist := false) -> void:
	var s := _settings()
	if s:
		s.set_value(key, on, persist)
