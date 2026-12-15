shader_type spatial;
uniform vec4 paint : source_color;
uniform bool vertical;
void vertex() {
	// Rotor assemblies share a single site mesh. Select the blade plane
	// in local metres, leaving the support columns and buildings fixed.
	if (vertical) {
		float cx = round(VERTEX.x / 19.0) * 19.0;
		vec2 r = VERTEX.xz - vec2(cx,-12.);
		if (VERTEX.y > 11. && VERTEX.z < -2. && length(r) > 1.5) {
			float a = TIME * 1.05 + cx;
			mat2 turn = mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
			VERTEX.xz = vec2(cx,-12.) + turn*r;
			NORMAL.xz = turn*NORMAL.xz;
		}
	} else {
		float cx = round(VERTEX.x / 70.) * 70.;
		float plane = (abs(cx)<.1) ? 28. : -23.;
		if (abs(VERTEX.z - plane)<.5 && VERTEX.y > 36.) {
			float a = TIME*.77;
			mat2 turn = mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
			vec2 hub = vec2(cx,72.);
			VERTEX.xy = hub + turn*(VERTEX.xy-hub);
			NORMAL.xy = turn*NORMAL.xy;
		}
	}
}
void fragment(){
	ALBEDO=paint.rgb;
	ROUGHNESS=.63;
}