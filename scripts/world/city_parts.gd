extends RefCounted
## Blender lot modules with normalized bounds. Stable IDs keep these portable in saved worlds.
const Landmarks=preload("res://scripts/world/landmarks.gd")
const COLORS := {
	"Driveway": "aba9a0",
	"Parking": "535962",
	"Stripe": "f8f0ca",
	"Sidewalk": "c5c1b6",
	"Field": "a1ae47",
	"Crops": "d4ba57",
	"Dock": "986f48",
	"Fence": "eee7d8",
	"Letterbox": "c94c45",
	"Post": "6e5647",
	"Access road": "ad8059",
	"Pool": "38bdcf", "Stone": "efdfbf", "Shed": "a05438", "Roof": "314551",
	"Plant": "43885b", "Petals": "ff9955", "Canvas": "e75d42", "Display": "ffc46b",
	"Lawn": "82ae62",
	"Foundation": "837e78"
}


static func entry(id: String) -> Dictionary:
	if id.begins_with(Landmarks.PREFIX):return Landmarks.asset(id)
	if not id.begins_with("@site/"):
		return {}
	var label := id.trim_prefix("@site/")
	if not COLORS.has(label):
		return {}
	return {
		"id": id, "name": label, "size": [1, 1, 1], "layer": "prop", "category": "Props", "pack": "City details"
	}


static func scene(label: String) -> PackedScene:
	var root := Node3D.new()
	var part := MeshInstance3D.new()
	var module:String={"Driveway":"Drive","Fence":"Fence0"}.get(label,label)
	if module in ["Drive","Sidewalk","Dock","Field","Roof","Fence0","Crops","Letterbox","Plant","Petals","Pool","Shed","Display"]:
		part.mesh=load("res://scenes/street/Lot"+module+".res")
	else:
		part.mesh=preload("res://scenes/street/Panel.res").duplicate()
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=Color(COLORS[label])
		part.mesh.surface_set_material(0,mat)
	part.position.y = 0.5
	root.add_child(part)
	part.owner = root
	var result := PackedScene.new()
	result.pack(root)
	root.free()
	return result
