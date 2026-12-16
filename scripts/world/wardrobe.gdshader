shader_type spatial;
render_mode cull_disabled;
uniform vec4 skin : source_color;
uniform vec4 hair : source_color;
uniform vec4 coat : source_color;
uniform vec4 pants : source_color;
uniform vec4 trim : source_color;
uniform vec4 iris : source_color;
uniform vec4 knit : source_color;
uniform vec4 whiskers : source_color;
void vertex(){
	if(COLOR.a < 0.5){
		int slot = int(round(COLOR.r * 10.0));
		vec3 tone = slot == 1 ? skin.rgb : (slot == 2 ? hair.rgb : (slot == 3 ? coat.rgb : (slot == 4 ? pants.rgb : trim.rgb)));
		if(slot==6) tone=iris.rgb;
		if(slot==7) tone=knit.rgb;
		if(slot==8) tone=whiskers.rgb;
		if(slot==9) tone=skin.rgb*vec3(1.0,.63,.61);
		COLOR = vec4(tone * COLOR.g * COLOR.g, 1.);
	} else {
		COLOR.rgb = pow(COLOR.rgb,vec3(2.2));
	}
}
void fragment(){
	ALBEDO = COLOR.rgb;
	ROUGHNESS = .83;
}