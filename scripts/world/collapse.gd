extends Node3D
const Art=preload("res://scripts/story/location_art.gd")
## Partition a visible model's actual triangle surfaces into temporary falling sections.
## The original meshes and world records remain untouched.
var sections={}
var floor_y:=0.
var origin:=Vector3.ZERO
var age:=0.
var duration:=0.
var pieces:=0
var building:=false
var center_point:=Vector3.ZERO
var dimensions:=Vector3.ONE
var cells:=Vector3.ONE
var bay:=Vector3.ONE
var dust_budget:=18
var advanced_fx:Node3D # set by the owning scene; null keeps native dust only
var split_budget:=14000
var supports=[]
var footprint={}
var floor_skins=[]
var impacts:=0
var settling=false
var sound
static var dust_mesh
const CHANNELS=[Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]

# Bisect oversized facade triangles before separating bays. Interpolate all
# surface attributes, preserving the building's existing color and UVs.
func partition(data,groups,xf,base,a,b,c,level=0):
	var verts=data[Mesh.ARRAY_VERTEX]
	var p:Vector3=xf*verts[a]
	var q:Vector3=xf*verts[b]
	var r:Vector3=xf*verts[c]
	if building and level<10 and split_budget>0:
		var ab=((p-q)/bay).length_squared()
		var bc=((q-r)/bay).length_squared()
		var ca=((r-p)/bay).length_squared()
		if maxf(ab,maxf(bc,ca))>1.25:
			var first=a
			var second=b
			var last=c
			if bc>ab and bc>=ca:
				first=b
				second=c
				last=a
			elif ca>ab:
				first=c
				second=a
				last=b
			var mid=verts.size()
			split_budget-=1
			for attr in CHANNELS:
				var source=data[attr]
				if source==null:continue
				var value=source[first].lerp(source[second],.5)
				if attr==Mesh.ARRAY_NORMAL:value=value.normalized()
				source.append(value)
			partition(data,groups,xf,base,first,mid,last,level+1)
			partition(data,groups,xf,base,mid,second,last,level+1)
			return
	var coord=((p+q+r)/3.-base)/bay
	var key=Vector3i(coord.floor().clamp(Vector3.ZERO,cells-Vector3.ONE))
	groups.get_or_add(key,[]).append_array([a,b,c])
	if building:
		var bounds:Rect2=footprint.get(key.y,Rect2(Vector2(p.x,p.z),Vector2.ZERO))
		footprint[key.y]=bounds.expand(Vector2(p.x,p.z)).expand(Vector2(q.x,q.z)).expand(Vector2(r.x,r.z))

func section(key):
	if sections.has(key):return sections[key][0]
	var pivot=Node3D.new()
	add_child(pivot)
	var pos=center_point+(Vector3(key)+Vector3.ONE*.5-cells*.5)*bay
	pivot.global_position=pos
	var angle:float=key.x*7.47+key.z*3.61+key.y*11.35
	var horizontal=Vector3(pos.x-origin.x,0,pos.z-origin.z).length()
	var release=.23+minf(.48,horizontal*.022)+sqrt(2.*key.y*bay.y/17.)*.54
	var drift=(pos-center_point)*Vector3(1,0,1)
	var outward=drift.normalized()
	var velocity=outward*.43+Vector3(sin(angle)*.32,-.12,cos(angle)*.32)
	var turn=Vector3(sin(angle),cos(angle*.47)*.48,sin(angle*.77))*.26
	if not building:
		velocity=outward*2.7+Vector3(0,2.,0)
		turn*=4.
		release=.022*pos.distance_to(origin)
	var rest=floor_y+.11+(.09+.041*bay.y)*key.y+.11*absf(sin(angle))
	sections[key]=[pivot,velocity,turn,release,0,pos,rest,angle]
	return pivot

func frame():
	# Floor diaphragms and columns keep the interior visible during failure.
	for layer in int(cells.y):
		if not footprint.has(layer):continue
		var area:Rect2=footprint[layer]
		if layer>0 and footprint.has(layer-1):area=area.intersection(footprint[layer-1])
		if area.size.x<2.8 or area.size.y<2.8:continue
		var spacing=area.size*.79/Vector2(cells.x,cells.z)
		for x in int(cells.x):
			for z in int(cells.z):
				var middle=area.get_center()+Vector2(x+.5-cells.x*.5,z+.5-cells.z*.5)*spacing
				var key=Vector3i(clampi(floori((middle.x-center_point.x)/bay.x+cells.x*.5),0,int(cells.x)-1),layer,clampi(floori((middle.y-center_point.z)/bay.z+cells.z*.5),0,int(cells.z)-1))
				var holder=section(key)
				var slab=Art.place(holder,"Spall"+str((x+layer+2*z)%3))
				slab.scale=Vector3(spacing.x*.975,1.,spacing.y*.975)
				slab.position=Vector3(middle.x-holder.position.x,bay.y*.29,middle.y-holder.position.z)
				slab.hide()
				floor_skins.append([slab,sections[key][3]])
				if x%2==0 and z%2==0:
					var beam=Art.place(holder,"Girder")
					beam.position=slab.position-Vector3.UP*bay.y*.5
					beam.scale.y=bay.y*.95
					beam.hide()
					floor_skins.append([beam,sections[key][3]])
					supports.append([beam,holder,bay.y*.95])
	puff(origin,1.2)
	sound=preload("res://scripts/leisure/action_audio.gd").new()
	add_child(sound)
	sound.one(sound.impact,"thud",-6.,.34)

func puff(point:Vector3,radius:float):
	if dust_budget<=0:return
	dust_budget-=1
	# Optional Effekseer burst (scripts/world/advanced/fx_router.gd); false = native dust below.
	if is_instance_valid(advanced_fx) and advanced_fx.emit_at("collapse_dust",point):return
	if not dust_mesh:
		var tex=GradientTexture2D.new()
		tex.fill=GradientTexture2D.FILL_RADIAL
		tex.fill_from=Vector2(.5,.5)
		tex.fill_to=Vector2(1.,.5)
		tex.gradient=Gradient.new()
		tex.gradient.colors=PackedColorArray([Color("c2b39fba"),Color("c2b39f00")])
		var mat=StandardMaterial3D.new()
		mat.albedo_texture=tex
		mat.vertex_color_use_as_albedo=true
		mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED
		mat.billboard_keep_scale=true
		mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		dust_mesh=QuadMesh.new()
		dust_mesh.material=mat
	for chips in [false,true]:
		var cloud=CPUParticles3D.new()
		cloud.emitting=false
		cloud.one_shot=true
		cloud.explosiveness=.87
		cloud.amount=14 if chips else 23
		cloud.lifetime=.84 if chips else 2.72
		cloud.mesh=Art.mesh("Chip") if chips else dust_mesh
		cloud.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cloud.direction=Vector3.UP
		cloud.spread=83.
		cloud.initial_velocity_min=1.
		cloud.initial_velocity_max=6. if chips else 3.7
		cloud.gravity=Vector3.DOWN*15. if chips else Vector3.UP*.39
		cloud.scale_amount_min=.12 if chips else radius*1.4
		cloud.scale_amount_max=.47 if chips else radius*4.1
		if not chips:
			cloud.color_ramp=Gradient.new()
			cloud.color_ramp.colors=PackedColorArray([Color.WHITE,Color(1,1,1,0)])
			cloud.scale_amount_curve=Curve.new()
			cloud.scale_amount_curve.add_point(Vector2(0,.16))
			cloud.scale_amount_curve.add_point(Vector2(.66,1))
		add_child(cloud)
		cloud.global_position=point
		cloud.finished.connect(cloud.queue_free)
		cloud.emitting=true

func fracture(obj,impact:Vector3):
	var bounds:AABB=obj.world_aabb()
	floor_y=bounds.position.y
	origin=impact
	building=obj.layer=="structure"
	center_point=bounds.get_center()
	dimensions=bounds.size.max(Vector3.ONE)
	cells=Vector3(4,clampi(ceili(dimensions.y/3.3),2,10),4) if building else Vector3(3,2,3)
	bay=dimensions/cells
	var count=0
	for part in obj.find_children("*","MeshInstance3D",true,false):
		if not part.mesh or (not part.visible and not building):continue
		var transform3:Transform3D=part.global_transform
		for surface in part.mesh.get_surface_count():
			if count>=180000 or pieces>=340:break
			var arrays=part.mesh.surface_get_arrays(surface)
			if arrays.is_empty():continue
			var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var indices=arrays[Mesh.ARRAY_INDEX]
			var indexed=indices!=null and indices.size()>0
			var length:int=indices.size() if indexed else vertices.size()
			var groups={}
			for attr in CHANNELS:
				if arrays[attr]!=null:arrays[attr]=Array(arrays[attr])
			for j in range(0,length-2,3):
				var a:int=indices[j] if indexed else j
				var b:int=indices[j+1] if indexed else j+1
				var c:int=indices[j+2] if indexed else j+2
				partition(arrays,groups,transform3,bounds.position,a,b,c)
			count+=length/3
			for key in groups:
				if pieces>=340:break
				var holder=section(key)
				var mesh=ArrayMesh.new()
				var data=[]
				data.resize(Mesh.ARRAY_MAX)
				var ids=PackedInt32Array(groups[key])
				# Compact each group so large tower surfaces aren't copied per section.
				for attr in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
					if arrays[attr]==null:continue
					var channel=PackedColorArray() if attr==Mesh.ARRAY_COLOR else PackedVector2Array() if attr in [Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2] else PackedVector3Array()
					channel.resize(ids.size())
					for k in ids.size():channel[k]=arrays[attr][ids[k]]
					data[attr]=channel
				mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
				var shard=MeshInstance3D.new()
				shard.mesh=mesh
				shard.material_override=part.get_active_material(surface)
				holder.add_child(shard)
				shard.global_transform=transform3
				pieces+=1
	if building:frame()
	duration=clampf(sqrt(dimensions.y)*1.2+3.,6.,30.)

func _process(dt):
	age+=dt
	if age>duration or settling:
		if not building:queue_free()
		else:set_process(false)
		return
	for pair in floor_skins:
		if age>=pair[1]-.08:pair[0].show()
	for support in supports:
		var beam=support[0]
		var drop=support[1].rotation.length()+absf(support[1].position.y-floor_y)
		var fold=smoothstep(0.,.36,age)*smoothstep(0.,1.,1.-drop/dimensions.y)
		beam.scale.y=support[2]*(1.-fold*.54)
		beam.rotation.z=fold*.79
	var moving=false
	for state in sections.values():
		if state[4]>=2:continue
		moving=true
		var part=state[0]
		var time=age-state[3]
		if time<0:
			if building:
				# The intact upper mass settles and leans into the first failure.
				var strain=smoothstep(0.,state[3],age)
				var lean=(origin-center_point)*Vector3(1,0,1)
				part.position=state[5]+lean.normalized()*.18*strain-Vector3.UP*(.16+minf(.56,state[3]*.16))*strain
				part.rotation.z=.026*strain*signf(lean.x)
			continue
		var v:Vector3=state[1]
		v.y-=15.8*dt
		part.position+=v*dt
		part.rotation+=state[2]*dt
		if part.position.y<=state[6] and v.y<0:
			part.position.y=state[6]
			if building and state[4]==0:
				if impacts%9==0:puff(part.position,clampf(bay.x*.56,1.1,3.8))
				if impacts%27==0:sound.one(sound.tap,"thud",-9.,.36+.09*cos(state[7]))
				impacts+=1
				# Compaction at contact leaves low overlapping slabs, not upright walls.
				part.scale.y=clampf(.44/bay.y,.07,.41)
				part.rotation.x*=.24
				part.rotation.z*=.24
			v*=.19
			v.y=minf(.85,absf(v.y))
			state[2]*=.29
			state[4]+=1
		state[1]=v
	settling=not moving
