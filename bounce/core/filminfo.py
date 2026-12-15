"""Sizes for the film-set / studio props (builders: render/filmlib.py). Merged into propinfo.PROPS.
size = (x, y, z) at scale 1, base at z 0, front +y. Hand props are held with +y pointing away from the fist."""

PROPS = {
    # hand props
    "coffee_cup":     dict(size=(0.8, 0.8, 1.15), hand=True, grip=(0.0, 0.62, -1.55), hold_rot=(0.0, 0.0, 0.0)),   # upright in the fist (arm "down")
    "clapper_open":   dict(size=(2.3, 0.2, 2.6), hand=True),       # "text" on the slate
    "clapper_shut":   dict(size=(2.3, 0.2, 2.2), hand=True),
    "script_page":    dict(size=(1.5, 0.06, 2.0), hand=True),      # "text" on the page
    "megaphone":      dict(size=(1.3, 1.7, 1.3), hand=True),
    "tennis_stick":   dict(size=(0.8, 5.6, 1.9), hand=True, grip=(0.0, -0.4, -1.5)),   # ball ~5 studs out from the fist
    "fishing_rod":    dict(size=(0.6, 7.0, 4.9), hand=True, grip=(0.0, -0.1, -1.5)),
    "sandwich":       dict(size=(1.0, 1.0, 0.5), hand=True),
    "paint_roller":   dict(size=(1.2, 3.4, 1.8), hand=True, grip=(0.0, -0.2, -1.5)),
    # floor props
    "film_camera":    dict(size=(2.8, 3.4, 6.9)),                  # lens toward +y at z ~5.3
    "light_stand":    dict(size=(2.8, 2.8, 8.5)),                  # lit softbox faces +y
    "road_case":      dict(size=(3.1, 2.0, 2.0), seat=2.0),
    "directors_chair": dict(size=(2.0, 1.6, 4.2), seat=2.4),
    "dolly_track":    dict(size=(20.4, 2.6, 0.35)),
    "step_ladder":    dict(size=(1.9, 2.1, 7.1)),
    "rowboat":        dict(size=(3.4, 7.0, 1.3), seat=1.25),       # bow at +y; sit on the bench (y -0.3)
    "lake_eye":       dict(size=(12.0, 8.0, 10.0)),                # eye faces +y; raise it out of water with a path
    "freezer_door":   dict(size=(3.5, 0.4, 8.0)),
    "freezer_door_frost": dict(size=(3.5, 0.4, 8.0)),
    "soup_bowl":      dict(size=(1.9, 1.9, 0.7)),
    "present_blue":   dict(size=(2.3, 2.3, 2.5)),
    "present_purple": dict(size=(2.3, 2.3, 2.5)),
    "present_yellow": dict(size=(2.3, 2.3, 2.5)),
    "banner":         dict(size=(14.4, 0.3, 2.6)),
    "warning_sign":   dict(size=(9.4, 0.4, 3.6)),
    "chalkboard":     dict(size=(12.6, 0.8, 8.1)),
    "comment_card":   dict(size=(6.4, 0.3, 1.9)),
    "comment_card_b": dict(size=(6.4, 0.3, 1.9)),
    "comment_card_c": dict(size=(6.4, 0.3, 1.9)),
    "comment_card_d": dict(size=(6.4, 0.3, 1.9)),
    "count_card":     dict(size=(5.2, 0.3, 1.9)),
    "pineapple_house": dict(size=(10.4, 12.0, 17.0)),              # doorway at the front (+y), stand at (0, 3.2)
    "phone_frame":    dict(size=(9.0, 0.7, 18.0)),                  # standing; "image" on the screen
}
