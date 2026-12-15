"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "slip":         dict(size=(1.8, 0.06, 1.0), hand=True,  # a paper slip with a name: a draw, a lottery. Placed:
                         grip=(0.0, 0.0, -1.5), hold_rot=(180.0, 0.0, 0.0)),   # "text"; held: item "slip:NAME",
                                                                 # shown upright above the fist with the arm raised
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "frying_pan":   dict(size=(1.9, 3.4, 0.5), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "pancake_stack": dict(size=(2.0, 2.0, 1.2)),
    "stove":        dict(size=(4.0, 2.4, 2.8)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0), seat=1.85),
    "chair":        dict(size=(2.3, 2.2, 4.0), seat=1.62),     # "seat": a person can sit on it ("on": its name)
    "lawn_chair":   dict(size=(2.1, 2.0, 3.0), seat=1.45),
    "bed":          dict(size=(4.1, 7.4, 4.4), seat=2.1),       # lie on it: z 2.2 (head at -y, so yaw 180 lies head-first)
    # monster story props (2026-12)
    "fridge":       dict(size=(3.2, 2.8, 6.6)),
    "bookshelf":    dict(size=(5.0, 1.4, 7.2)),
    "bookshelf_empty": dict(size=(5.0, 1.4, 7.2)),
    "chess_table":  dict(size=(2.2, 2.2, 2.9)),
    "board_games":  dict(size=(2.2, 1.8, 1.4)),
    "card":         dict(size=(1.6, 1.1, 0.06)),                # "text" is printed on it, lying flat
    "name_card":    dict(size=(1.8, 0.6, 1.25)),               # standing card; "text" (a name) prints on its front
    "picture":      dict(size=(4.4, 0.25, 5.6)),               # framed poster/photo; "image" = a png/jpg shown on it
    "screen_panel": dict(size=(16.6, 0.3, 9.6)),               # a flat screen / jumbotron; "image" = what it shows
    "cereal_box":   dict(size=(2.2, 0.8, 3.0)),                 # "image" on the front
    "lunchbox":     dict(size=(2.4, 1.0, 2.2), hand=True),     # "image" on the front; a kid can hold it
    "ribbon":       dict(size=(3.6, 0.2, 1.6), hand=True),
    "fridge_open":  dict(size=(4.4, 3.4, 7.4)),                 # a kid fits inside (stand them at its centre)
    "paper_list":   dict(size=(5.2, 0.1, 7.6)),                 # "text" goes on it (11 lines fit)
    "highlight":    dict(size=(8.0, 0.05, 0.6)),                # yellow marker bar: place it just behind a line of words
    "bassinet":     dict(size=(3.0, 2.4, 3.9)),                 # a baby lies in it at z 3.2
    "fire_helmet":  dict(size=(1.7, 1.8, 0.8)),
    "toy_shelf":    dict(size=(3.6, 0.7, 1.3)),
    "bunting":      dict(size=(8.2, 0.1, 1.0)),
    "wall_clock":   dict(size=(1.6, 0.2, 1.6)),
    "stopwatch":    dict(size=(1.3, 0.4, 1.6), hand=True),     # a big silver stopwatch, red zone on the dial
    "alarm_clock":  dict(size=(1.3, 0.5, 1.5)),                 # red alarm clock, two bells
    "pillow":       dict(size=(2.2, 1.4, 0.7)),
    "notice_board": dict(size=(6.2, 0.6, 6.7)),                 # "text": "NO POWERS\nWITHIN 1 MILE" goes on the board
    "billboard":    dict(size=(16.4, 1.8, 16.4)),
    "rock_golem":   dict(size=(7.0, 3.0, 10.0)),
    "birthday_cake": dict(size=(2.0, 2.0, 2.0)),
    "party_table":  dict(size=(7.0, 3.0, 3.9)),
    "crate":        dict(size=(3.0, 3.0, 1.8), seat=1.8),
    "balloon":      dict(size=(1.1, 1.1, 9.0)),
    "headstone":    dict(size=(3.4, 4.0, 3.8)),
    "lantern":      dict(size=(0.7, 0.7, 2.2), hand=True, grip=(0.0, 0.0, -1.3)),     # held glowing lantern
    "cottage":      dict(size=(7.0, 6.8, 7.6)),
    "grocery_bag":  dict(size=(1.3, 0.9, 1.9), hand=True),     # held: bread + milk in a paper bag
    "police_car":   dict(size=(9.0, 4.4, 3.6)),                 # red/blue roof lights flash; front at +x
    "tv_screen":    dict(size=(7.4, 1.6, 6.0)),                 # "text": the caption under the picture
    "pet_bowl":     dict(size=(1.9, 1.9, 0.7)),
    "cucumber":     dict(size=(2.6, 0.8, 0.7)),
    "lab_chair":    dict(size=(3.4, 3.0, 12.3), seat=2.0),      # sit "on": "lab_chair" (wires hang from the lamp)                 # "text": "NAME\n1944 - 2026"               # "text" goes on the right half (art on the left)
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
    # HUSS pigeon video (2026-12-02)
    "net":          dict(size=(2.0, 2.0, 5.4), hand=True),
    "cage":         dict(size=(3.4, 3.4, 4.7)),
    "bread":        dict(size=(1.0, 0.6, 0.6), hand=True),
    # "Skip a Cat" video (2026-12-02)
    "console_tower": dict(size=(1.6, 3.0, 3.4)),
    "teddy":        dict(size=(1.2, 0.9, 1.9)),
    "fireball":     dict(size=(2.0, 2.0, 2.0)),
    "ember":        dict(size=(0.4, 0.4, 0.4)),
    # "Half" glove video (2026-12-04)
    "glove":        dict(size=(1.5, 1.2, 2.0), hand=True),
    "pie":          dict(size=(1.9, 1.9, 0.5), hand=True),
    "pie_half":     dict(size=(1.9, 1.0, 0.5), hand=True),
    # added 2026-12-04
    "door_shadow":  dict(size=(2.5, 0.05, 5.2)),
    "door_feet":    dict(size=(2.3, 0.04, 0.22)),
    # three knocks remaster (2026-12-13): swinging front doors (hinge at x 0, leaf to +x)
    "key_hook":     dict(size=(2.6, 0.6, 1.6)),
    "home_door":    dict(size=(5.2, 0.5, 8.0)),
    "porch_door":   dict(size=(4.2, 0.5, 8.0)),
}
try:                                                 # food and coin props (sizes in foodinfo.py, builders in render/foodlib.py)
    import foodinfo as _foodinfo
    PROPS.update(_foodinfo.PROPS)
except ModuleNotFoundError as _e:
    if _e.name != "foodinfo":
        raise
try:                                                 # film-set / studio props (sizes in filminfo.py, builders in render/filmlib.py)
    import filminfo as _filminfo
    PROPS.update(_filminfo.PROPS)
except ModuleNotFoundError as _e:
    if _e.name != "filminfo":
        raise
try:                                                 # mirror-story props (sizes in mirrorinfo.py, builders in render/mirrorlib.py)
    import mirrorinfo as _mirrorinfo
    PROPS.update(_mirrorinfo.PROPS)
except ModuleNotFoundError as _e:
    if _e.name != "mirrorinfo":
        raise
for _lib in ("homeinfo", "brickinfo", "xmasinfo"):               # family-home props; toy brick city (builders: render/homelib.py, bricklib.py)
    try:
        PROPS.update(__import__(_lib).PROPS)
    except ModuleNotFoundError as _e:
        if _e.name != _lib:
            raise
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "hospital_room": {"bed": (-7.0, -4.6, 0.0, 2.1), "visitor_chair": (-2.2, -4.0, 100.0, 1.62)},
    "party_yard": {"party_crate": (-3.5, 1.5, 8.0, 1.8)},
    "lab": {"lab_chair": (0.0, -2.8, 0.0, 2.0)},
    "xmas_living": {"couch1": (3.6, -8.7, 0.0, 1.95), "couch2": (0.0, -8.7, 0.0, 1.95), "couch3": (-3.6, -8.7, 0.0, 1.95)},
    "attic_bedroom": {"bed": (-5.0, 3.5, -90.0, 2.15), "bed_edge": (-3.2, 3.5, -90.0, 2.15)},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, "swing1"/"swing2" on a swing_set prop in the beat, or a
    chair prop in the beat (its "name", or its kind, e.g. "chair")."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    if name in SEATS.get(set_name, {}):
        x, y, yaw, h = SEATS[set_name][name]
        return dict(x=x, y=y, yaw=yaw, h=h)
    # a placed prop someone can sit on (chair, lawn_chair, rocking_chair): "on" = its name or its prop kind
    key = name[5:] if name.startswith("prop:") else name
    for p in props:
        if key in (p.get("name"), p.get("prop")) and PROPS.get(p.get("prop"), {}).get("seat"):
            sc = p.get("scale", 1.0)
            pz = p["pos"][2] if len(p["pos"]) > 2 else 0.0
            return dict(x=p["pos"][0], y=p["pos"][1], yaw=p.get("yaw", 0), h=PROPS[p["prop"]]["seat"] * sc + pz)
    raise ValueError("sit on %r: no such seat in set %s and no chair prop with that name in the beat" % (name, set_name))


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
