extends SceneTree

## Smoke test for the free-fly map explorer on the real Oido map
## (stage 6: oido_realistic_map.glb). Verifies, in-engine:
##   1. scenes/map_explorer.tscn loads and instantiates
##   2. the instanced GLB contains the 4 satellite terrain quadrants
##      (TERRAIN_SRTM_q0..3) and the OSM layers (buildings / roads / sea)
##   3. the sun is in the south-east with shadow_enabled (cast shadows
##      point north-west, matching the shadows baked into the satellite photo)
##   4. the fly camera starts above the West Sea with a working Camera3D
## When run with a display (not --headless), also saves a real rendered
## frame to tests/out/<SHOT_SUBDIR>/explorer_shot.png.
## Usage (from game-1/):
##   Godot --headless --path . -s res://tests/map_explorer_smoke_test.gd
##   xvfb-run -a Godot --path . --rendering-method gl_compatibility \
##       --rendering-driver opengl3 -s res://tests/map_explorer_smoke_test.gd

const EXPLORER_SCENE := "res://scenes/map_explorer.tscn"
const TERRAIN_QUADRANTS := ["TERRAIN_SRTM_q0", "TERRAIN_SRTM_q1", "TERRAIN_SRTM_q2", "TERRAIN_SRTM_q3"]
const KEY_LAYERS := ["BUILDINGS_MID", "BUILDINGS_HIGH", "ROADS_MAJOR", "SEA_SURFACE"]
# light travels down + toward NW (sun in the SE, matching the photo's baked shadows)
const SUN_WANT := Vector3(-0.4529, -0.785, -0.4227)
const SHOT_FRAME := 40

var _frames := 0
var _failures := 0
var _explorer: Node = null


func _initialize() -> void:
	process_frame.connect(_tick)


func _tick() -> void:
	_frames += 1
	if _frames == 2:
		var ps: PackedScene = load(EXPLORER_SCENE)
		if ps == null:
			_fail("map_explorer.tscn failed to load (missing import cache? run: Godot --headless --path . --import)")
			_finish()
			return
		_explorer = ps.instantiate()
		root.add_child(_explorer)
		_check(true, "map_explorer.tscn instantiated")
		_verify_structure()
	if _frames == SHOT_FRAME and _explorer != null:
		_shot("explorer_shot.png")
		_finish()


func _verify_structure() -> void:
	var map := _explorer.get_node_or_null("OidoMap")
	_check(map != null, "OidoMap node present")
	if map == null:
		return
	for q in TERRAIN_QUADRANTS:
		_check(map.find_child(q, true, false) != null, "terrain quadrant %s" % q)
	for layer in KEY_LAYERS:
		_check(map.find_child(layer, true, false) != null, "OSM layer %s" % layer)
	# the GLB merges each OSM layer into one large mesh (16 nodes total),
	# so the meaningful check is coverage: a terrain quadrant must span
	# its ~6.4 km slice of the island, not a node count.
	var meshes := _count_meshes(map)
	_check(meshes >= 10, "map carries MeshInstance3D nodes (%d)" % meshes)
	var q0 := map.find_child("TERRAIN_SRTM_q0", true, false) as MeshInstance3D
	_check(q0 != null, "terrain quadrant q0 is a MeshInstance3D")
	if q0 != null:
		var aabb := q0.get_aabb()
		_check(aabb.size.x > 4000.0, "terrain quadrant q0 spans the island (%.0f x %.0f m)" % [aabb.size.x, aabb.size.z])

	var sun := _explorer.get_node_or_null("SunLight") as DirectionalLight3D
	_check(sun != null, "SunLight present")
	if sun != null:
		_check(sun.shadow_enabled, "sun shadows enabled")
		var d := -sun.global_transform.basis.z
		_check(d.dot(SUN_WANT) > 0.95, "sun in the SE so shadows fall NW (dir %s)" % d)

	var fly := _explorer.get_node_or_null("FlyCamera")
	_check(fly != null, "FlyCamera present")
	if fly != null:
		_check(fly.position.y > 100.0, "camera starts above the West Sea (y=%.0f)" % fly.position.y)
		_check(_find_camera(fly) != null, "Camera3D found under fly_camera.tscn")


func _count_meshes(n: Node) -> int:
	var c := 1 if n is MeshInstance3D else 0
	for ch in n.get_children():
		c += _count_meshes(ch)
	return c


func _find_camera(n: Node) -> Camera3D:
	if n is Camera3D:
		return n
	for ch in n.get_children():
		var found := _find_camera(ch)
		if found != null:
			return found
	return null


func _shot(file_name: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var image := root.get_texture().get_image()
	if image == null or image.is_empty():
		_fail("no rendered frame captured")
		return
	var subdir := OS.get_environment("SHOT_SUBDIR").strip_edges()
	var out_dir := ProjectSettings.globalize_path("res://tests/out")
	if subdir != "":
		out_dir = out_dir.path_join(subdir)
	DirAccess.make_dir_recursive_absolute(out_dir)
	var err := image.save_png(out_dir.path_join(file_name))
	if err != OK:
		_fail("save_png returned %d" % err)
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


func _finish() -> void:
	print("MAP EXPLORER SMOKE TEST DONE failures=%d" % _failures)
	quit(1 if _failures > 0 else 0)
