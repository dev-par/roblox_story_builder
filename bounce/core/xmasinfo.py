"""Sizes for the Christmas props (builders: render/xmaslib.py). Merged into propinfo.PROPS.
size = (x, y, z) at scale 1, base at z 0, front +y. Hand props are held in the right fist; with arm "down" or an arm
pointing forward the default grip keeps them upright in front of the hand."""

PROPS = {
    # hand props (also fine placed on a floor or table)
    "santa_letter":     dict(size=(2.0, 0.06, 1.6), hand=True),     # white letter, "text" (default none) in red
    "flower_bouquet":   dict(size=(1.7, 1.2, 2.3), hand=True),
    "chocolate_heart":  dict(size=(2.2, 0.7, 2.0), hand=True),      # a red heart-shaped chocolate box, standing
    "tiny_dress":       dict(size=(1.5, 0.3, 1.6), hand=True),      # a very small red party dress
    "nice_list":        dict(size=(2.2, 0.2, 3.6), hand=True),      # a long scroll, NAUGHTY / NICE with ticks
    "gold_key":         dict(size=(1.0, 0.3, 2.3), hand=True),
    "gift_red":         dict(size=(1.6, 1.6, 1.8), hand=True),
    "candy_cane":       dict(size=(0.8, 0.3, 2.0), hand=True),
    "sack_hand":        dict(size=(2.0, 1.9, 2.1), hand=True, grip=(0.55, 0.0, -3.5), hold_rot=(0.0, 0.0, 0.0)),  # "arm": "down"
    "cereal_spoon":     dict(size=(0.5, 1.9, 0.4), hand=True, grip=(-0.5, 0.0, -2.0), hold_rot=(0.0, 0.0, 90.0)),
    # floor, wall and ceiling props
    "gift_sack":        dict(size=(2.8, 2.6, 3.4)),                 # tied brown sack full of presents
    "gift_sack_open":   dict(size=(5.5, 4.2, 2.0)),                 # tipped over, presents spilling out
    "mail_truck":       dict(size=(9.4, 4.6, 5.6)),                 # front at +x, MAIL on both sides
    "wreath":           dict(size=(2.4, 0.5, 2.4)),
    "mistletoe":        dict(size=(2.0, 1.4, 4.6)),                 # string + leaves + berries; top of the string = z 4.6
    "santa_hat":        dict(size=(1.7, 1.6, 1.3)),                 # lying on a couch / floor
    "santa_beard":      dict(size=(1.5, 0.5, 1.5)),                 # the beard on its own (fell off)
    "blue_slippers":    dict(size=(2.8, 2.4, 1.0)),                 # a pair; stand an actor's feet in them
    "clock_dial":       dict(size=(5.0, 0.4, 5.0)),                 # big wall clock, faces +x: turn it with yaw (90 = +y)
    "clock_minute":     dict(size=(0.3, 0.3, 2.1)),                 # its hands: same pos (dial centre), path pitch turns them
    "clock_hour":       dict(size=(0.3, 0.3, 1.5)),
    "love_heart":       dict(size=(1.6, 0.4, 1.5)),                 # floating pink heart
    "cross_mark":       dict(size=(6.0, 0.4, 6.0)),                 # a big red X ("no such thing")
    "hall_sign":        dict(size=(6.4, 0.3, 2.6)),                 # green wall sign, "text" in white
}
