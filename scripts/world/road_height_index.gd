extends RefCounted
## Bucket sampled deck heights once per road rebuild. Walk, swim and drive
## query only the cell under the player. Keep the original route order for ties.
const CELL := 24.
var buckets := {}

func rebuild(routes: Array):
	buckets.clear()
	for route in routes:
		var radius:float = route.width * .5
		for v in route.line:
			var point := Vector2(v.x,v.z)
			var a := Vector2i(((point - Vector2.ONE * radius) / CELL).floor())
			var b := Vector2i(((point + Vector2.ONE * radius) / CELL).floor())
			for z in range(a.y,b.y+1):
				for x in range(a.x,b.x+1):
					var key := Vector2i(x,z)
					if not buckets.has(key):buckets[key]=[]
					buckets[key].append(Vector4(v.x,v.y,v.z,radius))

func height_at(point:Vector2) -> Variant:
	var best := INF
	var height:Variant=null
	var key:=Vector2i((point / CELL).floor())
	for v in buckets.get(key,[]):
		var gap:=point.distance_to(Vector2(v.x,v.z))
		if gap < best and gap < v.w:
			best=gap
			height=v.y
	return height
