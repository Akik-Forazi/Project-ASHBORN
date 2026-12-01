class_name SettingsStore
extends RefCounted

## Loads, applies and persists the engine-level settings the current project
## supports: display mode, vsync, master bus volume. This is a settings
## config, not a save system — no game progress is stored here.

const SAVE_PATH := "user://settings.cfg"
const MODE_NAMES := ["Windowed", "Borderless", "Fullscreen"]

var display_mode := 0 # index into MODE_NAMES
var vsync_enabled := true
var master_volume := 80.0 # percent


func load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SAVE_PATH) != OK:
		return
	display_mode = clampi(int(cfg.get_value("video", "display_mode", display_mode)), 0, MODE_NAMES.size() - 1)
	vsync_enabled = bool(cfg.get_value("video", "vsync_enabled", vsync_enabled))
	master_volume = clampf(float(cfg.get_value("audio", "master_volume", master_volume)), 0.0, 100.0)


func save_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("video", "display_mode", display_mode)
	cfg.set_value("video", "vsync_enabled", vsync_enabled)
	cfg.set_value("audio", "master_volume", master_volume)
	cfg.save(SAVE_PATH)


func apply() -> void:
	match display_mode:
		1:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)
		2:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
		_:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
			DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, false)
	DisplayServer.window_set_vsync_mode(
		DisplayServer.VSYNC_ENABLED if vsync_enabled else DisplayServer.VSYNC_DISABLED
	)
	var volume := clampf(master_volume / 100.0, 0.0, 1.0)
	AudioServer.set_bus_mute(0, volume <= 0.0)
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(volume, 0.0001)))
