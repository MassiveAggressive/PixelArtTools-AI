"""A pixel grid drawn with palette keys (one character each), turned into an RGBA image at the end."""

from PIL import Image

_NEIGHBOURS = ((1, 0), (-1, 0), (0, 1), (0, -1))
_DIAGONALS = ((1, 1), (-1, 1), (1, -1), (-1, -1))


class Canvas:
    """Pixels hold a palette key or None (transparent). Coordinates are inclusive; out-of-bounds pixels are ignored."""

    def __init__(self, width, height, palette):
        self.width = width
        self.height = height
        self.palette = palette
        self.pixels = [[None] * width for _ in range(height)]

    # --- single pixels ---
    def inside(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def set(self, x, y, key):
        if self.inside(x, y):
            self.pixels[y][x] = key

    def get(self, x, y):
        return self.pixels[y][x] if self.inside(x, y) else None

    def dots(self, points, key):
        for x, y in points:
            self.set(x, y, key)

    # --- shapes ---
    def rect(self, x0, y0, x1, y1, key):
        """Filled rectangle, corners included."""
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, key)

    def frame(self, x0, y0, x1, y1, key):
        """Rectangle border only."""
        self.rect(x0, y0, x1, y0, key)
        self.rect(x0, y1, x1, y1, key)
        self.rect(x0, y0, x0, y1, key)
        self.rect(x1, y0, x1, y1, key)

    def rows(self, x0, x1, y0, keys):
        """One horizontal line per key, from row y0 down: rows(5, 20, 4, "HMLD") shades a cylinder."""
        for i, key in enumerate(keys):
            self.rect(x0, y0 + i, x1, y0 + i, key)

    def cols(self, x0, y0, y1, keys):
        """One vertical line per key, from column x0 right."""
        for i, key in enumerate(keys):
            self.rect(x0 + i, y0, x0 + i, y1, key)

    def line(self, x0, y0, x1, y1, key):
        """Bresenham line."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            self.set(x0, y0, key)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, key, fill=True):
        """Ellipse centred on (cx, cy); half-pixel centres allowed (cx=7.5 for an even width)."""
        rx, ry = max(rx, 0.5), max(ry, 0.5)
        for y in range(self.height):
            for x in range(self.width):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0 and (fill or d >= (1 - 1.5 / min(rx, ry))):
                    self.set(x, y, key)

    def draw(self, art, x=0, y=0, transparent=". "):
        """ASCII art: a multi-line string or list of rows; each character a palette key, '.' or ' ' skipped."""
        lines = art.strip("\n").splitlines() if isinstance(art, str) else art
        for j, row in enumerate(lines):
            for i, ch in enumerate(row):
                if ch not in transparent:
                    self.set(x + i, y + j, ch)

    # --- whole-canvas passes ---
    def mirror_x(self):
        """Copies the left half onto the right half (symmetric sprites: draw one side only)."""
        for y in range(self.height):
            for x in range(self.width // 2):
                self.pixels[y][self.width - 1 - x] = self.pixels[y][x]

    def mirror_y(self):
        """Copies the top half onto the bottom half."""
        for y in range(self.height // 2):
            self.pixels[self.height - 1 - y] = list(self.pixels[y])

    def replace(self, old, new):
        for row in self.pixels:
            for x, key in enumerate(row):
                if key == old:
                    row[x] = new

    def outline(self, key="K", corners=False):
        """Fills every empty pixel touching a drawn one (not already `key`) with `key`."""
        filled = [[k is not None and k != key for k in row] for row in self.pixels]
        steps = _NEIGHBOURS + (_DIAGONALS if corners else ())
        for y in range(self.height):
            for x in range(self.width):
                if self.pixels[y][x] is None and any(
                    self.inside(x + dx, y + dy) and filled[y + dy][x + dx] for dx, dy in steps
                ):
                    self.pixels[y][x] = key

    def to_image(self, anchor=None):
        """RGBA image; with anchor (x, y), padded with transparent pixels so that point is the image's centre."""
        img = self._image()
        return centre_on(img, *anchor) if anchor else img

    def _image(self):
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        for y, row in enumerate(self.pixels):
            for x, key in enumerate(row):
                if key is not None:
                    img.putpixel((x, y), self.palette.rgba(key))
        return img


def centre_on(img, ax, ay):
    """
    Pads `img` so the point (ax, ay) is its centre. Coordinates are pixel edges (row y spans y..y+1): a barrel on rows
    4..9 has its axis at 7; on rows 5..7 at 6.5. Halves and whole numbers only.
    """
    for v in (ax, ay):
        if (v * 2) != int(v * 2):
            raise ValueError(f"Anchor {v} must be a whole or half pixel.")
    width = int(round(2 * max(ax, img.width - ax)))
    height = int(round(2 * max(ay, img.height - ay)))
    left, top = int(round(width / 2 - ax)), int(round(height / 2 - ay))
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    out.paste(img, (left, top))
    return out
