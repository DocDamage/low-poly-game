shader_type canvas_item;
render_mode unshaded;

// Each letter samples a shared horizon in label space, never the font atlas UV.
uniform vec2 label_size;
uniform float gleam;
varying vec2 face;

void vertex() {
	face = VERTEX / max(label_size, vec2(1.));
}

void fragment() {
	float y = face.y;
	vec3 sky = mix(vec3(.22, .4, .93), vec3(.56, 1., 1.), smoothstep(.21, .43, y));
	sky = mix(sky, vec3(1., .97, .98), smoothstep(.39, .49, y));
	vec3 ground = mix(vec3(.24, .09, .46), vec3(.88, .28, .68), smoothstep(.5, .64, y));
	ground = mix(ground, vec3(1., .87, .68), smoothstep(.61, .78, y));
	vec3 metal = mix(sky, ground, smoothstep(.482, .502, y));
	float shine = abs(face.x + (y - .5) * .12 - gleam);
	metal += .49 * (1. - smoothstep(.008, .045, shine));
	metal += .17 * (1. - smoothstep(.0, .13, shine));
	COLOR.rgb = metal;
}
