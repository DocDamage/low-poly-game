extends Node3D
## Companion Godot 4 elevator controller for Area51_SurfaceComplex_And_Elevator.glb.
## Rides between Surface Level (Z=0.05) and the Underground Bunker (Z=-17.95).

@export var elevator_car_path: NodePath = NodePath("Area51_WorkingElevatorCar")
@export var surface_y: float = 0.05
@export var underground_y: float = -17.95
@export var travel_seconds: float = 3.5
@export var interact_key: Key = KEY_E

var at_underground: bool = false
var _moving: bool = false

@onready var car: Node3D = get_node_or_null(elevator_car_path)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == interact_key:
		toggle_floor()


func toggle_floor() -> void:
	if car == null or _moving:
		return
	_moving = true
	at_underground = not at_underground
	var target_y: float = underground_y if at_underground else surface_y
	var tw: Tween = create_tween()
	tw.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	tw.tween_property(car, "position:y", target_y, travel_seconds)
	tw.finished.connect(func(): _moving = false)
