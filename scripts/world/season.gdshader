shader_type spatial;
render_mode depth_draw_never, cull_disabled;
uniform bool winter;
uniform bool foliage;
uniform bool wet;
uniform float depth_factor = 1.;
uniform sampler2D tracks : filter_linear, repeat_disable, hint_default_black;
uniform vec3 track_region; // centre xz and span in metres
uniform float track_time;
varying vec3 world;
varying float top;
void vertex(){
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	top=(MODEL_NORMAL_MATRIX*NORMAL).y;
}

float tyre_marks(vec3 p){
	if(track_region.z<=0.) return 0.;
	vec2 offset=(p.xz-track_region.xy)/track_region.z;
	float edge=max(abs(offset.x),abs(offset.y));
	if(edge>=.49) return 0.;
	vec4 stamp=texture(tracks,offset+.5);
	// Undo interpolation with empty pixels before reading time and height.
	vec3 contact=stamp.rgb/max(stamp.a,.001);
	float left=contact.r*64.+contact.g-track_time;
	float deck=1.-smoothstep(.36,1.,abs(p.y-contact.b));
	return stamp.a*deck*smoothstep(0.,14.,left)*(1.-smoothstep(.38,.49,edge));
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
		if(!foliage){
			// Avenues and their bends use gold vertex paint. Thin it unevenly,
			// leaving medians, ramps and unmarked junctions as drawn.
			float gold=step(.58,COLOR.r)*step(.08,COLOR.r-COLOR.g)*step(.12,COLOR.g-COLOR.b);
			float thaw=.5+.5*sin(world.x*3.63+world.z*2.83+patch*4.);
			float cover=clamp(depth_factor*(.79+.28*patch)+.07*(thaw-.5),0.,.86);
			cover*=mix(1.,.15+.47*thaw,gold);
			float ruts=tyre_marks(world);
			// Curved paint strips can have the opposite winding to straight spans.
			ALPHA=smoothstep(.15,.79,abs(top))*cover*(1.-.8*ruts);
			ROUGHNESS=mix(.24,.8,cover)*(1.-.46*ruts);
		}
	}
}
