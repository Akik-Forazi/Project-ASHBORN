class_name MenuTheme
extends RefCounted

## Typography and color constants for the cinematic menu: full-screen
## backdrop, left-aligned plain-text list, no boxed buttons. Deep charcoal,
## blue-black surfaces, muted steel tones, restrained cool-blue highlights.

const TEXT_PRIMARY := Color("f2f5f8") # selected / focused items
const TEXT_NORMAL := Color("b9c2cc") # idle items
const TEXT_DIM := Color("7e8894") # headers, hints, footer, values
const TEXT_DISABLED := Color("59626d") # Continue with no save system
const MARKER_COLOR := Color("a9cadd") # selection bar
const ACCENT := Color("8fb6cc") # rules and quiet highlights

const ITEM_FONT_SIZE := 34
const SUB_FONT_SIZE := 24
const HEADER_FONT_SIZE := 20
const LOCKUP_FONT_SIZE := 30
const FOOTER_FONT_SIZE := 13

const LEFT_MARGIN := 110.0
const ROW_SEPARATION := 10.0


static func make_redaction_bars(bar_height: float) -> HBoxContainer:
	## The three blocks of the public "PROJECT-" designation, drawn as
	## geometry so the title never depends on font glyph coverage. The true
	## franchise name must never appear in player-facing UI.
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	var bar_box := StyleBoxFlat.new()
	bar_box.bg_color = Color("04060a")
	bar_box.border_color = Color("39424e")
	bar_box.set_border_width_all(1)
	bar_box.set_corner_radius_all(2)
	for _i in 3:
		var bar := Panel.new()
		bar.add_theme_stylebox_override("panel", bar_box)
		bar.custom_minimum_size = Vector2(bar_height * 0.85, bar_height)
		row.add_child(bar)
	return row
