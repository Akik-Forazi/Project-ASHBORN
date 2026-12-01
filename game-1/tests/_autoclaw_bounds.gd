extends SceneTree
## AutoClaw: report the actual world-space AABB of an imported GLB scene,
## plus per-child bounds, so camera placement is based on real geometry.
func _initialize() -> void:
	process_frame.connect(_tick)
var _f := 0
var _started := false
func _tick() -> void:
	_f += 1
	if _f < 3 or _started:
		return
	_started = true
	_run()
func _run() -> void:
	var ps: PackedScene = load(OS.get_environment("SHOT_MAP_PATH"))
	if ps == null:
		push_error("cannot load")
		quit(1)
		return
	var inst := ps.instantiate()
	root.add_child(inst)
	await process_frame
	var total := AABB()
	var first := true
	var n := 0
	print("=== child AABBs (world space) ===")
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		var a: AABB = mi.global_transform * mi.get_aabb()
		n += 1
		if n <= 30:
			print("%-28s pos=(%8.1f,%7.1f,%8.1f) size=(%7.1f,%6.1f,%7.1f)" % [mi.name, a.position.x, a.position.y, a.position.z, a.size.x, a.size.y, a.size.z])
		if first:
			total = a; first = false
		else:
			total = total.merge(a)
	print("meshes=", n)
	print("TOTAL AABB pos=(%.1f, %.1f, %.1f) size=(%.1f, %.1f, %.1f)" % [total.position.x, total.position.y, total.position.z, total.size.x, total.size.y, total.size.z])
	print("CENTRE=(%.1f, %.1f, %.1f)" % [total.position.x + total.size.x/2, total.position.y + total.size.y/2, total.position.z + total.size.z/2])
	quit(0)
