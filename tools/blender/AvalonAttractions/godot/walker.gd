extends CharacterBody3D
var gravity := 9.81
var camera: Camera3D
var pitch := 0.0
const Parkour=preload("res://addons/new_avalon_attractions/parkour.gd")
var parkour:Node

func _ready() -> void:
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.32
	capsule.height = 1.72
	shape.shape = capsule
	shape.position.y = 0.86
	add_child(shape)
	parkour=Parkour.new();add_child(parkour);parkour.setup(self,shape)
	camera = Camera3D.new()
	camera.position.y = 1.65
	camera.current = true
	add_child(camera)
	floor_snap_length = 0.35
	floor_max_angle = deg_to_rad(55)
	platform_floor_layers = 0xffffffff

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		rotate_y(-event.relative.x * 0.0025)
		pitch = clampf(pitch - event.relative.y * 0.0025, -1.45, 1.45)
		camera.rotation.x = pitch

func _physics_process(delta: float) -> void:
	var movement := Vector3(
		float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)), 0,
		float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	var direction := basis * movement.normalized()
	var jump := Input.is_physical_key_pressed(KEY_SPACE)
	var sprint := Input.is_physical_key_pressed(KEY_SHIFT)
	var duck := Input.is_physical_key_pressed(KEY_CTRL)
	if parkour.update(delta,direction,-global_transform.basis.z,jump,sprint,duck):
		move_and_slide()
		return
	camera.position.y=move_toward(camera.position.y,1.0 if parkour.crouched else 1.65,delta*5)
	var speed:=2.4 if parkour.crouched else (8.0 if sprint and parkour.stamina>0 else 5.0)
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	if is_on_floor():
		if Input.is_physical_key_pressed(KEY_SPACE): velocity.y = 4.5
	else:
		velocity.y -= gravity * delta
	move_and_slide()
