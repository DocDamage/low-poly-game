shader_type canvas_item;

// Let the Blender backdrop show through the black surround of each NASA plate.
void fragment() {
	vec3 photo = texture(TEXTURE, UV).rgb;
	float light = max(max(photo.r, photo.g), photo.b);
	COLOR = vec4(photo, smoothstep(0.005, 0.065, light));
}