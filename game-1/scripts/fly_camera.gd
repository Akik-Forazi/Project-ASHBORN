extends Node3D

## Free-fly inspection camera — no player character, no physics body.
## F toggles fly mode. WASD moves, mouse looks, Space/Ctrl goes up/down,
## Shift sprints, Esc releases the mouse.

@export var fly_speed: float = 90.0
@export var sprint_multiplier: float = 4.0
@export var look_sensitivity: float = 0.0022

var _camera: Camera3D
var _keys := {}
var _fly_enabled := true
var _yaw := 0.0
var _pitch := 0.0
var _hint: Label

func _ready() -> void:
	_camera = get_node_or_null("Camera3D") as Camera3D
	if _camera == null:
		_camera = Camera3D.new()
		_camera.name = "Camera3D"
		add_child(_camera)
	_camera.current = true
	_yaw = rotation.y
	_pitch = rotation.x
	Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_make_hint()

func _make_hint() -> void:
	var layer := CanvasLayer.new()
	layer.name = "ControlHint"
	add_child(layer)
	_hint = Label.new()
	_hint.text = "FREE FLY  ·  WASD MOVE  ·  MOUSE LOOK  ·  SPACE/CTRL UP-DOWN  ·  SHIFT SPRINT  ·  F TOGGLE FLY  ·  ESC RELEASE MOUSE"
	_hint.add_theme_font_size_override("font_size", 14)
	_hint.add_theme_color_override("font_color", Color(0.9, 0.93, 1.0))
	_hint.position = Vector2(18, 16)
	layer.add_child(_hint)

func _input(event: InputEvent) -> void:
	if event is InputEventKey:
		if event.pressed:
			_keys[event.keycode] = true
			if event.keycode == KEY_F and not event.echo:
				_fly_enabled = not _fly_enabled
				if _hint:
					_hint.text = ("FREE FLY ON" if _fly_enabled else "FREE FLY OFF (F to resume)") + \
						"  ·  WASD MOVE  ·  MOUSE LOOK  ·  SPACE/CTRL UP-DOWN  ·  SHIFT SPRINT  ·  ESC RELEASE MOUSE"
			if event.keycode == KEY_ESCAPE:
				Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			_keys[event.keycode] = false
	elif event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_yaw -= event.relative.x * look_sensitivity
		_pitch -= event.relative.y * look_sensitivity
		_pitch = clampf(_pitch, -1.5, 1.5)
		rotation = Vector3(_pitch, _yaw, 0.0)

func _process(delta: float) -> void:
	if not _fly_enabled:
		return
	var forward := -_camera.global_transform.basis.z
	var right := _camera.global_transform.basis.x
	var direction := Vector3.ZERO
	if _keys.get(KEY_W, false):
		direction += forward
	if _keys.get(KEY_S, false):
		direction -= forward
	if _keys.get(KEY_D, false):
		direction += right
	if _keys.get(KEY_A, false):
		direction -= right
	if _keys.get(KEY_SPACE, false):
		direction += Vector3.UP
	if _keys.get(KEY_CTRL, false):
		direction -= Vector3.UP
	if direction.length_squared() > 0.0:
		direction = direction.normalized()
		var speed := fly_speed
		if _keys.get(KEY_SHIFT, false):
			speed *= sprint_multiplier
		global_position += direction * speed * delta
