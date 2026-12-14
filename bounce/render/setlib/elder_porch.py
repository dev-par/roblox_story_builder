"""elder_porch: the front porch of a neat house with a rocking chair, on a quiet street (saved set; metadata in
elder_porch.json). Daylight by default (use "look": "dusk" for evening, "twilight"/"city_night" for night).

For a visit to a neighbour, an old person on a porch, a doorstep talk, a warning or a goodbye. A cream house with
white trim, a green door and two lit windows fills the back (front wall at y -10); a porch floor (grey boards,
z 0.9) spans x -9..9, y -10..-3 with white posts, a railing and 2 steps down at y -3; a potted plant and a welcome
mat. A person stands on the porch at (x, -6) with z 0.9, or on the lawn below at y 4 (z 0). A rocking_chair prop
stands at (-4.5, -6.2) facing +y (yaw 0). Lawn and a picket fence in front, a street and houses behind the camera
at y 50. Look keys: "wall" (house colour), "door": "prop" (a real doorway into a lit hall: put a "porch_door"
prop at (-2.1, -10.05, 0.2), path yaw -95 swings it open into the house).
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    lit = bool(lk.get("night"))
    L = lk.get("lights", 1.0)
    plane("ep_lawn", -120, -60, 120, 60, 0.0, S.grass_mat("ep_grass") if not lit else mat("ep_lawn_d", "#2b4a30", 0.95))
    plane("ep_street", -120, 36, 120, 80, 0.01, S.asphalt_mat("ep_asphalt"))
    B = Batch("ep_house")
    trim, wall = mat("ep_trim", "#f4f0e6", 0.6), mat("ep_wall", lk.get("wall", "#f0dcb0"), 0.85)
    roof, green = mat("ep_roof", "#6a4a46", 0.8), mat("ep_door", "#2f6a4a", 0.6)
    glass = emit_mat("ep_glass", "#ffd48a", 2.2) if lit else mat("ep_glass_d", "#8ab4d0", 0.15)
    if lk.get("door") == "prop":                # a doorway (x -2.1..2.1, z 0.9..8.2) into a small warm hall
        for (cx, sx) in ((-8.55, 12.9), (8.55, 12.9)):
            B.box((cx, -15.0, 8.0), (sx, 10.0, 16.0), wall)
        B.box((0.0, -15.0, 12.1), (4.2, 10.0, 7.8), wall)                              # above the door
        B.box((0.0, -17.5, 4.6), (4.2, 5.0, 7.4), wall)                                # back of the hall
        hall = mat("ep_hall", "#e8c890", 0.8)
        B.box((0.0, -15.0 + 0.05, 4.6), (4.15, 0.1, 7.4), hall)
        B.box((0.0, -12.5, 0.85), (4.2, 5.0, 0.1), mat("ep_hallfloor", "#6b4a32", 0.6))
        S.point((0.0, -12.5, 7.0), "#ffd08a", 140.0 * L, 0.8)
    else:
        B.box((0.0, -15.0, 8.0), (30.0, 10.0, 16.0), wall)
    B.box((0.0, -10.0, 0.5), (30.4, 0.5, 1.0), trim)
    for side in (-1, 1):
        B.quad([(-16.0, -10.0 + 0.0, 16.0), (16.0, -10.0, 16.0), (16.0, -15.0, 23.0), (-16.0, -15.0, 23.0)][::side] if side < 0 else
               [(-16.0, -20.5, 16.0), (16.0, -20.5, 16.0), (16.0, -15.0, 23.0), (-16.0, -15.0, 23.0)][::-1], roof, thick=0.5)
    if lk.get("door") != "prop":
        B.box((0.0, -10.05, 4.2), (4.2, 0.3, 8.0), green)                              # front door
    for sx in (-1, 1):
        B.box((sx * 2.3, -10.0, 4.2), (0.4, 0.4, 8.4), trim)
        B.box((sx * 10.0, -10.05, 8.5), (3.4, 0.3, 4.4), glass)
        B.box((sx * 10.0, -10.0, 8.5), (3.9, 0.35, 0.3), trim)
        B.box((sx * 10.0, -10.0, 8.5), (0.3, 0.35, 4.9), trim)
    B.box((0.0, -10.0, 8.4), (4.8, 0.4, 0.5), trim)
    # porch floor, posts, roof, railing, steps
    B.box((0.0, -6.5, 0.45), (18.0, 7.0, 0.9), mat("ep_porch", "#8d8f98", 0.7))
    for sx in (-1, 1):
        B.box((sx * 8.6, -3.4, 5.0), (0.6, 0.6, 8.2), trim)
    B.box((0.0, -3.4, 9.3), (18.4, 1.0, 0.6), trim)
    B.quad([(-9.6, -2.8, 9.4), (9.6, -2.8, 9.4), (9.6, -10.0, 11.5), (-9.6, -10.0, 11.5)][::-1], roof, thick=0.4)
    for k in range(7):
        x = -8.0 + k * 2.6
        if abs(x) < 2.4:
            continue
        B.box((x, -3.4, 2.2), (0.25, 0.25, 2.6), trim)
    B.box((-5.4, -3.4, 3.5), (6.4, 0.3, 0.3), trim)
    B.box((5.4, -3.4, 3.5), (6.4, 0.3, 0.3), trim)
    for k in range(2):
        B.box((0.0, -2.6 + k * 0.9, 0.3 - k * 0.25 + 0.2 - 0.2), (4.4, 1.0, 0.6 - k * 0.4 + 0.0), trim)
    B.box((0.0, -8.6, 0.95), (3.0, 1.8, 0.1), mat("ep_mat", "#8a3a2a", 0.95))
    B.box((7.0, -8.6, 1.5), (1.5, 1.5, 1.2), mat("ep_pot", "#b5654a", 0.7))
    B.blob((7.0, -8.6, 3.0), 1.4, mat("ep_plant", "#3f8a4a", 0.9), rng, 0.2)
    # picket fence along the front of the lawn
    for k in range(-24, 25):
        B.box((k * 2.0, 22.0, 1.6), (0.7, 0.3, 3.2), trim)
    B.box((0.0, 22.0, 1.0), (50.0, 0.25, 0.4), trim)
    B.box((0.0, 22.0, 2.4), (50.0, 0.25, 0.4), trim)
    # neighbours behind the camera and a tree
    for x in (-40.0, -12.0, 20.0, 46.0):
        S.townhouse(B, x, 56.0, 180.0, 16.0, 12.0, 12.0, rng, mat("ep_nw%d" % int(x), rng.choice(("#c98f72", "#7d9a7a", "#6b7ca8")), 0.85),
                    roof, trim, glass, green, floors=2)
    B.build()
    TB = Batch("ep_trees")
    S.bare_tree(TB, -22.0, -4.0, 1.3, rng, mat("ep_bark", "#3a2e28", 0.9)) if lit or lk.get("bare") else None
    if not (lit or lk.get("bare")):
        for (x, y) in ((-24.0, 0.0), (26.0, -2.0), (-30.0, 20.0)):
            TB.cone((x, y, 0.0), 0.9, 0.7, 7.0, mat("ep_trunk", "#6a4a32", 0.9), sides=8)
            TB.blob((x, y, 9.0), 5.0, mat("ep_leaf", "#4f9a4a", 0.9), rng, 0.15)
    TB.build()
    if lit:
        S.point((0.0, -6.0, 9.0), "#ffd48a", 420.0 * L, 2.0)
        S.point((0.0, 6.0, 14.0), "#aab8ff", 320.0 * L, 3.0)
