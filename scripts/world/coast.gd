extends Node3D
const RELIEF="""
shader_type spatial;
render_mode cull_disabled;
""" + WaterShaders.FIELD + """
uniform vec2 bounds;
uniform bool sea;
uniform bool woods;
uniform vec3 horizon : source_color=vec3(.414,.651,.846);
uniform float snow;
uniform vec3 meadow : source_color;
varying vec3 p;
varying float distance_in;
varying float inlet;
varying float altitude;
void vertex(){
	float r=max(abs(VERTEX.x),abs(VERTEX.z));
	float d=r-1000.;
	vec2 dir=VERTEX.xz/r;
	vec2 rim=dir*bounds;
	vec2 uv=rim/water_span+.5;
	float wet=has_water ? smoothstep(.42,.58,textureLod(water_mask,uv,1.).r):0.;
	float edge=terrain_h(rim);
	if(sea && d<2.2)d=-min(12.,min(bounds.x,bounds.y)*.12);
	float sea_y=mix(edge-7.,wet>.0?level_at(rim):edge-7.,wet);
	float shelf=mix(edge,0.,smoothstep(10.,240.,d));
	float water=mix(sea_y,-6.,smoothstep(14.,255.,d))-.12*wet;
	float y=VERTEX.y+shelf-wet*(1.-smoothstep(180.,345.,d))*23.;
	if(sea){y=water+wet*.12;}
	float theta=atan(dir.y,dir.x);
	float swell=.24*sin(5.*theta+.5)+.12*cos(11.*theta)+.08*sin(18.*theta);
	vec2 arc=mix(dir,normalize(dir),smoothstep(15.,850.,d));
	float reach=d*(1.+swell*smoothstep(6.,100.,d));
	float crest=.45+.55*smoothstep(-.7,.6,sin(theta*4.)+.6*cos(theta*9.));
	if (!sea && d>250.) y=mix(y,y*crest-95.*(1.-crest),smoothstep(250.,880.,d));
	VERTEX=vec3(rim.x+arc.x*reach,y,rim.y+arc.y*reach);
	p=VERTEX; distance_in=d;inlet=wet;altitude=y-water;
}
void fragment(){
	float d=distance_in;
	if(!sea && inlet>.89 && d<94.)discard;
	vec4 far_point=INV_PROJECTION_MATRIX*vec4(0.,0.,0.,1.);
	float far_plane=-far_point.z/max(far_point.w,.0000001);
	float fade=max(smoothstep(2600.,6300.,d),smoothstep(.69,.985,-VERTEX.z/far_plane)*smoothstep(180.,1300.,d));

	vec3 n=normalize(cross(dFdy(p),dFdx(p)));
	if(n.y<0.)n=-n;
	vec3 grass=mix(meadow,vec3(.102,.226,.115),smoothstep(3.,85.,d));
	vec3 rock=mix(vec3(.155,.19,.215),vec3(.23,.285,.32),smoothstep(90.,950.,d));
	vec3 c=mix(rock,grass,smoothstep(.65,.94,n.y));
	c=mix(c,vec3(.77,.841,.87),smoothstep(148.,238.,altitude+n.y*22.));
	c=mix(c,vec3(.57,.465,.293),(1.-smoothstep(.45,2.5,altitude))*smoothstep(12.,52.,d));
	if(woods){
		if(inlet>.38)discard;
		c=mix(vec3(.029,.087,.078),vec3(.098,.25,.127),clamp(n.y,0.,1.));
		ROUGHNESS=.94;
	}else if(sea){
		float ripples=sin(p.x*.93+p.z*2.4+TIME*1.6+sin(p.x*.27-TIME))*sin(.46*p.x-.83*p.z+TIME);
		c=mix(vec3(.033,.33,.379),vec3(.021,.139,.243),smoothstep(85.,320.,d));
		c+=.038*ripples*(1.-smoothstep(40.,490.,length(CAMERA_POSITION_WORLD-p)));
		ROUGHNESS=.34;
	}else{
		ROUGHNESS=.97;
		c=mix(c,vec3(.84,.93,.94),(1.-smoothstep(.0,.35,altitude))*smoothstep(23.,79.,d));
	}
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	float haze=max(fade,smoothstep(230.,2460.,d));
	if(!sea)c=mix(c,vec3(.82,.91,.99),snow*(woods?.29:1.));
	ALBEDO=c*(1.-haze);
	EMISSION=horizon*haze;
	if(sea){
		float coupling=inlet*(1.-smoothstep(32.,335.,d));
		ALBEDO*=1.-coupling;
		EMISSION=mix(EMISSION,vec3(.032,.122,.205)+.007*sin(2.38*p.x+.51*p.z+TIME)*(1.-smoothstep(65.,185.,length(CAMERA_POSITION_WORLD-p))),coupling);
		SPECULAR=0.;
	}
}
"""
var materials:Array[ShaderMaterial]=[]
func _init():
	var shader:=Shader.new()
	shader.code=RELIEF
	for part in ["Cape","Sound","Cedars"]:
		var model:=MeshInstance3D.new()
		model.mesh=load("res://scenes/coast/"+part+".res")
		model.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat:=ShaderMaterial.new()
		mat.shader=shader
		mat.set_shader_parameter("sea",part=="Sound")
		mat.set_shader_parameter("woods",part=="Cedars")
		model.material_override=mat
		model.custom_aabb=AABB(Vector3(-40000,-1500,-40000),Vector3(80000,3500,80000))
		add_child(model)
		materials.append(mat)
func sync(size:Vector2,ground:ShaderMaterial,water):
	for mat in materials:
		mat.set_shader_parameter("bounds",size*.5)
		mat.set_shader_parameter("meadow",ground.get_shader_parameter("base_color") if ground.get_shader_parameter("base_color")!=null else SurfaceFinish.GROUND_COLOR)
		if water:
			water.bind_field(mat)
			if water._water_mat:water._water_mat.set_shader_parameter("city_bounds",size*.5)
			if water._bed_mat:water._bed_mat.set_shader_parameter("city_bounds",size*.5)
