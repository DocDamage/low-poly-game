shader_type spatial;
render_mode cull_disabled;

uniform vec3 deep : source_color = vec3(0.02, 0.27, 0.36);
uniform vec3 shallow : source_color = vec3(0.25, 0.72, 0.74);
uniform float swell = 0.05;
uniform vec2 drift = vec2(0.0);
uniform float flow = 0.0;
uniform sampler2D depth_tex : hint_depth_texture, filter_linear_mipmap;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += swell * (sin(world.x * .35 + TIME * 1.1) + sin(world.z * .28 - TIME * .8));
}

void fragment() {
	vec2 p = world.xz - drift * TIME * flow;
	vec3 n = vec3(0.0, 1.0, 0.0);
	n.x += .05 * sin(p.x * 1.7 + TIME * 1.6) + .04 * sin(dot(p, vec2(.9, 1.3)) * 1.9 - TIME * 1.9);
	n.z += .05 * cos(p.y * 1.5 - TIME * 1.3) + .04 * sin(dot(p, vec2(-1.1, .8)) * 2.3 + TIME * 1.5);
	float fade = clamp(1.0 - length(VERTEX) / 160.0, 0.0, 1.0);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(mix(vec3(0.0, 1.0, 0.0), n, fade)), 0.0)).xyz);
	float d = texture(depth_tex, SCREEN_UV).x;
	vec4 u = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
	float under = max(0.0, VERTEX.z - u.z / u.w);
	float t = 1.0 - exp(-under * .45);
	float foam = smoothstep(.35, .0, under + .12 * sin(p.x * 2.1 + p.y * 1.7 + TIME * 1.4)) * step(.001, under);
	ALBEDO = mix(mix(shallow, deep, t), vec3(.95), foam * .7);
	ALPHA = clamp(.42 + t * .55 + foam * .4, 0.0, 1.0);
	ROUGHNESS = .12;
	SPECULAR = .5;
}
