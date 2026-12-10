"""buddy_bedroom: a blue bedroom with a bed and a chair beside it (saved set; metadata in buddy_bedroom.json).

For sleep shifts, bedtime, a friend keeping watch, waking up, a night visit, mornings. Blue walls with white trim, a
dark wooden floor, a dark red rug, a window on the back wall (y -9, centre x -6; night sky and a moon, or daylight by
day: use "look": "room" for morning) and an open doorway on the left wall (y 6) with the hall light spilling in.
The bed has its head at the back wall: mattress top z 2.4, centre (3, -4.2), 5.4 wide, 9 long, white sheets, a dark
headboard. A sleeper lies on it with {"do": "sleep", "x": 3, "y": -4.2, "z": 2.4, "yaw": 0} (head at -y), a person
sits beside it on a "chair" prop at (-2.6, -3.6, 90) facing the bed (yaw 90 faces -x: use yaw -90 for the sitter to
face +x toward the bed). A nightstand stands at (8.4, -6.8), top z 2.5: put an alarm_clock or stopwatch on it with
"pos": [8.4, -6.8, 2.5]. A framed picture hangs on the back wall (x 9) and a small lamp glows on the nightstand
at night. The room is long toward +y so cameras stay inside.
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane

X0, X1, Y0, Y1, H = -12.0, 12.0, -9.0, 40.0, 14.0


def build(rng, lk):
    lit = bool(lk.get("night")) or lk.get("name") in ("room_night", "dark_home", "dream", "twilight", "night")
    L = lk.get("lights", 1.0)
    wall = mat("bb_wall", "#3a54cf" if lit else "#4f6fe0", 0.85)
    white = mat("bb_trim", "#f4f2ee", 0.5)
    wood = mat("bb_wood", "#4a2c1a", 0.6)
    plane("bb_floor", X0 - 1, Y0 - 1, X1 + 1, Y1 + 1, 0.0,
          S.plank_mat("bb_floor", "#7b4a2a", "#6b3f22", width=1.3, length=12.0, rough=0.6, grain=0.35, gap="#2a170d"))
    B = Batch("bb_room")
    B.box((X1 + 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0 + 2, H), wall)                  # right wall
    dy, dw, dh = 6.0, 4.6, 7.6                                                          # left wall with a doorway
    B.box((X0 - 0.5, (Y0 + dy - dw / 2) / 2 - 0.5, H / 2), (1.0, dy - dw / 2 - Y0 + 1, H), wall)
    B.box((X0 - 0.5, (dy + dw / 2 + Y1) / 2, H / 2), (1.0, Y1 - (dy + dw / 2), H), wall)
    B.box((X0 - 0.5, dy, (dh + H) / 2), (1.0, dw, H - dh), wall)
    for sy in (-1, 1):
        B.box((X0 + 0.15, dy + sy * (dw / 2 + 0.15), dh / 2), (0.4, 0.3, dh), white)
    B.box((X0 + 0.15, dy, dh + 0.15), (0.4, dw + 0.6, 0.3), white)
    wx, wz, ww, wh = -6.0, 7.2, 5.2, 5.4                                                 # back wall with a window
    for (cx, cz, sx, sz) in (((X0 + wx - ww / 2) / 2, H / 2, (wx - ww / 2) - X0, H),
                             ((wx + ww / 2 + X1) / 2, H / 2, X1 - (wx + ww / 2), H),
                             (wx, (wz - wh / 2) / 2, ww, wz - wh / 2),
                             (wx, (wz + wh / 2 + H) / 2, ww, H - (wz + wh / 2))):
        B.box((cx, Y0 - 0.5, cz), (sx, 1.0, sz), wall)
    for (cx, cz, sx, sz) in ((wx, wz - wh / 2, ww + 0.6, 0.35), (wx, wz + wh / 2, ww + 0.6, 0.35),
                             (wx - ww / 2, wz, 0.35, wh), (wx + ww / 2, wz, 0.35, wh), (wx, wz, 0.22, wh),
                             (wx, wz, ww, 0.22)):
        B.box((cx, Y0 + 0.05, cz), (sx, 0.5, sz), white)
    for (cx, cy_, sx, sy_) in ((0.0, Y0 + 0.2, X1 - X0, 0.4), (X1 - 0.2, (Y0 + Y1) / 2, 0.4, Y1 - Y0)):
        B.box((cx, cy_, 0.5), (sx, sy_, 1.0), white)                                    # baseboards
    # the bed: head at the back wall
    sheet, frame = mat("bb_sheet", "#f2f1f6", 0.85), wood
    B.box((3.0, -4.2, 0.9), (5.8, 9.4, 1.4), frame)
    B.box((3.0, -4.2, 2.0), (5.4, 9.0, 0.8), sheet)
    B.box((3.0, -8.7, 3.4), (6.0, 0.5, 4.8), frame)
    B.box((3.0, 0.9, 1.6), (6.0, 0.5, 2.4), frame)
    B.box((3.0, -7.4, 2.6), (3.0, 1.4, 0.6), mat("bb_pillow", "#fbfbfd", 0.85))
    # nightstand + picture + rug
    B.box((8.4, -6.8, 1.2), (2.6, 2.6, 2.4), frame)
    B.box((8.4, -5.5, 1.2), (2.2, 0.1, 1.8), mat("bb_drawer", "#5a3622", 0.6))
    for (cx, cz, sx, sz) in ((9.0, 9.0, 3.4, 0.25), (9.0, 11.0, 3.4, 0.25), (7.4, 10.0, 0.25, 2.1), (10.6, 10.0, 0.25, 2.1)):
        B.box((cx, Y0 + 0.3, cz), (sx, 0.3, sz), white)
    B.box((9.0, Y0 + 0.4, 10.0), (3.0, 0.1, 1.8), mat("bb_picture", "#2a55d9", 0.5))
    B.box((3.0, 4.0, 0.04), (13.0, 16.0, 0.08), mat("bb_rug", "#7e1c1f", 0.95))
    B.box((-2.6, -3.0, 0.05), (4.0, 4.0, 0.1), mat("bb_rug2", "#6a1719", 0.95))
    B.build()
    sky = Batch("bb_sky")                                                               # what shows in the window
    if lit:
        sky.box((wx, Y0 - 40.0, wz), (90.0, 1.0, 60.0), emit_mat("bb_night", "#1c3aa8", 1.6))
        sky.box((wx + 1.4, Y0 - 38.0, wz + 1.0), (2.4, 0.4, 2.4), emit_mat("bb_moon", "#fffbe8", 8.0))
        for _ in range(30):
            sky.box((wx + rng.uniform(-14, 14), Y0 - 38.5, wz + rng.uniform(-9, 9)), (0.15, 0.2, 0.15),
                    emit_mat("bb_star", "#ffffff", 6.0))
    else:
        sky.box((wx, Y0 - 40.0, wz), (90.0, 1.0, 60.0), emit_mat("bb_day", "#b9defc", 3.0))
    sky.box((X0 - 12.0, dy, 6.0), (1.0, 14.0, 16.0), emit_mat("bb_hall", "#ffe7bd", 1.2))   # the hall beyond the door
    sky.build(shadows=False)
    if lit:
        S.point((8.4, -6.8, 4.5), "#ffcf8a", 160.0 * L, 0.8)
        S.point((wx, Y0 + 3.0, wz), "#8fa8ff", 420.0 * L, 2.0)
        S.point((X0 + 4.0, dy, 8.0), "#ffe1a8", 150.0 * L, 2.0)
        S.point((2.0, 6.0, 12.0), "#9fb4ff", 420.0 * L, 3.0)
    else:
        S.point((wx, Y0 + 3.0, wz), "#fff1d6", 420.0 * L, 2.5)
