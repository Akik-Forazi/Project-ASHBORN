extends SceneTree

## Verifies that user:// is writable so SettingsStore persistence works.
## Usage: Godot_console.exe --path . -s res://tests/user_dir_check.gd

func _initialize() -> void:
	var path := "user://write_test.cfg"
	var cfg := ConfigFile.new()
	cfg.set_value("test", "ok", true)
	var save_err := cfg.save(path)
	var loaded := ConfigFile.new()
	var load_err := loaded.load(path)
	print("USER_DIR=", OS.get_user_data_dir())
	print("SAVE_ERR=", save_err, " LOAD_ERR=", load_err, " VALUE=", loaded.get_value("test", "ok", false))
	if save_err == OK and load_err == OK:
		quit(0)
	else:
		quit(1)
