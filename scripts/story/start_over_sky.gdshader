shader_type spatial;
render_mode unshaded, cull_front, fog_disabled, shadows_disabled;
uniform float dusk;
uniform float sunrise;
varying vec3 ray;
void vertex() {
	ray=VERTEX;
}
void fragment() {
	vec3 d=normalize(ray);
	float h=clamp(d.y*1.6,0.,1.);
	vec3 horizon=mix(vec3(1.,.51,.32),vec3(.94,.12,.27),dusk);
	vec3 high=mix(vec3(.06,.27,.56),vec3(.054,.018,.17),dusk);
	vec3 sky=mix(horizon,high,smoothstep(.0,.71,pow(h,.58)));
	float sun=length(d-normalize(vec3(.22,.115+sunrise*.11,-1.)));
	sky+=vec3(1.,.45,.15)*exp(-sun*5.6);
	sky=mix(sky,vec3(1.,.87,.44),1.-smoothstep(.111,.114,sun));
	float cloud=sin(28.*d.x+64.*d.y)*sin(7.*d.z+19.*d.x);
	sky+=vec3(.29,.105,.09)*smoothstep(.71,.94,cloud)*exp(-abs(.23-d.y)*9.);
	if(d.y<-.01){
		float glint=pow(max(0.,cos(700.*d.y+sin(260.*d.x))),7.);
		sky=mix(vec3(.012,.04,.12),horizon,.17+.28*glint*exp(-abs(d.x-.2)*10.));
	}
	ALBEDO=sky;
}
