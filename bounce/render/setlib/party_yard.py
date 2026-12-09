"""party_yard: a birthday party on the driveway of a house (saved set; metadata in party_yard.json). Day.

The house front is the back wall (y -10): grey-blue wood siding, two windows with navy shutters (x -10, x -3), a navy
front door (x 2.5) and a white garage door (x 10, 8 wide) under a "HAPPY BIRTHDAY" banner (env BANNER_TEXT changes
it). Pastel bunting along the wall, balloons by the door and the garage, concrete underfoot.
A white party table at (0, -3) (top z 3) with a cake at its left end, and a wooden crate at (-3.5, 1.5) a kid can
sit on (sit "on": "party_crate", h 1.8). The garage door is a good place for a portal (pos (10, -9.4, 4.5)).
Any birthday, block party or barbecue works.
"""
import math
import os

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

Y0 = -10.0


def _lib(name, x, y, z=0.0, yaw=0.0, scale=1.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    plane("py_ground", -200, -200, 200, 200, 0.0, S.concrete_mat("py_concrete", "#c7c9cf"))
    siding = S.plank_mat("py_siding", "#8f9bb0", "#7f8ba1", width=0.9, length=30.0, axis="xz", gap="#5f6a7e",
                         rough=0.8, grain=0.3)
    B = Batch("py_house")
    B.box((0, Y0 - 1.0, 9.0), (60.0, 2.0, 18.0), siding)
    B.box((0, Y0 - 2.0, 18.6), (62.0, 6.0, 1.2), mat("py_eave", "#e5e7eb", 0.5))
    navy, white = mat("py_navy", "#1e3a6e", 0.5), mat("py_white", "#f4f5f7", 0.45)
    glass = mat("py_glass", "#9cc7e8", 0.08, spec=0.9)
    for x in (-10.0, -3.0, -22.0):
        B.box((x, Y0 + 0.05, 7.2), (3.4, 0.2, 4.0), white)
        B.box((x, Y0 + 0.12, 7.2), (2.9, 0.15, 3.5), glass)
        for sx in (-1, 1):
            B.box((x + sx * 2.3, Y0 + 0.1, 7.2), (1.0, 0.25, 4.4), navy)
    B.box((2.5, Y0 + 0.08, 3.6), (3.2, 0.2, 7.2), navy)                                # front door
    B.box((2.5, Y0 + 0.02, 3.7), (3.8, 0.12, 7.6), white)
    B.box((1.4, Y0 + 0.25, 3.6), (0.25, 0.25, 0.25), mat("py_knob", "#d1d5db", 0.3))
    B.box((10.0, Y0 + 0.08, 4.4), (8.0, 0.25, 8.8), white)                              # garage door
    for z in range(1, 8):
        B.box((10.0, Y0 + 0.22, z * 1.1), (8.0, 0.08, 0.08), mat("py_garage_line", "#d6d9de", 0.5))
    B.box((10.0, Y0 + 0.3, 10.2), (9.4, 0.2, 1.6), white)                               # banner
    B.box((10.0, Y0 + 0.35, 10.2), (9.0, 0.15, 1.3), mat("py_banner", "#fff1f5", 0.6))
    B.box((-1.0, Y0 + 0.2, 6.4), (0.4, 0.4, 0.7), emit_mat("py_lamp", "#fff4d6", 3.0))
    B.build()
    t = K.text(os.environ.get("BANNER_TEXT", "HAPPY BIRTHDAY"), (10.0, Y0 + 0.5, 9.85), 0.95, "#e11d48",
               extrude=0.03)
    for x in (-9.0, 4.0):
        _lib("bunting", x, Y0 + 0.4, 9.2)
    for (x, c) in ((-0.8, 0), (0.4, 40), (14.5, 90), (15.3, 140), (5.0, 200)):
        _lib("balloon", x, Y0 + 1.2, -rng.uniform(0, 1.5), yaw=c)
    _lib("party_table", 0.0, -3.0)
    _lib("birthday_cake", -2.4, -3.0, 3.03)
    _lib("crate", -3.5, 1.5, yaw=8)
    S.city_skyline(rng, False, n=60, r=(140, 260), tall_side=1, name="py_city")
    for x in (-34.0, 30.0):                                  # neighbours' trees at the ends
        T = Batch("py_tree")
        S.leafy_tree(T, x, Y0 + 4, 1.3, rng, [mat("py_leaves", "#4d8f2f", 0.8), mat("py_leaves2", "#5a9e36", 0.8)], mat("py_trunk", "#6b4a2b", 0.8))
        T.build()
    S.point((0.0, 6.0, 9.0), "#fff5e6", 300.0 * lk.get("lights", 1.0), 2.0)
