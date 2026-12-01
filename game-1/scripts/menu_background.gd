class_name MenuBackground
extends Control

## Full-screen cinematic backdrop: a generated still of a Korean industrial
## waterfront before dawn, drifting very slowly, with a darkening grade, a
## bottom gradient for list legibility, and a soft vignette. 2D only — no
## video and no real-time 3D, safe for integrated graphics.

const TEXTURE_PATH := "res://assets/backgrounds/menu_waterfront.jpg"
const OVERSCAN := 40.0
const DRIFT_AMPLITUDE := Vector2(14.0, 9.0)
const DRIFT_SPEED := 0.05

var _time := 0.0
var _photo: TextureRect


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE

	var texture := load(TEXTURE_PATH)
	if texture != null:
		_photo = TextureRect.new()
		_photo.texture = texture
		_photo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_photo.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		_photo.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_photo)
		_photo.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_photo.offset_left = -OVERSCAN
		_photo.offset_top = -OVERSCAN
		_photo.offset_right = OVERSCAN
		_photo.offset_bottom = OVERSCAN
	else:
		push_warning("Menu background texture missing; using flat fallback.")
		var fallback := ColorRect.new()
		fallback.color = Color("0a0f16")
		fallback.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(fallback)
		fallback.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var grade := ColorRect.new()
	grade.color = Color(0.0, 0.02, 0.05, 0.30)
	grade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(grade)
	grade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_make_bottom_gradient()
	_make_vignette()


func _process(delta: float) -> void:
	_time += delta
	if _photo != null:
		_photo.position = Vector2(
			-OVERSCAN + sin(_time * DRIFT_SPEED * TAU) * DRIFT_AMPLITUDE.x,
			-OVERSCAN + sin(_time * DRIFT_SPEED * 0.8 * TAU) * DRIFT_AMPLITUDE.y
		)


func _make_bottom_gradient() -> TextureRect:
	var gradient := Gradient.new()
	gradient.set_offset(0, 0.0)
	gradient.set_color(0, Color(0.0, 0.0, 0.0, 0.0))
	gradient.set_offset(1, 1.0)
	gradient.set_color(1, Color(0.0, 0.0, 0.02, 0.78))
	var tex := GradientTexture2D.new()
	tex.gradient = gradient
	tex.fill_from = Vector2(0.0, 0.0)
	tex.fill_to = Vector2(0.0, 1.0)

	var rect := TextureRect.new()
	rect.texture = tex
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_SCALE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(rect)
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	rect.anchor_top = 0.42
	rect.offset_top = 0.0
	return rect


func _make_vignette() -> TextureRect:
	var gradient := Gradient.new()
	gradient.set_offset(0, 0.0)
	gradient.set_color(0, Color(0.0, 0.0, 0.0, 0.0))
	gradient.set_offset(1, 1.0)
	gradient.set_color(1, Color(0.0, 0.0, 0.01, 0.5))
	var tex := GradientTexture2D.new()
	tex.gradient = gradient
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.46)
	tex.fill_to = Vector2(0.5, 1.15)
	tex.width = 256
	tex.height = 256

	var rect := TextureRect.new()
	rect.texture = tex
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_SCALE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(rect)
	rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return rect
