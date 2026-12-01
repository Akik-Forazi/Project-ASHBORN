class_name NoticeOverlay
extends MenuOverlay

## Small informational dialog (used by New Game while no gameplay entry scene
## exists). Set `notice_title` / `notice_text` before the node enters the
## tree; the content is built once in _ready.

var notice_title := "Notice"
var notice_text := ""


func _init() -> void:
	back_label_text = "OK  (Esc)"


func _title_text() -> String:
	return notice_title


func _build_content(box: VBoxContainer) -> void:
	var label := Label.new()
	label.text = notice_text
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size = Vector2(480, 0)
	label.add_theme_font_size_override("font_size", 20)
	label.add_theme_color_override("font_color", MenuTheme.TEXT_SECONDARY)
	box.add_child(label)
