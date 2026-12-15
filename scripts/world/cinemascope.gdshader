shader_type spatial;
render_mode unshaded;
uniform sampler2D film:source_color,repeat_disable;
uniform bool playing=false;
void vertex(){UV=vec2(.5+VERTEX.x/1.94,.5-VERTEX.y/1.12);}
void fragment(){ALBEDO=playing && NORMAL.z>-.99 ? texture(film,UV).rgb:vec3(.004,.013,.023);}