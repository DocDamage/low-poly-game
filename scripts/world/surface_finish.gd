class_name SurfaceFinish
extends RefCounted
## Texture finishes made from texture sets (see TextureLibrary): the ground's
## surface, and a texture laid over placed objects.
##
## An object's finish is drawn as an overlay pass, so the asset's own materials
## are never changed and every copy of the asset stays as it was:
##   grain: keeps the model's colours and adds the texture's light and dark
##          detail (each pixel's brightness against the texture's average);
##   paint: the texture's own colours over the model, mixed by strength.
## The texture is projected from three sides in the object's own frame, in
## metres, so it moves and turns with the object and needs no UVs.
##
## A finish is stored in the object's record:
##   "finish": {"tex": key, "name": shown name, "mode": "grain"|"paint", "strength": 0..1, "tile": metres}
## and the ground in the world file:
##   "ground": {"color": [r, g, b], "tex": key, "name": …, "strength": 0..1, "tile": metres}

const MODES := ["grain", "paint"]
const MODE_LABELS := ["Grain (keeps the model's colours)", "Paint (the texture's colours)"]
const DEFAULT_MODE := "grain"
const DEFAULT_STRENGTH := 0.6
const DEFAULT_TILE := 2.0
const GROUND_COLOR := Color(0.36, 0.42, 0.33)
const GROUND_TILE := 4.0

const _COMMON := """
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : filter_linear_mipmap, repeat_enable;
uniform bool has_rough = false;
uniform int rough_ch = 0;
uniform bool rough_inv = false;
uniform float tile = 2.0;
uniform float strength = 0.6;
uniform float mean_lum = 0.2;
uniform mat4 to_obj;            // world -> the object's frame (rotation and position only)
varying vec3 v_pos;
varying vec3 v_nrm;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_pos = (to_obj * vec4(w, 1.0)).xyz;
	v_nrm = mat3(to_obj) * normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

vec3 tri_weights(vec3 n) {
	vec3 b = pow(abs(normalize(n)), vec3(6.0));
	return b / max(b.x + b.y + b.z, 0.0001);
}

// Three projections in metres; walls keep the texture upright. (One function
// per texture: Godot refuses one sampler argument fed textures whose hints differ.)
vec4 tri_albedo(vec3 p, vec3 b) {
	return texture(albedo_tex, vec2(p.z, -p.y) / tile) * b.x
		+ texture(albedo_tex, p.xz / tile) * b.y
		+ texture(albedo_tex, vec2(p.x, -p.y) / tile) * b.z;
}

vec4 tri_rough(vec3 p, vec3 b) {
	return texture(rough_tex, vec2(p.z, -p.y) / tile) * b.x
		+ texture(rough_tex, p.xz / tile) * b.y
		+ texture(rough_tex, vec2(p.x, -p.y) / tile) * b.z;
}
"""

const GRAIN_SHADER := "shader_type spatial;\nrender_mode blend_mix, depth_draw_never, cull_back;\n" + _COMMON + """
void fragment() {
	vec3 b = tri_weights(v_nrm);
	vec3 c = tri_albedo(v_pos, b).rgb;
	float rel = dot(c, vec3(0.2126, 0.7152, 0.0722)) / max(mean_lum, 0.005);
	float d = clamp((rel - 1.0) * strength, -1.0, 1.0);
	// Darker than average: shade the model; lighter: brighten it gently.
	ALBEDO = d < 0.0 ? vec3(0.0) : vec3(1.0);
	ALPHA = d < 0.0 ? -d : d * 0.35;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
"""

const PAINT_SHADER := "shader_type spatial;\nrender_mode blend_mix, depth_draw_never, cull_back;\n" + _COMMON + """
void fragment() {
	vec3 b = tri_weights(v_nrm);
	ALBEDO = tri_albedo(v_pos, b).rgb;
	float r = 0.85;
	if (has_rough) {
		vec4 rt = tri_rough(v_pos, b);
		r = rough_ch == 1 ? rt.g : rt.r;
		r = rough_inv ? 1.0 - r : r;
	}
	ROUGHNESS = r;
	SPECULAR = 0.4;
	ALPHA = strength;
}
"""

const GROUND_SHADER := """
shader_type spatial;
""" + WaterShaders.FIELD + """
uniform vec2 skate_center = vec2(99999.0);
uniform sampler2D road_cuts : filter_nearest, repeat_disable, hint_default_black;
uniform sampler2D cover : source_color, filter_linear, repeat_disable;
uniform float cover_span = 0.0;
uniform float snow_amount = 0.0;
uniform vec3 base_color : source_color = vec3(0.36, 0.42, 0.33);
uniform bool has_tex = false;
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_tex : filter_linear_mipmap, repeat_enable;
uniform bool has_normal = false;
uniform bool normal_dx = false;
uniform bool has_rough = false;
uniform int rough_ch = 0;
uniform bool rough_inv = false;
uniform float tile = 4.0;
uniform float strength = 1.0;
uniform float mean_lum = 0.2;
uniform vec2 half_size = vec2(1000000.0);
varying vec3 wpos;

void vertex() {
	// Lifted to the terrain (a hair under it, so things standing on it never flicker).
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float h = terrain_h(w.xz);
	VERTEX.y = h - 0.002 - MODEL_MATRIX[3].y - UV2.x * 3.0;
	NORMAL = terrain_normal(w.xz);
	TANGENT = normalize(vec3(1.0, 0.0, 0.0) - NORMAL * NORMAL.x);
	BINORMAL = cross(NORMAL, TANGENT);
	wpos = vec3(w.x, h, w.z);
}

void fragment() {
	if (all(lessThan(abs(wpos.xz-skate_center),vec2(89.95)))) { discard; }
	if (any(greaterThan(abs(wpos.xz), half_size))) {
		discard;                                     // the chunks reach past a world that is not square
	}
	vec3 col = base_color;
	// World-anchored meadow tones stay stable when orbiting or zooming.
	vec2 field = wpos.xz;
	float meadow = sin(dot(field, vec2(0.077, 0.022)) + sin(field.y * 0.087))
		* cos(field.y * 0.11 + sin(field.x * 0.065));
	float blades = fract(sin(dot(floor(field * 1.4), vec2(13.47, 71.52))) * 437.23);
	float near_detail = 1.0 - smoothstep(0.25, 1.2, length(fwidth(field)));
	col *= 1.0 + meadow * 0.092 + (blades - 0.5) * near_detail * 0.12;
	float rough = 1.0;
	if (has_tex) {
		vec2 uv = wpos.xz / tile;
		vec3 t = texture(albedo_tex, uv).rgb;
		// A larger, turned copy varies the brightness, so the repeat shows less from above.
		vec2 big = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)) * uv * 0.137;
		float macro = dot(texture(albedo_tex, big).rgb, vec3(0.2126, 0.7152, 0.0722)) / max(mean_lum, 0.005);
		t *= mix(1.0, clamp(macro, 0.5, 1.5), 0.35);
		col = mix(base_color, t, strength);
		if (has_rough) {
			vec4 r = texture(rough_tex, uv);
			float v = rough_ch == 1 ? r.g : r.r;
			rough = mix(1.0, rough_inv ? 1.0 - v : v, strength);
		}
		if (has_normal) {
			vec3 n = texture(normal_tex, uv).rgb;
			if (normal_dx) {
				n.g = 1.0 - n.g;
			}
			NORMAL_MAP = n;
			NORMAL_MAP_DEPTH = strength;
		}
	}
	if (!has_tex) {
		vec2 patch = floor(wpos.xz * 0.38);
		float scatter = fract(sin(dot(patch,vec2(17.31,62.1)))*1213.0);
		float field = sin(wpos.x*0.057 + sin(wpos.z*0.11))*cos(wpos.z*0.083);
		col *= 0.98 + 0.055*field + 0.045*scatter;
	}
	if (cover_span > 0.0) {
		if (texture(road_cuts,wpos.xz/cover_span+0.5).r>0.5) { discard; }
		vec4 painted = texture(cover, wpos.xz / cover_span + 0.5);
		col = mix(col, painted.rgb, painted.a);
	}
	col = mix(col, vec3(0.82,0.91,0.99), snow_amount);
	if (has_water) {
		// Painted water: the ground opens over the lake bed, and is wet just before it.
		float b1 = mask_cubic(wpos.xz / water_span + 0.5, 1.0);
		if (b1 > 0.5) {
			discard;
		}
		float shore = mask_cubic(wpos.xz / water_span + 0.5, 3.0);
		col = mix(col, vec3(0.77,0.59,0.29), smoothstep(0.04,0.35,shore)*0.82);
		float wet = smoothstep(0.3, 0.5, b1);
		col *= mix(1.0, 0.62, wet);
		rough = mix(rough, 0.45, wet);
	}
	ALBEDO = col;
	ROUGHNESS = rough;
	SPECULAR = 0.5;
}
"""

static var _shaders := {}


static func shader(kind: String) -> Shader:
	if not _shaders.has(kind):
		var sh := Shader.new()
		sh.code = {"grain": GRAIN_SHADER, "paint": PAINT_SHADER, "ground": GROUND_SHADER}[kind]
		_shaders[kind] = sh
	return _shaders[kind]


## A finish dictionary with every field filled in.
static func normalized(f: Dictionary) -> Dictionary:
	var mode := String(f.get("mode", DEFAULT_MODE))
	return {"tex": String(f.get("tex", "")), "name": String(f.get("name", "")),
		"mode": mode if mode in MODES else DEFAULT_MODE,
		"strength": clampf(float(f.get("strength", DEFAULT_STRENGTH)), 0.0, 1.0),
		"tile": maxf(0.05, float(f.get("tile", DEFAULT_TILE)))}


## The overlay material for an object's finish; reuses `reuse` when it has the right shader.
static func object_material(f: Dictionary, maps: Dictionary, reuse: ShaderMaterial = null) -> ShaderMaterial:
	var n := normalized(f)
	var sh := shader(n["mode"])
	var mat := reuse if reuse != null and reuse.shader == sh else ShaderMaterial.new()
	mat.shader = sh
	apply_maps(mat, maps)
	mat.set_shader_parameter("tile", n["tile"])
	mat.set_shader_parameter("strength", n["strength"])
	return mat


## Puts a texture set's maps (TextureLibrary.request) into a finish or ground material.
static func apply_maps(mat: ShaderMaterial, maps: Dictionary) -> void:
	var ok := maps.has("albedo")
	mat.set_shader_parameter("has_tex", ok)
	mat.set_shader_parameter("albedo_tex", maps.get("albedo"))
	mat.set_shader_parameter("normal_tex", maps.get("normal"))
	mat.set_shader_parameter("has_normal", maps.has("normal"))
	mat.set_shader_parameter("normal_dx", bool(maps.get("normal_dx", false)))
	mat.set_shader_parameter("rough_tex", maps.get("rough"))
	mat.set_shader_parameter("has_rough", maps.has("rough"))
	mat.set_shader_parameter("rough_ch", int(maps.get("rough_ch", 0)))
	mat.set_shader_parameter("rough_inv", bool(maps.get("rough_inv", false)))
	mat.set_shader_parameter("mean_lum", float(maps.get("mean_lum", 0.2)))


## Short description for the status bar and panels.
static func describe(f: Dictionary) -> String:
	var n := normalized(f)
	return "%s, %s %d%%, %s tiles" % [n["name"] if n["name"] != "" else String(n["tex"]).capitalize(), n["mode"],
		roundi(float(n["strength"]) * 100.0), WBUtil.fmt_m(float(n["tile"]))]
