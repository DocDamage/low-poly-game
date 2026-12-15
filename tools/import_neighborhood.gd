extends SceneTree
## Convert a local copy of Isometric Interiors plus the seven HanX packs.
## Arguments after -- are the Fab GLB export folder, HanX root and library.
var registry:={}
var dest:String
var failed:=0

func _initialize() -> void:
	var args:=OS.get_cmdline_user_args()
	dest=args[2].replace("\\","/").path_join("neighborhood")
	DirAccess.make_dir_recursive_absolute(dest+"/thumbs")
	var atlas:=Image.load_from_file(args[0].path_join("atlas.tga"))
	if atlas==null or atlas.save_png(dest+"/atlas.png")!=OK:
		quit(2)
		return
	scan(args[0].replace("\\","/"),"Isometric Interiors")
	scan(args[1].replace("\\","/"),"")
	print("Converted ",registry.size()," failed ",failed)
	if not failed and registry.size()>0:
		WBUtil.write_json(dest+"/index.json",registry,false)
	quit(int(failed>0))

func scan(path:String,pack:String) -> void:
	for file in DirAccess.get_files_at(path):
		if file.get_extension().to_lower()=="glb" and not file.begins_with("_"):
			convert_mesh(path.path_join(file),pack)
	for folder in DirAccess.get_directories_at(path):
		var label:=folder.trim_suffix("_Pack").replace("_"," ") if folder.begins_with("HanX_") else pack
		scan(path.path_join(folder),label)

func category(stem:String,pack:String)->String:
	if pack=="Isometric Interiors":return "Furniture"
	for key in ["Apartment","Shop_","Hotel","Garage","Building","Cafe_Small","Row_Houses","Office_Tower","Kiosk","Newsstand","Site_Office","Gas_Station_Store"]:
		if key in stem:return "Buildings"
	for key in ["Car_","Truck","Van_","Bus_City","School_Bus","Bicycle","Scooter","Forklift","Excavator","Bulldozer","Wheel_Loader","Road_Roller","Fuel_Tanker"]:
		if key in stem:return "Vehicles"
	for key in ["Bush","Tree","Flower","Fern","Reeds","Mushrooms","Hedge","Grass","Rock_","Shrub","Lily"]:
		if key in stem:return "Nature"
	if stem.begins_with("Road_"):return "Roads"
	if stem.begins_with("Tile_") or stem.begins_with("Ground_"):return "Terrain"
	return "Props"

func convert_mesh(path:String,pack:String) -> void:
	var stem:=path.get_file().get_basename().trim_prefix("SM_")
	var key:=pack.replace(" ","_")+"_"+stem
	var uid:="@local/"+pack+"::"+stem
	var doc:=GLTFDocument.new()
	var state:=GLTFState.new()
	if doc.append_from_file(path,state)!=OK:
		failed+=1
		return
	var src:=doc.generate_scene(state)
	var root3:=Node3D.new()
	var bounds:=AABB()
	var tris:=0
	var materials:=[]
	for child in src.find_children("*","MeshInstance3D",true,false):
		if not child.mesh:continue
		var mi:=MeshInstance3D.new()
		mi.mesh=child.mesh
		mi.transform=WBUtil.xform_to(child,src)
		var rect:=mi.transform*mi.get_aabb()
		bounds=rect if root3.get_child_count()==0 else bounds.merge(rect)
		root3.add_child(mi,true)
		mi.owner=root3
		tris+=mi.mesh.get_faces().size()/3
		for idx in mi.mesh.get_surface_count():
			if pack=="Isometric Interiors":
				var mat:=StandardMaterial3D.new()
				mat.set_meta("wb_tex",{"0":"atlas.png"})
				mi.mesh.surface_set_material(idx,mat)
			var material=mi.mesh.surface_get_material(idx)
			if material:materials.append(material.resource_name)
	src.free()
	if not tris or pack=="":
		print("No mesh/pack ",path)
		failed+=1
		root3.free()
		return
	var shift:=bounds.get_center()
	shift.y=bounds.position.y
	for c in root3.get_children():c.position-=shift
	var ps:=PackedScene.new()
	var file:=key+".scn"
	if ps.pack(root3)!=OK or ResourceSaver.save(ps,dest.path_join(file),ResourceSaver.FLAG_COMPRESS)!=OK:
		failed+=1
	var n:=root3.get_child_count()
	root3.free()
	var title:=stem.replace("_"," ")
	registry[uid]={"id":uid,"pack":pack,"name":title,"category":category(stem,pack),"size":WBUtil.vec3_to_arr(bounds.size),"footprint":[bounds.size.x,bounds.size.z],"tags":[pack,stem],"kind":"asset","confidence":"high","source_id":uid.get_slice("::",0),"source":path.get_file(),"group_key":stem,"anchor":"bottom-center","scene":"neighborhood/"+file,"tex_dir":"neighborhood","thumb":"neighborhood/thumbs/"+key+".png","tris":tris,"meshes":n,"materials":materials,"members":[stem],"member_count":1,"parts":n,"merged":false,"sort_key":key,"files":[path.get_file()]}

