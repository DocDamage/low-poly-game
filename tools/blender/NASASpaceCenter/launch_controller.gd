extends Node3D
## Companion Godot 4 launch controller for NASA_WorkingRocket_And_LaunchPad.glb.
## Plays the embedded glTF RocketLaunchSequence animation on input/trigger
## or drives countdown -> umbilical retract -> ignition -> liftoff -> stage separation.

@export var animation_player_path: NodePath = NodePath("AnimationPlayer")
@export var launch_action_name: String = "RocketLaunchSequence"
@export var trigger_key: Key = KEY_SPACE

var _launched: bool = false

@onready var anim_player: AnimationPlayer = get_node_or_null(animation_player_path)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == trigger_key:
		if not _launched:
			trigger_launch()
		else:
			reset_to_pad()


func trigger_launch() -> void:
	_launched = true
	if anim_player and anim_player.get_animation_list().size() > 0:
		var anim_name: String = launch_action_name if anim_player.has_animation(launch_action_name) else anim_player.get_animation_list()[0]
		anim_player.play(anim_name)


func reset_to_pad() -> void:
	_launched = false
	if anim_player and anim_player.get_animation_list().size() > 0:
		var anim_name: String = launch_action_name if anim_player.has_animation(launch_action_name) else anim_player.get_animation_list()[0]
		anim_player.play(anim_name)
		anim_player.seek(0.0, true)
		anim_player.stop()
