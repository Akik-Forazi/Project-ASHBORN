class_name MenuTheme
extends RefCounted

## Shared look for the main menu: flat charcoal surfaces, thin steel-blue
## accents, no heavy effects. Built in code so no binary theme assets are
## needed.

const BG := Color("0e1217")
const BG_GRADIENT_TOP := Color("1a222c")
const PANEL_BORDER := Color("2a3441")
const BUTTON_BG := Color("141922")
const BUTTON_BG_HOVER := Color("1b232e")
const BUTTON_BG_PRESSED := Color("10151d")
const BUTTON_BORDER := Color("262e3a")
const ACCENT := Color("7fa8bf")
const TEXT_PRIMARY := Color("d9dee6")
const TEXT_SECONDARY := Color("8b95a3")
const TEXT_DISABLED := Color("57606c")
const REDACTION_BAR := Color("04060a")
const REDACTION_BAR_BORDER := Color("39424e")


static func build() -> Theme:
	var theme := Theme.new()
	var normal := _box(BUTTON_BG, BUTTON_BORDER, 1)
	var hover := _box(BUTTON_BG_HOVER, ACCENT, 1)
	var pressed := _box(BUTTON_BG_PRESSED, ACCENT, 1)
	var focus := _box(BUTTON_BG, ACCENT, 2)
	var disabled := _box(BUTTON_BG, BUTTON_BORDER, 1)
	for button_type in ["Button", "OptionButton"]:
		theme.set_stylebox("normal", button_type, normal)
		theme.set_stylebox("hover", button_type, hover)
		theme.set_stylebox("pressed", button_type, pressed)
		theme.set_stylebox("focus", button_type, focus)
		theme.set_stylebox("disabled", button_type, disabled)
		theme.set_color("font_color", button_type, TEXT_PRIMARY)
		theme.set_color("font_hover_color", button_type, Color.WHITE)
		theme.set_color("font_pressed_color", button_type, TEXT_PRIMARY)
		theme.set_color("font_focus_color", button_type, TEXT_PRIMARY)
		theme.set_color("font_disabled_color", button_type, TEXT_DISABLED)
		theme.set_font_size("font_size", button_type, 24)

	var panel := StyleBoxFlat.new()
	panel.bg_color = Color("151b23")
	panel.border_color = PANEL_BORDER
	panel.set_border_width_all(1)
	panel.set_corner_radius_all(6)
	panel.set_content_margin_all(24)
	theme.set_stylebox("panel", "PanelContainer", panel)
	return theme


static func _box(bg: Color, border: Color, border_width: int) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = bg
	box.border_color = border
	box.set_border_width_all(border_width)
	box.set_corner_radius_all(3)
	box.set_content_margin_all(12)
	return box


static func make_redaction_bars(bar_height: float) -> HBoxContainer:
	## The three blocks of the public "PROJECT-" designation, drawn as
	## geometry so the title never depends on font glyph coverage. The true
	## franchise name must never appear in player-facing UI.
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	var bar_box := StyleBoxFlat.new()
	bar_box.bg_color = REDACTION_BAR
	bar_box.border_color = REDACTION_BAR_BORDER
	bar_box.set_border_width_all(1)
	bar_box.set_corner_radius_all(2)
	for _i in 3:
		var bar := Panel.new()
		bar.add_theme_stylebox_override("panel", bar_box)
		bar.custom_minimum_size = Vector2(bar_height * 0.85, bar_height)
		row.add_child(bar)
	return row
