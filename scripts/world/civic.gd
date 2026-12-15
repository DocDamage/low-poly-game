extends RefCounted

const MODELS := {
	"Power": "Zone_ (7)::Vung07_Item_028",
	"Water": "Zone_ (6)::Vung06_Item_403",
	"Waste": "Zone_ (6)::Vung06_Item_399",
	"Hospital": "Zone_ (6)::Vung06_Item_180",
	"School": "Zone_ (6)::Vung06_Item_304",
	"Transit": "roads/PLUS/gltf/BusStop1::BusStop1",
	"Park": "Zone_ (6)::Vung06_Item_279",
	"Homes": "Zone_ (7)::Vung07_Item_016",
	"Restaurant": "Cute Town Asset Pack::Building_018",
	"Fishing": "Zone_ (10)::Vung10_Item_049",
	"Industry": "Zone_ (6)::Vung06_Item_181",
	"Farm": "list1_detailed::Greenhouse",
	"Warehouse": "Ultima City/Blue Warehouse::Blue Warehouse",
	"Shop": "Zone_ (9)::Vung09_Item_035"
}
const WIDTH := {"Power":16,"Water":7,"Waste":14,"School":16,"Hospital":17,"Transit":8,"Park":2,"Homes":11,"Restaurant":10,"Fishing":8,"Industry":16,"Shop":5,"Farm":13,"Warehouse":17}

static func fit(record: Dictionary, role: String) -> void:
	if role not in ["Power","Water","Waste","School","Hospital","Transit"]:
		return
	var e := Catalog.get_asset(MODELS[role])
	if e.is_empty():
		return
	var original := Catalog.get_asset(record.asset.id)
	var old := WBUtil.arr_to_vec3(record.scale)
	var box := WBUtil.arr_to_vec3(original.size) * old
	var size := WBUtil.arr_to_vec3(e.size)
	var factor := minf(box.x / size.x, box.z / size.z)
	if record.has("parcel"):
		for i in 4:
			record.parcel[i] *= (old.x if i % 2 == 0 else old.z) / factor
	record.asset = {"id":e.id}
	record.scale = [factor,factor,factor]
	record.layer = "structure"
