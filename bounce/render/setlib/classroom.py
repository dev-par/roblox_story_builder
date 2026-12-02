"""classroom: a school classroom (saved set; metadata in classroom.json).

Chalkboard on the back wall (y -13), windows on the left, door + bulletin board on the right, rows of kid desks
behind the actors, a teacher's desk on screen-right. Indoor: every wall and the ceiling are cutaways.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 11.0, 11.0
    floor = _noise_mat("cr_floor", "#c9a26b", "#b98f57", scale=5.0, rough=0.5, bump=0.08, detail=2)
    plane("cr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wall, base = mat("cr_wall", "#f6ecc8", 0.85), mat("cr_base", "#4a8f7c", 0.6)
    trim, board_c = mat("cr_trim", "#fffaf0", 0.5), mat("cr_board", "#2f5d50", 0.9)
    frame = mat("cr_frame", "#8a5a2b", 0.5)
    sky = emit_mat("cr_window", "#d8ecff", 2.0)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 2.0), (size[0], size[1], 4.0), base)
        B.box((cx, cy, 4.0 + (H - 4.0) / 2), (size[0], size[1], H - 4.0), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):                                    # chalkboard, tray, clock, ABC strip
        B.box((0, Y0 + 0.3, 6.6), (15.0, 0.2, 5.6), frame)
        B.box((0, Y0 + 0.42, 6.6), (14.2, 0.1, 4.8), board_c)
        B.box((0, Y0 + 0.45, 4.0), (14.6, 0.5, 0.25), frame)                       # chalk tray
        for k, c in enumerate(("#ffffff", "#ffd166", "#ef476f")):
            B.box((-5.5 + k * 0.9, Y0 + 0.62, 4.2), (0.5, 0.18, 0.12), mat("chalk%d" % k, c, 0.6))
        for k in range(4):                                                         # scribbles on the board
            B.box((-4.0 + k * 3.1, Y0 + 0.5, 7.8 - 0.4 * (k % 2)), (2.4, 0.04, 0.12), mat("scribble", "#f3f4f6", 0.6))
        B.box((9.4, Y0 + 0.45, 8.9), (2.0, 0.2, 2.0), mat("clock_rim", "#1f2937", 0.5))
        B.box((9.4, Y0 + 0.56, 8.9), (1.7, 0.1, 1.7), mat("clock_face", "#ffffff", 0.4))
        B.box((9.4, Y0 + 0.62, 9.25), (0.08, 0.06, 0.7), mat("clock_hand", "#111827", 0.4))
        B.box((9.65, Y0 + 0.62, 8.9), (0.6, 0.06, 0.08), mat("clock_hand", "#111827", 0.4))
        for k in range(10):                                                        # alphabet banner
            B.box((-8.5 + k * 1.9, Y0 + 0.4, 10.2), (1.4, 0.12, 0.9),
                  mat("abc%d" % (k % 4), ("#ef4444", "#3b82f6", "#facc15", "#22c55e")[k % 4], 0.7))

    def left(B):                                    # windows (bright daylight)
        for y in (-8.0, -1.0, 6.0):
            B.box((X0 + 0.3, y, 6.4), (0.2, 4.6, 4.4), trim)
            B.box((X0 + 0.42, y, 6.4), (0.1, 4.0, 3.8), sky)
            B.box((X0 + 0.5, y, 6.4), (0.1, 0.2, 3.8), trim)
            B.box((X0 + 0.5, y, 6.4), (0.1, 4.0, 0.2), trim)

    def right(B):                                   # door and bulletin board
        B.box((X1 - 0.3, 6.5, 3.2), (0.2, 3.6, 6.4), mat("cr_door", "#9a6a3a", 0.5))
        B.box((X1 - 0.42, 6.5, 3.2), (0.1, 3.0, 5.8), mat("cr_door2", "#b07d46", 0.5))
        B.box((X1 - 0.3, -4.0, 6.4), (0.2, 7.0, 4.0), mat("cork", "#c58a50", 0.9))
        for k in range(6):
            B.box((X1 - 0.45, -6.6 + k * 1.05, 6.4 + 0.7 * math.sin(k * 1.7)), (0.08, 0.8, 0.9),
                  mat("paper%d" % (k % 3), ("#fde68a", "#bfdbfe", "#fbcfe8")[k % 3], 0.8))

    wall_group("cr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("cr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("cr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("cr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    # kid desks in rows behind the actors, all facing the board (-y)
    D = Batch("desks")
    top, leg, seat = mat("desk_top", "#e0b878", 0.55), mat("desk_leg", "#6b7280", 0.4), mat("desk_seat", "#3b82f6", 0.6)
    for row, y in enumerate((-6.2, -9.6)):
        for k, x in enumerate(range(-12, 13, 4)):
            if row == 0 and abs(x) < 5:
                continue                              # keep the middle of the front row clear for the actors
            D.box((x, y, 2.45), (2.8, 1.9, 0.22), top)
            for lx in (-1.2, 1.2):
                for ly in (-0.7, 0.7):
                    D.box((x + lx, y + ly, 1.2), (0.16, 0.16, 2.4), leg)
            D.box((x, y + 1.9, 1.5), (1.6, 1.5, 0.2), seat)
            D.box((x, y + 2.65, 2.6), (1.6, 0.2, 1.8), seat)
    D.build()
    # teacher's desk (screen right) with an apple, books and a lamp
    T = Batch("teacher_desk")
    wood = mat("td_wood", "#7a4a22", 0.5)
    T.box((13.0, -9.0, 2.9), (6.0, 2.8, 0.3), wood)
    T.box((13.0, -9.0, 1.4), (5.6, 2.4, 2.8), mat("td_body", "#8d5a2e", 0.6))
    T.box((11.4, -9.0, 3.5), (1.6, 1.2, 0.7), mat("book1", "#ef4444", 0.6))
    T.box((11.4, -9.0, 4.0), (1.4, 1.0, 0.4), mat("book2", "#3b82f6", 0.6))
    T.cone((14.6, -9.0, 3.05), 0.45, 0.35, 0.7, mat("apple", "#e11d48", 0.4), sides=10)
    T.build()
    # bookshelf in the back-left corner
    BS = Batch("bookshelf")
    BS.box((-15.0, -12.0, 3.0), (5.0, 1.2, 6.0), mat("shelf", "#8a5a2b", 0.6))
    for z in (1.2, 3.0, 4.8):
        for k in range(7):
            BS.box((-17.0 + k * 0.62, -11.5, z + 0.55), (0.45, 0.8, 1.0 + 0.2 * (k % 3)),
                   mat("bk%d" % (k % 5), ("#ef4444", "#3b82f6", "#22c55e", "#f59e0b", "#a855f7")[k % 5], 0.7))
    BS.build()
    S.point((0, -4.0, 8.0), "#fff4dc", 700.0, 1.0)
    C = Batch("cr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("cr_ceiling", "#fbf8f0", 0.8))
    for x in (-9.0, 0.0, 9.0):
        C.box((x, -2.0, H - 0.1), (5.0, 1.0, 0.2), emit_mat("cr_light", "#ffffff", 2.2))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -2.0, H - 0.4), (14.0, 10.0), 900.0, "#fff6ea", shadow=True, square=True)
    K.area_light((X0 + 1.0, -1.0, 6.0), (4.0, 14.0), 500.0, "#dbeafe", shadow=False, rot=(0, math.radians(90), 0))
