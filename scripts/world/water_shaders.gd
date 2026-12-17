class_name WaterShaders
extends RefCounted
## Shader code for water: the lake bed, the water surface, the ripple simulation,
## and the piece every one of them shares (FIELD), which turns the painted water
## mask into the bed's depth exactly as WaterMap.bed_depth() does on the CPU.

## Uniforms and functions shared by the ground, bed, water and grid shaders.
const FIELD := """
uniform sampler2D water_mask : filter_linear_mipmap, repeat_disable;
uniform float water_span = 1000.0;
uniform vec2 city_bounds = vec2(100000.0);
uniform float water_depth_max = 4.0;
uniform sampler2D water_bathy : filter_linear, repeat_disable;     // charted seabed (see WaterMap.bathy)
uniform bool has_bathy = false;
uniform float bathy_max = 0.0;
uniform float water_level = -0.35;
uniform bool has_water = false;
uniform sampler2D water_base : filter_linear_mipmap, repeat_disable;   // the land each water cell belongs to (see WaterMap.base)
uniform bool has_base = false;
uniform sampler2D terrain_tex : filter_nearest, repeat_disable;       // heights (see TerrainMap)
uniform float terrain_span = 1000.0;
uniform bool has_terrain = false;

// Height of the ground at xz: bilinear between cell centres, as TerrainMap.height_at().
float terrain_h(vec2 xz) {
	if (!has_terrain) {
		return 0.0;
	}
	ivec2 sz = textureSize(terrain_tex, 0);
	vec2 c = (xz / terrain_span + 0.5) * vec2(sz) - 0.5;
	vec2 fl = floor(c);
	vec2 f = c - fl;
	ivec2 i = ivec2(fl);
	ivec2 hi = sz - 1;
	float a = texelFetch(terrain_tex, clamp(i, ivec2(0), hi), 0).r;
	float b = texelFetch(terrain_tex, clamp(i + ivec2(1, 0), ivec2(0), hi), 0).r;
	float c0 = texelFetch(terrain_tex, clamp(i + ivec2(0, 1), ivec2(0), hi), 0).r;
	float d = texelFetch(terrain_tex, clamp(i + ivec2(1, 1), ivec2(0), hi), 0).r;
	return mix(mix(a, b, f.x), mix(c0, d, f.x), f.y);
}

vec3 terrain_normal(vec2 xz) {
	if (!has_terrain) {
		return vec3(0.0, 1.0, 0.0);
	}
	float e = terrain_span / float(textureSize(terrain_tex, 0).x);
	float dx = terrain_h(xz + vec2(e, 0.0)) - terrain_h(xz - vec2(e, 0.0));
	float dz = terrain_h(xz + vec2(0.0, e)) - terrain_h(xz - vec2(0.0, e));
	return normalize(vec3(-dx, 2.0 * e, -dz));
}

// Height of the water surface at xz: `water_level` below the land the water was
// painted into, averaged over the water cells around xz only (further out where
// there are none, so the surface carries on a little past the shore).
float level_at(vec2 xz) {
	if (!has_base) {
		return water_level;
	}
	vec2 uv = xz / water_span + 0.5;
	for (int l = 0; l < 11; l++) {
		float lod = float(l);
		float m = textureLod(water_mask, uv, lod).r;
		if (m > 0.004) {
			return textureLod(water_base, uv, lod).r / m + water_level;
		}
	}
	return water_level;
}

vec4 wb_bspline(float t) {
	float t2 = t * t;
	float t3 = t2 * t;
	return vec4((1.0 - t) * (1.0 - t) * (1.0 - t), 3.0 * t3 - 6.0 * t2 + 4.0, -3.0 * t3 + 3.0 * t2 + 3.0 * t + 1.0, t3) / 6.0;
}

// Smooth (cubic B-spline) sample of the mask's mip level `lod`, from four bilinear taps.
float mask_cubic(vec2 uv, float lod) {
	vec2 size = vec2(textureSize(water_mask, int(lod)));
	vec2 x = uv * size - 0.5;
	vec2 f = fract(x);
	x -= f;
	vec4 xc = wb_bspline(f.x);
	vec4 yc = wb_bspline(f.y);
	vec4 c = x.xxyy + vec2(-0.5, 1.5).xyxy;
	vec4 s = vec4(xc.xz + xc.yw, yc.xz + yc.yw);
	vec4 o = (c + vec4(xc.yw, yc.yw) / s) / size.xxyy;
	float s0 = textureLod(water_mask, o.xz, lod).r;
	float s1 = textureLod(water_mask, o.yz, lod).r;
	float s2 = textureLod(water_mask, o.xw, lod).r;
	float s3 = textureLod(water_mask, o.yw, lod).r;
	float sx = s.x / (s.x + s.y);
	float sy = s.z / (s.z + s.w);
	return mix(mix(s3, s2, sx), mix(s1, s0, sx), sy);
}

// 0 at the shore (b = 0.5) to 1 well inside the water, with no kinks: a kink
// in the bed's depth would show as a line on the bed and in the water's colour.
float wramp(float b) {
	return smoothstep(0.5, 1.0, b);
}

// Metres from the ground down to the bed; 0 on dry land.
float bed_depth(vec2 xz) {
	vec2 uv = xz / water_span + 0.5;
	if (!has_water || uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) {
		return 0.0;
	}
	float b1 = mask_cubic(uv, 1.0);
	if (b1 <= 0.5) {
		return 0.0;
	}
	if (has_bathy) {
		vec2 c = textureLod(water_bathy, uv, 0.0).ra;
		if (c.y > 0.5) {
			return c.x * c.x * bathy_max;
		}
	}
	float s = wramp(b1);
	float g = 0.25 + 0.2 * wramp(mask_cubic(uv, 3.0)) + 0.25 * wramp(mask_cubic(uv, 5.0)) + 0.3 * wramp(mask_cubic(uv, 6.0));
	return water_depth_max * s * g;
}

// Height of the lake bed (the ground where it is dry).
float bed_y(vec2 xz) {
	return terrain_h(xz) - bed_depth(xz);
}

// 0 in a pond or a narrow river, 1 out on a big lake.
float openness(vec2 xz) {
	return has_water ? wramp(mask_cubic(xz / water_span + 0.5, 6.0)) : 0.0;
}

float wb_hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

vec2 wb_hash22(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.xx + p3.yz) * p3.zy);
}

vec3 wb_hash32(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	p3 += dot(p3, p3.yxz + 33.33);
	return fract((p3.xxy + p3.yzz) * p3.zyx);
}

float wb_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(wb_hash12(i), wb_hash12(i + vec2(1.0, 0.0)), u.x),
		mix(wb_hash12(i + vec2(0.0, 1.0)), wb_hash12(i + vec2(1.0, 1.0)), u.x), u.y);
}
"""


## The lake bed: a grid displaced down to bed_depth(), sand at the shore, silt
## deeper down, wet near the water line, and caustics where the water is shallow.
const BED := "shader_type spatial;\nrender_mode cull_disabled;\n" + FIELD + """
uniform vec3 ground_color : source_color = vec3(0.36, 0.42, 0.33);
uniform float wtime = 0.0;
uniform float caustic_light = 1.0;
varying vec3 v_w;
varying float v_lv;

// Distance to the second-nearest minus the nearest of moving points: 0 on the cell edges.
float wb_cells(vec2 p, float t) {
	vec2 b = floor(p);
	vec2 f = fract(p);
	float d1 = 8.0;
	float d2 = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 h = wb_hash22(b + g);
			vec2 o = 0.5 + 0.42 * sin(t * (0.7 + 0.5 * h.yx) + 6.2831 * h);
			float d = length(g + o - f);
			if (d < d1) {
				d2 = d1;
				d1 = d;
			} else if (d < d2) {
				d2 = d;
			}
		}
	}
	return d2 - d1;
}

float caustics(vec2 p, float t) {
	vec2 w = vec2(wb_noise(p * 0.35 + t * 0.05), wb_noise(p * 0.35 + 7.3 - t * 0.04)) * 1.4;
	float a = wb_cells(p * 0.85 + w, t * 0.9);
	float b = wb_cells(p * 1.21 - w + 3.7, t * 1.1);
	return pow(1.0 - smoothstep(0.0, 0.22, a), 3.0) * 0.6 + pow(1.0 - smoothstep(0.0, 0.18, b), 3.0) * 0.5;
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float h = bed_y(w.xz);
	float e = 0.6;
	float gx = bed_y(w.xz + vec2(e, 0.0)) - bed_y(w.xz - vec2(e, 0.0));
	float gz = bed_y(w.xz + vec2(0.0, e)) - bed_y(w.xz - vec2(0.0, e));
	NORMAL = normalize(vec3(-gx, 2.0 * e, -gz));
	// Where it is dry the bed hides under the ground: well under it away from the
	// water, so the two meshes (each with its own triangles) never cross on a slope.
	float b1 = has_water ? mask_cubic(w.xz / water_span + 0.5, 1.0) : 0.0;
	VERTEX.y = h - 0.01 - smoothstep(0.5, 0.3, b1) * 2.0 - UV2.x * 1.5;
	v_w = vec3(w.x, h, w.z);
	v_lv = level_at(w.xz);
}

void fragment() {
	vec2 bed_gap=city_bounds-abs(v_w.xz);
	if(min(bed_gap.x,bed_gap.y)<0.)discard;

	float wd = v_lv - v_w.y;                         // water over this point (< 0: above the water)
	float n1 = wb_noise(v_w.xz * 0.45) * 0.6 + wb_noise(mat2(vec2(0.8, -0.6), vec2(0.6, 0.8)) * v_w.xz * 0.93 + 4.1) * 0.4;
	float n2 = wb_noise(v_w.xz * 2.7);
	float n3 = wb_noise(v_w.xz * 9.0);
	vec3 sand = vec3(0.58, 0.51, 0.37) * (0.82 + 0.25 * n2 + 0.1 * n3);
	vec3 pebbles = vec3(0.42, 0.40, 0.35) * (0.7 + 0.5 * n3);
	vec3 silt = vec3(0.24, 0.25, 0.17) * (0.75 + 0.45 * n1);
	sand = mix(sand, pebbles, smoothstep(0.55, 0.8, n2) * 0.6);
	float deep = smoothstep(0.4, 2.8, wd + (n1 - 0.5) * 1.2);
	vec3 col = mix(sand, silt, deep);
	float rough = 0.85;
	if (wd < 0.0) {
		// The bank above the water: wet sand at the water line, the wet ground at the top.
		float up = smoothstep(0.0, 0.32, -wd);
		col = mix(sand * 0.62, ground_color * 0.62, up);
		rough = mix(0.35, 0.8, up);
	} else {
		col *= 0.78;                                  // wet
		rough = 0.5;
		float c = caustics(v_w.xz, wtime) * exp(-wd * 0.45) * smoothstep(0.0, 0.35, wd) * caustic_light;
		col *= 1.0 + c * 0.9;
	}
	ALBEDO = col;
	ROUGHNESS = rough;
}
"""


## The water surface.
## Vertex: six Gerstner waves (smaller near the shore and in small ponds; waves too
## short for the grid only show in the normals).
## Fragment: wave, detail, ripple and rain normals; refraction of what is under
## the water, absorbed and scattered from shallow to deep colour by the real depth
## (read from the depth buffer, so rocks and hulls count too); planar reflection
## with Fresnel; foam on the shore, around anything in the water, on crests and in
## wakes; sun glints in light().
const WATER := "shader_type spatial;\nrender_mode blend_mix, depth_draw_always, cull_disabled;\n" + FIELD + """
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D refl_tex : source_color, filter_linear, repeat_disable;
uniform bool has_refl = false;
uniform vec3 sky_zenith : source_color = vec3(0.22, 0.40, 0.70);
uniform vec3 sky_horizon : source_color = vec3(0.74, 0.82, 0.90);
uniform sampler2D detail_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D foam_tex : filter_linear_mipmap, repeat_enable;
uniform vec3 shallow_color : source_color = vec3(0.12, 0.62, 0.56);
uniform vec3 deep_color : source_color = vec3(0.015, 0.10, 0.17);
uniform float clarity = 0.55;
uniform float wind = 0.3;
uniform vec2 wind_vec = vec2(0.82, 0.57);
uniform float rain = 0.0;
uniform float wtime = 0.0;
uniform float body_light = 1.0;
uniform float glint = 1.0;
uniform vec4 wave_a[6];
uniform vec4 wave_b[6];
uniform sampler2D sim_tex : filter_nearest, repeat_disable;
uniform bool has_sim = false;
uniform vec2 sim_origin = vec2(0.0);
uniform float sim_size = 128.0;
instance uniform float grid_spacing = 1.0;

varying vec3 v_world;
varying vec2 v_flat;
varying float v_att;
varying float v_open;
varying float v_foam;
varying float v_foot;
varying vec2 v_flow;               // downhill slope of the surface (rivers, rapids, falls)
varying float v_churn;             // the steepest water a few metres around (the pool under a fall)

float wave_att(float depth, float open) {
	return smoothstep(0.0, 2.0, depth) * mix(0.3, 1.0, open);
}

// --- surf: waves that run in to the shore and break ---
// Distance from the shore (m), from a blurred copy of the mask: crests follow the
// shoreline. 0 on land and at the water's edge, 30 m and more out on the water.
float shore_dist(vec2 xz) {
	return clamp((mask_cubic(xz / water_span + 0.5, 3.0) - 0.5) * 30.0, 0.0, 30.0);
}

float surf_len() {
	return mix(5.0, 12.0, wind);                  // wavelength out where the surf begins
}

// Phase of the surf at a distance sd from the shore: the waves shorten and slow down
// as the water gets shallow (local wavelength sqrt(sd * L)), and run in toward the shore.
float surf_phase(float sd, vec2 xz) {
	float L = surf_len();
	float period = sqrt(6.2831 * L / 9.81);
	return 2.0 * sqrt(sd * L) / L + wtime / period + wb_noise(xz * 0.025) * 0.6;
}

// Height of the surf as a fraction of its size: a steep face toward the shore, a long back.
float surf_profile(float x) {
	return max(exp(-3.5 * x), smoothstep(0.8, 1.0, x)) - 0.3;
}

float surf_break_dist() {
	return mix(2.0, 6.0, wind);                   // the waves break this close to the shore
}

// How much open water lies around xz, measured so that it stays high along the
// shore of a big lake (about 0.5 there) and low around a pond.
float surf_open(vec2 xz) {
	return smoothstep(0.08, 0.42, mask_cubic(xz / water_span + 0.5, 6.0));
}

// Size of the surf at xz (0 in ponds, calm weather and far out).
float surf_amp(float sd, float open, vec2 xz) {
	float a = mix(0.04, 0.55, wind) * open * smoothstep(0.03, 0.2, wind);
	a *= smoothstep(28.0, 10.0, sd);                                 // builds up toward the shore
	a *= mix(0.45, 1.0, smoothstep(0.8, surf_break_dist(), sd));     // broken: a lower rush of foam
	return a * (0.6 + 0.4 * wb_noise(xz * 0.05 + vec2(wtime * 0.03)));
}

// The surface's slope (downhill): 0 on a lake, steep in rapids and falls.
vec2 surface_flow(vec2 xz) {
	if (!has_base) {
		return vec2(0.0);
	}
	float e = 1.5;
	return -vec2(level_at(xz + vec2(e, 0.0)) - level_at(xz - vec2(e, 0.0)),
		level_at(xz + vec2(0.0, e)) - level_at(xz - vec2(0.0, e))) / (2.0 * e);
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 xz = w.xz;
	float lv = level_at(xz);
	float depth = lv - bed_y(xz);
	float open = openness(xz);
	vec2 flow = surface_flow(xz);
	float slope = length(flow);
	float att = wave_att(depth, open) * (1.0 - smoothstep(0.01, 0.06, slope));   // no lake waves on a river
	float sd = shore_dist(xz);
	float land = smoothstep(0.3, 0.5, mask_cubic(xz / water_span + 0.5, 1.0));   // runs a little way up the beach
	float surf = surf_amp(sd, surf_open(xz), xz) * land * (1.0 - smoothstep(0.005, 0.03, slope)) * smoothstep(2.5, 5.0, surf_len() / max(grid_spacing, 0.01))
		* surf_profile(fract(surf_phase(sd, xz)));
	vec3 disp = vec3(0.0);
	for (int i = 0; i < 6; i++) {
		vec4 a = wave_a[i];
		vec4 b = wave_b[i];
		float fade = smoothstep(3.0, 6.0, b.w / max(grid_spacing, 0.01));
		float ph = a.z * dot(a.xy, xz) - b.x * wtime + b.y;
		float amp = a.w * att * fade;
		disp.xz += amp * a.xy * cos(ph);
		disp.y += amp * sin(ph);
	}
	disp.y += surf;
	if (slope > 0.02) {
		// Rapids: the water heaves over the stones.
		vec2 dir = flow / slope;
		float sp = clamp(sqrt(slope) * 5.0, 0.0, 6.0);
		disp.y += smoothstep(0.02, 0.2, slope) * 0.09 * (wb_noise(xz * 0.9 - dir * wtime * sp * 0.9) - 0.5)
			* smoothstep(2.0, 4.0, 1.1 / max(grid_spacing, 0.01));
	}
	vec2 edge_gap=city_bounds-abs(xz);
	disp*=smoothstep(0.,8.,min(edge_gap.x,edge_gap.y));
	VERTEX.xz += disp.xz;
	VERTEX.y = lv + disp.y - UV2.x * 0.6;
	v_world = vec3(w.x + disp.x, lv + disp.y, w.z + disp.z);
	v_flow = flow;
	v_churn = 0.0;
	if (has_base) {
		for (int k = 0; k < 4; k++) {
			vec2 o = vec2(k == 0 ? 3.5 : (k == 1 ? -3.5 : 0.0), k == 2 ? 3.5 : (k == 3 ? -3.5 : 0.0));
			v_churn = max(v_churn, length(surface_flow(xz + o)));
		}
	}
	v_flat = xz;
	v_att = att;
	v_open = open;
}

vec3 view_pos(vec2 uv, float raw, mat4 inv_proj) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(uv, raw) * 2.0 - 1.0;
#else
	vec3 ndc = vec3(uv * 2.0 - 1.0, raw);
#endif
	vec4 v = inv_proj * vec4(ndc, 1.0);
	return v.xyz / v.w;
}

float sim_unpack(vec4 c) {
	return ((c.r * 255.0 * 256.0 + c.g * 255.0) / 65535.0 * 2.0 - 1.0) * 0.5;
}

float sim_at(vec2 uv) {
	ivec2 sz = textureSize(sim_tex, 0);
	vec2 x = uv * vec2(sz) - 0.5;
	vec2 i = floor(x);
	vec2 f = x - i;
	ivec2 p = ivec2(i);
	ivec2 hi = sz - 1;
	float a = sim_unpack(texelFetch(sim_tex, clamp(p, ivec2(0), hi), 0));
	float b = sim_unpack(texelFetch(sim_tex, clamp(p + ivec2(1, 0), ivec2(0), hi), 0));
	float c = sim_unpack(texelFetch(sim_tex, clamp(p + ivec2(0, 1), ivec2(0), hi), 0));
	float d = sim_unpack(texelFetch(sim_tex, clamp(p + ivec2(1, 1), ivec2(0), hi), 0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

// Rings of single rain drops: cells of ~0.65 m, each with a drop at a random
// place and moment, again and again (somewhere else each time). xy: the slope
// the rings give the water, z: the little crown of spray where a drop just hit.
vec3 rain_rings(vec2 p, float t) {
	vec2 g = vec2(0.0);
	float splash = 0.0;
	for (int layer = 0; layer < 3; layer++) {
		vec2 q = p * 1.55 + vec2(float(layer) * 7.31, float(layer) * 3.17);
		vec2 base = floor(q);
		for (int j = -1; j <= 1; j++) {
			for (int i = -1; i <= 1; i++) {
				vec2 cell = base + vec2(float(i), float(j));
				float cyc = t * 1.1 + wb_hash12(cell + float(layer) * 31.7);
				float n = floor(cyc);
				float life = cyc - n;
				vec3 h = wb_hash32(cell + n * 13.17 + float(layer) * 5.3);
				if (h.z > rain) {
					continue;
				}
				vec2 d = q - (cell + h.xy);
				float dist = length(d);
				float x = dist - life * 0.85;
				float env = exp(-x * x * 90.0) * (1.0 - life) * (1.0 - life);
				g += d / max(dist, 0.001) * sin(x * 46.0) * env;
				splash += exp(-dist * dist * 900.0) * (1.0 - smoothstep(0.0, 0.1, life));
			}
		}
	}
	return vec3(g * 1.2, splash);
}

// The sky seen in a direction (the colour a mirror pointing that way shows).
vec3 sky_at(vec3 r) {
	float e = clamp(r.y, 0.0, 1.0);
	return mix(sky_horizon, sky_zenith, pow(e, 0.6));
}

void fragment() {
	vec2 xz = v_flat;
	vec2 remain=city_bounds-abs(xz);
	float border=min(remain.x,remain.y);
	if(border<0.)discard;

	float t = wtime;
	if (has_water && mask_cubic(xz / water_span + 0.5, 1.0) < 0.3) {
		discard;                                     // past the shore (where the land is lower than the water)
	}
	// --- normal ---
	vec3 nw = vec3(0.0, 1.0, 0.0);
	float crest = 0.0;
	float steep = 0.0;
	for (int i = 0; i < 6; i++) {
		vec4 a = wave_a[i];
		vec4 b = wave_b[i];
		float ph = a.z * dot(a.xy, xz) - b.x * t + b.y;
		float ka = a.z * a.w * v_att;
		float c = cos(ph);
		nw.x -= a.x * ka * c;
		nw.z -= a.y * ka * c;
		nw.y -= ka * sin(ph);
		crest += ka * sin(ph);
		steep += ka;
	}
	vec2 fw = fwidth(xz);
	float foot = max(fw.x, fw.y);                    // metres of water in this pixel
	v_foot = foot;
	float ds = (mix(0.16, 0.7, wind) * mix(0.55, 1.0, v_open) + rain * 0.15) * mix(1.0, 0.3, smoothstep(0.06, 0.5, foot));
	vec2 u1 = xz / mix(2.4, 6.5, wind) + wind_vec * t * mix(0.03, 0.09, wind);
	vec2 u2 = (mat2(vec2(0.8, -0.6), vec2(0.6, 0.8)) * xz) / mix(5.5, 15.0, wind) + vec2(-wind_vec.y, wind_vec.x) * t * 0.025;
	vec3 d1 = texture(detail_tex, u1).xyz * 2.0 - 1.0;
	vec3 d2 = texture(detail_tex, u2).xyz * 2.0 - 1.0;
	float slope = length(v_flow);
	float flowing = smoothstep(0.004, 0.03, slope);
	nw.x += (d1.x * 0.6 + d2.x * 0.4) * ds * (1.0 - flowing * 0.7);
	nw.z += (d1.y * 0.6 + d2.y * 0.4) * ds * (1.0 - flowing * 0.7);
	// Flowing water: ripples carried downstream (two copies, each restarting while the other shows).
	vec2 fdir = slope > 0.0001 ? v_flow / slope : vec2(0.0);
	vec2 fv = fdir * clamp(sqrt(slope) * 6.0, 0.3, 7.0);   // m/s
	float per = 1.4;
	float f0 = fract(t / per);
	float f1 = fract(t / per + 0.5);
	float fw1 = abs(f0 * 2.0 - 1.0);
	float rip_pat = 0.0;
	if (flowing > 0.0) {
		vec3 r0 = texture(detail_tex, (xz - fv * f0 * per) / 1.6).xyz * 2.0 - 1.0;
		vec3 r1 = texture(detail_tex, (xz - fv * f1 * per) / 1.6 + 0.37).xyz * 2.0 - 1.0;
		vec2 rf = mix(r0.xy, r1.xy, fw1) * flowing * (0.35 + min(slope, 1.0) * 0.6);
		nw.x += rf.x;
		nw.z += rf.y;
		// Foam drawn out into streaks along the flow.
		vec2 across = vec2(-fdir.y, fdir.x);
		vec2 fq = vec2(dot(xz, across), dot(xz, fdir) * 0.35);
		float run = length(fv) * per * 0.35;
		float q0 = texture(foam_tex, (fq - vec2(0.0, run * f0)) / 1.8).r;
		float q1 = texture(foam_tex, (fq - vec2(0.0, run * f1)) / 1.8 + 0.61).r;
		rip_pat = mix(q0, q1, fw1);
	}
	// Surf: slope from the profile along the direction to the shore.
	float sd = shore_dist(xz);
	float s_amp = surf_amp(sd, surf_open(xz), xz);
	float s_ph = surf_phase(sd, xz);
	float s_x = fract(s_ph);
	if (s_amp > 0.002) {
		float e = 0.75;
		vec2 gsd = vec2(shore_dist(xz + vec2(e, 0.0)) - sd, shore_dist(xz + vec2(0.0, e)) - sd) / e;
		float dsd = 0.05;
		float dh = (s_amp * surf_profile(fract(surf_phase(sd + dsd, xz))) - s_amp * surf_profile(s_x)) / dsd;
		dh = clamp(dh, -3.0, 3.0);
		nw.x -= dh * gsd.x;
		nw.z -= dh * gsd.y;
	}
	float sim_h = 0.0;
	if (has_sim) {
		vec2 su = (xz - sim_origin) / sim_size;
		if (su.x > 0.01 && su.y > 0.01 && su.x < 0.99 && su.y < 0.99) {
			float e = 1.0 / float(textureSize(sim_tex, 0).x);
			sim_h = sim_at(su);
			float hx = sim_at(su + vec2(e, 0.0)) - sim_at(su - vec2(e, 0.0));
			float hz = sim_at(su + vec2(0.0, e)) - sim_at(su - vec2(0.0, e));
			float edge = smoothstep(0.01, 0.08, min(min(su.x, su.y), min(1.0 - su.x, 1.0 - su.y)));
			nw.x -= hx / (2.0 * e * sim_size) * 2.5 * edge;
			nw.z -= hz / (2.0 * e * sim_size) * 2.5 * edge;
			sim_h *= edge;
		}
	}
	float drops = 0.0;
	if (rain > 0.001) {
		vec3 g = rain_rings(xz, t);
		float near = 1.0 - smoothstep(0.03, 0.12, foot);   // too small to see from far away
		nw.x += g.x * near;
		nw.z += g.y * near;
		drops = g.z * near;
	}
	vec3 n = normalize(nw);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);

	// --- what is under the water ---
	vec3 surf = VERTEX;
	float raw = texture(depth_tex, SCREEN_UV).r;
	vec3 scene = view_pos(SCREEN_UV, raw, INV_PROJECTION_MATRIX);
	float vdepth = max(v_world.y - (INV_VIEW_MATRIX * vec4(scene, 1.0)).y, 0.0);
	// Bend by how far the waves tilt the normal (not by the camera's own tilt).
	vec3 tilt = NORMAL - normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec2 ruv = SCREEN_UV + vec2(tilt.x, -tilt.y) * 0.05 * clamp(vdepth, 0.0, 1.0);
	vec3 scene2 = view_pos(ruv, texture(depth_tex, ruv).r, INV_PROJECTION_MATRIX);
	if (scene2.z > surf.z - 0.02) {
		ruv = SCREEN_UV;                              // something in front of the water: no bending
		scene2 = scene;
	}
	float path = length(scene2 - surf);
	float vd2 = max(v_world.y - (INV_VIEW_MATRIX * vec4(scene2, 1.0)).y, 0.0);
	vec3 refr = textureLod(screen_tex, ruv, 0.0).rgb;
	float murk = mix(3.0, 0.3, clarity);
	vec3 sigma = vec3(0.45, 0.13, 0.09) * murk;      // red is absorbed first, then green
	vec3 trans = exp(-sigma * (path + vd2));         // light goes down to the bed and back up to the eye
	float deepness = 1.0 - exp(-(vd2 + path * 0.5) * 0.45 * murk);
	vec3 scatter = mix(shallow_color, deep_color, smoothstep(0.0, 1.0, deepness));
	vec3 body = refr * trans + scatter * (1.0 - trans) * body_light;

	// --- reflection ---
	vec3 vw = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	vec3 r = reflect(-vw, n);
	vec3 refl = sky_at(r) * body_light;
	if (has_refl) {
		vec2 fuv = vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y) + vec2(n.x, n.z) * 0.05;
		vec4 obj = texture(refl_tex, clamp(fuv, vec2(0.001), vec2(0.999)));
		refl = mix(refl, obj.rgb, obj.a);
	}
	float ndv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float F = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
	F = clamp(F * 1.6 + 0.015, 0.0, 1.0);
	vec3 col = mix(body, refl, F);

	// --- foam ---
	float fa = texture(foam_tex, xz / 3.1 + wind_vec * t * 0.02).r;
	float fb = texture(foam_tex, xz / 1.35 - wind_vec * t * 0.035).r;
	float pattern = smoothstep(0.42, 0.78, fa * 0.6 + fb * 0.55);
	float reach = mix(0.22, 0.9, wind) + 0.12;
	float shore = 1.0 - smoothstep(0.0, reach, vdepth);
	float bands = 0.5 + 0.5 * sin(vdepth * 9.0 / reach - t * 1.7 + fa * 4.0);
	float foam = shore * shore * mix(0.55, 1.0, bands) * (0.35 + pattern);
	foam += smoothstep(0.45, 0.95, crest / max(steep, 0.02)) * smoothstep(0.25, 0.7, wind) * pattern * v_att;
	foam += smoothstep(0.03, 0.16, abs(sim_h)) * (0.3 + pattern);
	foam += drops * 0.8;
	if (slope > 0.03) {
		// White water: streaks in rapids, nearly all white where it falls.
		float rapid = smoothstep(0.05, 0.35, slope);
		float fall = smoothstep(0.7, 1.8, slope);
		foam += rapid * smoothstep(0.5, 0.85, rip_pat) * 0.85 + fall * (0.5 + 0.5 * smoothstep(0.3, 0.7, rip_pat));
	}
	// Churned water in the pool under a fall.
	float churn = smoothstep(0.6, 1.6, v_churn) * (1.0 - smoothstep(0.7, 1.8, slope));
	foam += churn * (0.35 + 0.65 * smoothstep(0.3, 0.75, pattern + 0.25 * sin(t * 3.1 + fa * 9.0)));
	if (s_amp > 0.002) {
		// White water on the face of a breaking wave and in the rush behind it.
		float brk = smoothstep(surf_break_dist() + 4.0, surf_break_dist(), sd);
		float white = smoothstep(0.82, 0.97, s_x) + exp(-s_x * 7.0) * 0.8 + exp(-s_x * 2.2) * 0.45 * pattern;
		foam += brk * white * smoothstep(0.02, 0.15, s_amp) * (0.45 + pattern);
	}
	foam = clamp(foam, 0.0, 1.0);
	v_foam = foam;

	ALBEDO = vec3(0.9, 0.93, 0.95) * foam;
	float blend_sea=1.-smoothstep(0.,min(145.,water_span*.2),border);
	float aerial=smoothstep(.22,1.7,foot)*smoothstep(1.2,4.,vdepth);
	blend_sea=max(blend_sea,aerial*.88);
	v_foam=mix(foam,1.,blend_sea);
	ALBEDO*=1.-blend_sea;
	EMISSION = mix(col * (1.0 - foam),vec3(.032,.122,.205)+.007*sin(2.38*xz.x+.51*xz.y+TIME)*(1.-smoothstep(.12,.6,foot)),blend_sea);
	ROUGHNESS = mix(0.05, 0.85, foam);
	SPECULAR = 0.0;
	float outside=blend_sea*smoothstep(.55,.91,mask_cubic(xz/water_span+.5,1.));
	ALPHA = mix(clamp(vdepth / 0.05, 0.0, 1.0),1.,outside);
}

void light() {
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(VIEW + LIGHT);
	float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	float p = mix(1400.0, 260.0, wind);
	float far = smoothstep(0.04, 0.6, v_foot);
	p = mix(p, 90.0, far);
	float fr = 0.02 + 0.98 * pow(1.0 - clamp(dot(h, VIEW), 0.0, 1.0), 5.0);
	SPECULAR_LIGHT += (1.0-smoothstep(.12,1.,v_foot)*.98)*pow(nh, p) * (p + 8.0) / (8.0 * PI) * fr * ATTENUATION * LIGHT_COLOR * (1.0 - v_foam) * glint * mix(1.0, 0.35, far);
}
"""


## One step of the ripple simulation (the wave equation on a height grid that
## follows the camera). Heights are packed into two bytes each: RG now, BA the
## step before, so it runs the same in every renderer.
const SIM := """
shader_type canvas_item;
render_mode blend_disabled;
uniform sampler2D prev : filter_nearest, repeat_disable;
uniform sampler2D water_mask : filter_linear_mipmap, repeat_disable;
uniform vec2 shift = vec2(0.0);
uniform vec4 drops[48];
uniform int drop_count = 0;
uniform float c2 = 0.06;
uniform float damping = 0.988;
uniform vec2 dom_origin = vec2(0.0);
uniform float dom_size = 128.0;
uniform float water_span = 1000.0;
uniform vec2 city_bounds = vec2(100000.0);
uniform bool reset = false;

float unpack2(vec2 v) {
	return (v.x * 255.0 * 256.0 + v.y * 255.0) / 65535.0 * 2.0 - 1.0;
}

vec2 pack2(float h) {
	float x = floor(clamp(h * 0.5 + 0.5, 0.0, 1.0) * 65535.0 + 0.5);
	float hi = floor(x / 256.0);
	return vec2(hi, x - hi * 256.0) / 255.0;
}

vec2 state(ivec2 p, ivec2 sz) {
	if (p.x < 0 || p.y < 0 || p.x >= sz.x || p.y >= sz.y) {
		return vec2(0.0);
	}
	vec4 c = texelFetch(prev, p, 0);
	return vec2(unpack2(c.rg), unpack2(c.ba));
}

void fragment() {
	if (reset) {
		COLOR = vec4(pack2(0.0), pack2(0.0));
	} else {
		ivec2 sz = textureSize(prev, 0);
		ivec2 p = ivec2(floor(UV * vec2(sz))) + ivec2(shift);
		vec2 s = state(p, sz);
		float h = s.x;
		float lap = state(p + ivec2(1, 0), sz).x + state(p - ivec2(1, 0), sz).x
			+ state(p + ivec2(0, 1), sz).x + state(p - ivec2(0, 1), sz).x - 4.0 * h;
		float hn = (2.0 * h - s.y + c2 * lap) * damping;
		for (int i = 0; i < 48; i++) {
			if (i >= drop_count) {
				break;
			}
			vec2 d = (UV - drops[i].xy) / drops[i].z;
			hn += drops[i].w * exp(-dot(d, d) * 3.0);
		}
		float m = textureLod(water_mask, (dom_origin + UV * dom_size) / water_span + 0.5, 0.0).r;
		float keep = smoothstep(0.2, 0.8, m);
		COLOR = vec4(pack2(clamp(hn * keep, -1.0, 1.0)), pack2(h * keep));
	}
}
"""
