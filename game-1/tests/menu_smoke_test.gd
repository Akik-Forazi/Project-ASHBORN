extends SceneTree

## Deterministic, state-gated smoke test for the redesigned main menu.
## Injects real ui_* action events and retries them (bounded per-step
## timeouts) until the expected state is observed, so a dropped input event
## cannot skew the run. Verifies settings changes against engine state
## (window mode, vsync, master bus) and persistence, saves screenshots to
## tests/out/<SHOT_SUBDIR>/, exits 0 on success.
## Usage (from game-1/):
##   SHOT_SUBDIR=1280x720 Godot_console.exe --path . -s res://tests/menu_smoke_test.gd --resolution 1280x720

const MENU_SCENE := "res://scenes/main_menu.tscn"
const ROOT_ORDER := ["NEW GAME", "SETTINGS", "CREDITS", "QUIT GAME"]
const SETTINGS_ORDER := ["DISPLAY MODE", "VSYNC", "MASTER VOLUME", "BACK"]

var _frames := 0
var _failures := 0
var _step := 0
var _step_start := 0


func _initialize() -> void:
	process_frame.connect(_tick)


func _tick() -> void:
	_frames += 1
	if _frames == 2:
		var err := change_scene_to_file(MENU_SCENE)
		if err != OK:
			_fail("change_scene_to_file returned %d" % err)
			quit(1)
		return
	if current_scene == null or not current_scene.has_method("current_page_id"):
		return
	if _frames - _step_start > 900:
		_fail("timeout waiting at step %d" % _step)
		_next()
		return
	_run_step()


func _next() -> void:
	_step += 1
	_step_start = _frames


func _page() -> String:
	return current_scene.current_page_id()


func _sel() -> String:
	return current_scene.current_selection_label()


func _store() -> Variant:
	return current_scene.get_settings()


func _run_step() -> void:
	match _step:
		0:
			if _page() == "root" and _frames - _step_start >= 50:
				_shot("01_root.png")
				_next()
		1:
			_nav_to("SETTINGS", ROOT_ORDER)
		2:
			if _page() == "settings":
				_check(true, "settings page opened via Enter")
				_shot("02_settings.png")
				_next()
			elif _sel() == "SETTINGS" and _frames % 8 == 0:
				_key("ui_accept")
		3:
			_nav_to("MASTER VOLUME", SETTINGS_ORDER)
		4:
			if absf(_store().master_volume - 85.0) < 0.01:
				_check(true, "volume raised to 85")
				_check(absf(AudioServer.get_bus_volume_db(0) - linear_to_db(0.85)) < 0.05, "master bus follows volume")
				_next()
			elif _frames % 8 == 0:
				_key(_vol_dir(85.0))
		5:
			if absf(_store().master_volume - 80.0) < 0.01:
				_check(true, "volume lowered back to 80")
				_next()
			elif _frames % 8 == 0:
				_key(_vol_dir(80.0))
		6:
			_nav_to("VSYNC", SETTINGS_ORDER)
		7:
			if not _store().vsync_enabled and DisplayServer.window_get_vsync_mode() == DisplayServer.VSYNC_DISABLED:
				_check(true, "vsync actually disabled")
				_next()
			elif _frames % 8 == 0:
				_key("ui_right")
		8:
			if _store().vsync_enabled and DisplayServer.window_get_vsync_mode() == DisplayServer.VSYNC_ENABLED:
				_check(true, "vsync actually re-enabled")
				_next()
			elif _frames % 8 == 0:
				_key("ui_right")
		9:
			_nav_to("DISPLAY MODE", SETTINGS_ORDER)
		10:
			if _store().display_mode == 1 \
					and DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_WINDOWED \
					and DisplayServer.window_get_flag(DisplayServer.WINDOW_FLAG_BORDERLESS):
				_check(true, "borderless mode applied")
				_next()
			elif _frames % 8 == 0:
				_key(_mode_dir(1))
		11:
			if _store().display_mode == 2 \
					and DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN:
				_check(true, "fullscreen mode applied")
				_next()
			elif _frames % 8 == 0:
				_key(_mode_dir(2))
		12:
			if _store().display_mode == 0 \
					and DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_WINDOWED \
					and not DisplayServer.window_get_flag(DisplayServer.WINDOW_FLAG_BORDERLESS):
				_check(true, "returned to windowed mode")
				_next()
			elif _frames % 8 == 0:
				_key(_mode_dir(0))
		13:
			if _page() == "root":
				_check(true, "Esc returned to root")
				_next()
			elif _frames % 8 == 0:
				_key("ui_cancel")
		14:
			_nav_to("QUIT GAME", ROOT_ORDER)
		15:
			if _page() == "quit":
				_check(true, "quit confirm opened")
				_shot("04_quit_confirm.png")
				_next()
			elif _sel() == "QUIT GAME" and _frames % 8 == 0:
				_key("ui_accept")
		16:
			if _page() == "root":
				_check(true, "Esc declined quit")
				_next()
			elif _frames % 8 == 0:
				_key("ui_cancel")
		17:
			_nav_to("CREDITS", ROOT_ORDER)
		18:
			if _page() == "credits":
				_check(true, "credits page opened")
				_shot("03_credits.png")
				_next()
			elif _sel() == "CREDITS" and _frames % 8 == 0:
				_key("ui_accept")
		19:
			if _page() == "root":
				_check(true, "Esc left credits")
				_next()
			elif _frames % 8 == 0:
				_key("ui_cancel")
		20:
			if _page() == "notice":
				_check(true, "new game notice opened (no entry scene exists)")
				_shot("05_new_game_notice.png")
				_next()
			elif _sel() == "NEW GAME" and _frames % 8 == 0:
				_key("ui_accept")
		21:
			if _page() == "root":
				_check(true, "Esc closed notice")
				_next()
			elif _frames % 8 == 0:
				_key("ui_cancel")
		22:
			var fresh := SettingsStore.new()
			fresh.load_settings()
			_check(absf(fresh.master_volume - 80.0) < 0.01, "volume persisted to disk")
			_check(fresh.vsync_enabled, "vsync state persisted to disk")
			_check(fresh.display_mode == 0, "display mode persisted to disk")
			print("SMOKE TEST DONE failures=%d" % _failures)
			quit(1 if _failures > 0 else 0)


func _nav_to(target: String, order: Array) -> void:
	var sel := _sel()
	if sel == target:
		_next()
		return
	if _frames % 8 == 0:
		_key(_nav_dir(sel, target, order))


func _nav_dir(current: String, target: String, order: Array) -> String:
	var a := order.find(current)
	var b := order.find(target)
	if a == -1 or b == -1:
		return "ui_down"
	var forward := (b - a + order.size()) % order.size()
	return "ui_down" if forward <= order.size() / 2 else "ui_up"


func _vol_dir(target: float) -> String:
	return "ui_right" if _store().master_volume < target - 0.01 else "ui_left"


func _mode_dir(target: int) -> String:
	var current := int(_store().display_mode)
	var forward := (target - current + 3) % 3
	return "ui_left" if forward == 2 else "ui_right"


func _key(action: String) -> void:
	var press := InputEventAction.new()
	press.action = action
	press.pressed = true
	Input.parse_input_event(press)
	var release := InputEventAction.new()
	release.action = action
	release.pressed = false
	Input.parse_input_event(release)


func _shot(file_name: String) -> void:
	var image := root.get_texture().get_image()
	var subdir := OS.get_environment("SHOT_SUBDIR").strip_edges()
	var out_dir := ProjectSettings.globalize_path("res://tests/out")
	if subdir != "":
		out_dir = out_dir.path_join(subdir)
	DirAccess.make_dir_recursive_absolute(out_dir)
	var path := out_dir.path_join(file_name)
	var err := image.save_png(path)
	if err != OK:
		_fail("save_png(%s) returned %d" % [file_name, err])
	else:
		print("SHOT %s %dx%d" % [file_name, image.get_width(), image.get_height()])


func _check(condition: bool, label: String) -> void:
	if condition:
		print("PASS %s" % label)
	else:
		_fail(label)


func _fail(message: String) -> void:
	_failures += 1
	print("FAIL %s" % message)
