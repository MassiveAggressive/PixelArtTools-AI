"""Contact sheet: every sprite enlarged on one image, so one look checks them all."""

from PIL import Image, ImageDraw

BACKGROUND = (40, 42, 54, 255)
CHECKER = (52, 54, 68, 255)
LABEL = (220, 220, 230, 255)


def contact_sheet(items, target_height=96, max_scale=8, columns=4, pad=12):
    """items: list of (name, Image). Each sprite is scaled by a whole number so the tallest is about target_height."""
    if not items:
        return None
    tallest = max(img.height for _, img in items)
    scale = max(1, min(max_scale, target_height // max(tallest, 1)))
    cells = [(name, img.resize((img.width * scale, img.height * scale), Image.NEAREST)) for name, img in items]
    cell_w = max(img.width for _, img in cells) + pad * 2
    cell_h = max(img.height for _, img in cells) + pad * 2 + 14
    columns = max(1, min(columns, len(cells)))
    rows = (len(cells) + columns - 1) // columns
    sheet = Image.new("RGBA", (cell_w * columns, cell_h * rows), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    for i, (name, img) in enumerate(cells):
        cx, cy = (i % columns) * cell_w, (i // columns) * cell_h
        x, y = cx + (cell_w - img.width) // 2, cy + pad
        for ty in range(y, y + img.height, scale * 2):  # checker behind the sprite shows transparency
            for tx in range(x, x + img.width, scale * 2):
                if ((tx - x) // (scale * 2) + (ty - y) // (scale * 2)) % 2 == 0:
                    draw.rectangle([tx, ty, min(tx + scale * 2, x + img.width) - 1,
                                    min(ty + scale * 2, y + img.height) - 1], fill=CHECKER)
        sheet.alpha_composite(img, (x, y))
        draw.text((cx + pad, cy + pad + img.height + 2), f"{name} ({img.width // scale}x{img.height // scale})",
                  fill=LABEL)
    return sheet
