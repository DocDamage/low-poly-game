shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled;

// kind: 0 still, 1 wave pool, 2 race lagoon, 3 surf sheet.
// The wave sum must match swell() in waterpark.gd.
uniform int kind = 0;
uniform float clock = 0.0;
uniform float power = 0.0;
uniform vec3 tint : source_color = vec3(0.18, 0.66, 0.72);
uniform float alpha = 0.68;

uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;

varying vec3 world_pos;
varying vec3 world_nrm;
varying float crest;

// Match swell() in waterpark.gd so floating rings and wave physics stay synced.
float swell(vec2 p) {
	float ph = (p.x + 76.0) * 0.483 - clock * 2.4;
	float shape = pow(0.5 + 0.5 * sin(ph), 2.6);
	float side = smoothstep(0.0, 4.0, 18.0 + 9.0 * (p.x + 76.0) / 46.0 - abs(p.y));
	float shore = mix(1.0, 0.22, smoothstep(-46.0, -32.0, p.x));
	return (shape * 1.75 - 0.42) * power * mix(0.2, 1.0, side) * shore;
}

float ripple_h(vec2 p) {
	float w1 = sin(dot(p, vec2(0.86, 0.51)) * 1.65 + clock * 1.55);
	float w2 = cos(dot(p, vec2(-0.62, 0.78)) * 2.15 - clock * 1.25);
	float w3 = sin(dot(p, vec2(0.31, -0.95)) * 3.40 + clock * 2.05);
	float w4 = cos(dot(p, vec2(-0.92, -0.39)) * 4.70 - clock * 2.60);
	float amp = (kind == 1) ? 0.032 : ((kind == 2) ? 0.038 : 0.022);
	return (w1 * 0.42 + w2 * 0.30 + w3 * 0.18 + w4 * 0.10) * amp;
}

vec2 hash22(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453123);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453);
	float b = fract(sin(dot(i + vec2(1.0, 0.0), vec2(127.1, 311.7))) * 43758.5453);
	float c = fract(sin(dot(i + vec2(0.0, 1.0), vec2(127.1, 311.7))) * 43758.5453);
	float d = fract(sin(dot(i + vec2(1.0, 1.0), vec2(127.1, 311.7))) * 43758.5453);
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	v += 0.55 * vnoise(p);
	v += 0.30 * vnoise(p * 2.07 + vec2(7.3, 1.9));
	v += 0.15 * vnoise(p * 4.13 - vec2(3.1, 5.4));
	return v;
}

// Smooth cellular Voronoi caustics web matching WorldBuilder WaterShaders.
float voronoi_caustic(vec2 x, float t) {
	vec2 n = floor(x);
	vec2 f = fract(x);
	float md = 8.0;
	float md2 = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 o = hash22(n + g);
			o = 0.5 + 0.42 * sin(t + 6.2831853 * o);
			vec2 r = g + o - f;
			float d = dot(r, r);
			if (d < md) {
				md2 = md;
				md = d;
			} else if (d < md2) {
				md2 = d;
			}
		}
	}
	float edge = sqrt(md2) - sqrt(md);
	return pow(clamp(1.0 - edge * 1.55, 0.0, 1.0), 3.0);
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_nrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	crest = 0.0;
	if (kind == 1) {
		float h = swell(w.xz) + 0.035 * sin(w.x * 1.3 + clock * 1.4) * cos(w.z * 1.1 - clock);
		crest = h;
		VERTEX.y += h;
	} else if (kind == 2) {
		VERTEX.y += 0.04 * sin(w.x * 0.9 + clock * 2.0) * cos(w.z * 0.8 + clock * 1.6);
	} else if (kind == 3) {
		VERTEX.y += 0.008 * sin(w.z * 3.8 + clock * 15.0) * cos(w.x * 2.6);
	}
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

vec3 sky_reflection(vec3 dir) {
	// Matches _sky() in waterpark.gd and WorldBuilder sky_at().
	vec3 horizon = vec3(0.725, 0.851, 0.902);
	vec3 zenith = vec3(0.247, 0.525, 0.741);
	float t = pow(clamp(dir.y, 0.0, 1.0), 0.55);
	return mix(horizon, zenith, t);
}

void fragment() {
	vec2 p = world_pos.xz;
	float e = 0.14;
	vec3 base_n = normalize(world_nrm);
	vec3 wn;
	if (kind == 1) {
		float hc = swell(p) + ripple_h(p);
		float hx = swell(p + vec2(e, 0.0)) + ripple_h(p + vec2(e, 0.0));
		float hz = swell(p + vec2(0.0, e)) + ripple_h(p + vec2(0.0, e));
		wn = normalize(vec3((hc - hx) / e, 1.0, (hc - hz) / e));
	} else if (kind == 3) {
		// Smooth C2 curved ramp normal uphill toward -Z so quad profile seams vanish.
		float u = clamp((-world_pos.z - 4.5) / 12.8, 0.0, 1.0);
		float dz_slope = 0.36 * sin(u * 3.14159265);
		base_n = normalize(vec3(0.0, 1.0, dz_slope));
		// Curved sheet flows rapidly uphill toward -Z; stretch ripples lengthwise.
		vec2 flow_uv = vec2(p.x * 2.8, p.y * 0.68 + clock * 6.5);
		float f0 = fbm(flow_uv);
		float fx = fbm(flow_uv + vec2(0.18, 0.0));
		float fz = fbm(flow_uv + vec2(0.0, 0.18));
		vec3 pert = vec3((f0 - fx) * 0.42, 0.0, (f0 - fz) * 0.18);
		wn = normalize(base_n + pert);
	} else {
		float r0 = ripple_h(p);
		float rx = ripple_h(p + vec2(e, 0.0));
		float rz = ripple_h(p + vec2(0.0, e));
		wn = normalize(vec3((r0 - rx) / e, 1.0, (r0 - rz) / e));
	}

	vec3 view_w = normalize(CAMERA_POSITION_WORLD - world_pos);
	if (dot(wn, view_w) < 0.0) {
		wn = -wn;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);

	// Reconstruct underwater surface world position from Mobile Vulkan depth buffer.
	float raw_depth = texture(depth_tex, SCREEN_UV).x;
	vec4 bg_clip = vec4(SCREEN_UV * 2.0 - 1.0, raw_depth, 1.0);
	vec4 bg_view = INV_PROJECTION_MATRIX * bg_clip;
	bg_view /= bg_view.w;
	vec3 bg_world = (INV_VIEW_MATRIX * bg_view).xyz;
	float optical_depth = (raw_depth > 0.0001) ? max(world_pos.y - bg_world.y, 0.0) : 2.5;
	optical_depth = clamp(optical_depth, 0.0, 12.0);

	vec2 ripple_xz = (kind == 3) ? (wn.xz - base_n.xz) : wn.xz;
	// Wave-bent refraction with guard so emerged objects (floats/boats/swimmers) don't smear.
	vec2 ref_ofs = ripple_xz * clamp(optical_depth * 0.022, 0.001, 0.018);
	vec2 ref_uv = clamp(SCREEN_UV + ref_ofs, vec2(0.002), vec2(0.998));
	float ref_raw = texture(depth_tex, ref_uv).x;
	vec4 ref_view = INV_PROJECTION_MATRIX * vec4(ref_uv * 2.0 - 1.0, ref_raw, 1.0);
	ref_view /= ref_view.w;
	vec3 ref_world = (INV_VIEW_MATRIX * ref_view).xyz;
	bool valid_ref = (ref_raw > 0.0001) && (ref_world.y <= world_pos.y + 0.05);
	vec2 sample_uv = valid_ref ? ref_uv : SCREEN_UV;
	vec3 bed_xz = valid_ref ? ref_world : bg_world;
	vec3 under = texture(screen_tex, sample_uv).rgb;

	// Beer-Lambert shallow turquoise to rich deep lagoon teal (matching WorldBuilder WaterShaders).
	vec3 shallow_col = mix(tint, vec3(0.14, 0.72, 0.68), 0.45);
	vec3 deep_col = mix(vec3(0.02, 0.16, 0.24), tint * vec3(0.28, 0.54, 0.68), 0.55);
	float absorb_rate = (kind == 3) ? 1.85 : 0.62;
	float deepness = 1.0 - exp(-optical_depth * absorb_rate);
	vec3 water_tint = mix(shallow_col, deep_col, deepness);

	// Underwater cellular Voronoi caustics projected onto the pool bed.
	vec2 c_uv = (kind == 3) ? vec2(p.x * 1.4, p.y * 0.45 + clock * 4.2) : (bed_xz.xz * 0.55);
	float c_time = (kind == 3) ? clock * 2.4 : clock * 1.15;
	float caus = voronoi_caustic(c_uv, c_time) * 0.65 + voronoi_caustic(c_uv * 1.7 - vec2(clock * 0.22, -clock * 0.16), c_time * 1.35) * 0.35;
	float caus_mask = smoothstep(0.02, 0.24, optical_depth) * exp(-optical_depth * 0.22);
	vec3 under_lit = under * mix(vec3(1.0), water_tint * 1.35, clamp(deepness * 0.72, 0.0, 0.72));
	under_lit += caus * vec3(0.45, 0.80, 0.84) * caus_mask * (kind == 3 ? 0.22 : 0.36);

	// Fresnel reflection against park sky.
	float ndv = clamp(dot(wn, view_w), 0.0, 1.0);
	float fresnel = 0.028 + 0.972 * pow(1.0 - ndv, 5.0);
	vec3 refl_dir = reflect(-view_w, wn);
	vec3 sky_col = sky_reflection(refl_dir);

	// Organic shoreline, crest, and rushing surf foam.
	float f_noise = fbm(p * 1.45 + vec2(clock * 0.28, -clock * 0.20));
	float f_fine = vnoise(p * 4.2 - vec2(clock * 0.45, clock * 0.32));
	float shore_foam = (kind == 3) ? 0.0 : smoothstep(0.18 + 0.09 * f_noise, 0.012, optical_depth) * smoothstep(0.0, 0.014, optical_depth);
	float crest_foam = (kind == 1) ? smoothstep(0.68, 1.16, crest + (f_noise - 0.45) * 0.44) * smoothstep(0.28, 0.72, f_fine * 0.55 + f_noise * 0.45 + 0.22) * 0.78 : 0.0;
	float surf_foam = 0.0;
	if (kind == 3) {
		float streak = fbm(vec2(p.x * 2.4, p.y * 0.32 + clock * 4.8));
		float jets = smoothstep(-7.2, -4.4, world_pos.z);
		float lip = smoothstep(-15.5, -17.3, world_pos.z);
		surf_foam = clamp((smoothstep(0.56, 0.78, streak) * 0.48 + jets * 0.55 + lip * 0.42), 0.0, 0.88);
	}
	float foam = clamp(shore_foam * 0.72 + crest_foam + surf_foam, 0.0, 1.0);

	// Combine transmitted underwater image with scattered water volume, Fresnel sky, and foam.
	float transmit = (1.0 - deepness * 0.76) * (1.0 - foam * 0.90) * clamp(1.0 - fresnel * 0.65, 0.2, 1.0);
	vec3 foam_col = vec3(0.93, 0.98, 1.0);
	vec3 scatter = mix(water_tint * (0.45 + 0.55 * (1.0 - deepness)), sky_col, fresnel);
	vec3 surface = mix(scatter, foam_col, foam);

	float edge_fade = (kind == 3) ? clamp(alpha + foam * 0.35, 0.0, 1.0) : smoothstep(0.0, 0.085, optical_depth);

	// Underwater transmission in EMISSION preserves pool-floor shadows without double-darkening.
	EMISSION = under_lit * transmit * edge_fade;
	ALBEDO = surface * mix(clamp(1.0 - transmit, 0.18, 0.95), 1.0, foam);
	ALPHA = edge_fade;
	ROUGHNESS = mix(0.055, 0.84, foam);
	SPECULAR = mix(0.65, 0.15, foam);
}

void light() {
	float ndl = max(dot(NORMAL, LIGHT), 0.0);
	DIFFUSE_LIGHT += ALBEDO * ndl * LIGHT_COLOR * ATTENUATION;
	// Crisp sun glints on glossy open water, softened over frothy foam.
	vec3 h = normalize(LIGHT + VIEW);
	float ndh = max(dot(NORMAL, h), 0.0);
	float gloss_exp = mix(420.0, 18.0, ROUGHNESS);
	float glint = pow(ndh, gloss_exp) * mix(1.35, 0.02, ROUGHNESS);
	SPECULAR_LIGHT += glint * LIGHT_COLOR * ATTENUATION;
}
