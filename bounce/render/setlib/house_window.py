"""house_window: outside a house at night, looking in through a big lit living-room window (saved set; metadata in
house_window.json). For peeking in, overhearing the TV, sneaking past a house.

The house wall runs along y -4 (grey-blue stone, x -16..16) with a wide window (x -9..3, z 2..9.5) into a warm
living room (sofa, lamp, a TV on the back wall at (-3, -15): put a "tv_screen" prop there for words on screen, or
leave env TV=1 for the built-in one). Outside: a dark lawn with little white flowers (actors stand on it, y -2..6).
Use "look": "city_night" or "night".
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
    for (cx, cz, sx, sz) in ((-12.5, 7.0, 7.0, 14.0), (9.5, 7.0, 13.0, 14.0), (-3.0, 1.0, 12.0, 2.0),
                             (-3.0, 11.75, 12.0, 4.5)):
        B.box((cx, -4.5, cz), (sx, 1.0, sz), stone)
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
    K.area_light((-3, -11, 13.5), (14.0, 10.0), 900.0 * lk.get("lights", 1.0), "#ffe2b8")
    S.point((-3, -6, 6), "#ffd9a0", 500.0 * lk.get("lights", 1.0), 2.0)
    S.point((-3, 4, 9), "#a9bcff", 350.0 * lk.get("lights", 1.0), 3.0)
