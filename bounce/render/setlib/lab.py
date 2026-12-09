"""lab: a cold secret laboratory (saved set; metadata in lab.json). Dark navy walls, a glossy blue tiled floor with a
glowing yellow square marked round the chair, white wall panels, a big round ring lamp hanging over a white lab chair
full of wires (lab_chair prop at (0, -3): a kid sits in it, sit "on": "lab_chair"). Sun emblems on the side walls.
For experiments, a kid strapped in a chair, scientists in white coats.
"""
import math

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    tile = S._brick_mat("lb_tile", "#3a5a9a", "#35538f", "#7d9bd6", 1.0)
    plane("lb_floor", -30, -30, 30, 40, 0.0, tile)
    B = Batch("lb_room")
    wall = mat("lb_wall", "#1d2a55", 0.7)
    B.box((0, -14.5, 10), (46, 1, 20), wall)
    B.box((-22.5, 10, 10), (1, 50, 20), wall)
    B.box((22.5, 10, 10), (1, 50, 20), wall)
    panel = mat("lb_panel", "#e5e9f2", 0.4)
    for x in (-10.0, 9.0):
        B.box((x, -13.9, 7.0), (5.0, 0.4, 12.0), panel)
    yl = emit_mat("lb_line", "#facc15", 2.5)
    for (cx, cy, sx, sy) in ((0, -7.5, 9.0, 0.3), (0, 1.5, 9.0, 0.3), (-4.5, -3.0, 0.3, 9.0), (4.5, -3.0, 0.3, 9.0)):
        B.box((cx, cy, 0.03), (sx, sy, 0.05), yl)
    B.box((0, -1.0, 0.03), (1.2, 7.0, 0.04), mat("lb_cable", "#0f172a", 0.4))
    B.build()
    r = proplib.build("lab_chair")
    r.location = (0.0, -3.0, 0.0)
    sun = Batch("lb_sun")
    sm = emit_mat("lb_sun", "#f59e0b", 2.0)
    for x in (-21.9, 21.9):
        sun.blob((x, -4.0, 11.0), 1.4, sm, rng, jitter=0.02)
        for k in range(7):
            a = math.pi * (k / 6.0) - math.pi / 2
            sun.box((x, -4.0 + 2.4 * math.cos(a) * (1 if x < 0 else -1), 11.0 + 2.4 * math.sin(a)), (0.3, 0.4, 1.2),
                    sm)
    sun.build(shadows=False)
    K.area_light((0, -3, 16), (10.0, 10.0), 1500.0 * lk.get("lights", 1.0), "#f2f6ff")
    S.point((0, 6, 8), "#8fb0ff", 400.0 * lk.get("lights", 1.0), 2.0)
