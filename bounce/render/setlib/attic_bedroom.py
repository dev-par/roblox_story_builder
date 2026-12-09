"""attic_bedroom: a kid's bedroom up in the attic (saved set; metadata in attic_bedroom.json). Night by default.

The roof ridge runs front to back (along y) at x 0, z 16. The side walls are low knee walls (z 8) at x -11 and +11,
with the ceiling sloping up from each to the ridge. Grey-blue painted planks on walls and ceiling, a warm wood floor.
- Left wall (x -11): a big window (y -6.5..-0.5, z 2..7.6) with blue curtains, looking out on a lit city at night.
- Back wall (y -10, a gable): a light-blue door (x 3.5), a mirror leaning on it (x 8), a Captain-style hero poster
  near the window corner (x -8), a small side table (x 9.5, y -8).
- The bed: head against the left wall at y 3.5, foot toward +x (sit: x -6.5, y 3.5, h 2.2, yaw -90 faces +x).
- A desk on the right wall (x 9.5, y -1), top z 3.6, with a phone on it at (8.6, -1.6).
- A round blue rug at (1.5, 0) r 4.5, a blue ball (-6.5, -8), slippers by the bed (-3.6, 6.4).
- String lights along both wall-tops. Env POSTER_TEXT changes the poster's words (default "CAPTAIN SOLAR").
Indoor: every wall and both roof slopes are cutaways. Good for an attic bedroom at night (a
hero floating outside the window) or any bedroom-at-night scene.
"""
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

X0, X1, Y0, Y1 = -11.0, 11.0, -10.0, 9.0
KNEE, RIDGE = 8.0, 16.0
WIN = (-6.5, -0.5, 2.0, 7.6)          # window on the left wall: y0, y1, z0, z1


def _roof_z(x):
    return KNEE + (RIDGE - KNEE) * (1 - abs(x) / X1)


def build(rng, lk):
    night = bool(lk.get("night"))
    floor = S.plank_mat("at_floor", "#9a5a2c", "#87491f", width=1.1, length=9.0, axis="xy", gap="#4a2810",
                        rough=0.45, grain=0.45)
    plane("at_floor", X0 - 0.5, Y0 - 40, X1 + 40, Y1 + 40, 0.0, floor)       # not past the window wall
    plane("at_street", -400, -400, X0 - 0.5, 400, -30.0, S.asphalt_mat("at_street"))  # far below: the street
    wall_x = S.plank_mat("at_wall_x", "#a9b6cc", "#93a2bb", width=1.0, length=16.0, axis="yz", angle=0.0)
    wall_y = S.plank_mat("at_wall_y", "#a9b6cc", "#93a2bb", width=1.0, length=16.0, axis="xz", angle=0.0)
    roof = S.plank_mat("at_roof", "#b3c0d4", "#9aa9c0", width=1.0, length=9.0, axis="yz", angle=0.0)
    trim = mat("at_trim", "#f4f6fa", 0.5)
    base = mat("at_skirt", "#e8edf4", 0.5)

    # left knee wall with the window hole
    L = Batch("at_left")
    y0w, y1w, z0w, z1w = WIN
    for (ya, yb, za, zb) in ((Y0, y0w, 0, KNEE), (y1w, Y1, 0, KNEE), (y0w, y1w, 0, z0w), (y0w, y1w, z1w, KNEE)):
        L.box((X0 - 0.25, (ya + yb) / 2, (za + zb) / 2), (0.5, yb - ya, zb - za), wall_x)
    L.box((X0 + 0.05, (Y0 + Y1) / 2, 0.3), (0.12, Y1 - Y0, 0.6), base)
    for (yc, zc, sy, sz) in (((y0w + y1w) / 2, z0w, y1w - y0w + 0.6, 0.35), ((y0w + y1w) / 2, z1w, y1w - y0w + 0.6, 0.3),
                             (y0w, (z0w + z1w) / 2, 0.3, z1w - z0w), (y1w, (z0w + z1w) / 2, 0.3, z1w - z0w),
                             ((y0w + y1w) / 2, (z0w + z1w) / 2, 0.14, z1w - z0w)):
        L.box((X0 + 0.05, yc, zc), (0.45, sy, sz), trim)
    L.box((X0 + 0.4, (y0w + y1w) / 2, z0w - 0.1), (0.9, y1w - y0w + 1.0, 0.25), trim)        # sill
    cutaway(L.build(), (X0 + 1.2, 0, 0), (1, 0, 0))
    C = Batch("at_curtains")                                                                 # curtains + rod
    cur = mat("at_curtain", "#1f4fa8", 0.8)
    for yc in (y0w - 0.9, y1w + 0.9):
        for k in range(4):
            C.box((X0 + 0.7, yc - 0.6 + k * 0.4, (z0w + z1w + 1.4) / 2 - 0.4), (0.35, 0.36, z1w - z0w + 2.4), cur)
    C.box((X0 + 0.85, (y0w + y1w) / 2, z1w + 0.7), (0.12, y1w - y0w + 4.2, 0.12), mat("at_rod", "#1b1f27", 0.4))
    cutaway(C.build(), (X0 + 1.6, 0, 0), (1, 0, 0))

    R = Batch("at_right")
    R.box((X1 + 0.25, (Y0 + Y1) / 2, KNEE / 2), (0.5, Y1 - Y0, KNEE), wall_x)
    R.box((X1 - 0.05, (Y0 + Y1) / 2, 0.3), (0.12, Y1 - Y0, 0.6), base)
    cutaway(R.build(), (X1 - 1.2, 0, 0), (-1, 0, 0))

    def gable(name, y, n, door=False):
        G = Batch(name)
        G.box((0, y, KNEE / 2), (X1 - X0, 0.5, KNEE), wall_y)
        for xs in ((X0, 0.0), (0.0, X1)):                     # the triangle above the knee height
            xa, xb = xs
            pts = [(xa, y - n * 0.25, KNEE), (xb, y - n * 0.25, KNEE), (xb, y - n * 0.25, _roof_z(xb)),
                   (xa, y - n * 0.25, _roof_z(xa))]
            if n > 0:
                pts = pts[::-1]
            G.quad(pts, wall_y, thick=0.5)
        G.box((0, y - n * 0.3, 0.3), (X1 - X0, 0.12, 0.6), base)
        if door:
            G.box((3.5, y - n * 0.3, 3.4), (3.6, 0.2, 6.8), mat("at_door", "#b9d4ee", 0.5))
            G.box((3.5, y - n * 0.36, 3.4), (4.1, 0.12, 7.3), trim)
            G.box((2.1, y - n * 0.5, 3.4), (0.25, 0.3, 0.25), mat("at_knob", "#e5e7eb", 0.25))
        out = G.build()
        cutaway(out, (0, y - n * 1.2, 0), (0, -n, 0))
    gable("at_back", Y0 - 0.25, -1, door=True)
    gable("at_front", Y1 + 0.25, 1)

    for side in (-1, 1):                                       # the two roof slopes (slabs) + string lights
        Rf = Batch("at_roof%d" % side)
        xa, xb = side * X1, 0.0
        pts = [(xa, Y0 - 0.6, KNEE), (xa, Y1 + 0.6, KNEE), (xb, Y1 + 0.6, RIDGE), (xb, Y0 - 0.6, RIDGE)]
        if side > 0:
            pts = [pts[1], pts[0], pts[3], pts[2]]
        Rf.quad(pts, roof, thick=0.4)
        nx = -side * (RIDGE - KNEE)
        cutaway(Rf.build(), (side * X1 * 0.5, 0, (KNEE + RIDGE) / 2), (nx / abs(nx) * 0.7, 0, -0.7))
        Lt = Batch("at_lights%d" % side)
        bulb = emit_mat("at_bulb", "#fff2cf", 6.0)
        wire = mat("at_wire", "#15171c", 0.5)
        x = side * (X1 - 0.6)
        for k in range(15):
            y = Y0 + 0.8 + k * (Y1 - Y0 - 1.6) / 14
            z = KNEE + 0.2 - 0.35 * math.sin(math.pi * ((k % 3) / 3.0))
            Lt.blob((x, y, z - 0.35), 0.26, bulb, rng, jitter=0.0)
            Lt.box((x, y, z), (0.05, (Y1 - Y0) / 14, 0.05), wire)
        cutaway(Lt.build(shadows=False), (side * X1 * 0.7, 0, 0), (-side, 0, 0))

    # furniture
    F = Batch("at_furniture")
    frame_m, sheet, pillow = mat("at_bedframe", "#8d97a8", 0.6), mat("at_sheet", "#1d4fc4", 0.8), mat("at_pillow", "#f4f6fb", 0.8)
    bx0, by = X0 + 0.4, 3.5
    F.box((bx0 + 4.0, by, 0.7), (8.0, 5.0, 1.4), frame_m)
    F.box((bx0 + 4.1, by, 1.75), (7.6, 4.7, 0.7), sheet)
    F.box((bx0 + 0.5, by, 2.3), (0.6, 5.2, 4.6), frame_m)                     # headboard
    F.box((bx0 + 1.6, by, 2.3), (1.6, 3.6, 0.6), pillow)
    F.box((bx0 + 5.2, by, 2.15), (5.0, 4.8, 0.25), sheet)
    desk = S.plank_mat("at_desk", "#c9c6c0", "#b8b4ad", width=0.6, length=6.0, axis="xy", gap="#a19c94", grain=0.6)
    F.box((X1 - 1.6, -1.0, 3.45), (3.4, 7.0, 0.3), desk)                      # desk
    for (dx, dy) in ((-1.4, -4.1), (-1.4, 2.1), (1.4, -4.1), (1.4, 2.1)):
        F.box((X1 - 1.6 + dx * 0.9, -1.0 + dy * 0.9 + 1.0, 1.65), (0.3, 0.3, 3.3), desk)
    F.box((X1 - 2.4, -1.6, 3.65), (0.9, 1.7, 0.1), mat("at_phone", "#111318", 0.3))   # phone
    F.box((X1 - 2.4, -1.6, 3.71), (0.75, 1.5, 0.02), emit_mat("at_phone_screen", "#1f2937", 0.6))
    F.box((9.5, -8.3, 1.4), (2.2, 2.2, 0.2), mat("at_table", "#d6d3cd", 0.5))           # side table
    for (dx, dy) in ((-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)):
        F.box((9.5 + dx, -8.3 + dy, 0.65), (0.2, 0.2, 1.3), mat("at_table", "#d6d3cd", 0.5))
    F.box((7.8, Y0 + 0.7, 3.6), (2.4, 0.25, 6.6), trim)                                 # mirror
    F.box((7.8, Y0 + 0.86, 3.6), (2.0, 0.1, 6.2), mat("at_glass", "#dfe8f5", 0.05, spec=0.9))
    F.cone((1.5, 0.0, 0.0), 4.5, 4.5, 0.08, mat("at_rug", "#3f7fd6", 0.95), sides=40)
    F.cone((1.5, 0.0, 0.0), 3.6, 3.6, 0.1, mat("at_rug_in", "#5590e0", 0.95), sides=40)
    F.blob((-6.5, -8.0, 0.75), 0.75, mat("at_ball", "#3a83ea", 0.35), rng, jitter=0.0)
    for k in (-0.5, 0.5):
        F.box((-3.6 + k * 0.9, 6.4, 0.2), (0.7, 1.4, 0.35), mat("at_slipper", "#5b8fdc", 0.9))
    F.build()

    # hero poster on the back wall by the window
    P = Batch("at_poster")
    px, pz = -8.0, 5.0
    P.box((px, Y0 + 0.08, pz), (3.2, 0.06, 4.6), mat("at_poster_bg", "#fde047", 0.7))
    P.box((px, Y0 + 0.1, pz - 1.75), (3.2, 0.06, 1.0), mat("at_poster_band", "#fff7d6", 0.7))
    sun_m = mat("at_poster_sun", "#f59e0b", 0.6)
    for k in range(12):
        a = 2 * math.pi * k / 12
        P.box((px + 1.05 * math.cos(a), Y0 + 0.13, pz + 0.55 + 1.05 * math.sin(a)), (0.18, 0.04, 0.7), sun_m,
              yaw=0)
    P.box((px, Y0 + 0.15, pz + 0.55), (1.3, 0.05, 1.3), mat("at_poster_face", "#f4c99a", 0.7))
    P.box((px, Y0 + 0.15, pz + 1.25), (1.4, 0.05, 0.45), mat("at_poster_hair", "#f6c445", 0.7))
    ink = mat("at_poster_ink", "#1f2937", 0.7)
    for dx in (-0.3, 0.3):
        P.box((px + dx, Y0 + 0.18, pz + 0.65), (0.13, 0.04, 0.18), ink)
    P.box((px, Y0 + 0.18, pz + 0.25), (0.55, 0.04, 0.08), ink)
    P.box((px, Y0 + 0.15, pz - 0.7), (1.8, 0.05, 0.9), mat("at_poster_suit", "#ffffff", 0.7))
    cutaway(P.build(), (0, Y0 + 1.5, 0), (0, 1, 0))
    t = K.text(os.environ.get("POSTER_TEXT", "CAPTAIN SOLAR"), (px, Y0 + 0.2, pz - 1.75), 0.42, "#ea580c",
               extrude=0.02)                                       # default rot: reads from +y (the room)
    cutaway([t], (0, Y0 + 1.5, 0), (0, 1, 0))

    # outside the window: a night sky backdrop and a lit city (or a day sky)
    S.city_skyline(rng, night, n=90, r=(120, 250), tall_side=-1, name="at_city")
    S.backdrop(-320.0, "x", night, rng=rng)
    # lights: cool fill from the window side, warm bulbs, soft ceiling bounce
    K.area_light((X0 + 1.0, (y0w + y1w) / 2, 5.0), (6.0, 5.0), 900.0 * lk.get("lights", 1.0), "#9fb6ff", shadow=True,
                 rot=(0.0, math.radians(-90), 0.0))
    K.area_light((0, 0, RIDGE - 1.0), (10.0, 10.0), 500.0 * lk.get("lights", 1.0), "#dfe6ff", shadow=False, square=True)
    for side in (-1, 1):
        S.point((side * (X1 - 1.5), 0, KNEE - 0.6), "#ffd9a0", 90.0 * lk.get("lights", 1.0), 1.0)
