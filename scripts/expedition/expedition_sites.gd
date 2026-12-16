extends Node3D
## Persistent town names and footprints stay in the map. Only the scenery is
## recreated on load, so adding a story prop never duplicates a business.
const Space = preload("res://scripts/world/parkour_space.gd")
const COLORS := ["d7c1a0","c48864","b7b3a0","a88873"]
const DISTRICTS := {
	"New Haven Green":[62,"The old nine squares meet at a public bandstand."],
	"Wooster Square":[58,"Cherry trees, brownstones and a coal-fired apizza stand."],
	"Prospect Hill":[93,"Deep lawns, long drives and the most expensive leases on the ridge."],
	"Whitneyville":[71,"A commuter village of detached homes and neighborhood shops."],
	"East Rock Heights":[86,"Hillside estates along the old carriage road."],
	"Beaver Hills":[67,"Garden houses between two freshwater ponds."],
	"Westville":[56,"The former mill workers’ rooms now house print shops and studios."],
	"Quinnipiac Meadows":[45,"Riverside homes on the bend above the salt marsh."],
	"Dixwell":[28,"A rowhouse district where neighbors run a mutual aid kitchen."],
	"Grand Avenue":[47,"Grocers and repair shops on the eastbound market road."],
	"Dwight":[38,"Small apartments, student rentals and independent shops."],
	"Mill River":[24,"Shift workers share narrow houses by the warehouses."],
	"The Hill":[22,"Low rents, close-set homes and a busy tenants’ association."],
	"Long Wharf":[42,"Fish merchants, ferry crews and the dawn seafood trade."]
}
static var converter:GLTFDocumentExtensionConvertImporterMesh
var models := {}
var colliders := []
var lights := []
var active_marker: Label3D
var postbag: MeshInstance3D
var outcome: Label3D

func art(id:String, at:Vector3, angle:=0.) -> Node3D:
	if not models.has(id):
		var path := "res://assets/expedition/"+id+".glb"
		if ResourceLoader.exists(path):
			models[id] = load(path)
		elif FileAccess.file_exists(path):
			if converter==null:
				converter=GLTFDocumentExtensionConvertImporterMesh.new()
				GLTFDocument.register_gltf_document_extension(converter)
			var doc := GLTFDocument.new()
			var state := GLTFState.new()
			if doc.append_from_file(path,state)==OK:
				var scene := doc.generate_scene(state)
				var pack := PackedScene.new()
				if pack.pack(scene)==OK:models[id]=pack
				scene.free()
	if not models.has(id):
		push_warning("Missing expedition model "+id)
		return null
	var n:Node3D = models[id].instantiate()
	add_child(n)
	n.position=at
	n.rotation.y=angle
	for piece in n.find_children("*","GeometryInstance3D",true,false):
		piece.visibility_range_end = 480. if id=="cave_mouth" else 230.
		piece.layers |= 2
	return n

func shape(mesh:Mesh, at:Vector3, color:String, lit:=false) -> MeshInstance3D:
	var m:=MeshInstance3D.new()
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color(color)
	if lit:
		mat.emission_enabled=true
		mat.emission=Color(color)
		mat.emission_energy_multiplier=2.
	m.material_override=mat
	m.mesh=mesh
	m.position=at
	m.visibility_range_end=165.
	add_child(m)
	return m

func box(at:Vector3, size:Vector3, color:String) -> MeshInstance3D:
	var mesh:=BoxMesh.new()
	mesh.size=size
	return shape(mesh,at,color)

func tag(words:String, at:Vector3, distance:=50.) -> Label3D:
	var label:=Label3D.new()
	label.text=words
	label.font_size=40
	label.outline_size=10
	label.pixel_size=.009
	label.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	label.modulate=Color("ffe4a3")
	label.outline_modulate=Color("11232b")
	label.position=at
	label.visibility_range_end=distance
	add_child(label)
	return label

func solid(at:Vector3, size:Vector3, can_climb:=false):
	var obstacle:=Space.Solid.new("expedition/"+str(colliders.size()),at,size,Basis.IDENTITY)
	obstacle.climb=can_climb
	colliders.append(obstacle)

func add_collisions(space, feet:Vector3):
	for item in colliders:
		if absf(feet.x-item.center.x) < item.half.x+4. and absf(feet.z-item.center.z) < item.half.z+4.:
			space.solids.append(item)

func road_clear(pos:Vector3) -> bool:
	for item in colliders:
		if item.bottom<pos.y+1.9 and item.top>pos.y+.5 and item.contains(pos,.95):return false
	return true

func plaza(key:String, center:Vector3, index:int):
	var civic := key in ["New Haven Green","Westville","Dixwell","Long Wharf"]
	var kind := "pavilion" if civic else ("apizza" if key in ["Wooster Square","Grand Avenue","The Hill"] else "memorial")
	var paving:=CylinderMesh.new()
	paving.top_radius=11.5
	paving.bottom_radius=11.5
	paving.height=.065
	paving.radial_segments=12
	shape(paving,center+Vector3.UP*.027,COLORS[index%4])
	for i in 2:
		var path:=box(center+Vector3.UP*(.052+i*.003),Vector3(3.1,.04,56.),"c5b195")
		path.rotation.y=i*PI*.5
	art(kind,center)
	if kind=="pavilion":
		for i in 8:
			var a:=TAU*(i+.5)/8.
			solid(center+Vector3(sin(a),0,cos(a))*4.58,Vector3(.34,4.,.34))
		solid(center,Vector3(9.8,.21,9.8))
		solid(center+Vector3.UP*.21,Vector3(8.75,.21,8.75))
		solid(center+Vector3.UP*3.75,Vector3(9.,4.8,9.))
	else:
		solid(center,Vector3(4.9,4.4,3.8) if kind=="apizza" else Vector3(2.61,6.85,2.61))
	for i in 4:
		var side:=1. if i%2==0 else -1.
		var row:=1. if i<2 else -1.
		var at:=center+Vector3(side*13.,.03,row*13.)
		if not key in ["Mill River","Long Wharf"] or i%2==0:
			art("cherry", at, i+index*.25)
			solid(at,Vector3(.48,2.35,.48))
		var seat:=center+Vector3(side*7.,.06,row*5.)
		box(seat+Vector3.UP*.46,Vector3(2.3,.13,.52),"784332")
		for x in [-.9,.9]:box(seat+Vector3(x,.22,0),Vector3(.14,.44,.44),"374e50")
		solid(seat,Vector3(2.3,.52,.52),true)
	tag(key.to_upper(),center+Vector3(0,3.8,6.),76.)

func build(letters, secrets):
	var index:=0
	for key in DISTRICTS:
		if letters.sites.has(key):plaza(key,letters.place(key),index)
		index+=1
	for i in letters.GATES.size():
		var at:Vector3=letters.place(letters.GATES[i])
		art("cave_mouth",at)
		for x in [-7.7,7.7]:solid(at+Vector3(x,0,0),Vector3(9.5,10.,12.))
		solid(at+Vector3(0,0,-4.5),Vector3(6.,10.,5.4))
		solid(at+Vector3.UP*5.,Vector3(6.,6.,9.))
		tag(letters.GATES[i].to_upper()+"   /   UNDERGROUND",at+Vector3(0,5.8,7.),90.)
	for i in letters.DIVES.size():
		var at:Vector3=letters.stations[i]
		art("buoy",at)
		tag(letters.TITLES[i],at+Vector3.UP*4.4,145.)
		var bottom:Vector3=letters.beds[i]
		if i==2:
			art("wreck",bottom-Vector3.UP*.32)
			solid(bottom-Vector3.UP*.32,Vector3(10.8,4.,3.5))
		else:
			box(bottom+Vector3.UP*.43,Vector3(2.8,.94,1.3),"8d513a")
			for offset in [-1.,1.]:
				box(bottom+Vector3(offset,1.,0),Vector3(.08,2.2,.1),"ba9662")
		var cable:=CylinderMesh.new()
		cable.top_radius=.045
		cable.bottom_radius=.045
		cable.height=at.y-bottom.y
		shape(cable,(bottom+at)*.5,"ecd999")
		var row:=[]
		for p in letters.points[i]:
			var ring:=TorusMesh.new()
			ring.inner_radius=.49
			ring.outer_radius=.62
			var halo:=shape(ring,p,"ffab39",true)
			halo.rotation.x=PI*.5
			row.append(halo)
		lights.append(row)
	postbag=box(letters.place("New Haven Green",7.)+Vector3.UP*.42,Vector3(.94,.76,.55),"713e28")
	outcome=tag("",letters.place("Wooster Square",4.5)+Vector3.UP*2.7,31.)
	active_marker=tag("◆",Vector3.ZERO,105.)
	active_marker.modulate=Color("6bffdf")
	active_marker.no_depth_test=true
	secrets.visuals(self)
	refresh(letters)

func refresh(letters):
	for i in lights.size():
		for j in lights[i].size():
			lights[i][j].visible=letters.phase(i)==j
	postbag.visible=not letters.data.get("opened",false)
	if letters.data.has("ending"):
		outcome.text="WE REMEMBER ALL SIXTY" if letters.data.ending=="public" else "LETTERS DELIVERED   •   60 / 60"
