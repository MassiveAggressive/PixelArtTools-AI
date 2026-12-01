"""Palette: one-character keys mapped to colours, loaded from JSON ({"colors": {"K": "#161820", ...}})."""

import json


def parse_hex(value):
    v = value.lstrip("#")
    if len(v) == 6:
        v += "ff"
    if len(v) != 8:
        raise ValueError(f"Bad colour '{value}': use #rrggbb or #rrggbbaa.")
    return tuple(int(v[i:i + 2], 16) for i in range(0, 8, 2))


class Palette:
    def __init__(self, colors, name=""):
        self.name = name
        self.colors = {}
        for key, value in colors.items():
            if len(key) != 1:
                raise ValueError(f"Palette key '{key}' must be one character.")
            self.colors[key] = parse_hex(value)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return cls(data["colors"], data.get("name", ""))

    def extended(self, extra):
        """A copy with extra or overridden keys (a sprite's own colours)."""
        p = Palette({}, self.name)
        p.colors = dict(self.colors)
        for key, value in (extra or {}).items():
            p.colors[key] = parse_hex(value)
        return p

    def rgba(self, key):
        try:
            return self.colors[key]
        except KeyError:
            raise KeyError(f"Colour key '{key}' is not in the palette ({''.join(self.colors)}).") from None
