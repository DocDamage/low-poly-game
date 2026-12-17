shader_type spatial;
// Rubber belt with crisp beveled slats that slide along. flow is belt speed in world x and z.
uniform vec2 flow = vec2(2.2, 0.0);
uniform float clock = 0.0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 dir = normalize(flow);
	float along = dot(world.xz, dir) - length(flow) * clock;
	float slat = step(0.5, fract(along * 1.1));
	float groove = smoothstep(0.0, 0.06, fract(along * 1.1)) * smoothstep(1.0, 0.94, fract(along * 1.1));
	float seam = step(0.95, fract(along * 0.22));
	vec3 base = mix(vec3(0.052, 0.062, 0.082), vec3(0.110, 0.128, 0.160), slat * groove);
	ALBEDO = mix(base, vec3(0.76, 0.26, 0.36), seam);
	ROUGHNESS = 0.83;
}
