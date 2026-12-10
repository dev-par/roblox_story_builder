"""long_hallway: a very long indoor hallway of doors (saved set; metadata in long_hallway.json).

For a hallway that is wrong: too long, doors that all lead back, something at the far end, a chase, a nightmare, a
hotel, an old house. Dark red carpet runner, blue-grey walls over a navy lower panel, white-framed wooden doors on
both sides every 13 studs (the left and right walls at x -4.5 and +4.5), hanging lamps every 14 studs, a window at the
far end (y -165: night sky, or "look": "day" for daylight). The corridor runs along y from y 40 (behind the camera,
closed by a wall) to -165, 9 wide and 9.5 high with a ceiling, so a camera on the walk (from +y) sees it recede.
Look keys: "doors" (default 28: how many doors line each wall, from the camera end), "wall" (colour), "lamps"
(false = unlit). Standing spots: the walk (x -2..2). Use "look": "room_night" (default) or "dark_home".
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane

HW, H, Y_NEAR, Y_FAR = 4.5, 13.0, 40.0, -165.0


def build(rng, lk):
    L = lk.get("lights", 1.0)
    wallc = lk.get("wall", "#5a6f93")
    lit = bool(lk.get("night")) or lk.get("name") in ("room_night", "dark_home", "twilight", "night")
    cy, ln = (Y_NEAR + Y_FAR) / 2, Y_NEAR - Y_FAR
    plane("lh_floor", -HW - 1, Y_FAR - 1, HW + 1, Y_NEAR + 1, 0.0,
          S.plank_mat("lh_floor", "#6e3a24", "#5e3020", width=1.2, length=10.0, rough=0.6, grain=0.3, gap="#2a140c"))
    B = Batch("lh_hall")
    wall, navy = mat("lh_wall", wallc, 0.9), mat("lh_navy", "#232b46", 0.85)
    white, wood = mat("lh_white", "#f1efe9", 0.6), mat("lh_door", "#5a2a20", 0.55)
    gold = mat("lh_knob", "#d8b25a", 0.3)
    for sx in (-1, 1):
        B.box((sx * (HW + 0.5), cy, H / 2), (1.0, ln, H), wall)
        B.box((sx * (HW - 0.05), cy, 2.4), (0.2, ln, 4.8), navy)                       # lower panel
        B.box((sx * (HW - 0.15), cy, 4.9), (0.35, ln, 0.3), white)                     # chair rail
        B.box((sx * (HW - 0.2), cy, 0.35), (0.4, ln, 0.7), white)                      # baseboard
    B.box((0.0, Y_NEAR + 0.5, H / 2), (2 * HW + 2, 1.0, H), wall)                      # closes behind the camera
    B.box((0.0, Y_FAR - 0.5, H / 2), (2 * HW + 2, 1.0, H), wall)                       # far end (with a window)
    ceil = mat("lh_ceil", "#d0bd96", 0.9)
    B.box((0.0, cy, H + 0.5), (2 * HW + 2, ln, 1.0), ceil)
    for y in range(int(Y_NEAR), int(Y_FAR), -7):                                        # ceiling beams
        B.box((0.0, y, H - 0.2), (2 * HW, 0.5, 0.4), mat("lh_beam", "#b5a27c", 0.9))
    rug = mat("lh_rug", "#6e1620", 0.95)
    B.box((0.0, cy, 0.04), (7.0, ln, 0.08), rug)
    B.box((0.0, cy, 0.09), (7.0 - 0.9, ln, 0.04), mat("lh_rug_edge", "#8a2230", 0.95))
    n = int(lk.get("doors", 28))
    for k in range(n):
        y = 30.0 - k * 13.0
        for sx in (-1, 1):
            B.box((sx * (HW - 0.3), y, 3.9), (0.4, 3.6, 7.8), wood)
            for (dy_, w_) in ((-2.0, 0.4), (2.0, 0.4)):
                B.box((sx * (HW - 0.45), y + dy_, 3.9), (0.4, w_, 8.0), white)
            B.box((sx * (HW - 0.45), y, 7.9), (0.4, 4.4, 0.45), white)
            B.box((sx * (HW - 0.55), y + 1.2 * (-sx), 3.7), (0.3, 0.35, 0.35), gold)
            if k % 2 == 1:                                                              # a small framed picture
                B.box((sx * (HW - 0.2), y - 6.5, 6.4), (0.2, 2.0, 2.6), mat("lh_frame", "#3a2418", 0.6))
                B.box((sx * (HW - 0.3), y - 6.5, 6.4), (0.1, 1.5, 2.1), mat("lh_pic%d" % (k % 3), ("#7a8a9a", "#8a7a5a", "#5a7a6a")[k % 3], 0.8))
    B.build()
    lamp_on = lk.get("lamps", True)
    T = Batch("lh_lamps")
    shade = emit_mat("lh_shade", "#fff0c8", 3.0) if (lit and lamp_on) else mat("lh_shade_off", "#e9e2c9", 0.5)
    cord = mat("lh_cord", "#2a2622", 0.6)
    for y in range(int(Y_NEAR) - 4, int(Y_FAR), -14):
        T.box((0.0, y, H - 1.2), (0.12, 0.12, 2.4), cord)
        T.cone((0.0, y, H - 2.6), 0.9, 0.9, 1.1, shade, sides=10)
        T.cone((0.0, y, H - 2.8), 0.6, 0.6, 0.2, shade, sides=10)
    T.build(shadows=False)
    sky = Batch("lh_window")                                                            # a window at the far end
    wz = 5.5
    for (cx, cz, sx, sz) in ((0, wz - 2.4, 4.6, 0.4), (0, wz + 2.4, 4.6, 0.4), (-2.1, wz, 0.4, 4.8), (2.1, wz, 0.4, 4.8),
                             (0, wz, 0.25, 4.8), (0, wz, 4.4, 0.25)):
        sky.box((cx, Y_FAR + 0.15, cz), (sx, 0.4, sz), white)
    sky.box((0.0, Y_FAR - 0.3, wz), (4.0, 0.2, 4.4),
            emit_mat("lh_night", "#18307a", 1.5) if lit else emit_mat("lh_day", "#bfe3ff", 3.0))
    sky.build(shadows=False)
    if lit and lamp_on:
        for y in range(36, -165, -14):
            if -150 < y:
                S.point((0.0, y, H - 3.0), "#ffe2a8", 220.0 * L, 1.2)
        S.point((0.0, Y_FAR + 3.0, wz), "#8fa8ff", 160.0 * L, 1.5)
    else:
        S.point((0.0, 10.0, H - 3.0), "#fff1d6", 600.0 * L, 3.0)
