extends SceneTree
## Temporary render harness (AutoClaw). Loads a scene, waits for it to settle,
## moves the camera to fixed viewpoints and saves PNGs.
## Usage:
##   SHOT_DIR=<out dir, res:// or abs> SHOT_MODE=baseline|glb \
##   [SHOT_MAP_PATH=res://assets/models/x.glb] \
##   godot --path . -s res://tests/_autoclaw_shot.gd
##   baseline -> loads scenes/map_explorer.tscn untouched
##   glb      -> instances SHOT_MAP_PATH with its own default environment

var _out := ""
var _cam: Camera3D
var _ready_frames := 0
var _started := false

func _initialize() -> void:
	_out = OS.get_environment("SHOT_DIR")
	if _out == "":
		_out = "res://tests/out/autoclaw_shots"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(_out))
	process_frame.connect(_tick)

func _tick() -> void:
	_ready_frames += 1
	if _ready_frames < 3 or _started:
		return
	_started = true
	_run()

func _run() -> void:
	var mode := OS.get_environment("SHOT_MODE")
	if mode == "baseline":
		var ps: PackedScene = load("res://scenes/map_explorer.tscn")
		if ps == null:
			push_error("cannot load map_explorer.tscn")
			quit(1)
			return
		var inst := ps.instantiate()
		root.add_child(inst)
		_cam = inst.find_child("Camera3D", true, false) as Camera3D
		if _cam == null:
			_cam = Camera3D.new()
			root.add_child(_cam)
		_cam.current = true
	else:
		var glb := OS.get_environment("SHOT_MAP_PATH")
		var ps: PackedScene = load(glb)
		if ps == null:
			push_error("cannot load " + glb)
			quit(1)
			return
		root.add_child(ps.instantiate())
		_cam = Camera3D.new()
		_cam.near = 0.3
		_cam.far = 8000.0
		root.add_child(_cam)
		_cam.current = true
	for i in 12:
		await process_frame
	await _shot("A_street_level", Vector3(0, 1.7, 60), Vector3(0, 14, -40), 70.0)
	await _shot("B_intersection", Vector3(120, 14, 120), Vector3(60, 6, 60), 65.0)
	await _shot("C_rooftop", Vector3(-220, 95, 260), Vector3(0, 20, 0), 60.0)
	await _shot("D_aerial", Vector3(-520, 400, 640), Vector3(0, 0, 0), 55.0)
	await _shot("E_waterfront_low", Vector3(-60, 10, -480), Vector3(40, 22, -300), 68.0)
	await _shot("F_waterfront_high", Vector3(-260, 150, -780), Vector3(0, 10, -200), 55.0)
	print("DONE")
	quit(0)

func _shot(name: String, pos: Vector3, look: Vector3, fov: float) -> void:
	_cam.position = pos
	_cam.fov = fov
	_cam.look_at(look, Vector3.UP)
	_cam.make_current()
	for i in 4:
		await process_frame
	var img := root.get_viewport().get_texture().get_image()
	var path := _out.path_join(name + ".png")
	var err := img.save_png(path)
	print("SHOT ", name, " err=", err)
