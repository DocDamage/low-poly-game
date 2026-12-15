class_name BendKeeper
extends Node
## Keeps road tiles that rest on the ground bent over it (MeshBender), so a road
## follows the hills when the ground under it is sculpted, dug out or levelled. A
## tile rests when it stands at the height of the ground under its middle (the road
## layer's rule, see BuilderWorld.CENTRE_LAYERS); one raised on purpose (PgUp)
## stays rigid, and so does one on level ground.
##
## A change only marks the tiles it touches. They are bent a few at a time each frame
## (BUDGET_MS), from whatever the ground and the tile are by then, so the order of an
## undo step's parts (ground first or objects first) does not matter.

const LAYERS := ["road"]
const BUDGET_MS := 6.0
const TOLERANCE := 0.03            # metres off the ground that still count as resting

var world: BuilderWorld
var _dirty := {}                   # uid -> true


func _ready() -> void:
	set_process(false)


## Looks at the object again soon (if it is a road tile, or bent).
func mark(o: PlacedObject) -> void:
	if o != null and (LAYERS.has(o.layer) or o.bent):
		_dirty[o.uid] = true
		set_process(true)


## Looks again at every road tile over a world rectangle (after the ground changed there).
func mark_area(r: Rect2) -> void:
	for o in world.query_aabb(AABB(Vector3(r.position.x, -1.0e6, r.position.y), Vector3(r.size.x, 2.0e6, r.size.y))):
		mark(o)


func pending() -> int:
	return _dirty.size()


func _process(_delta: float) -> void:
	if _dirty.is_empty():
		set_process(false)
		return
	var t0 := Time.get_ticks_usec()
	for uid in _dirty.keys():
		_dirty.erase(uid)
		var o := world.get_object(uid)
		if o:
			update(o)
		if Time.get_ticks_usec() - t0 > BUDGET_MS * 1000.0:
			break


## Bends (or straightens) every marked tile now.
func flush() -> void:
	var all := _dirty.keys()
	_dirty.clear()
	for uid in all:
		var o := world.get_object(uid)
		if o:
			update(o)


## Bends the tile over the ground if it follows it, else makes it rigid again.
func update(o: PlacedObject) -> void:
	if not o.loaded:
		return                      # bent once its model is built (model_loaded)
	var base: Variant = follow_base(o)
	if base == null:
		o.unbend()
	else:
		o.bend_over(world.terrain, float(base))


## The ground's height under the middle of a road tile that rests on the ground,
## else null.
func rest_base(o: PlacedObject) -> Variant:
	if not LAYERS.has(o.layer):
		return null
	if o.transform.basis.y.normalized().dot(Vector3.UP) < 0.999:
		return null                 # tilted by hand: leave it as it is
	var h := world.terrain.height_at(BuilderWorld.footprint_rect(o).get_center())
	var dy := o.position.y - h
	if absf(dy) > TOLERANCE and absf(dy - world.place_height) > TOLERANCE:
		return null
	return h


## Like rest_base, but null where the ground under the tile is level (nothing to bend).
func follow_base(o: PlacedObject) -> Variant:
	if world.terrain.flat:
		return null
	var base: Variant = rest_base(o)
	if base == null:
		return null
	var t := world.terrain
	var span := t.range_in(t.cells_of(BuilderWorld.footprint_rect(o).grow(t.cell_size())))
	return base if span.y - span.x > 0.005 else null
