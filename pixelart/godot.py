"""Writing properties into Godot text resources (.tres) without the editor."""

import re

TEXTURE = "$texture"  # In a spec's BIND: the sprite's own texture.


class Raw(str):
    """A value written as is (Vector2(1, 2), Color(...), ExtResource(...))."""


def _format(value, texture_id):
    if isinstance(value, Raw):
        return str(value)
    if value == TEXTURE:
        return f'ExtResource("{texture_id}")'
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        text = repr(value)
        return text if any(c in text for c in ".e") else text + ".0"
    if isinstance(value, str):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    raise TypeError(f"Cannot write {value!r} into a .tres; wrap it in Raw('...').")


def set_properties(tres_path, properties, texture_res_path=None):
    """
    Sets `properties` in the [resource] section of `tres_path`; adds an ext_resource for `texture_res_path` when
    a value is TEXTURE. Existing lines are replaced, missing ones appended. Returns True if the file changed.
    """
    with open(tres_path, encoding="utf-8") as f:
        text = f.read()
    lines = text.split("\n")

    texture_id = None
    if TEXTURE in properties.values():
        if not texture_res_path:
            raise ValueError("TEXTURE used without a texture path.")
        for line in lines:
            if line.startswith("[ext_resource") and f'path="{texture_res_path}"' in line:
                texture_id = re.search(r'\bid="([^"]+)"', line).group(1)
                break
        if texture_id is None:
            stem = re.sub(r"\W", "_", texture_res_path.rsplit("/", 1)[-1].rsplit(".", 1)[0])
            texture_id = f"pixelart_{stem}"
            last_ext = max((i for i, l in enumerate(lines) if l.startswith("[ext_resource")), default=0)
            lines.insert(last_ext + 1,
                         f'[ext_resource type="Texture2D" path="{texture_res_path}" id="{texture_id}"]')
            if last_ext == 0:
                lines.insert(1, "")
            m = re.search(r"load_steps=(\d+)", lines[0])
            if m:
                lines[0] = lines[0].replace(m.group(0), f"load_steps={int(m.group(1)) + 1}")

    try:
        start = lines.index("[resource]")
    except ValueError:
        raise ValueError(f"{tres_path} has no [resource] section.") from None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("[")), len(lines))
    while end > start + 1 and lines[end - 1].strip() == "":
        end -= 1

    for name, value in properties.items():
        new = f"{name} = {_format(value, texture_id)}"
        for i in range(start + 1, end):
            if lines[i].startswith(f"{name} = "):
                lines[i] = new
                break
        else:
            lines.insert(end, new)
            end += 1

    result = "\n".join(lines)
    if result == text:
        return False
    with open(tres_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(result)
    return True
