shader_type spatial;
// Rubber belt with slats that slide along. flow is the belt speed in world x and z.
uniform vec2 flow = vec2(2.2, 0.0);
uniform float clock = 0.0;
varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float along = dot(world.xz, normalize(flow)) - length(flow) * clock;
	float slat = step(.5, fract(along * 1.1));
	float seam = step(.96, fract(along * .22));
	ALBEDO = mix(mix(vec3(.030, .037, .052), vec3(.062, .076, .100), slat), vec3(.62, .17, .25), seam);
	ROUGHNESS = .85;
}
