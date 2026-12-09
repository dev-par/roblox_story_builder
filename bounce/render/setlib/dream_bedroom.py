"""dream_bedroom: a small kid's bedroom at night in dreamy purple (saved set; metadata in dream_bedroom.json).

Lavender walls, a big window on the back wall (y -9, centre x 4) showing a starry blue night with a full moon, a white
bed with a pink frame along the left wall (head at -y; mattress top z 2.2, sleeper at (-5, -3)), a pink rug and a
small lamp. Use "look": "dream" (default) for memories / dreams, "room_night" for a plain night. Good for a
sleeping kid floating above the bed, or any bedtime, dream or night-visit scene.
"""
import math

import proplib
import sets as S
from sets import Batch, mat, emit_mat, plane

X0, X1, Y0, Y1, H = -12.0, 12.0, -9.0, 40.0, 14.0     # long toward +y so cameras stay inside


def build(rng, lk):
    wall = mat("kr_wall", "#8b7fd6", 0.85)
    plane("kr_floor", X0 - 1, Y0 - 1, X1 + 1, Y1 + 1, 0.0,
          S.plank_mat("kr_floor", "#a79fd9", "#9a92cf", width=1.2, length=14.0, rough=0.7, grain=0.3))
    B = Batch("kr_room")
    B.box((X0 - 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0 + 2, H), wall)          # left wall (no ceiling:
    B.box((X1 + 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0 + 2, H), wall)          #   high shots look in)
    wx, wz, ww, wh = 4.0, 6.5, 7.0, 5.6                                            # back wall with a window hole
    for (cx, cz, sx, sz) in (((X0 + wx - ww / 2) / 2, H / 2, (wx - ww / 2) - X0, H),
                             ((wx + ww / 2 + X1) / 2, H / 2, X1 - (wx + ww / 2), H),
                             (wx, (wz - wh / 2) / 2, ww, wz - wh / 2),
                             (wx, (wz + wh / 2 + H) / 2, ww, H - (wz + wh / 2))):
        B.box((cx, Y0 - 0.5, cz), (sx, 1.0, sz), wall)
    white = mat("kr_white", "#f4f2ff", 0.4)
    for (cx, cz, sx, sz) in ((wx, wz - wh / 2, ww + 0.6, 0.4), (wx, wz + wh / 2, ww + 0.6, 0.4),
                             (wx - ww / 2, wz, 0.4, wh), (wx + ww / 2, wz, 0.4, wh), (wx, wz, 0.25, wh)):
        B.box((cx, Y0 + 0.05, cz), (sx, 0.5, sz), white)
    pink, sheet = mat("kr_pink", "#d86fa8", 0.5), mat("kr_sheet", "#f3f0fb", 0.8)  # bed: head at -y, left wall
    B.box((-5.0, -2.5, 0.6), (4.4, 9.0, 1.2), pink)
    B.box((-5.0, -2.5, 1.65), (4.0, 8.6, 1.1), sheet)
    B.box((-5.0, -7.2, 2.0), (4.6, 0.5, 4.0), pink)
    B.box((-5.0, -6.2, 2.45), (2.6, 1.2, 0.5), sheet)                              # pillow
    B.box((-5.0, 0.5, 2.25), (4.1, 4.8, 0.2), mat("kr_quilt", "#c9b8f5", 0.8))
    B.box((3.0, 2.0, 0.03), (6.0, 4.0, 0.06), mat("kr_rug", "#e7a3cf", 0.9))
    B.box((-8.5, -8.0, 1.2), (1.6, 1.6, 2.4), mat("kr_table", "#b8a9ef", 0.6))
    B.box((-8.5, -8.0, 3.0), (0.9, 0.9, 1.0), emit_mat("kr_lamp", "#ffd9f0", 3.0))
    B.build()
    sky = Batch("kr_sky")                                                            # night beyond the window
    sky.box((wx, Y0 - 40.0, wz), (80.0, 1.0, 60.0), emit_mat("kr_night", "#1f3fb8", 1.8))
    sky.box((wx + 1.6, Y0 - 38.0, wz + 1.2), (2.6, 0.4, 2.6), emit_mat("kr_moon", "#fffbe8", 8.0))
    for _ in range(40):
        sky.box((wx + rng.uniform(-14, 14), Y0 - 38.5, wz + rng.uniform(-10, 10)), (0.15, 0.2, 0.15),
                emit_mat("kr_star", "#ffffff", 6.0))
    sky.build(shadows=False)
    S.point((-8.5, -7.0, 4.5), "#ffb3e6", 120.0 * lk.get("lights", 1.0), 1.0)
    S.point((wx, Y0 + 3.0, wz), "#9fb6ff", 260.0 * lk.get("lights", 1.0), 2.0)
