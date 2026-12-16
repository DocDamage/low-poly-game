extends RefCounted
## Flat-shaded set dressing. Bake each rigid assembly into one vertex-painted
## mesh so the shop windows, steps and dashboard don't each cost a draw call.
var points:=PackedVector3Array()
var normals:=PackedVector3Array()
var colors:=PackedColorArray()
var indices:=PackedInt32Array()

func face(a:Vector3,b:Vector3,c:Vector3,d:Vector3,paint:Color):
	var normal:=(b-a).cross(c-a).normalized()
	var start:=points.size()
	for point in [a,b,c,d]:
		points.append(point)
		normals.append(normal)
		colors.append(paint)
	indices.append_array([start,start+2,start+1,start,start+3,start+2])

# Rings run clockwise in the XZ plane, from the nose toward local +X.
func band(low:PackedVector3Array,high:PackedVector3Array,paint:Color):
	for i in low.size():
		var j:=(i+1)%low.size()
		face(low[i],high[i],high[j],low[j],paint)

func cap(ring:PackedVector3Array,paint:Color,top:bool):
	for i in range(1,ring.size()-1):
		if top:face(ring[0],ring[i+1],ring[i],ring[0],paint)
		else:face(ring[0],ring[i],ring[i+1],ring[0],paint)

func outline(at:Vector3,half_x:float,half_z:float,corner:float,axes:=Basis.IDENTITY)->PackedVector3Array:
	var x:=half_x
	var z:=half_z
	var c:=minf(corner,minf(x,z)*.99)
	var corners:=[[x,-z],[x,z],[-x,z],[-x,-z]] if c==0 else [
		[x-c,-z],[x,c-z],[x,z-c],[x-c,z],[c-x,z],[-x,z-c],[-x,c-z],[c-x,-z]]
	var ring:=PackedVector3Array()
	for v in corners:ring.append(at+axes*Vector3(v[0],0,v[1]))
	return ring

func panel(at:Vector3,size:Vector3,tint:String,corner:=0.,axes:=Basis.IDENTITY):
	var r:=size*.5
	var lower:=outline(at-axes.y*r.y,r.x,r.z,corner,axes)
	var upper:=outline(at+axes.y*r.y,r.x,r.z,corner,axes)
	var paint:=Color(tint)
	band(lower,upper,paint)
	cap(lower,paint,false)
	cap(upper,paint,true)

func beam(a:Vector3,b:Vector3,width:float,paint:String,depth:=0.):
	var along:=b-a
	var axes:=Basis(Quaternion(Vector3.UP,along.normalized()))
	panel((a+b)*.5,Vector3(width,along.length(),depth if depth>0 else width),paint,0.,axes)

func drum(at:Vector3,radius:float,height:float,tint:String,axes:=Basis.IDENTITY,count:=16,top_ratio:=1.):
	var lower:=PackedVector3Array()
	var upper:=PackedVector3Array()
	for i in count:
		var t:=TAU*i/count
		var radius_vector:=(axes.x*sin(t)-axes.z*cos(t))*radius
		lower.append(at+radius_vector-axes.y*height*.5)
		upper.append(at+radius_vector*top_ratio+axes.y*height*.5)
	var paint:=Color(tint)
	band(lower,upper,paint)
	cap(lower,paint,false)
	cap(upper,paint,true)

func bake(parent:Node3D,lit:=true):
	if points.is_empty():return
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=points
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_COLOR]=colors
	arrays[Mesh.ARRAY_INDEX]=indices
	var surface:=ArrayMesh.new()
	surface.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var paint:=StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo=true
	paint.vertex_color_is_srgb=true
	paint.roughness=.68
	if not lit:paint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	var instance:=MeshInstance3D.new()
	instance.mesh=surface
	instance.material_override=paint
	if not lit:instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	points.clear()
	normals.clear()
	colors.clear()
	indices.clear()
