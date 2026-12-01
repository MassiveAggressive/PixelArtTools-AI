---
name: pixel-art
description: Create or change pixel art sprites for this Godot project with the PixelArtTools generator (specs in Art/Sprites, PNG output, auto-binding into .tres, contact sheet, in-game capture). Use whenever the user asks for a sprite, icon, pixel art asset or a new look for a weapon/item/character.
---

# Pixel art sprites

Everything needed is here and in `Docs/ART.md`; do not read engine or game code to find out how sprites are drawn.

## Steps
1. Read `Docs/ART.md` (style, sizes, binding) and `pixelart.json` (tool path, folders). Look at one existing spec in
   `Art/Sprites/` as the model; do not read the tool's source.
2. Write the spec `Art/Sprites/<Folder>/<Name>.py` (format below). Several sprites asked → write all, build once.
3. Build: `python <tool> build <Folder>/<Name> [more...]` (no names: all). It writes the PNGs, binds them (BIND) and
   writes `.pixelart/sheet.png`.
4. Look at `.pixelart/sheet.png` **once** (one image for all new sprites). Fix and rebuild only if something is wrong.
5. In-game check only when size/placement matters or the user asks: `python <tool> capture <Folder>/<Name>` →
   `.pixelart/capture_<Folder>_<Name>.png` (opens a Godot window for a few seconds).
6. New PNGs are imported by the editor or `godot --headless --path . --import`. Pure art changes need no tests.

## Spec format
```python
SIZE = (34, 16)                       # width, height in pixels
COLORS = {"x": "#ff00ff"}             # optional: extra keys beyond Art/palette.json
ANCHOR = (17, 7)                      # optional: this point becomes the PNG's centre (transparent padding);
                                      # pixel edges, halves allowed: barrel on rows 4..9 -> y 7
BIND = {                              # optional: properties written into a .tres when built
    "Resource/Weapons/Minigun.tres": {"Sprite": TEXTURE, "SpriteScale": 3.5},
}

def draw(c):
    c.rows(15, 29, 4, "HMLDMD")       # one line per key from row 4 down, x 15..29 (shaded cylinder)
    c.rect(3, 4, 12, 10, "M")         # filled, inclusive
    c.draw('''
    ..KK..
    .KOOK.
    ''', x=10, y=2)                    # ASCII art; '.' and ' ' are transparent
    c.outline("K")                    # always last
```
Canvas: `set(x,y,k)`, `dots([(x,y)...],k)`, `rect`, `frame`, `rows(x0,x1,y0,keys)`, `cols(x0,y0,y1,keys)`,
`line(x0,y0,x1,y1,k)`, `ellipse(cx,cy,rx,ry,k,fill=True)`, `draw(art,x,y)`, `mirror_x()`, `mirror_y()`,
`replace(old,new)`, `outline(k,corners=False)`. Values in BIND: `TEXTURE` (this sprite), numbers, strings, bool,
`Raw("Vector2(1, 2)")` for anything else.

## Token rules
- Do not read generated PNGs one by one; the sheet shows them all.
- Do not open `.tres` files to bind; BIND does it.
- If the Godot editor is open with an older build, it may resave a `.tres` and drop new properties: rebuild the C#
  project, reload the resource, run `build` again.
