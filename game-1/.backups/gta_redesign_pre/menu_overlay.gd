class_name MenuOverlay
extends Control

## Base for full-screen menu overlays (Settings, Credits, notices). Covers
## the menu with a dim layer, centers one panel, and reports closure through
## the `closed` signal. Escape handling lives in the main menu script so the
## topmost overlay always wins exactly once.

signal closed

var back_label_text := "Back  (Esc)"

var _content: VBoxContainer
var _back_button: Button


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false

	var dim := ColorRect.new()
	dim.color = Color(0.0, 0.0, 0.0, 0.55)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(640, 0)
	center.add_child(panel)

	_content = VBoxContainer.new()
	_content.add_theme_constant_override("separation", 12)
	panel.add_child(_content)

	var title := Label.new()
	title.text = _title_text()
	title.add_theme_font_size_override("font_size", 34)
	title.add_theme_color_override("font_color", MenuTheme.TEXT_PRIMARY)
	_content.add_child(title)

	var rule := ColorRect.new()
	rule.color = Color(MenuTheme.ACCENT, 0.45)
	rule.custom_minimum_size = Vector2(0, 2)
	_content.add_child(rule)

	_build_content(_content)

	_back_button = Button.new()
	_back_button.text = back_label_text
	_back_button.pressed.connect(close)
	_content.add_child(_back_button)


func open() -> void:
	visible = true
	_back_button.grab_focus.call_deferred()


func close() -> void:
	visible = false
	closed.emit()


func _title_text() -> String:
	return ""


func _build_content(_box: VBoxContainer) -> void:
	pass
