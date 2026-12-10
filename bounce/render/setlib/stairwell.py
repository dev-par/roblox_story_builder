"""stairwell: a long wooden staircase climbing away from the camera into the dark (saved set; metadata in
stairwell.json).

For running down (or up) stairs that never end, a chase on stairs, a spooky house. The flight rises toward -y:
steps 1.0 deep and 0.55 high start at y 30 (z 0) and climb to y -100 (z 71.5), with a white railing on the left
(x -3.6) and a blue wall on the right, a sloping brown-board ceiling with a row of lamps, and a landing at the
bottom. A person on the stairs gets z = (30 - y) * -0.55 + 0.55 -> at y 10: z 11; use `{"do": "fly", "h": z}` to
put them on the right step. To run DOWN: start high (e.g. y -40, z 22) and run toward +y while flying down to
the slope. Look key "lamps" (false = dark), "wall" (colour). Use "look": "room_night" (default) or "dark_home".
Steps climb 0.55 per 1.0; the stair is 7 wide (x -3.5..3.5). The top of the flight fades into darkness.
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane

RISE, RUN, Y0, Y1 = 0.55, 1.0, 30.0, -100.0


def build(rng, lk):
    L = lk.get("lights", 1.0)
    lit = bool(lk.get("night")) or lk.get("name") in ("room_night", "dark_home", "twilight", "night")
    wallc = lk.get("wall", "#3f5a8c")
    plane("sw_floor", -9, Y0 - 12, 9, Y0 + 22, 0.0,
          S.plank_mat("sw_floor", "#6e3a24", "#5e3020", width=1.2, length=10.0, rough=0.6, grain=0.3, gap="#2a140c"))
    B = Batch("sw_stairs")
    tread, riser = mat("sw_tread", "#a8703f", 0.65), mat("sw_riser", "#7a4a2a", 0.7)
    wall, white = mat("sw_wall", wallc, 0.9), mat("sw_white", "#f2f0ea", 0.6)
    n = int((Y0 - Y1) / RUN)
    for k in range(n):
        y = Y0 - k * RUN
        z = (k + 1) * RISE
        B.box((0.0, y - RUN / 2, z / 2), (7.0, RUN, z), tread if k % 2 else mat("sw_tread2", "#946036", 0.65))
        B.box((0.0, y + 0.02, z - RISE / 2), (7.0, 0.08, RISE), riser)
    zt = n * RISE
    # walls and the sloping ceiling that follows the flight
    for sx, m in ((1, wall), (-1, None)):
        if m is not None:
            B.quad([(4.0, Y0 + 4.0, 0.0), (4.0, Y1 - 2.0, 0.0), (4.0, Y1 - 2.0, zt + 11.0), (4.0, Y0 + 4.0, 11.0)], m, thick=0.5)
    B.box((4.0, Y0 + 5.0, 6.0), (0.5, 2.0, 12.0), wall)
    B.box((-4.0, Y0 + 5.0, 6.0), (0.5, 2.0, 12.0), wall)
    B.quad([(-4.0, Y0 + 4.0, 0.0), (-4.0, Y1 - 2.0, 0.0), (-4.0, Y1 - 2.0, zt + 11.0), (-4.0, Y0 + 4.0, 11.0)][::-1],
           mat("sw_wall_l", "#2f4876", 0.9), thick=0.5)
    ceil = mat("sw_ceil", "#8a6a48", 0.85)
    B.quad([(-4.2, Y0 + 4.0, 11.0), (4.2, Y0 + 4.0, 11.0), (4.2, Y1 - 2.0, zt + 11.0), (-4.2, Y1 - 2.0, zt + 11.0)], ceil, thick=0.5)
    # the white railing on the left, following the slope
    for k in range(0, n, 3):
        y = Y0 - k * RUN
        z = (k + 1) * RISE
        B.box((-3.4, y, z + 1.5), (0.25, 0.25, 3.0), white)
    B.beam((-3.4, Y0, RISE + 3.1), (-3.4, Y1, zt + 3.1), 0.35, white)
    B.beam((-3.4, Y0, RISE + 0.6), (-3.4, Y1, zt + 0.6), 0.2, white)
    B.build()
    T = Batch("sw_lamps")
    shade = emit_mat("sw_shade", "#fff0c8", 3.0) if (lit and lk.get("lamps", True)) else mat("sw_shade_off", "#e9e2c9", 0.5)
    for y in range(int(Y0) - 2, int(Y1), -9):
        z = (Y0 - y) * RISE / RUN
        T.box((0.0, y, z + 10.0), (0.12, 0.12, 1.4), mat("sw_cord", "#2a2622", 0.6))
        T.cone((0.0, y, z + 8.4), 0.7, 0.7, 0.9, shade, sides=10)
    T.build(shadows=False)
    if lit:
        for y in range(int(Y0) - 2, -60, -9):
            z = (Y0 - y) * RISE / RUN
            S.point((0.0, y, z + 8.0), "#ffe2a8", 700.0 * L, 1.5)
        S.point((0.0, Y0 + 8.0, 9.0), "#9fb4ff", 700.0 * L, 3.0)
    else:
        S.point((0.0, Y0 + 6.0, 9.0), "#fff1d6", 500.0 * L, 3.0)
