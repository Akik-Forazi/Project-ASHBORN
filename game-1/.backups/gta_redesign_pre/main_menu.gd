extends Control

## Main menu for the Game 1 Godot project.
##
## Canon discipline: the player-facing franchise designation is the redacted
## "PROJECT-" plus three block bars. The true franchise name is never rendered
## here or anywhere else player-facing.
##
## New Game targets the intended gameplay entry scene, which is NOT
## established yet — the button reports that honestly instead of inventing a
## placeholder gameplay scene. Continue stays disabled because the project
## has no save system.

const START_SCENE := "res://scenes/levels/chapter_01.tscn"
const TITLE_FONT_SIZE := 56

var _new_game_button: Button
var _settings_overlay: SettingsOverlay
var _credits_overlay: CreditsOverlay
var _notice_overlay: NoticeOverlay
var _settings: SettingsStore


func _ready() -> void:
	theme = MenuTheme.build()

	_settings = SettingsStore.new()
	_settings.load_settings()
	_settings.apply()

	_build_background()

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)

	var column := VBoxContainer.new()
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	column.add_theme_constant_override("separation", 10)
	center.add_child(column)

	_build_title(column)
	_build_buttons(column)
	_build_footer()

	_settings_overlay = SettingsOverlay.new()
	add_child(_settings_overlay)
	_settings_overlay.closed.connect(_focus_first_button)

	_credits_overlay = CreditsOverlay.new()
	add_child(_credits_overlay)
	_credits_overlay.closed.connect(_focus_first_button)

	_notice_overlay = NoticeOverlay.new()
	_notice_overlay.notice_title = "Chapter unavailable"
	_notice_overlay.notice_text = (
		"No gameplay entry scene is established in this project yet, so there is nothing to start.\n"
		+ "New Game will launch \"%s\" once that scene exists." % START_SCENE
	)
	add_child(_notice_overlay)
	_notice_overlay.closed.connect(_focus_first_button)

	_focus_first_button.call_deferred()


func _build_background() -> void:
	var background := ColorRect.new()
	background.color = MenuTheme.BG
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(background)

	var gradient := Gradient.new()
	gradient.set_color(0, MenuTheme.BG_GRADIENT_TOP)
	gradient.set_color(1, Color(MenuTheme.BG_GRADIENT_TOP, 0.0))
	var gradient_texture := GradientTexture2D.new()
	gradient_texture.gradient = gradient
	gradient_texture.fill_from = Vector2(0.0, 0.0)
	gradient_texture.fill_to = Vector2(0.0, 1.0)

	var tint := TextureRect.new()
	tint.texture = gradient_texture
	tint.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tint.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tint.stretch_mode = TextureRect.STRETCH_SCALE
	tint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(tint)


func _build_title(column: VBoxContainer) -> void:
	var title_row := HBoxContainer.new()
	title_row.alignment = BoxContainer.ALIGNMENT_CENTER
	title_row.add_theme_constant_override("separation", 6)
	column.add_child(title_row)

	var prefix := Label.new()
	prefix.text = "PROJECT-"
	prefix.add_theme_font_size_override("font_size", TITLE_FONT_SIZE)
	prefix.add_theme_color_override("font_color", MenuTheme.TEXT_PRIMARY)
	title_row.add_child(prefix)

	title_row.add_child(MenuTheme.make_redaction_bars(TITLE_FONT_SIZE * 0.6))

	var rule := ColorRect.new()
	rule.color = Color(MenuTheme.ACCENT, 0.4)
	rule.custom_minimum_size = Vector2(320, 2)
	rule.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	column.add_child(rule)

	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 26)
	column.add_child(gap)


func _build_buttons(column: VBoxContainer) -> void:
	var buttons := VBoxContainer.new()
	buttons.add_theme_constant_override("separation", 14)
	column.add_child(buttons)

	_new_game_button = _menu_button(buttons, "New Game", show_new_game_notice)
	var continue_button := _menu_button(buttons, "Continue", _on_continue_pressed)
	continue_button.disabled = true
	continue_button.tooltip_text = "No save system is implemented yet — Continue unlocks when saves exist."
	_menu_button(buttons, "Settings", open_settings)
	_menu_button(buttons, "Credits", open_credits)

	var quit_gap := Control.new()
	quit_gap.custom_minimum_size = Vector2(0, 10)
	buttons.add_child(quit_gap)
	_menu_button(buttons, "Quit Game", _on_quit_pressed)


func _menu_button(parent: Container, label: String, handler: Callable) -> Button:
	var button := Button.new()
	button.text = label
	button.custom_minimum_size = Vector2(340, 52)
	button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	button.pressed.connect(handler)
	parent.add_child(button)
	return button


func _build_footer() -> void:
	var footer := Label.new()
	footer.text = "FRAZIYM SOFT  ·  prototype build"
	footer.add_theme_font_size_override("font_size", 14)
	footer.add_theme_color_override("font_color", Color(MenuTheme.TEXT_SECONDARY, 0.7))
	footer.anchor_top = 1.0
	footer.anchor_bottom = 1.0
	footer.offset_left = 16.0
	footer.offset_top = -40.0
	footer.offset_bottom = -14.0
	footer.grow_vertical = Control.GROW_DIRECTION_BEGIN
	add_child(footer)


func show_new_game_notice() -> void:
	if FileAccess.file_exists(START_SCENE):
		get_tree().change_scene_to_file(START_SCENE)
	else:
		_notice_overlay.open()


func open_settings() -> void:
	_settings_overlay.open()


func open_credits() -> void:
	_credits_overlay.open()


func close_overlays() -> void:
	for overlay: MenuOverlay in [_settings_overlay, _credits_overlay, _notice_overlay]:
		overlay.close()


func is_any_overlay_open() -> bool:
	return _settings_overlay.visible or _credits_overlay.visible or _notice_overlay.visible


func _on_continue_pressed() -> void:
	pass # Continue is disabled while no save system exists; unreachable today.


func _on_quit_pressed() -> void:
	get_tree().quit()


func _focus_first_button() -> void:
	if _new_game_button != null:
		_new_game_button.grab_focus()


func _unhandled_input(event: InputEvent) -> void:
	if not event.is_action_pressed("ui_cancel"):
		return
	if _notice_overlay.visible:
		_notice_overlay.close()
	elif _settings_overlay.visible:
		_settings_overlay.close()
	elif _credits_overlay.visible:
		_credits_overlay.close()
	else:
		return
	get_viewport().set_input_as_handled()
