extends Control

## Main menu — cinematic left-aligned plain-text list over a full-screen
## waterfront backdrop, submenu pages replacing the list (no popup panels).
##
## Canon discipline: the player-facing title is the redacted "PROJECT-" plus
## three block bars. The true franchise name is never rendered here or
## anywhere else player-facing.
##
## Functional guards: New Game targets the intended gameplay entry scene,
## which is NOT established yet — it reports that honestly instead of
## inventing a placeholder scene. Continue stays disabled because the
## project has no save system.

const START_SCENE := "res://scenes/levels/chapter_01.tscn"
const EXPLORE_SCENE := "res://scenes/map_explorer.tscn"
const CREDITS_PATH := "res://data/credits.txt"

var _store: SettingsStore
var _ui_layer: Control
var _list_box: VBoxContainer
var _page_tween: Tween

var _stack: Array = []
var _selection := 0
var _rows: Array = []


func _ready() -> void:
	_store = SettingsStore.new()
	_store.load_settings()
	_store.apply()

	var background := MenuBackground.new()
	add_child(background)
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	_ui_layer = Control.new()
	add_child(_ui_layer)
	_ui_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_ui_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE

	_build_lockup()
	_build_list_host()
	_build_footer()
	_build_hints()

	_push_page(_root_page())

	_ui_layer.modulate.a = 0.0
	var fade := create_tween()
	fade.tween_property(_ui_layer, "modulate:a", 1.0, 0.5)


# --- pages -----------------------------------------------------------------


func _root_page() -> Dictionary:
	return {
		"id": "root",
		"title": "",
		"items": [
			{"label": "New Game", "action": _on_new_game_selected},
			{"label": "Explore Map (Free Fly)", "action": _on_explore_selected},
			{"label": "Continue", "disabled": true,
				"tooltip": "No save system is implemented yet — Continue unlocks when saves exist."},
			{"label": "Settings", "action": func() -> void: _push_page(_settings_page())},
			{"label": "Credits", "action": func() -> void: _push_page(_credits_page())},
			{"label": "Quit Game", "action": func() -> void: _push_page(_quit_page())},
		],
	}


func _settings_page() -> Dictionary:
	return {
		"id": "settings",
		"title": "Settings",
		"items": [
			{"label": "Display Mode", "value": _value_display_mode, "adjust": _adjust_display_mode},
			{"label": "VSync", "value": _value_vsync, "adjust": _adjust_vsync},
			{"label": "Master Volume", "value": _value_volume, "adjust": _adjust_volume},
			{"label": "Back", "action": _pop_page},
		],
	}


func _credits_page() -> Dictionary:
	var body: Array = []
	for entry in _load_credit_entries():
		body.append(entry)
	return {
		"id": "credits",
		"title": "Credits",
		"body": body,
		"items": [{"label": "Back", "action": _pop_page}],
	}


func _notice_page() -> Dictionary:
	return {
		"id": "notice",
		"title": "New Game",
		"body": [
			{"kind": "body",
				"text": "No gameplay entry scene is established in this project yet, so there is nothing to start."},
			{"kind": "body",
				"text": "New Game will launch the opening chapter once its scene exists at %s." % START_SCENE},
			{"kind": "gap", "text": ""},
		],
		"items": [{"label": "Understood", "action": _pop_page}],
	}


func _quit_page() -> Dictionary:
	return {
		"id": "quit",
		"title": "Quit Game",
		"body": [{"kind": "body", "text": "Quit to desktop?"}],
		"items": [
			{"label": "Yes", "action": func() -> void: get_tree().quit()},
			{"label": "No", "action": _pop_page},
		],
	}


# --- settings values and adjustments ---------------------------------------


func _value_display_mode() -> String:
	return String(SettingsStore.MODE_NAMES[_store.display_mode])


func _value_vsync() -> String:
	return "On" if _store.vsync_enabled else "Off"


func _value_volume() -> String:
	return "%d%%" % int(round(_store.master_volume))


func _adjust_display_mode(dir: int) -> void:
	_store.display_mode = wrapi(_store.display_mode + dir, 0, SettingsStore.MODE_NAMES.size())
	_store.apply()
	_store.save_settings()


func _adjust_vsync(dir: int) -> void:
	if dir == 0:
		return
	_store.vsync_enabled = not _store.vsync_enabled
	_store.apply()
	_store.save_settings()


func _adjust_volume(dir: int) -> void:
	_store.master_volume = clampf(_store.master_volume + 5.0 * dir, 0.0, 100.0)
	_store.apply()
	_store.save_settings()


# --- page stack and rendering ----------------------------------------------


func _push_page(page: Dictionary) -> void:
	_stack.append(page)
	_selection = _first_enabled_index(page)
	_render_page()


func _pop_page() -> void:
	if _stack.size() <= 1:
		return
	_stack.pop_back()
	_selection = _first_enabled_index(_stack.back())
	_render_page()


func _current_page() -> Dictionary:
	return _stack.back()


func _first_enabled_index(page: Dictionary) -> int:
	var items: Array = page["items"]
	for i in items.size():
		if not items[i].get("disabled", false):
			return i
	return 0


func _render_page() -> void:
	for child in _list_box.get_children():
		child.queue_free()
	_rows.clear()

	var page: Dictionary = _current_page()

	if String(page.get("title", "")) != "":
		var header := Label.new()
		header.text = String(page["title"]).to_upper()
		header.add_theme_font_size_override("font_size", MenuTheme.HEADER_FONT_SIZE)
		header.add_theme_color_override("font_color", MenuTheme.TEXT_DIM)
		header.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_list_box.add_child(header)
		var header_gap := Control.new()
		header_gap.custom_minimum_size = Vector2(0, 8)
		header_gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_list_box.add_child(header_gap)

	for entry in page.get("body", []):
		_list_box.add_child(_make_body_label(entry))

	var items: Array = page["items"]
	for i in items.size():
		_list_box.add_child(_make_row(items[i], i))

	_apply_selection_visuals()

	if _page_tween != null and _page_tween.is_valid():
		_page_tween.kill()
	_list_box.modulate.a = 0.0
	_page_tween = create_tween()
	_page_tween.tween_property(_list_box, "modulate:a", 1.0, 0.15)


func _make_body_label(entry: Dictionary) -> Control:
	if entry["kind"] == "gap":
		var gap := Control.new()
		gap.custom_minimum_size = Vector2(0, 10)
		gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return gap
	var label := Label.new()
	label.text = String(entry["text"])
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if entry["kind"] == "header":
		label.add_theme_font_size_override("font_size", 22)
		label.add_theme_color_override("font_color", MenuTheme.ACCENT)
	else:
		label.add_theme_font_size_override("font_size", 20)
		label.add_theme_color_override("font_color", MenuTheme.TEXT_NORMAL)
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		label.custom_minimum_size = Vector2(560, 0)
	return label


func _make_row(item: Dictionary, index: int) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	row.mouse_filter = Control.MOUSE_FILTER_PASS
	row.tooltip_text = String(item.get("tooltip", ""))

	var marker := ColorRect.new()
	marker.color = MenuTheme.MARKER_COLOR
	marker.custom_minimum_size = Vector2(3, 30)
	marker.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	marker.visible = false
	marker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(marker)

	var label := Label.new()
	label.text = String(item["label"]).to_upper()
	label.add_theme_font_size_override("font_size", MenuTheme.ITEM_FONT_SIZE)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(label)

	var value_label: Label = null
	if item.has("value"):
		var spacer := Control.new()
		spacer.custom_minimum_size = Vector2(34, 0)
		spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(spacer)

		row.add_child(_make_arrow("<", func() -> void: _adjust_row(index, -1)))

		value_label = Label.new()
		value_label.text = item["value"].call()
		value_label.add_theme_font_size_override("font_size", MenuTheme.SUB_FONT_SIZE)
		value_label.custom_minimum_size = Vector2(120, 0)
		value_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(value_label)

		row.add_child(_make_arrow(">", func() -> void: _adjust_row(index, 1)))

	row.mouse_entered.connect(_on_row_hovered.bind(index))
	row.gui_input.connect(_on_row_input.bind(index))

	_rows.append({
		"marker": marker,
		"label": label,
		"value_label": value_label,
		"item": item,
	})
	return row


func _make_arrow(glyph: String, handler: Callable) -> Label:
	var arrow := Label.new()
	arrow.text = glyph
	arrow.add_theme_font_size_override("font_size", MenuTheme.SUB_FONT_SIZE)
	arrow.add_theme_color_override("font_color", MenuTheme.TEXT_DIM)
	arrow.custom_minimum_size = Vector2(22, 0)
	arrow.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	arrow.mouse_filter = Control.MOUSE_FILTER_STOP
	arrow.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	arrow.gui_input.connect(_on_arrow_input.bind(handler))
	return arrow


# --- selection, input, activation ------------------------------------------


func _apply_selection_visuals() -> void:
	for i in _rows.size():
		var row: Dictionary = _rows[i]
		var item: Dictionary = row["item"]
		var disabled: bool = item.get("disabled", false)
		var selected: bool = i == _selection and not disabled
		row["marker"].visible = selected
		(row["label"] as Label).add_theme_color_override(
			"font_color",
			MenuTheme.TEXT_PRIMARY if selected
			else (MenuTheme.TEXT_DISABLED if disabled else MenuTheme.TEXT_NORMAL)
		)
		if row["value_label"] != null:
			(row["value_label"] as Label).add_theme_color_override(
				"font_color",
				MenuTheme.TEXT_PRIMARY if selected else MenuTheme.TEXT_DIM
			)


func _move_selection(dir: int) -> void:
	if _rows.is_empty():
		return
	var items: Array = _current_page()["items"]
	var count := items.size()
	for _step in count:
		_selection = wrapi(_selection + dir, 0, count)
		if not items[_selection].get("disabled", false):
			break
	_apply_selection_visuals()


func _activate_selected() -> void:
	if _rows.is_empty():
		return
	var item: Dictionary = _rows[_selection]["item"]
	if item.get("disabled", false):
		return
	if item.has("value"):
		_adjust_row(_selection, 1)
	elif item.has("action"):
		item["action"].call()


func _adjust_selected(dir: int) -> void:
	if _rows.is_empty():
		return
	_adjust_row(_selection, dir)


func _adjust_row(index: int, dir: int) -> void:
	var item: Dictionary = _rows[index]["item"]
	if not item.has("adjust"):
		return
	item["adjust"].call(dir)
	var value_label: Label = _rows[index]["value_label"]
	if value_label != null:
		value_label.text = item["value"].call()


func _on_row_hovered(index: int) -> void:
	var item: Dictionary = _rows[index]["item"]
	if item.get("disabled", false) or index == _selection:
		return
	_selection = index
	_apply_selection_visuals()


func _on_row_input(event: InputEvent, index: int) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var item: Dictionary = _rows[index]["item"]
		if item.get("disabled", false):
			return
		if item.has("value"):
			_adjust_row(index, 1)
		elif item.has("action"):
			item["action"].call()


func _on_arrow_input(event: InputEvent, handler: Callable) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		handler.call()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_down"):
		_move_selection(1)
	elif event.is_action_pressed("ui_up"):
		_move_selection(-1)
	elif event.is_action_pressed("ui_accept"):
		_activate_selected()
	elif event.is_action_pressed("ui_right"):
		_adjust_selected(1)
	elif event.is_action_pressed("ui_left"):
		_adjust_selected(-1)
	elif event.is_action_pressed("ui_cancel"):
		_pop_page()
	else:
		return
	get_viewport().set_input_as_handled()


func _on_new_game_selected() -> void:
	if FileAccess.file_exists(START_SCENE):
		get_tree().change_scene_to_file(START_SCENE)
	else:
		_push_page(_notice_page())


func _on_explore_selected() -> void:
	if FileAccess.file_exists(EXPLORE_SCENE):
		get_tree().change_scene_to_file(EXPLORE_SCENE)
	else:
		_push_page(_notice_page())


func _load_credit_entries() -> Array:
	var entries: Array = []
	var file := FileAccess.open(CREDITS_PATH, FileAccess.READ)
	if file == null:
		entries.append({"kind": "body", "text": "Credits list missing: %s" % CREDITS_PATH})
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


# --- layout construction ----------------------------------------------------


func _build_lockup() -> void:
	var lockup := VBoxContainer.new()
	lockup.add_theme_constant_override("separation", 8)
	lockup.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui_layer.add_child(lockup)
	lockup.position = Vector2(MenuTheme.LEFT_MARGIN, 54.0)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 7)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lockup.add_child(row)

	var prefix := Label.new()
	prefix.text = "PROJECT-"
	prefix.add_theme_font_size_override("font_size", MenuTheme.LOCKUP_FONT_SIZE)
	prefix.add_theme_color_override("font_color", MenuTheme.TEXT_PRIMARY)
	prefix.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(prefix)

	row.add_child(MenuTheme.make_redaction_bars(MenuTheme.LOCKUP_FONT_SIZE * 0.58))

	var rule := ColorRect.new()
	rule.color = Color(MenuTheme.ACCENT, 0.5)
	rule.custom_minimum_size = Vector2(210, 2)
	rule.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lockup.add_child(rule)


func _build_list_host() -> void:
	var margin := MarginContainer.new()
	_ui_layer.add_child(margin)
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_left", int(MenuTheme.LEFT_MARGIN))
	margin.add_theme_constant_override("margin_top", 110)
	margin.add_theme_constant_override("margin_right", 110)
	margin.add_theme_constant_override("margin_bottom", 90)
	margin.mouse_filter = Control.MOUSE_FILTER_IGNORE

	_list_box = VBoxContainer.new()
	_list_box.alignment = BoxContainer.ALIGNMENT_CENTER
	_list_box.add_theme_constant_override("separation", int(MenuTheme.ROW_SEPARATION))
	_list_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margin.add_child(_list_box)


func _build_footer() -> void:
	var footer := Label.new()
	footer.text = "FRAZIYM SOFT  ·  prototype build"
	footer.add_theme_font_size_override("font_size", MenuTheme.FOOTER_FONT_SIZE)
	footer.add_theme_color_override("font_color", MenuTheme.TEXT_DIM)
	footer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui_layer.add_child(footer)
	footer.anchor_top = 1.0
	footer.anchor_bottom = 1.0
	footer.offset_left = 18.0
	footer.offset_top = -34.0
	footer.offset_bottom = -12.0


func _build_hints() -> void:
	var hints := Label.new()
	hints.text = "UP/DOWN NAVIGATE      ENTER CONFIRM      ESC BACK"
	hints.add_theme_font_size_override("font_size", MenuTheme.FOOTER_FONT_SIZE)
	hints.add_theme_color_override("font_color", Color(MenuTheme.TEXT_DIM, 0.75))
	hints.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	hints.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui_layer.add_child(hints)
	hints.anchor_left = 1.0
	hints.anchor_right = 1.0
	hints.anchor_top = 1.0
	hints.anchor_bottom = 1.0
	hints.offset_right = -18.0
	hints.offset_top = -34.0
	hints.offset_bottom = -12.0
	hints.grow_horizontal = Control.GROW_DIRECTION_BEGIN


# --- test/inspection API ----------------------------------------------------


func current_page_id() -> String:
	return String(_current_page().get("id", ""))


func current_selection_label() -> String:
	if _rows.is_empty():
		return ""
	return (_rows[_selection]["label"] as Label).text


func get_settings() -> SettingsStore:
	return _store
