class_name CreditsOverlay
extends MenuOverlay

## Simple credits panel. Entries come from res://data/credits.txt so they can
## be edited without touching code: lines starting with "# " are section
## headers, blank lines are spacing, everything else is body text.

const CREDITS_PATH := "res://data/credits.txt"


func _title_text() -> String:
	return "Credits"


func _build_content(box: VBoxContainer) -> void:
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(580, 380)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)

	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 6)
	scroll.add_child(list)

	for entry in _load_entries():
		if entry.kind == "header":
			var header := Label.new()
			header.text = entry.text
			header.add_theme_font_size_override("font_size", 22)
			header.add_theme_color_override("font_color", MenuTheme.ACCENT)
			list.add_child(header)
		elif entry.kind == "gap":
			var gap := Control.new()
			gap.custom_minimum_size = Vector2(0, 10)
			list.add_child(gap)
		else:
			var body := Label.new()
			body.text = entry.text
			body.add_theme_font_size_override("font_size", 18)
			body.add_theme_color_override("font_color", MenuTheme.TEXT_SECONDARY)
			list.add_child(body)


func _load_entries() -> Array:
	var entries: Array = []
	var file := FileAccess.open(CREDITS_PATH, FileAccess.READ)
	if file == null:
		entries.append({
			"kind": "body",
			"text": "Credits list missing: %s" % CREDITS_PATH,
		})
		return entries
	while not file.eof_reached():
		var line := file.get_line()
		if line.begins_with("# "):
			entries.append({"kind": "header", "text": line.substr(2)})
		elif line.strip_edges() == "":
			entries.append({"kind": "gap", "text": ""})
		else:
			entries.append({"kind": "body", "text": line})
	return entries
