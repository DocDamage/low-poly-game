extends RefCounted
## Native helper for the packaged local files. No plugin or Internet required.
const BASE := "res://CityRadioPack/"
var assets: Dictionary = {}
var stations: Array = []

func load_pack() -> bool:
	var catalog: Variant = JSON.parse_string(FileAccess.get_file_as_string(BASE + "Catalog.json"))
	var definitions: Variant = JSON.parse_string(FileAccess.get_file_as_string(BASE + "Stations.json"))
	if not catalog is Dictionary or not definitions is Dictionary:
		push_error("CityRadioPack: catalog unavailable or invalid")
		return false
	assets.clear()
	for entry: Variant in catalog.get("assets", []):
		if entry is Dictionary:
			assets[String(entry.get("id", ""))] = entry
	stations = definitions.get("stations", [])
	return not assets.is_empty() and not stations.is_empty()

func get_asset(id: String) -> Dictionary:
	return assets.get(id, {})

func get_station(id: String) -> Dictionary:
	for station: Dictionary in stations:
		if station.get("id") == id:
			return station
	return {}

func load_audio(id: String) -> AudioStream:
	var info := get_asset(id)
	if info.is_empty():
		return null
	var path := BASE + String(info.get("path", ""))
	if not ResourceLoader.exists(path):
		push_warning("CityRadioPack: missing " + path)
		return null
	return ResourceLoader.load(path) as AudioStream

func get_event_clips(event_kind: String) -> Array[String]:
	var found: Array[String] = []
	for id: String in assets:
		var entry := get_asset(id)
		if entry.get("trigger") == event_kind and "event_only" in entry.get("tags", []):
			found.append(id)
	return found
