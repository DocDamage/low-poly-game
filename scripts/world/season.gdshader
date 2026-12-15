shader_type spatial;
render_mode depth_draw_never, cull_disabled;
uniform bool winter;
uniform bool foliage;
uniform bool wet;
uniform float depth_factor = 1.;
varying vec3 world;
varying float top;
void vertex(){
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	top=(MODEL_NORMAL_MATRIX*NORMAL).y;
}
void fragment(){
	float patch=sin(world.x*.74+world.z*.41)*cos(world.z*1.12-world.x*.52);
	ALBEDO=vec3(.037,.058,.072);
	ROUGHNESS=.13;
	ALPHA=wet?smoothstep(.6,.98,top)*(.14+smoothstep(.28,.68,patch)*.58):0.;
	if(foliage){
		ALBEDO=mix(vec3(.72,.13,.025),vec3(.93,.5,.035),.5+.5*patch);
		ALPHA=.74*smoothstep(-.45,.35,top);
		ROUGHNESS=.82;
	}
	if(winter && depth_factor>.01){
		ALBEDO=vec3(.86,.93,1.);
		ALPHA=smoothstep(.15,.79,top)*clamp(depth_factor+.31*patch,0.,1.);
		ROUGHNESS=.76;
	}
}