shader_type sky;

// The same sky is visible from street level, high landmarks and the water.
uniform vec3 zenith : source_color;
uniform vec3 horizon : source_color;
uniform float daylight;
uniform float sunset;
uniform float coverage;
uniform vec2 wind;

float hash(vec2 p) {
	vec3 t=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
	t+=dot(t,t.yzx+33.33);
	return fract((t.x+t.y)*t.z);
}
float noise2(vec2 p) {
	vec2 i=floor(p), f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
float field(vec2 p) {
	float h=0.;
	float a=.54;
	for(int i=0;i<5;i++){
		h+=a*noise2(p);
		p=mat2(vec2(1.71,1.17),vec2(-1.17,1.71))*p+23.6;
		a*=.49;
	}
	return h;
}
void sky(){
	vec3 d=EYEDIR;
	float up=max(0.,d.y);
	vec3 c=mix(horizon,zenith,pow(up,.51));
	if(d.y>0.){
		vec3 sun=LIGHT0_DIRECTION;
		float dot_s=max(dot(d,sun),0.);
		float fade=smoothstep(0.,.18,up);
		float halo=pow(dot_s,10.)*.23+pow(dot_s,250.)*.8;
		vec3 light=mix(vec3(.56,.69,1.),mix(vec3(1.,.92,.75),vec3(1.,.49,.19),sunset),daylight);
		c+=light*halo*(.19+.81*daylight);
		vec2 star=SKY_COORDS*vec2(1350.,675.);
		float speck=smoothstep(.991,1.,hash(floor(star)))*(1.-smoothstep(.03,.38,length(fract(star)-.5)));
		c+=vec3(speck*fade*(1.-daylight));
		c+=light*(1.-smoothstep(.012,.016,length(d-sun)))*(1.4+daylight);
		vec2 plane=d.xz/(up+.045)*1.32+wind;
		float cloud=field(plane);
		float density=smoothstep(.49-.32*coverage,.69-.21*coverage,cloud);
		vec3 shade=mix(vec3(.034,.048,.095),vec3(.95,.96,1.),daylight);
		shade*=1.-.46*coverage-.36*smoothstep(.56,.86,cloud);
		shade=mix(shade,vec3(1.,.57,.39),sunset*(.27+.6*dot_s));
		c=mix(c,shade+light*halo*.13,density*fade);
	}
	COLOR=c;
}
