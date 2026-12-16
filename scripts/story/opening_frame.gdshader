shader_type canvas_item;
render_mode unshaded;

// Sample the live city before any titles, subtitles or the original print.
uniform sampler2D film : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float exposure_burn;
uniform float memory;
uniform float shade;
uniform float neon;
uniform float tape_position;
uniform float seconds;

void fragment() {
	vec2 p = UV - .5;
	float edge = smoothstep(.16, .71, length(p));
	// One traveling tracking band at selected action cuts. The rest of the
	// frame stays locked, including the fine horizontal phosphor pattern.
	float band = 1.0 - smoothstep(.0, .075, abs(UV.y - tape_position));
	vec2 px = vec2(SCREEN_PIXEL_SIZE.x, 0.);
	vec2 uv = SCREEN_UV + px * band * 1.45;
	vec2 fringe = px * (.24 + edge * 1.08 + band * 1.7) * (.38 + .62 * neon);
	vec3 color = textureLod(film, uv, 0.).rgb;
	color.r = textureLod(film, uv + fringe, 0.).r;
	color.b = textureLod(film, uv - fringe, 0.).b;
	float luma = dot(color, vec3(.299, .587, .114));

	// Cyan shadows, hot coral sky. Keep skin and dark midtones intact in close-ups.
	vec3 cyan = vec3(.01, .57, .78);
	vec3 rose = vec3(1., .1, .48);
	float sky = (1. - smoothstep(.16, .55, UV.y)) * smoothstep(.28, .87, luma);
	vec3 base = (color - .4) * 1.12 + .4 + vec3(.028, .033, .076);
	base = mix(vec3(luma), base, 1. + .15 * neon);
	base += neon * mix(cyan * .125, rose * .15, smoothstep(.25, .77, luma));
	base = mix(base, mix(vec3(.58, .18, .75), vec3(1., .44, .49), UV.y * 2.),
		neon * sky * .48);
	// Soft bloom from two scales of the screen mip chain. Thresholding it
	// prevents light from bleeding out of every surface on an overcast day.
	vec3 halo = textureLod(film, uv, 2.3).rgb * .55 + textureLod(film, uv, 4.2).rgb * .45;
	halo *= smoothstep(.53, .89, max(halo.r, max(halo.g, halo.b)));
	base += halo * vec3(1., .64, .94) * (.05 + .16 * neon);
	base += band * .065 * cyan;
	vec3 print_color = vec3(1., .84, .63) * (.065 + 1.03 * luma);
	base = mix(base, print_color, memory * .92);

	vec2 pixel = floor(FRAGCOORD.xy + floor(seconds * 12.0));
	float grain = fract(52.982 * fract(dot(pixel, vec2(.06711, .00584)))) - .5;
	float scan = .5 + .5 * cos(FRAGCOORD.y * 2.0943951);
	base *= 1. - scan * (.027 + .037 * neon) * (1. - memory);
	base += grain * (.018 + memory * .047);
	float foot = smoothstep(.69, .94, UV.y);
	base *= (1. - edge * .29) * (1. - foot * .76) * (1. - shade);

	// Both sides of the shutter cut meet on the same warm frame.
	float leak = smoothstep(0., 1., exposure_burn * (1.4 - .55 * length(p)));
	COLOR = vec4(mix(base, vec3(.99, .78, .60), leak * .94), 1.);
}
