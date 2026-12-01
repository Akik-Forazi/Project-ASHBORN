extends SceneTree
## Report what the HDRI actually contains, and render a panorama preview.
var _f := 0
var _started := false
func _initialize() -> void:
	process_frame.connect(_tick)
func _tick() -> void:
	_f += 1
	if _f < 3 or _started: return
	_started = true
	_run()
func _run() -> void:
	var t: Texture2D = load("res://assets/cc0/hdri/kloofendal_43d_clear_puresky_2k.hdr")
	print("size=", t.get_width(), "x", t.get_height(), " class=", t.get_class())
	var img := t.get_image()
	print("format=", img.get_format(), " mipmaps=", img.has_mipmaps())
	# sample brightness at zenith (top), horizon (middle), ground (bottom)
	var samples := [["zenith", 4], ["upper", 200], ["horizon", 512], ["lower", 800], ["ground", 1018]]
	for s in samples:
		var label: String = s[0]
		var y: int = s[1]
		var c := img.get_pixel(1024, y)
		print("  %s y=%d  rgb=(%.3f, %.3f, %.3f)" % [label, y, c.r, c.g, c.b])
	# brightest pixel = sun position
	var best := Vector2i.ZERO
	var bl := -1.0
	for y in range(0, 1024, 8):
		for x in range(0, 2048, 8):
			var c := img.get_pixel(x, y)
			var l := c.r + c.g + c.b
			if l > bl:
				bl = l
				best = Vector2i(x, y)
	var bc := img.get_pixel(best.x, best.y)
	print("  brightest at (x=%d,y=%d) rgb=(%.3f,%.3f,%.3f)" % [best.x, best.y, bc.r, bc.g, bc.b])
	# save a small tonemapped preview so we can SEE it
	var small := Image.create(512, 256, false, Image.FORMAT_RGB8)
	for y in 256:
		for x in 512:
			var src := img.get_pixel(x * 4, y * 4)
			var c := Color(src.r, src.g, src.b)
			c = c.clamp()
			small.set_pixel(x, y, c)
	small.save_png("res://tests/out/hdri_preview2.png")
	print("saved preview")
	quit(0)
