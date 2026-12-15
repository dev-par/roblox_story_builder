"""Sizes for the family-home props (builders: render/homelib.py). Merged into propinfo.PROPS.
size = (x, y, z) at scale 1, base at z 0, front +y. Doors: ORIGIN = bottom of the hinge edge, the leaf runs to +x."""

PROPS = {
    "quilt": dict(size=(5.4, 5.6, 1.4)),          # over a sleeper: [bed x, bed y + 1.6, mattress z]
    "room_door":     dict(size=(4.1, 0.6, 7.7)),                     # plain white panel door, brass knobs
    "room_door_kid": dict(size=(4.1, 0.6, 7.7)),                     # same, with a child's paper name sign ("text") and stickers
    "light_switch":  dict(size=(0.7, 0.2, 1.1)),                     # rocker up (on); light_switch_off = rocker down; origin = plate centre
    "light_switch_off": dict(size=(0.7, 0.2, 1.1)),
    "mailbox_name":  dict(size=(2.8, 1.3, 4.9)),                     # long side (+y) is blank: put scrawl_ letters on it at z 3.95
    "hairbrush":     dict(size=(0.6, 0.4, 2.0), hand=True, grip=(0.0, 0.0, 0.35)),   # upright like a microphone
    "marker":        dict(size=(0.25, 0.25, 1.3), hand=True),
    "step_stool":    dict(size=(2.6, 2.2, 1.3), seat=1.3),
    "plush_bunny":   dict(size=(1.5, 1.2, 2.6)),
    "kid_drawing":   dict(size=(2.2, 0.1, 1.7)),                     # crayon drawing: a big and a small stick person under a sun; origin = centre
    "folded_towels": dict(size=(1.8, 1.4, 0.8)),
}
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":                               # one hand-written marker letter; origin = its centre
    PROPS["scrawl_" + _c] = dict(size=(1.1, 0.1, 1.6))
PROPS.update({"clock_%d" % h: dict(size=(1.6, 0.25, 1.6)) for h in range(1, 13)})   # wall clocks at h:00, hang on a wall
