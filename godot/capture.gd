## Runs a scene for some frames and saves a screenshot, then quits. Started by `pixelart capture`:
##   godot --path <project> -s capture.gd -- --scene=res://X.tscn --frames=60 --out=C:/abs/shot.png --set=Prop=value
## --set assigns a property on the scene's root before it enters the tree; res:// values are loaded as resources,
## others parsed with str_to_var (numbers, Vector2(...), true). Needs a window (not --headless): it reads the screen.
extends SceneTree

var _frames_left := 60
var _out := ""


func _initialize() -> void:
	var scene_path := ""
	var sets := {}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--scene="):
			scene_path = arg.substr(8)
		elif arg.begins_with("--frames="):
			_frames_left = maxi(int(arg.substr(9)), 1)
		elif arg.begins_with("--out="):
			_out = arg.substr(6)
		elif arg.begins_with("--set="):
			var pair := arg.substr(6).split("=", true, 1)
			if pair.size() == 2:
				sets[pair[0]] = pair[1]

	var packed := load(scene_path) as PackedScene
	if packed == null or _out == "":
		push_error("capture.gd: need --scene=<res://...tscn> and --out=<path>.")
		quit(1)
		return

	var node := packed.instantiate()
	for key in sets:
		var value: String = sets[key]
		node.set(key, load(value) if value.begins_with("res://") else str_to_var(value))
	root.add_child(node)


func _process(_delta: float) -> bool:
	if _out == "":
		return false
	_frames_left -= 1
	if _frames_left > 0:
		return false
	var image := root.get_texture().get_image()
	var error := image.save_png(_out)
	quit(0 if error == OK else 1)
	return false
