# Renders the app's 3D wood pigeon at high resolution on a transparent
# background, with the camera the app uses for its menu portraits. Run it with
# Godot from a copy of the app's project (review/pet in the app repository), so
# Godot's import cache stays out of the app's checkout:
#
#   godot --path . --script PATH/TO/render_bird.gd -- bird-2048.png 2048 Woodland adult -0.28
#
# The arguments are the output file, its size in pixels, the plumage, the life
# stage and the turn of the body in radians. tools/build_images.py takes it
# from there.
extends SceneTree


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var output: String = args[0]
	var size: int = int(args[1]) if args.size() > 1 else 1024
	var variant: String = args[2] if args.size() > 2 else "Woodland"
	var stage: String = args[3] if args.size() > 3 else "adult"
	var yaw: float = float(args[4]) if args.size() > 4 else -.28
	root.size = Vector2i(32, 32)
	root.position = Vector2i(40, 40)
	root.transparent_bg = true
	root.transparent = true
	root.borderless = true
	root.unfocusable = true
	var viewport: SubViewport = SubViewport.new()
	viewport.size = Vector2i(size, size)
	viewport.transparent_bg = true
	viewport.own_world_3d = true
	viewport.msaa_3d = Viewport.MSAA_8X
	root.add_child(viewport)
	var bird: PetPigeon3D = PetPigeon3D.new()
	viewport.add_child(bird)
	var camera: Camera3D = Camera3D.new()
	camera.fov = PigeonView.CAMERA_FOV
	camera.near = 4.0
	camera.far = 20.0
	camera.position = Vector3(-.24, 1.18, PigeonView.camera_distance(3.4))
	viewport.add_child(camera)
	bird.configure(stage, variant, "")
	bird.pose("idle", 1.2, -1, yaw, false, true)
	for i in 3:
		viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
		await process_frame
		await RenderingServer.frame_post_draw
	var image: Image = viewport.get_texture().get_image()
	print("used rect: ", image.get_used_rect())
	if image.save_png(output) != OK:
		push_error("save failed")
		quit(1)
		return
	print("saved ", output)
	quit()
