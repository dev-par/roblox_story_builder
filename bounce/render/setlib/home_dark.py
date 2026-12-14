"""home_dark: a family living room at night (saved set; metadata in home_dark.json).

The front door is centred on the back wall (y -13): dark wood, a frosted window with cold light behind it, a bright
strip under it (feet can stand in that strip), a deadbolt and a chain. A sofa and rug sit left, a warm floor lamp
beside them, a window with moonlight on the left wall, framed pictures, a coat rack and shoes by the door.
Look key "door": "prop" leaves a real doorway (x -2.7..2.7, z 0..8.1) with a cold porch and night outside; put a
"home_door" prop (hinge) at (-2.7, -12.75, 0) and swing it with a path yaw (+95 = open into the room).
Indoor: every wall and the ceiling are cutaways. Actors stand around the origin, the camera comes from +y.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway

DOOR_Y = -13.0


def build(rng, lk):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 11.0, 11.0
    planks = _noise_mat("ln_planks", "#3b2a22", "#2e2019", scale=6.0, rough=0.45, bump=0.1, detail=2)
    plane("ln_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, planks)
    wall, wain = mat("ln_wall", "#3a4162", 0.85), mat("ln_wain", "#232842", 0.7)
    trim = mat("ln_trim", "#6b5a4c", 0.5)
    cold = emit_mat("ln_cold", "#a9c1ff", 1.5)
    moon = emit_mat("ln_moon", "#8aa2ee", 1.1)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 2.0), (size[0], size[1], 4.0), wain)
        B.box((cx, cy, 4.0 + (H - 4.0) / 2), (size[0], size[1], H - 4.0), wall)
        B.box((cx, cy, 4.05), (size[0], size[1] + 0.08, 0.18), trim)                  # chair rail
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):                                    # THE DOOR
        y = Y0 + 0.3
        B.box((0, y, 4.3), (6.4, 0.3, 8.9), trim)                                                  # frame
        B.box((0, y + 0.18, 4.05), (5.4, 0.2, 8.1), mat("ln_door", "#4a3326", 0.5))                # slab
        B.box((0, y + 0.3, 2.0), (4.4, 0.08, 3.4), mat("ln_door_panel", "#3d291e", 0.55))          # lower panel
        B.box((0, y + 0.3, 5.9), (3.6, 0.12, 3.6), trim)                                           # glass frame
        B.box((0, y + 0.36, 5.9), (3.2, 0.1, 3.2), cold)                                           # frosted glass, lit
        B.box((0, y + 0.43, 5.9), (0.12, 0.06, 3.2), trim)
        B.box((0, y + 0.43, 5.9), (3.2, 0.06, 0.12), trim)
        B.box((0, y + 0.3, 0.12), (5.2, 0.12, 0.26), emit_mat("ln_under", "#dbe7ff", 3.2))          # light under the door
        gold = mat("ln_brass", "#c9a64b", 0.3)
        B.box((1.9, y + 0.4, 3.9), (0.45, 0.3, 0.45), gold)                                        # knob
        B.box((1.9, y + 0.4, 4.9), (0.5, 0.2, 0.9), gold)                                          # deadbolt
        B.box((1.5, y + 0.38, 6.4), (0.9, 0.12, 0.12), gold)                                       # chain
        B.box((-5.6, y - 0.1, 7.6), (1.8, 0.2, 2.4), mat("ln_pic", "#59627f", 0.7))                # pictures
        B.box((5.9, y - 0.1, 7.2), (2.2, 0.2, 1.8), mat("ln_pic2", "#4f5976", 0.7))
        B.box((-5.6, y + 0.02, 7.6), (1.5, 0.1, 2.1), mat("ln_pic_in", "#7a8bb8", 0.6))
        B.box((5.9, y + 0.02, 7.2), (1.9, 0.1, 1.5), mat("ln_pic_in2", "#6d7ca6", 0.6))

    def left(B):                                    # a window: moonlight
        for y in (-5.0, 3.0):
            B.box((X0 + 0.3, y, 6.6), (0.2, 4.4, 4.6), trim)
            B.box((X0 + 0.42, y, 6.6), (0.1, 3.8, 4.0), moon)
            B.box((X0 + 0.5, y, 6.6), (0.1, 0.2, 4.0), trim)
            B.box((X0 + 0.5, y, 6.6), (0.1, 3.8, 0.2), trim)

    def right(B):                                   # a hall doorway into the dark, and a clock
        B.box((X1 - 0.3, -4.0, 3.6), (0.2, 4.4, 7.2), mat("ln_dark", "#05060b", 0.9))
        B.box((X1 - 0.35, 5.0, 8.2), (0.2, 1.6, 1.6), mat("ln_clock", "#d8d2c4", 0.5))

    if lk.get("door") == "prop":                    # a real doorway: put a "home_door" prop at (-2.7, -12.75, 0)
        BW = Batch("ln_back")
        for (cx, sx) in (((X0 - 2.7) / 2, -2.7 - X0), ((X1 + 2.7) / 2, X1 - 2.7)):
            BW.box((cx, Y0 - 0.25, 2.0), (sx, 0.5, 4.0), wain)
            BW.box((cx, Y0 - 0.25, 4.0 + (H - 4.0) / 2), (sx, 0.5, H - 4.0), wall)
            BW.box((cx, Y0 - 0.25, 4.05), (sx, 0.58, 0.18), trim)
        BW.box((0, Y0 - 0.25, (8.1 + H) / 2), (5.4, 0.5, H - 8.1), wall)               # over the door
        y = Y0 + 0.3
        for sx in (-1, 1):
            BW.box((sx * 2.95, y, 4.3), (0.5, 0.3, 8.9), trim)                         # jambs
        BW.box((0, y, 8.5), (6.4, 0.3, 0.6), trim)                                     # header
        BW.box((-5.6, y - 0.1, 7.6), (1.8, 0.2, 2.4), mat("ln_pic", "#59627f", 0.7))
        BW.box((5.9, y - 0.1, 7.2), (2.2, 0.2, 1.8), mat("ln_pic2", "#4f5976", 0.7))
        BW.box((-5.6, y + 0.02, 7.6), (1.5, 0.1, 2.1), mat("ln_pic_in", "#7a8bb8", 0.6))
        BW.box((5.9, y + 0.02, 7.2), (1.9, 0.1, 1.5), mat("ln_pic_in2", "#6d7ca6", 0.6))
        cutaway(BW.build(), (0, Y0, 0), (0, 1, 0))
        OUT = Batch("ln_outside")                                                      # the night outside the door
        OUT.box((0, Y0 - 4.5, 0.1), (16.0, 8.0, 0.2), mat("ln_porch", "#2a2f3c", 0.8))    # porch boards
        OUT.box((0, Y0 - 40.0, 20.0), (120.0, 1.0, 60.0), emit_mat("ln_night", lk.get("outside", "#0b1530"), lk.get("outside_glow", 0.6)))   # sky ("outside": "#cfe6ff" by day)
        for k in range(-3, 4):                                                         # a far fence line
            OUT.box((k * 3.0, Y0 - 14.0, 1.2), (0.4, 0.3, 2.4), mat("ln_fence", "#1a2030", 0.9))
        OUT.box((0, Y0 - 14.0, 1.8), (21.0, 0.25, 0.3), mat("ln_fence", "#1a2030", 0.9))
        OUT.build()
        S.point((3.5, Y0 - 1.5, 8.5), lk.get("porch_light", "#b9ccff"), 260.0 * lk.get("porch_watts", 1.0), 1.0)   # porch light
    else:
        wall_group("ln_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("ln_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("ln_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("ln_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    # rug, sofa (left), coffee table, floor lamp, armchair
    R = Batch("ln_rug")
    R.box((0, -2.0, 0.04), (14.0, 9.0, 0.08), mat("ln_rug", "#5a2630", 0.95))
    R.box((0, -2.0, 0.06), (12.6, 7.6, 0.06), mat("ln_rug2", "#47202a", 0.95))
    R.build()
    SF = Batch("ln_sofa")
    sofa, sofa_d = mat("ln_sofa", "#3b4a63", 0.85), mat("ln_sofa_d", "#2d3a50", 0.85)
    SF.box((-13.0, -8.0, 1.3), (3.2, 8.0, 1.6), sofa)                       # seat
    SF.box((-14.5, -8.0, 3.2), (1.0, 8.0, 3.6), sofa_d)                     # back
    SF.box((-13.0, -11.7, 2.3), (3.2, 0.9, 2.4), sofa_d)                    # arms
    SF.box((-13.0, -4.3, 2.3), (3.2, 0.9, 2.4), sofa_d)
    for k in range(2):
        SF.box((-12.7, -10.0 + k * 3.8, 2.4), (2.4, 3.2, 0.7), mat("ln_cush", "#46587a", 0.9))
    SF.build()
    CT = Batch("ln_table")
    wood = mat("ln_wood", "#4b3426", 0.5)
    CT.box((-6.5, -4.5, 1.5), (4.0, 2.4, 0.3), wood)
    for lx in (-1.6, 1.6):
        for ly in (-0.8, 0.8):
            CT.box((-6.5 + lx, -4.5 + ly, 0.7), (0.3, 0.3, 1.4), wood)
    CT.box((-6.5, -4.5, 1.85), (0.9, 0.9, 0.5), mat("ln_mug", "#c9c2b0", 0.5))      # a mug
    CT.build()
    L = Batch("ln_lamp")
    L.box((-11.0, -12.0 + 0.2, 0.2), (1.2, 1.2, 0.4), wood)
    L.box((-11.0, -11.8, 3.2), (0.18, 0.18, 6.0), mat("ln_lamp_pole", "#2b2118", 0.5))
    L.box((-11.0, -11.8, 6.5), (2.0, 2.0, 1.8), emit_mat("ln_shade", "#ffb867", 2.6))
    L.build()
    S.point((-11.0, -10.0, 6.4), "#ffb066", 1100.0, 0.8)
    S.point((-9.0, -2.0, 7.0), "#ffa860", 260.0, 1.5)                     # warm spill on the people                     # the one warm light
    # shoes and a coat rack by the door
    SH = Batch("ln_shoes")
    for k, (x, c) in enumerate(((3.8, "#1c1c24"), (4.9, "#5b2f2f"), (-4.2, "#2c3b52"))):
        SH.box((x, Y0 + 1.4, 0.3), (0.9, 1.9, 0.6), mat("ln_shoe%d" % k, c, 0.7))
    SH.box((7.8, Y0 + 0.9, 3.6), (0.3, 0.3, 7.2), mat("ln_rack", "#2b2118", 0.5))
    for z, c in ((6.8, "#3b2f52"), (5.2, "#523b2f")):
        SH.box((7.8, Y0 + 1.1, z - 1.3), (1.5, 0.9, 2.6), mat("ln_coat%d" % int(z), c, 0.9))
    SH.build()
    # cold light from the door glass and the window, a little warm bounce, dim ceiling
    K.area_light((0, Y0 + 1.5, 6.0), (4.2, 5.0), 520.0, "#9db8ff", shadow=True, rot=(math.radians(90), 0, 0))
    K.area_light((0, Y0 + 1.5, 0.5), (5.0, 1.0), 260.0, "#cfe0ff", shadow=True, rot=(math.radians(90), 0, 0))
    K.area_light((X0 + 1.0, -1.0, 6.5), (4.0, 12.0), 260.0, "#7f95e0", shadow=False, rot=(0, math.radians(90), 0))
    K.area_light((0, 8.0, 10.0), (16.0, 10.0), 420.0, "#8aa0e8", shadow=False, rot=(math.radians(-45), 0, 0))   # moon fill
    C = Batch("ln_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("ln_ceiling", "#1b1f33", 0.9))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
