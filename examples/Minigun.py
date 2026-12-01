# Minigun: three stacked barrels, rear motor hub, orange-striped body, carry handle, ammo drum and belt.
SIZE = (34, 16)
BIND = {"Resource/Weapons/Minigun.tres": {"Sprite": TEXTURE, "SpriteScale": 3.5}}


def draw(c):
    # Barrels (shaded rows), muzzle ring with dark bores.
    c.rows(15, 29, 4, "HMLDMD")
    c.rect(29, 3, 30, 10, "D")
    c.rect(29, 3, 30, 3, "L")
    c.dots([(30, 4), (30, 6), (30, 8)], "K")
    # Barrel clamps.
    for x in (17, 24):
        c.rect(x, 3, x + 1, 10, "D")
        c.rect(x, 3, x + 1, 3, "L")
        c.rect(x, 4, x, 9, "M")
    # Motor hub between body and barrels.
    c.rect(13, 3, 15, 10, "D")
    c.rect(13, 3, 15, 3, "M")
    c.set(14, 6, "O")
    c.set(14, 7, "R")
    # Body: highlight on top, orange stripe, vents.
    c.rect(3, 4, 12, 10, "M")
    c.rows(3, 12, 4, "L")
    c.rows(3, 12, 10, "D")
    c.rows(4, 11, 5, "H")
    c.rows(3, 12, 7, "OR")
    c.dots([(5, 9), (7, 9), (9, 9)], "D")
    # Carry handle on top.
    c.rect(5, 1, 10, 1, "D")
    c.rect(6, 1, 9, 1, "M")
    c.rect(5, 2, 5, 3, "D")
    c.rect(10, 2, 10, 3, "D")
    # Rear grip.
    c.rect(1, 5, 2, 9, "D")
    c.set(1, 5, "M")
    # Ammo drum and belt.
    c.rect(5, 11, 10, 13, "M")
    c.rows(5, 10, 11, "L")
    c.rows(5, 10, 13, "D")
    c.rows(6, 9, 12, "O")
    for x in (11, 13):
        c.set(x, 11, "B")
        c.set(x, 12, "b")
    c.outline("K")
