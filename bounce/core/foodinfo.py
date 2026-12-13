"""Sizes for the food / coin / money props (builders: render/foodlib.py). Merged into propinfo.PROPS.
size = (x, y, z) at scale 1, base at z 0, front +y."""

PROPS = {
    # hand props
    "carrot":        dict(size=(0.5, 1.9, 0.5), hand=True),          # lies along y: leafy top at -y (fist end), tip at +y
    "apple":         dict(size=(0.75, 0.75, 0.9), hand=True),
    "steak":         dict(size=(1.5, 1.1, 0.4), hand=True),          # T-bone lying flat
    "banana":        dict(size=(0.6, 0.35, 1.4), hand=True),         # stands upright, bowed toward +x
    "cheeseburger":  dict(size=(1.15, 1.15, 0.85), hand=True),
    "golden_cheese": dict(size=(1.25, 1.1, 0.5), hand=True),         # wedge lying flat, holes on the wide +y end
    "pizza_whole":   dict(size=(1.6, 1.6, 0.2), hand=True),          # flat, like a tray
    "coin":          dict(size=(0.95, 0.2, 1.0), hand=True),         # standing, face toward +y
    # floor props
    "coin_pile":     dict(size=(8.0, 8.0, 3.2)),
    "coin_jar":      dict(size=(1.4, 1.4, 2.2)),
    "gold_pond":     dict(size=(8.6, 8.6, 0.6)),
    "pull_up_bar":   dict(size=(5.2, 1.0, 7.5)),                     # bar top-centre at z 7.2
    "cheese_pedestal": dict(size=(6.2, 3.6, 3.0)),                   # top plate at z 3.0 (rope posts either side)
    "sun_lounger":   dict(size=(2.2, 6.0, 3.0)),                     # back raised at -y, seat z 1.3
    "beach_umbrella": dict(size=(7.2, 7.2, 8.1)),
    "distance_sign": dict(size=(2.6, 0.3, 4.2)),                     # board 2.4 x 1.2 at z 3.5, faces +y
    "shop_counter":  dict(size=(6.4, 2.3, 3.7)),                     # top at z 2.6, register on top; front +y
    "mailbox":       dict(size=(1.3, 2.0, 4.2)),                     # door toward +y
}
