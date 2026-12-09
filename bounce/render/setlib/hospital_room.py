"""hospital_room: a bright, homely hospital room (saved set; metadata in hospital_room.json). Day.

Cream walls over a sage-green tiled lower wall, pale grey-beige wood floor, pastel bunting, a clock, a light-blue
ceiling. Two areas on the back wall (y -10):
- Left, a patient's bed (prop "bed", head at -y) at (-7, -5.5): lie at x -7, y -5.2, z 2.2, yaw 180 (head toward the
  wall); sit on its edge at (-5.2, -4.5, h 2.1). A side table at (-3.4, -8.6) with a red fire helmet on it, and a
  visitor's chair at (-2.2, -4.0) facing the bed (sit "on": "visitor_chair").
- Right, the nursery corner: a baby's bassinet at (7, -4) (baby lies in it at z 3.2), a shelf of toy bears on the wall
  above (8, -9.6, z 5.8), paper mobiles hanging over it.
Indoor: every wall and the ceiling are cutaways. Good for a last day in
hospital, a newborn, or any sickroom, maternity ward or nursery scene.
"""
import math

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

X0, X1, Y0, Y1, H = -14.0, 14.0, -10.0, 9.0, 11.0


def _lib(name, x, y, z=0.0, yaw=0.0, scale=1.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    floor = S.plank_mat("hr_floor", "#cfc9bf", "#bdb6aa", width=1.4, length=10.0, axis="xy", gap="#8f897f",
                        rough=0.5, grain=0.4)
    plane("hr_floor", X0 - 40, Y0 - 40, X1 + 40, Y1 + 40, 0.0, floor)
    wall = mat("hr_wall", "#ead9bb", 0.85)
    try:
        tile = S._brick_mat("hr_tile", "#6f9a86", "#679180", "#c9d6cf", scale=1.3)
    except Exception:
        tile = mat("hr_tile", "#6f9a86", 0.5)
    trim = mat("hr_trim", "#f4efe6", 0.5)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.6), (size[0], size[1], 3.2), tile)
        B.box((cx, cy, 3.2 + (H - 3.2) / 2), (size[0], size[1], H - 3.2), wall)
        inset = 0.3 if size[1] < size[0] else 0.0
        if size[1] < size[0]:
            B.box((cx, cy - n[1] * 0.3, 3.25), (size[0], 0.12, 0.2), trim)
        else:
            B.box((cx - n[0] * 0.3, cy, 3.25), (0.12, size[1], 0.2), trim)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    wall_group("hr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0))
    wall_group("hr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("hr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0))
    wall_group("hr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    C = Batch("hr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("hr_ceiling", "#9fc4e0", 0.8))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))

    # the bed area
    _lib("bed", -7.0, -5.5)
    T = Batch("hr_table")
    tw = mat("hr_table_wood", "#8a5a33", 0.55)
    T.box((-3.4, -8.6, 2.6), (2.4, 2.0, 0.25), tw)
    for (dx, dy) in ((-1.0, -0.8), (1.0, -0.8), (-1.0, 0.8), (1.0, 0.8)):
        T.box((-3.4 + dx, -8.6 + dy, 1.25), (0.22, 0.22, 2.5), tw)
    T.build()
    _lib("fire_helmet", -3.4, -8.6, 2.73, yaw=20)
    _lib("chair", -2.2, -4.0, yaw=100)
    # the nursery corner
    _lib("bassinet", 7.0, -4.0)
    _lib("toy_shelf", 8.0, -9.55, 5.8)
    _lib("bunting", -7.0, -9.7, 8.0)
    _lib("bunting", 7.0, -9.7, 8.4)
    _lib("wall_clock", 2.0, -9.7, 8.0)
    M = Batch("hr_mobiles")                                   # paper squares hanging over the bassinet
    for k, c in enumerate(("#fde68a", "#bfdbfe", "#bbf7d0", "#fbcfe8", "#ddd6fe", "#fecaca")):
        a = 2 * math.pi * k / 6
        x, y, z = 7.0 + 1.6 * math.cos(a), -4.0 + 1.2 * math.sin(a), 8.0 + 0.6 * (k % 2)
        M.box((x, y, z), (0.9, 0.04, 0.9), mat("hr_paper_" + c[1:], c, 0.9), yaw=rng.uniform(0, 180))
        M.box((x, y, (z + H) / 2), (0.02, 0.02, H - z), mat("hr_thread", "#d1d5db", 0.9))
    M.build()
    K.area_light((0, -3.0, H - 0.5), (14.0, 10.0), 900.0 * lk.get("lights", 1.0), "#fff6e8", shadow=True)
    S.point((-6.0, 3.0, 7.0), "#fff3e0", 150.0 * lk.get("lights", 1.0), 1.0)
    S.point((7.0, 3.0, 7.0), "#eaf4ff", 150.0 * lk.get("lights", 1.0), 1.0)
