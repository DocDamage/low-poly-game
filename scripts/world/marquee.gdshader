shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D stars:source_color,filter_linear_mipmap;
uniform sampler2D saturn:source_color,repeat_disable;
uniform sampler2D jupiter:source_color,repeat_disable;
uniform int mode=0;
uniform sampler2D feed:source_color,repeat_disable;
uniform bool on_air=false;
varying vec3 p;
void vertex(){p=VERTEX;}
void fragment(){
 vec3 dir=normalize(p);
 vec2 uv=dir.xz;
 float a=TIME*.026;
 mat2 spin=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
 vec2 field=spin*uv;
 vec3 sky=texture(stars,.5+field*.495).rgb;
 sky*=3.3+.8*sin(47.*field.x+TIME*1.7+33.*field.y);
 vec2 moon=(field-vec2(.32*cos(a),-.46+.12*sin(a)))*vec2(2.2,1.8)+.5;
 vec2 giant=(field-vec2(-.54,.26+.25*sin(a*1.8)))*3.2+.5;
 sky+=texture(saturn,moon).rgb+texture(jupiter,giant).rgb;
 if(mode==0){
  float t=mod(TIME,16.)-2.;
  vec2 streak=field-vec2(t*.42-.9,.1-.13*t);
  sky+=vec3(.38,.77,1.)*exp(-abs(streak.y+.31*streak.x)*240.-abs(streak.x)*(streak.x>0.?250.:11.));
  ALBEDO=sky;
 }else{
  vec2 xy=mode==1?vec2(atan(p.z,p.x)*2.,(p.y-45.)*.056):vec2((p.x+p.z)*.105,p.y*.28);
  float phase=xy.x-TIME*.45;
  float trace=sin(phase*2.+sin(xy.y+TIME*.4))+sin(xy.y+phase)*.63;
  vec3 bands=mix(vec3(.035,.02,.6),vec3(1.,.012,.28),.5+.5*sin(phase+xy.y));
  bands+=vec3(.04,.77,1.)*pow(.5+.5*cos(trace*4.+TIME),6.);
  vec3 panorama=texture(stars,vec2(phase*.2,xy.y*.11)).rgb*7.;
  ALBEDO=(bands*(.2+.8*abs(trace))+panorama)*(.86+.14*cos(xy.y*120.));
 }
 if(on_air && mode!=2){
  vec2 screen;
  if(mode==0){
   screen=vec2(.5+p.x*.58,.5+-p.z*1.04);
  }else if(mode==1){
   screen=vec2(fract(atan(p.x,p.z)*.63661977+.5),.5-(p.y-45.)/46.);
  }else{
   float h=mode==4?21.:(mode==5?17.:14.);
   bool roof=p.y>h*.965 || (mode==5 && p.y>16.1);
   float width=mode==4?43.:22.;
   screen=roof?vec2(.5+p.x/width,fract(-p.z*1.7778/width+.5)):
    vec2(fract(sign(p.x)*p.z/(h*1.28)+.5),.5-(p.y-h*.60)/(h*.72));
  }
  if(all(greaterThanEqual(screen,vec2(.015))) && all(lessThanEqual(screen,vec2(.985)))){
   ALBEDO=texture(feed,(screen-.015)/.97).rgb;
  }
 }
}