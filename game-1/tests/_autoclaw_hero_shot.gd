extends SceneTree
## AutoClaw harness: shoot a map with correct daylight.
## SHOT_MAP_PATH=res://assets/models/x.glb  SHOT_DIR=res://tests/out/<dir>
##
## Camera positions come from real OSM road coordinates, not guesses:
##   OSM (x, y) -> Godot (x, height, -y)
## Hero centre (-1500, 1000); nearest major road is 옥구상가1길.

const HERO := Vector3(-1500, 0, -1000)

var _out := ""
var _cam: Camera3D
var _frames := 0
var _started := false

func _initialize() -> void:
	_out = OS.get_environment("SHOT_DIR")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(_out))
	process_frame.connect(_tick)

func _tick() -> void:
	_frames += 1
	if _frames < 3 or _started:
		return
	_started = true
	_run()

func _add_light() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY

	var sky := Sky.new()
	var mat := PanoramaSkyMaterial.new()
	var hdr := load("res://assets/cc0/hdri/kloofendal_43d_clear_puresky_2k.hdr")
	if hdr != null:
		mat.panorama = hdr
		print("HDRI loaded")
	else:
		print("HDRI MISSING")
	sky.sky_material = mat
	env.sky = sky

	# The HDRI is a real clear sky (zenith ~0.13, horizon ~0.81 linear).
	# Sky contribution drives ambient; keep it moderate so walls are not washed out.
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 1.0
	env.ambient_light_energy = 0.62

	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 0.72
	env.tonemap_white = 6.0

	var we := WorldEnvironment.new()
	we.environment = env
	root.add_child(we)

	# Sun matched to the HDRI's sun position (azimuth ~ -30 deg, elevation ~ 46 deg).
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-46, -30, 0)
	sun.light_energy = 1.35
	sun.light_color = Color(1.0, 0.96, 0.91)
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 700.0
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.2
	root.add_child(sun)

func _run() -> void:
	var ps: PackedScene = load(OS.get_environment("SHOT_MAP_PATH"))
	if ps == null:
		push_error("cannot load map")
		quit(1)
		return
	root.add_child(ps.instantiate())
	_add_light()
	_cam = Camera3D.new()
	_cam.near = 0.3
	_cam.far = 20000.0
	root.add_child(_cam)
	_cam.current = true
	for i in 14:
		await process_frame

	# --- real street position on 옥구상가1길 -------------------------
	# OSM cam (-1549.6, 1038.2) looking to (-1592.6, 983.0)
	await _shot("S1_street", Vector3(-1549.6, 1.7, -1038.2), Vector3(-1592.6, 9.0, -983.0), 72.0)
	await _shot("S2_street_back", Vector3(-1592.6, 1.7, -983.0), Vector3(-1549.6, 9.0, -1038.2), 72.0)
	# --- elevated views over the hero area ---------------------------
	await _shot("H3_mid_oblique", HERO + Vector3(-260, 90, 300), HERO + Vector3(0, 10, 0), 60.0)
	await _shot("H4_aerial", HERO + Vector3(-420, 380, 520), HERO + Vector3(0, 0, 0), 55.0)
	await _shot("H5_towers", HERO + Vector3(-700, 60, -700), HERO + Vector3(-600, 40, -900), 60.0)
	await _shot("H6_wide", HERO + Vector3(-900, 220, 900), HERO + Vector3(0, 0, 0), 50.0)
	print("DONE")
	quit(0)

func _shot(name: String, pos: Vector3, look: Vector3, fov: float) -> void:
	_cam.position = pos
	_cam.fov = fov
	_cam.look_at(look, Vector3.UP)
	_cam.make_current()
	for i in 5:
		await process_frame
	var img := root.get_viewport().get_texture().get_image()
	var err := img.save_png(_out.path_join(name + ".png"))
	print("SHOT ", name, " err=", err)
