shader_type spatial;
// Every solid surface: shared maps tinted by vertex colour, with machine movement done on the GPU.

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D glow_map : source_color, filter_linear_mipmap, repeat_enable;
uniform float glow = 0.0;
uniform float bump = 1.0;
uniform float sway = 0.0;
instance uniform vec4 motion = vec4(0.0);   // kind, phase, amount, unused
instance uniform vec3 pivot = vec3(0.0);    // hinge point, or travel direction for belts

mat3 turn(vec3 k, float a) {
	float c = cos(a), s = sin(a), t = 1.0 - c;
	return mat3(vec3(t * k.x * k.x + c, t * k.x * k.y + s * k.z, t * k.x * k.z - s * k.y),
		vec3(t * k.x * k.y - s * k.z, t * k.y * k.y + c, t * k.y * k.z + s * k.x),
		vec3(t * k.x * k.z + s * k.y, t * k.y * k.z - s * k.x, t * k.z * k.z + c));
}

void vertex() {
	int kind = int(motion.x + .5);
	if (kind >= 1 && kind <= 3) {
		mat3 r = turn(kind == 1 ? vec3(1.0, 0.0, 0.0) : kind == 2 ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0), motion.y);
		VERTEX = r * (VERTEX - pivot) + pivot;
		NORMAL = r * NORMAL;
	} else if (kind == 4) {
		VERTEX += vec3(0.0, .02 * sin(motion.y * 5.0), .025 * cos(motion.y * 5.0));
	} else if (kind == 5) {
		mat3 r = turn(vec3(1.0, 0.0, 0.0), motion.z * sin(motion.y));
		VERTEX = r * (VERTEX - pivot) + pivot;
		NORMAL = r * NORMAL;
	} else if (kind == 6) {
		UV.y += motion.y * .5;
	} else if (kind == 7) {
		VERTEX += pivot * fract(motion.y / .55) * .55;
	} else if (kind == 8) {
		VERTEX.y += motion.z * (.5 + .5 * sin(motion.y));
	}
	if (sway > 0.0) {
		vec3 w = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
		float h = max(0.0, VERTEX.y);
		VERTEX.x += sway * h * .012 * sin(TIME * 1.3 + w.x * .3 + w.z * .2 + h * .4);
	}
}

void fragment() {
	vec4 t = texture(albedo_map, UV);
	ALBEDO = t.rgb * COLOR.rgb;
	vec3 orm = texture(orm_map, UV).rgb;
	AO = orm.r;
	ROUGHNESS = orm.g;
	METALLIC = orm.b;
	vec3 n = texture(normal_map, UV).xyz * 2.0 - 1.0;
	vec3 p1 = dFdx(VERTEX), p2 = dFdy(VERTEX);
	vec2 u1 = dFdx(UV), u2 = dFdy(UV);
	vec3 a = cross(p2, NORMAL), b = cross(NORMAL, p1);
	vec3 tx = a * u1.x + b * u2.x, ty = a * u1.y + b * u2.y;
	float m = inversesqrt(max(max(dot(tx, tx), dot(ty, ty)), 1e-12));
	vec2 k = n.xy * bump * clamp(1.0 - length(VERTEX) / 140.0, 0.0, 1.0);
	NORMAL = normalize(NORMAL * max(n.z, .3) + tx * m * k.x + ty * m * k.y);
	EMISSION = glow * COLOR.rgb * texture(glow_map, UV).rgb;
}
