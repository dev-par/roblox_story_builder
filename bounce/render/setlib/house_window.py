"""house_window: outside a house at night, looking in through a big lit living-room window (saved set; metadata in
house_window.json). For peeking in, overhearing the TV, sneaking past a house.

The house wall runs along y -4 (grey-blue stone, x -16..16) with a wide window (x -9..3, z 2..9.5) into a warm
living room (sofa, lamp, a TV on the back wall at (-3, -15): put a "tv_screen" prop there for words on screen, or
leave env TV=1 for the built-in one). Outside: a dark lawn with little white flowers (actors stand on it, y -2..6).
Use "look": "city_night" or "night". Look key "door": "prop" adds a front door at x 7.2..12.4 (a "home_door" prop
with its hinge at (7.2, -4.5, 0); path yaw +95 swings it open outward toward the lawn, -95 into the house).
"""
import math
import os

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    plane("hw_lawn", -200, -4.0, 200, 200, 0.0, S.grass_mat("hw_lawn"))
    plane("hw_floor", -16, -18, 16, -4.0, 0.0, S.plank_mat("hw_floor", "#a08a6e", "#94806a", width=1.0, length=12.0))
    stone = S._brick_mat("hw_stone", "#7d8fa8", "#7488a0", "#5d6c80")
    B = Batch("hw_house")
    for (cx, cz, sx, sz) in ((-12.5, 7.0, 7.0, 14.0), (-3.0, 1.0, 12.0, 2.0),
                             (-3.0, 11.75, 12.0, 4.5)):
        B.box((cx, -4.5, cz), (sx, 1.0, sz), stone)
    if lk.get("door") == "prop":                # a front door at x 7.2..12.4: put a "home_door" prop at (7.2, -4.5, 0)
        for (cx, cz, sx, sz) in ((5.1, 7.0, 4.2, 14.0), (14.2, 7.0, 3.6, 14.0), (9.8, 11.1, 5.2, 5.8)):
            B.box((cx, -4.5, cz), (sx, 1.0, sz), stone)
        dtrim = mat("hw_dtrim", "#eef2f7", 0.4)
        for x in (6.95, 12.65):
            B.box((x, -3.9, 4.1), (0.5, 0.4, 8.4), dtrim)
        B.box((9.8, -3.9, 8.35), (6.2, 0.4, 0.5), dtrim)
        B.box((9.8, -3.0, 0.15), (6.0, 2.0, 0.3), mat("hw_step", "#9aa3b0", 0.8))                # door step
        S.point((9.8, -1.5, 9.2), "#ffd9a0", 160.0 * lk.get("lights", 1.0), 0.6)                # porch lamp
    else:
        B.box((9.5, -4.5, 7.0), (13.0, 1.0, 14.0), stone)
    trim = mat("hw_trim", "#eef2f7", 0.4)
    for (cx, cz, sx, sz) in ((-3, 2.0, 12.6, 0.5), (-3, 9.5, 12.6, 0.5), (-9.2, 5.75, 0.5, 8.0), (3.2, 5.75, 0.5, 8.0),
                             (-3, 5.75, 0.25, 7.5)):
        B.box((cx, -3.9, cz), (sx, 0.6, sz), trim)
    B.box((-3, -3.4, 1.9), (13.0, 1.4, 0.3), trim)                                      # sill
    wall = mat("hw_room", "#c8b79c", 0.85)
    B.box((0, -18.5, 7), (32, 1, 14), wall)
    B.box((-16.5, -11, 7), (1, 15, 14), wall)
    B.box((16.5, -11, 7), (1, 15, 14), wall)
    B.box((0, -11, 14.5), (34, 15, 1), wall)
    B.box((-10.0, -13.5, 1.2), (6.0, 2.6, 2.4), mat("hw_sofa", "#3b5b8c", 0.8))         # sofa
    B.box((-10.0, -14.6, 2.8), (6.0, 0.8, 2.4), mat("hw_sofa", "#3b5b8c", 0.8))
    B.box((6.0, -16.0, 3.5), (0.8, 0.8, 7.0), mat("hw_lampst", "#4b5563", 0.5))
    B.box((6.0, -16.0, 7.4), (1.8, 1.8, 1.4), emit_mat("hw_shade", "#ffe7b8", 3.0))
    gm = mat("hw_flowerleaf", "#2f5d2a", 0.9)
    fm = emit_mat("hw_flower", "#eef3ff", 0.6)
    for _ in range(140):                                         # little white flowers along the wall
        x, y = rng.uniform(-16, 16), rng.uniform(-3.4, -1.0)
        B.box((x, y, 0.35), (0.08, 0.08, 0.7), gm)
        B.box((x, y, 0.75), (0.32, 0.32, 0.18), fm)
    B.build()
    if os.environ.get("TV", "1") != "0":
        r = proplib.build("tv_screen")
        r.location = (-3.0, -17.6, 0.0)
    if lk.get("street"):
        _street(rng, lk)
    K.area_light((-3, -11, 13.5), (14.0, 10.0), 900.0 * lk.get("lights", 1.0), "#ffe2b8")
    S.point((-3, -6, 6), "#ffd9a0", 500.0 * lk.get("lights", 1.0), 2.0)
    S.point((-3, 4, 9), "#a9bcff", 350.0 * lk.get("lights", 1.0), 3.0)


def _street(rng, lk):
    """Look key "street": True: a whole suburban street around the house so no shot shows empty grass or sky.
    Neighbour houses either side (fronts on y -4), a picket fence with a gate (y 13), a sidewalk (y 14..18), a road
    (y 18..32) with a parked car, a far sidewalk and a row of houses facing us (y 44), lampposts, trees, hedges,
    trash cans and a mailbox with HALE crossed out by the gate. At night: lit windows, lamps, a moon."""
    lit = S.lit_look(lk)
    L = lk.get("lights", 1.0)
    B = Batch("hw_street")
    trim = mat("hws_trim", "#f2efe6", 0.5)
    glass = emit_mat("hws_glass", "#ffcf7a", 2.2) if lit else mat("hws_glass_d", "#7fa8c8", 0.15)
    roofs = [mat("hws_roof%d" % i, c, 0.8) for i, c in enumerate(("#3b3f4a", "#5a3a32", "#2f3a4a"))]
    walls = [mat("hws_wall%d" % i, c, 0.85) for i, c in enumerate(("#c98f72", "#7d9a7a", "#6b7ca8", "#d8c9a0", "#9a8fb0"))]
    doors = [mat("hws_door%d" % i, c, 0.6) for i, c in enumerate(("#7a2f2f", "#2f4a6a", "#2f5a3a"))]
    shut = [mat("hws_shut%d" % i, c, 0.6) for i, c in enumerate(("#2f3f6a", "#4a2f3a", "#2f5a4a"))]
    for x in (-32.0, 34.0, -58.0, 60.0):                           # neighbours either side of our house
        S.townhouse(B, x, -4.0, 0.0, rng.choice((16.0, 18.0)), 14.0, 14.0, rng, rng.choice(walls), rng.choice(roofs),
                    trim, glass, rng.choice(doors), floors=2, porch=3.0 if abs(x) < 40 else 0.0, chimney=True,
                    shutters=shut, door_at=rng.uniform(-0.25, 0.25))
    for k in range(-14, 15):                                       # far row, facing us across the road
        x = k * 19.0 + rng.uniform(-1.5, 1.5)
        S.townhouse(B, x, 44.0, 180.0, rng.choice((14.0, 16.0)), 12.0, 13.0, rng, rng.choice(walls), rng.choice(roofs),
                    trim, glass, rng.choice(doors), floors=2, porch=3.0 if rng.random() < 0.6 else 0.0,
                    chimney=rng.random() < 0.5, shutters=shut, door_at=rng.uniform(-0.3, 0.3))
    walk = S.concrete_mat("hws_walk", "#b9b6b0")
    plane("hws_walk1", -200, 14.0, 200, 18.0, 0.03, walk)
    plane("hws_road", -200, 18.0, 200, 32.0, 0.02, S.asphalt_mat("hws_asphalt"))
    plane("hws_walk2", -200, 32.0, 200, 36.0, 0.03, walk)
    curb = mat("hws_curb", "#9a9894", 0.8)
    for y in (18.0, 32.0):
        B.box((0.0, y, 0.2), (400.0, 0.5, 0.4), curb)
    dash = mat("hws_dash", "#e8d27a", 0.6)
    for k in range(-40, 41):
        B.box((k * 5.0, 25.0, 0.06), (2.6, 0.3, 0.04), dash)
    for k in range(-30, 31):                                       # picket fence with a gate gap at x 8..12
        x = k * 1.6
        if 7.6 < x < 12.4:
            continue
        B.box((x, 13.0, 1.5), (0.55, 0.25, 3.0), trim)
    for (x0, x1) in ((-48.0, 7.6), (12.4, 48.0)):
        for z in (1.0, 2.3):
            B.box(((x0 + x1) / 2, 13.0, z), (x1 - x0, 0.2, 0.35), trim)
    path = S.concrete_mat("hws_path", "#c8c2b6")
    plane("hws_path", 8.0, -3.0, 12.0, 14.0, 0.04, path)            # front path from the door to the gate
    hedge = mat("hws_hedge", "#2f5a32", 0.9)
    for x in (-22.0, 22.0):                                        # hedges between the lots
        B.box((x, 4.0, 1.6), (2.2, 16.0, 3.2), hedge)
    can = mat("hws_can", "#3a4a3a", 0.6)
    for k, x in enumerate((14.5, 16.0)):
        B.cone((x, 15.0, 0.0), 0.75, 0.68, 2.6, can, 10)
        B.cone((x, 15.0, 2.6), 0.82, 0.82, 0.2, mat("hws_lid", "#2a3a2a", 0.6), 10)
    post = mat("hws_mpost", "#5a4a3a", 0.8)                         # mailbox by the gate, HALE crossed out
    B.box((6.6, 13.8, 1.6), (0.35, 0.35, 3.2), post)
    B.box((6.6, 13.8, 3.6), (1.0, 1.8, 1.0), mat("hws_mbox", "#2f3a5a", 0.4))
    B.box((7.15, 13.8, 3.6), (0.05, 1.5, 0.5), mat("hws_plate", "#f2efe6", 0.5))
    B.box((7.2, 13.8, 3.6), (0.04, 1.6, 0.1), mat("hws_x", "#c0392b", 0.5), yaw=0.0)
    iron = mat("hws_iron", "#1c1c22", 0.5)
    lamp_m = emit_mat("hws_lamp", "#ffd9a0", 9.0) if lit else mat("hws_lamp_off", "#e9e2d0", 0.4)
    for x in range(-96, 97, 32):                                   # lampposts on our sidewalk
        B.cone((x, 16.8, 0.0), 0.45, 0.32, 0.8, iron, 8)
        B.cone((x, 16.8, 0.8), 0.2, 0.15, 9.2, iron, 8)
        B.box((x, 16.8, 10.6), (0.7, 0.7, 1.2), lamp_m)
        B.cone((x, 16.8, 11.2), 0.7, 0.0, 0.8, iron, 4, rot=math.pi / 4)
        if lit and abs(x) < 70:
            S.point((x, 16.8, 10.0), "#ffd9a0", 260.0 * L, 1.0)
    car = mat("hws_car", rng.choice(("#8a2f2f", "#2f4a6a", "#d8d2c4")), 0.3)   # a parked car across the road
    win = mat("hws_carwin", "#1c2430", 0.1)
    cx, cy = -14.0, 28.5
    B.box((cx, cy, 1.5), (9.0, 4.2, 1.8), car)
    B.box((cx - 0.5, cy, 3.1), (5.0, 3.8, 1.5), win)
    B.box((cx - 0.5, cy, 3.95), (5.2, 4.0, 0.25), car)
    for dx in (-3.0, 3.0):
        for dy in (-2.1, 2.1):
            B.box((cx + dx, cy + dy, 0.8), (1.6, 0.5, 1.6), mat("hws_tyre", "#151515", 0.9))
    B.build()
    TB = Batch("hws_trees")
    bark = mat("hws_bark", "#3a2e28", 0.9)
    leaves = [mat("hws_leaf%d" % i, c, 0.9) for i, c in enumerate(("#3f7a3a", "#4f8a42", "#2f6a32"))]
    for x in (-40.0, -8.0, 26.0, 58.0, -70.0, 88.0):
        if lit:
            S.bare_tree(TB, x, 38.5, rng.uniform(1.1, 1.4), rng, bark)
        else:
            S.leafy_tree(TB, x, 38.5, rng.uniform(0.9, 1.2), rng, leaves, bark)
    for x in (-28.0, 24.0):
        if lit:
            S.bare_tree(TB, x, 8.0, 1.2, rng, bark)
        else:
            S.leafy_tree(TB, x, 8.0, 1.0, rng, leaves, bark)
    TB.build()
    if lit:
        S.moon((-60.0, 160.0, 70.0), r=10.0, glow=5.0)
