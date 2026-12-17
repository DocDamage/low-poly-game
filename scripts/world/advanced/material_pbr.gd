extends RefCounted
## Shared opaque UV PBR factory (plan A3). UV-mapped, opaque, owned assets only.
## Never assign to SurfaceFinish overlays or existing catalog materials.
## ORM packing: R = AO, G = roughness, B = metallic (linear); normals OpenGL +Y.

static var _shared := {}

static func build(albedo: Texture2D, normal: Texture2D, orm: Texture2D, tile: float) -> StandardMaterial3D:
	if albedo == null or tile <= 0.0:
		push_error("material_pbr: albedo and positive tile required")
		return null
	var m := StandardMaterial3D.new()
	m.albedo_texture = albedo
	m.uv1_scale = Vector3(tile, tile, 1)
	if normal:
		m.normal_enabled = true
		m.normal_texture = normal
	if orm:
		m.ao_enabled = true
		m.ao_texture = orm
		m.ao_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.roughness_texture = orm
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN
		m.metallic_texture = orm
		m.metallic_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_BLUE
		m.metallic = 1.0
		m.roughness = 1.0
	return m

## One shared material per material ID + tile profile, so batching keys stay stable.
static func shared(id: String, albedo: Texture2D, normal: Texture2D, orm: Texture2D, tile: float) -> StandardMaterial3D:
	var key := "%s@%s" % [id, tile]
	if not _shared.has(key):
		var m := build(albedo, normal, orm, tile)
		if m == null:
			return null
		m.resource_name = id
		_shared[key] = m
	return _shared[key]

static func shared_count() -> int:
	return _shared.size()

static func clear_shared() -> void:
	_shared.clear()
