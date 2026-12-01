# PixelArtTools

Pixel art sprites for Godot projects, drawn as small Python specs: consistent palette, versioned in git, rebuilt any
time. Made to be driven by Claude Code (a skill is installed into each project) but plain to use by hand.

Needs Python 3.9+ and Pillow (`pip install pillow`).

## Set up a project
```
python path/to/PixelArtTools/pixelart.py init path/to/GodotProject
```
Writes (keeps existing files unless `--force`):
- `pixelart.json`: tool path, Godot executable, folders, capture preset.
- `Art/palette.json`: palette (one-character keys).
- `Docs/ART.md`: style guide template; fill in sizes, orientation, binding.
- `.claude/skills/pixel-art/SKILL.md`: the workflow for Claude Code.
- `.pixelart/` in `.gitignore` (sheet and captures).

## Use
```
python <tool> build                      # all specs in Art/Sprites
python <tool> build Weapons/Minigun      # one (or more)
python <tool> capture Weapons/Minigun    # screenshot of the game with it (capture preset)
```
`build` writes `<out>/<name>.png`, applies the spec's `BIND` (properties in a `.tres`, the texture as an
ext_resource) and writes `.pixelart/sheet.png`, all built sprites enlarged on one image.

`capture` starts Godot windowed with `godot/capture.gd`: it instantiates the preset's scene, sets its root's
properties (`$target` = the spec's first BIND file), waits some frames, saves the screen and quits. `crop` cuts a
square from the centre.

## Spec
See `templates/SKILL.md` → Spec format, and `examples/`.

## Layout
- `pixelart/`: `canvas.py` (drawing), `palette.py`, `godot.py` (.tres writing), `sheet.py`, `cli.py`.
- `godot/capture.gd`: screenshot runner.
- `templates/`: files `init` copies.
- `examples/`: sample specs.
