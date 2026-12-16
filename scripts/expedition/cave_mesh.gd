extends RefCounted
## One opaque draw per passage / chamber. Flat mineral facets lit by an
## eye-space headlamp, independent of the time of day above ground.
const Chart = preload("res://scripts/expedition/cave_chart.gd")
const MASK := 1 << 18
const UP := Vector3.UP
const ROCK := Color("54525a")
const DARK := Color("393940")
const WOOD := Color("965e38")
const STEEL := Color("384652")
const GOLD := Color("ffb558")
const HEADLIGHT := """
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
varying vec3 local;
void vertex() {
	local = VERTEX;
}
void fragment() {
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	vec3 view = normalize(-VERTEX);
	float d = length(VERTEX);
	float cone = smoothstep(.59, .975, view.z);
	float incidence = max(.13, abs(dot(n, view)));
	float power = (.32 + 2.65 * cone) * incidence / (1. + .006 * d*d);
	float sky = abs(dot(n, normalize(vec3(.33, .74, .61))));
	float grain = .945 + .055 * sin(local.y * 6. + 1.7 * sin(local.x * .8) + sin(local.z));
	vec3 pigment = pow(max(COLOR.rgb, vec3(.001)), vec3(2.2));
	vec3 light = vec3(.19,.24,.34) * (.6 + sky) + vec3(1.,.915,.71) * power;
	vec3 glow = pigment * (1.8 + .55 * sin(TIME * 1.6 + local.y * .12));
	vec3 c = mix(glow, pigment * light * grain, COLOR.a);
	c = mix(c, vec3(.009,.017,.032), smoothstep(12.,88.,d) * .98);
	ALBEDO = OUTPUT_IS_SRGB ? pow(c, vec3(.454545)) : c;
}
"""
const Anchors=preload("res://scripts/expedition/cave_anchors.gd")
var barriers=Anchors.BARRIERS
var features=Anchors.FEATURES
var holder:Node3D

func _init(root:Node3D):
	holder=root
	var rock_material=ShaderMaterial.new()
	var shader=Shader.new()
	shader.code=HEADLIGHT
	rock_material.shader=shader
	var survey=load("res://data/locations/Survey.glb").instantiate()
	holder.add_child(survey)
	for part in survey.find_children("*","MeshInstance3D",true,false):
		part.layers=MASK
		part.material_override=rock_material
		part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for row in Anchors.SIGNS:sign_at(row[0],row[1],row[2],row[3])

func sign_at(p: Vector3, words: String, size: float, paint: Color):
	var label := Label3D.new()
	label.layers = MASK
	label.text = words
	label.font_size = 52
	label.pixel_size = size / 52.
	label.modulate = paint
	label.outline_size = 9
	label.outline_modulate = Color("0e141c")
	label.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	label.position = p
	label.visibility_range_end = 32.
	label.visibility_range_end_margin = 2.
	holder.add_child(label)
