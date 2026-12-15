"""Sizes for the toy-brick props (builders: render/bricklib.py). Merged into propinfo.PROPS.
size = (x, y, z) at scale 1, base at z 0 (local origin = centre of the base), front +y. The city props are built to sit on
the family_living rug: place them at z 0.08. brick_city_smashed also has loose bricks scattered out to about 4 studs
beyond the 11 x 8 base on the +x and +y sides (they are not counted in the size)."""

PROPS = {
    "brick_city":          dict(size=(11.0, 8.0, 5.2)),     # green base plate, grey streets, ~30 little brick buildings; tallest tower 5 at (-2.5, -1), 2nd 3.8 at (3.4, -0.9)
    "brick_city_smashed":  dict(size=(11.0, 8.0, 5.2)),     # same city, +x half destroyed, wobbly kid's tower at (3, 1)
    "brick_pile":          dict(size=(3.0, 3.0, 1.2)),      # a heap of loose bricks
    "brick_red":           dict(size=(1.3, 0.8, 0.6), hand=True),
    "brick_blue":          dict(size=(1.3, 0.8, 0.6), hand=True),
    "brick_yellow":        dict(size=(1.3, 0.8, 0.6), hand=True),
    "brick_tower_wobbly":  dict(size=(1.4, 1.4, 3.4)),      # the silly crooked tower with a paper flower on top
}
