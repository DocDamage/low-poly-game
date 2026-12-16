shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float immersion;
uniform float metres;
uniform float clarity;
uniform float low_air;

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	float depth = textureLod(depth_tex, SCREEN_UV, 0.0).r;
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
		depth = depth * 2.0 - 1.0;
	#endif
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.);
	vec3 ray = mat3(INV_VIEW_MATRIX) * normalize(p.xyz);
	float distance_m = length(p.xyz) / max(.00001, p.w);
	float extinction = mix(.14, .038, clarity);
	float scatter = 1.0 - exp(-distance_m * extinction);
	float light = exp(-.043 * metres);
	vec3 tint = mix(vec3(.004, .029, .075), vec3(.016, .24, .27), light);
	tint *= .78 + .37 * ray.y;
	// Shafts stay anchored to the light filtering through the waves.
	vec2 water = CAMERA_POSITION_WORLD.xz + ray.xz * min(22., metres / max(.24, ray.y));
	float ripple = sin(water.x * 1.25 + TIME * .64 + sin(water.y * .53 - TIME * .33));
	float shafts = pow(.5 + .5 * ripple, 6.) * light * smoothstep(-.4, .8, ray.y);
	tint += vec3(.10, .27, .24) * shafts;
	float rim = smoothstep(.25, .73, length(SCREEN_UV - .5));
	tint *= 1. - rim * (.24 + .42 * low_air);
	ALBEDO = tint;
	ALPHA = immersion * min(.985, .13 + .82 * scatter + rim * (.04 + .29 * low_air));
}
