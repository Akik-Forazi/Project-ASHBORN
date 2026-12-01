class_name SettingsOverlay
extends MenuOverlay

## Working settings panel. Only engine-level settings the current project
## supports: display mode, vsync, master bus volume. Every change applies
## immediately and is persisted to user://settings.cfg. No save system is
## fabricated here.

var _store: SettingsStore
var _mode_option: OptionButton
var _vsync_check: CheckButton
var _volume_slider: HSlider
var _volume_value: Label


func _title_text() -> String:
	return "Settings"


func _build_content(box: VBoxContainer) -> void:
	_store = SettingsStore.new()
	_store.load_settings()

	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 28)
	grid.add_theme_constant_override("v_separation", 18)
	box.add_child(grid)

	grid.add_child(_field_label("Display mode"))
	_mode_option = OptionButton.new()
	_mode_option.add_item("Windowed", 0)
	_mode_option.add_item("Fullscreen", 1)
	_mode_option.add_item("Exclusive fullscreen", 2)
	_mode_option.selected = _store.display_mode
	_mode_option.custom_minimum_size = Vector2(240, 0)
	_mode_option.item_selected.connect(_on_display_mode_selected)
	grid.add_child(_mode_option)

	grid.add_child(_field_label("VSync"))
	_vsync_check = CheckButton.new()
	_vsync_check.button_pressed = _store.vsync_enabled
	_vsync_check.toggled.connect(_on_vsync_toggled)
	grid.add_child(_vsync_check)

	grid.add_child(_field_label("Master volume"))
	var volume_row := HBoxContainer.new()
	volume_row.add_theme_constant_override("separation", 12)
	_volume_slider = HSlider.new()
	_volume_slider.min_value = 0.0
	_volume_slider.max_value = 100.0
	_volume_slider.step = 1.0
	_volume_slider.value = _store.master_volume
	_volume_slider.custom_minimum_size = Vector2(220, 0)
	_volume_slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_volume_slider.value_changed.connect(_on_volume_changed)
	volume_row.add_child(_volume_slider)
	_volume_value = Label.new()
	_volume_value.text = "%d%%" % int(_store.master_volume)
	_volume_value.add_theme_font_size_override("font_size", 18)
	_volume_value.add_theme_color_override("font_color", MenuTheme.TEXT_SECONDARY)
	volume_row.add_child(_volume_value)
	grid.add_child(volume_row)

	var note := Label.new()
	note.text = "Changes apply immediately and persist between sessions."
	note.add_theme_font_size_override("font_size", 14)
	note.add_theme_color_override("font_color", Color(MenuTheme.TEXT_SECONDARY, 0.8))
	box.add_child(note)


func _field_label(text_value: String) -> Label:
	var label := Label.new()
	label.text = text_value
	label.add_theme_font_size_override("font_size", 20)
	label.add_theme_color_override("font_color", MenuTheme.TEXT_SECONDARY)
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return label


func _on_display_mode_selected(index: int) -> void:
	_store.display_mode = index
	_store.apply()
	_store.save_settings()


func _on_vsync_toggled(pressed: bool) -> void:
	_store.vsync_enabled = pressed
	_store.apply()
	_store.save_settings()


func _on_volume_changed(value: float) -> void:
	_store.master_volume = value
	_volume_value.text = "%d%%" % int(value)
	_store.apply()
	_store.save_settings()
