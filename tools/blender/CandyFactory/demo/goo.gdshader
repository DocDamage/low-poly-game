shader_type spatial;
render_mode blend_mix, depth_draw_always, cull_disabled;

// Molten swirling strawberry-cream candy goo matching WorldBuilder fluid optics.
uniform float clock = 0.0;
uniform vec3 shallow_col : source_color = vec3(0.95, 0.56, 0.72);
uniform vec3 deep_col : source_color = vec3(0.72, 0.16, 0.36);

uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;

varying vec3 world_pos;
varying vec2 local_xz;

float swirl_wave(vec2 p) {
	float r = length(p);
	float a = atan(p.y, p.x);
	float w1 = sin(r * 3.4 - a * 3.0 - clock * 1.4);
	float w2 = cos(r * 5.2 + a * 2.0 + clock * 1.8);
	return (w1 * 0.6 + w2 * 0.4) * 0.032 * smoothstep(0.0, 0.6, r);
}

void vertex() {
	local_xz = VERTEX.xz;
	VERTEX.y += swirl_wave(local_xz);
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float e = 0.08;
	float h0 = swirl_wave(local_xz);
	float hx = swirl_wave(local_xz + vec2(e, 0.0));
	float hz = swirl_wave(local_xz + vec2(0.0, e));
	vec3 ln = normalize(vec3((h0 - hx) / e, 1.0, (h0 - hz) / e));
	vec3 wn = normalize((MODEL_MATRIX * vec4(ln, 0.0)).xyz);
	vec3 view_w = normalize(CAMERA_POSITION_WORLD - world_pos);
	if (dot(wn, view_w) < 0.0) { wn = -wn; }
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);

	float raw_depth = texture(depth_tex, SCREEN_UV).x;
	vec4 bg_view = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, raw_depth, 1.0);
	bg_view /= bg_view.w;
	vec3 bg_world = (INV_VIEW_MATRIX * bg_view).xyz;
	float depth_m = (raw_depth > 0.0001) ? clamp(world_pos.y - bg_world.y, 0.0, 3.0) : 0.9;

	vec2 ref_uv = clamp(SCREEN_UV + wn.xz * 0.015, vec2(0.002), vec2(0.998));
	vec3 under = texture(screen_tex, ref_uv).rgb;

	float r = length(local_xz);
	float a = atan(local_xz.y, local_xz.x);
	float ribbon = smoothstep(0.35, 0.90, 0.5 + 0.5 * sin(r * 2.8 - a * 3.0 - clock * 0.55));
	float deepness = 1.0 - exp(-depth_m * 1.6);
	vec3 goo_tint = mix(mix(shallow_col, deep_col, deepness), vec3(0.98, 0.84, 0.90), ribbon * 0.58);

	float ndv = clamp(dot(wn, view_w), 0.0, 1.0);
	float fresnel = 0.04 + 0.96 * pow(1.0 - ndv, 4.5);
	float transmit = (1.0 - deepness * 0.65) * 0.55;

	EMISSION = under * transmit * shallow_col;
	ALBEDO = mix(goo_tint, vec3(1.0, 0.94, 0.98), fresnel * 0.42);
	ALPHA = clamp(0.68 + 0.24 * deepness + 0.08 * ribbon, 0.0, 0.96);
	ROUGHNESS = 0.08;
	SPECULAR = 0.72;
}

void light() {
	float ndl = max(dot(NORMAL, LIGHT), 0.0);
	DIFFUSE_LIGHT += ALBEDO * ndl * LIGHT_COLOR * ATTENUATION;
	vec3 h = normalize(LIGHT + VIEW);
	float glint = pow(max(dot(NORMAL, h), 0.0), 180.0) * 0.85;
	SPECULAR_LIGHT += glint * LIGHT_COLOR * ATTENUATION;
}
