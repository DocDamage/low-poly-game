extends SceneTree
const N=preload("res://scripts/meridian/nightlife.gd")
const Layout=preload("res://scripts/world/nightlife_layout.gd")
const Cut=preload("res://scripts/story/meridian_opening_cut.gd")
const Scenes=preload("res://scripts/meridian/scenes.gd")
const Campaign=preload("res://scripts/meridian/campaign.gd")
var checks=0
var failures=0
func check(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures+=1;push_error(label)

class Site:
	var uid=""
	var asset_id=""
	var visible=true
	var missing=false
	var position=Vector3(1374,0,-343)
	var size=Vector3(52,21.8,134)
	var scale=Vector3.ONE
	var basis=Basis(Vector3.UP,PI/2)
class World:
	var objects={}
	func get_object(uid):return objects.get(uid)
	func ground_y(_at):return 0.

func sample()->Dictionary:
	var image=Image.create(1024,1024,false,Image.FORMAT_L8)
	var objects:Array=[]
	for id in Layout.ANCHORS:
		objects.append({"uid":id,"asset":{"id":"@site/Landmark/"+id.trim_prefix("avalon_"),"size":[84,28,74]},"layer":"structure","position":Layout.ANCHORS[id],"scale":[1,1,1],"rotation_deg":[0,0,0]})
	return {"city":{"avalon":true,"layout_revision":4,"paths":[{"points":[[1470,-402],[1470,-284]]},{"points":[[1278,-402],[1470,-402]]}]},"terrain":{"span":5680},"water":{"span":5680,"mask":Marshalls.raw_to_base64(image.save_png_to_buffer())},"objects":objects}

func _initialize()->void:
	var map:=sample()
	check(Layout.place(map,true),"existing vacant parcel receives real landmark")
	check(map.objects[-1].asset.id==Layout.ASSET and map.objects[-1].rotation_deg==[0,90,0],"real model and oriented entry")
	check(not Layout.place(map,true),"repeat migration is idempotent")
	map.objects.pop_back()
	check(not Layout.place(map,true),"respect deliberate deletion after placement")
	map=sample()
	check(not Layout.place(map,false),"no missing art substituted")
	map.objects.append({"uid":"custom","asset":{"id":"house","size":[10,10,10]},"layer":"structure","position":[1374,0,-343]})
	check(not Layout.place(map,true),"do not overwrite edited lot")
	map=sample()
	map.city.paths.append({"points":[[1374,-400],[1374,-280]]})
	check(not Layout.place(map,true),"do not build across edited road")
	map=sample()
	map.terrain.heights="edited"
	check(not Layout.place(map,true),"do not build on sculpted terrain")
	map=sample()
	map.objects[0].position=[1000,0,0]
	check(not Layout.place(map,true),"do not force modified layout")
	var file: String=OS.get_environment("AVALON_NIGHTLIFE_MAP")
	if file!="":
		map=JSON.parse_string(FileAccess.get_file_as_string(file))
		check(Layout.place(map,true),"actual upstream map geometry, water and road clearance")
	var world=World.new()
	var player:Dictionary={}
	var d:Dictionary={}
	var seen:Dictionary={}
	for row in Cut.long_cut():
		if row.has("landmark"):seen[row.landmark]=true
	for id in N.STOPS:
		var key:String=N.STOPS[id][0]
		var site=Site.new()
		site.uid=N.uid(key)
		site.asset_id="@site/Landmark/"+key
		world.objects[site.uid]=site
		check(seen.has(key),"opening features "+key)
		check(N.scene(world,id,Scenes.row(id))[0]==N.STOPS[id][1],"exact venue name "+key)
		check(N.credit(player,site.uid,key,site.asset_id),"prior native completion")
		N.prepare(d,player,id,world)
		check(not N.ready(d,player,id,site.uid),"no old result reused")
		check(not N.credit(player,site.uid,key,"@site/Landmark/Regent"),"wrong asset refused")
		check(N.credit(player,site.uid,key,site.asset_id),"new correct completion")
		check(N.ready(d,player,id,site.uid),"fresh correct completion")
		check(not N.ready(d,player,id,"another_site"),"wrong uid refused")
		N.prepare(d,player,id,world)
		check(N.ready(d,player,id,site.uid),"baseline persists on repeated tick")
		site.missing=true
		check(N.scene(world,id,Scenes.row(id))[0]=="Neon Mile","missing model has explicit archive route")
		site.missing=false
	var moved=Site.new()
	moved.uid="custom_Mile"
	moved.asset_id="@site/Landmark/Mile"
	world.objects.erase("avalon_Mile")
	world.objects[moved.uid]=moved
	check(N.venue(world,"X05_O02")==moved,"reuse an existing custom placement")
	print("Nightlife: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
