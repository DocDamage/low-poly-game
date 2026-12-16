shader_type canvas_item;
render_mode unshaded;

// Title only. World-space camera movement remains visible through the graphic.
uniform float aspect;
uniform float progress;

void fragment() {
	vec2 p = vec2((UV.x - .5) * aspect, UV.y);
	float rise = smoothstep(.03, .41, progress);
	vec2 offset = p - vec2(0., mix(.49, .344, rise));
	float radius = length(offset);
	float sun = 1. - smoothstep(.180, .183, radius);
	float stripe = abs(fract((offset.y + .182) * 42.) - .5);
	float gap = .69 * smoothstep(-.118, .077, offset.y);
	float width = .5 * (1. - gap);
	float aa = max(.008, fwidth(offset.y) * 21.);
	sun *= 1. - smoothstep(.0, .14, gap) * smoothstep(width - aa, width + aa, stripe);
	vec3 ink = mix(vec3(1., .82, .45), vec3(1., .065, .49), smoothstep(-.18, .036, offset.y));
	float opacity = sun * .88 + .23 * (1. - smoothstep(.16, .31, radius));

	// Project lines towards a single vanishing point. Fade the dense rows
	// before the horizon and filter their edges to avoid a shimmering grid.
	float depth = max(.026, p.y - .625);
	vec2 cell = vec2(p.x * 2.6, .46) / depth + vec2(0., progress * 1.6);
	vec2 to_line = abs(fract(cell + .5) - .5) / max(fwidth(cell), vec2(.0001));
	float d = min(to_line.x, to_line.y);
	float grid = .58 * (1. - smoothstep(.08, 1.36, d)) + .18 * (1. - smoothstep(0., 4., d));
	grid *= smoothstep(.676, .765, p.y) * (1. - smoothstep(.45, 1., abs(p.x)));
	float horizon = 1. - smoothstep(.0, .013, abs(p.y - .661));
	ink = mix(ink, mix(vec3(.16, .85, 1.), vec3(1., .1, .64), smoothstep(.68, .91, p.y)), step(.604, p.y));
	opacity += grid + horizon * .44 * (1. - smoothstep(.12, .83, abs(p.x)));
	COLOR = vec4(ink, clamp(opacity, 0., 1.) * rise * COLOR.a);
}
