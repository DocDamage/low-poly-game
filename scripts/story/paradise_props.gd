extends RefCounted
## Imported, rigid Blender set pieces. Pivots remain with the shot animation.
static var library={}
static func mount(parent:Node3D,key:String,lit:=true)->MeshInstance3D:
	if library.is_empty():
		var catalog=load("res://data/locations/FilmSets.glb").instantiate()
		for part in catalog.find_children("*","MeshInstance3D",true,false):
			library[String(part.name)]=part.mesh
		catalog.free()
	var part=MeshInstance3D.new()
	part.mesh=library[key]
	var paint=StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo=true
	paint.vertex_color_is_srgb=true
	paint.roughness=.68
	if not lit:
		paint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	part.material_override=paint
	parent.add_child(part)
	return part
