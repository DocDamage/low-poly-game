shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
// Sheets of falling water: spillways, outlets and waterfalls.

uniform float speed = 1.0;
instance uniform float amount = 1.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0)), f.x), f.y);
}

varying vec3 at;

void vertex() { at = VERTEX; }

void fragment() {
	float run = at.y * .22 + at.z * -.12 + TIME * 4.5 * speed;
	float s = noise(vec2(at.x * 2.4, run)) * .6 + noise(vec2(at.x * 6.0, run * 2.3)) * .4;
	ALBEDO = mix(vec3(.35, .72, .78), vec3(.96), smoothstep(.32, .66, s));
	ROUGHNESS = .25;
	ALPHA = clamp((.55 + s * .7) * amount - (1.0 - amount) * s, 0.0, .97);
}
