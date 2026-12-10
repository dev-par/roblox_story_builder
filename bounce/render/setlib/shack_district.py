"""shack_district: the poorest part of town, a lane of grey, weathered wooden shacks (boarded and broken windows,
rusty roofs) with dead trees, junk, litter, puddles, dry weeds, a broken fence and rags on a line (saved set; metadata in
shack_district.json). For a bleak overcast feel use the "bleak look" in STORY_PIPELINE (grey sky, low colour).

A packed-dirt lane runs left-right (y -2..4) in front of a row of dark plank shacks (fronts at y -8, x -40..40),
small square windows, crooked stovepipes and patched tin roofs (each lane shack hides itself when it would
block the shot); more shacks across the lane behind the camera
(y 30) and further rows beyond. A wooden sign on a post at (-9, -5) (set option "sign", default "DISTRICT 7";
"" = none). Three dressed corners, each a ready-made shot:
- (22, -4): a rusty shopping cart (basket z 1.2..3.4): kids standing at (21.4..22.6, -4.2) look like they ride
  in it (a "school bus").
- (-24, -5): a wall map of the districts: a cork board (top z 7.5, faces +y) with a grid of pastel squares, one
  spot left blank (option "map": false removes it).
- (-36, -4): a small table with one dusty gold trophy (option "trophy": false removes it).
Option "capitol": true adds a huge lit capitol on a hill far down the lane (-x, centre (-330, 11)): stand someone
at (6, 0) facing -x (yaw 90) to look at it (an ending: "tomorrow I go to the capitol").
Any poor village, mining town, slum, shanty town or forgotten neighbourhood works.
"""
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def _shack(B, x, y, yaw, w, d, h, wall, dark, roof, glass, rng):
    """One shack: (x, y) = middle of the front wall, front faces +y when yaw is 0 (or -y when 180)."""
    f = 1 if yaw == 0 else -1
    cy = y - f * d / 2
    B.box((x, cy, h / 2), (w, d, h), wall)
    for k in range(int(h // 1.6)):                                          # plank lines
        B.box((x, y + f * 0.03, 0.8 + k * 1.6), (w + 0.05, 0.06, 0.12), dark)
    rz = h + 1.4
    B.quad([(x - w / 2 - 0.6, y + f * 0.8, h), (x + w / 2 + 0.6, y + f * 0.8, h), (x + w / 2 + 0.6, cy, rz),
            (x - w / 2 - 0.6, cy, rz)], roof, thick=0.3)
    B.quad([(x - w / 2 - 0.6, cy, rz), (x + w / 2 + 0.6, cy, rz), (x + w / 2 + 0.6, y - f * (d + 0.8), h),
            (x - w / 2 - 0.6, y - f * (d + 0.8), h)], roof, thick=0.3)
    B.box((x - w * 0.18, y + f * 0.1, 3.2), (2.6, 0.2, 6.4), dark)                # door
    wx = x + w * 0.22
    B.box((wx, y + f * 0.1, 5.6), (2.4, 0.2, 2.4), glass)                         # window
    B.box((wx, y + f * 0.15, 5.6), (2.6, 0.12, 0.2), dark)
    board = mat("sd_board", "#7d6a55", 0.95)
    r = rng.random()
    if r < 0.45:                                                                  # boarded up with an X
        for a in (38, -38):
            B.box((wx, y + f * 0.28, 5.6), (3.2, 0.12, 0.4), board, 0)
            B.quad([(wx - 1.4, y + f * 0.3, 5.6 - 1.1 * (1 if a > 0 else -1)), (wx + 1.4, y + f * 0.3, 5.6 + 1.1 * (1 if a > 0 else -1)),
                    (wx + 1.4, y + f * 0.3, 5.6 + 1.1 * (1 if a > 0 else -1) + 0.45), (wx - 1.4, y + f * 0.3, 5.6 - 1.1 * (1 if a > 0 else -1) + 0.45)],
                   board, thick=0.1)
    elif r < 0.75:                                                                # broken: a black hole in the glass
        B.box((wx + 0.3, y + f * 0.16, 5.3), (1.1, 0.08, 1.0), mat("sd_hole", "#0e0c0b", 1.0), 20)
    for k in range(rng.randint(1, 3)):                                            # loose planks nailed over holes
        B.box((x + rng.uniform(-w / 2.5, w / 2.5), y + f * 0.2, rng.uniform(1.2, 4.0)), (rng.uniform(1.6, 3.0), 0.1, 0.45),
              board, 0)
    if rng.random() < 0.6:                                                       # stovepipe
        B.cone((x + w * 0.3, cy, h), 0.35, 0.35, rz - h + 2.5, mat("sd_pipe", "#3b3b3b", 0.6), sides=8)
    if rng.random() < 0.5:                                                       # a patch on the roof
        B.box((x + rng.uniform(-w / 4, w / 4), y - f * d * 0.25, (h + rz) / 2 + 0.25), (2.4, 2.2, 0.15),
              mat("sd_tin", "#7b8087", 0.5), rng.uniform(-8, 8))
    for k in range(rng.randint(1, 3)):                                            # rust streaks on the roof
        B.box((x + rng.uniform(-w / 2.2, w / 2.2), y + f * 0.4, h + 0.35), (rng.uniform(1.0, 2.4), 1.0, 0.12),
              mat("sd_rust", "#7a3f22", 0.9), 0)


def build(rng, lk):
    ground = S._noise_mat("sd_ground", "#6f685d", "#7d756a", scale=9.0, rough=0.98, speck="#4f4a42", bump=0.25)
    plane("sd_ground", -400, -400, 400, 400, 0.0, ground)
    lane = S._noise_mat("sd_lane", "#5e4e3e", "#6d5a47", scale=12.0, rough=0.95, speck="#3e3329", bump=0.35)
    plane("sd_lane", -400, -2.0, 400, 4.0, 0.02, lane)
    wall = S.plank_mat("sd_wall", "#4d453e", "#3a332d", width=1.6, length=12.0, axis="xz", gap="#1c1814",
                       rough=0.95, grain=0.6)                            # grey, weathered, unpainted
    dark = mat("sd_dark", "#221b17", 0.9)
    roof = mat("sd_roof", "#2a2a2e", 0.8)
    glass = mat("sd_glass", "#5b6b78", 0.3)
    for row, yaw in ((-8.0, 0), (30.0, 180)):           # the two rows on the lane: each shack hides itself
        x = -60.0                                        # when it stands between the camera and the subject
        k = 0
        while x < 60.0:
            w = rng.uniform(9.0, 12.0)
            one = Batch("sd_shack_%d_%d" % (int(row), k))
            _shack(one, x + w / 2, row + (-1 if yaw == 0 else 1) * rng.uniform(0, 1.2), yaw, w - 1.6,
                   rng.uniform(7, 9), rng.uniform(7.5, 9.0), wall, dark, roof, glass, rng)
            S.occluder(one.build())
            x += w + rng.uniform(1.0, 3.0)
            k += 1
    B = Batch("sd_shacks")
    for row in (-30.0, -48.0, 52.0):                                         # rows further away
        x = -90.0
        while x < 90.0:
            w = rng.uniform(9.0, 12.0)
            _shack(B, x + w / 2, row, 0 if row < 0 else 180, w - 1.6, 8.0, rng.uniform(7.0, 9.5), wall, dark, roof,
                   glass, rng)
            x += w + rng.uniform(2.0, 5.0)
    B.build()
    D = Batch("sd_dressing")
    wood = mat("sd_wood", "#6b4f38", 0.85)
    sign = lk.get("sign", os.environ.get("DISTRICT_SIGN", "DISTRICT 7"))
    if sign:
        D.box((-9.0, -5.0, 2.6), (0.4, 0.4, 5.2), wood)
        D.box((-9.0, -4.75, 4.6), (5.6, 0.3, 1.8), mat("sd_signboard", "#d9cfb8", 0.8))
    # the shopping cart "school bus"
    metal = mat("sd_cart", "#9aa1a8", 0.4)
    cx, cy = 22.0, -4.0
    for (dx, dy) in ((-1.7, -1.1), (1.7, -1.1), (-1.7, 1.1), (1.7, 1.1)):
        D.cone((cx + dx, cy + dy, 0.0), 0.3, 0.3, 0.5, dark, sides=10)
        D.box((cx + dx, cy + dy, 0.75), (0.12, 0.12, 0.5), metal)
    D.box((cx, cy, 1.15), (3.8, 2.6, 0.1), metal)
    for k in range(9):                                                       # wire sides
        u = -1.9 + k * 3.8 / 8
        D.box((cx + u, cy - 1.3, 2.3), (0.06, 0.06, 2.3), metal)
        D.box((cx + u, cy + 1.3, 2.3), (0.06, 0.06, 2.3), metal)
    for z in (1.6, 2.5, 3.4):
        for sy in (-1.3, 1.3):
            D.box((cx, cy + sy, z), (3.8, 0.07, 0.07), metal)
        for sx in (-1.9, 1.9):
            D.box((cx + sx, cy, z), (0.07, 2.6, 0.07), metal)
    D.box((cx + 2.6, cy, 3.6), (0.12, 2.4, 0.12), mat("sd_handle", "#c0392b", 0.5))
    # the district map
    if lk.get("map", True):
        D.box((-24.0, -5.4, 5.0), (8.6, 0.3, 5.6), mat("sd_cork", "#b98a58", 0.9))
        D.box((-24.0, -5.5, 5.0), (9.0, 0.2, 6.0), wood)
        pastel = ["#f8b4c4", "#b4e0f8", "#c8f0b4", "#f8e2a8", "#d8c4f4", "#f4c8a4", "#a8ecd8", "#f0b8e8"]
        i = 0
        for r in range(3):
            for c in range(4):
                if (r, c) == (2, 3):                                         # the spot nobody filled in
                    D.box((-24.0 - 3.0 + c * 2.0, -5.2, 6.6 - r * 1.6), (1.7, 0.06, 1.3), mat("sd_blank", "#e9e2d2", 0.9))
                    continue
                D.box((-24.0 - 3.0 + c * 2.0, -5.2, 6.6 - r * 1.6), (1.7, 0.1, 1.3),
                      mat("sd_map%d" % i, pastel[i % len(pastel)], 0.7))
                i += 1
    if lk.get("trophy", True):
        D.box((-36.0, -4.0, 1.6), (3.2, 2.0, 0.2), wood)
        for (dx, dy) in ((-1.4, -0.8), (1.4, -0.8), (-1.4, 0.8), (1.4, 0.8)):
            D.box((-36.0 + dx, -4.0 + dy, 0.75), (0.2, 0.2, 1.5), wood)
        gold = mat("sd_gold", "#c9a227", 0.35)
        D.box((-36.0, -4.0, 1.85), (0.9, 0.9, 0.3), dark)
        D.cone((-36.0, -4.0, 2.0), 0.12, 0.12, 0.6, gold, sides=10)
        D.cone((-36.0, -4.0, 2.6), 0.2, 0.6, 0.9, gold, sides=14)
        for sx in (-1, 1):
            D.box((-36.0 + sx * 0.7, -4.0, 3.15), (0.12, 0.12, 0.5), gold)
    _bleak(D, rng)
    D.build()
    if lk.get("capitol"):
        _far_capitol(lk)
    if sign:
        K.text(str(sign), (-9.0, -4.55, 4.6), 0.75, "#2b2118", extrude=0.03)
    if lk.get("map", True):
        K.text("MAP OF THE DISTRICTS", (-24.0, -5.15, 7.45), 0.42, "#2b2118", extrude=0.02)


KEEP = ((-36, 3), (-24, 5), (-9, 2.5), (22, 3.5), (0, 6), (4, 3))        # corners and marks left clear


def _clear(x):
    return all(abs(x - k) > r for k, r in KEEP)


def _bleak(D, rng):
    """What makes it read as poor: dead trees, junk, puddles, a sagging fence, rags on a line, dry weeds."""
    bark = mat("sd_bark", "#3a312b", 0.95)
    rustm = mat("sd_rust2", "#7a3f22", 0.9)
    tyre = mat("sd_tyre", "#1d1b1a", 0.9)
    paper = mat("sd_paper", "#cfc8b8", 0.95)
    weed = mat("sd_weed", "#8a7a4a", 0.95)
    puddle = mat("sd_puddle", "#2a2f33", 0.08, spec=0.9)
    crate = mat("sd_crate", "#6d5a44", 0.95)
    # dead trees along the backs of the lane
    for x in (-46, -15, 12, 33, 50):
        y = -6.0 + rng.uniform(-0.6, 0.4)
        h = rng.uniform(7.0, 10.0)
        D.cone((x, y, 0), 0.45, 0.2, h, bark, sides=6)
        for k in range(5):
            z = h * rng.uniform(0.45, 0.95)
            yaw = rng.uniform(0, 360)
            ln = rng.uniform(1.6, 3.2)
            a = math.radians(yaw)
            D.box((x + math.cos(a) * ln / 2, y + math.sin(a) * ln / 2 * 0.3, z + ln * 0.25), (ln, 0.18, 0.18), bark, yaw)
    # junk against the shacks: barrels, tyres, crates, trash
    xs = [x for x in range(-58, 60, 3) if _clear(x)]
    for x in rng.sample(xs, 14):
        y = -6.4 + rng.uniform(-0.3, 0.8)
        k = rng.random()
        if k < 0.3:
            D.cone((x, y, 0), 0.75, 0.75, 1.9, rustm, sides=12)
        elif k < 0.55:
            for j in range(rng.randint(1, 3)):
                D.cone((x, y, 0.32 * j), 0.75, 0.75, 0.3, tyre, sides=14)
        elif k < 0.8:
            D.box((x, y, 0.6), (1.4, 1.2, 1.2), crate, rng.uniform(-25, 25))
            if rng.random() < 0.5:
                D.box((x + 0.3, y, 1.5), (1.1, 1.0, 0.7), crate, rng.uniform(-30, 30))
        else:
            D.box((x, y, 0.5), (1.6, 1.0, 1.0), mat("sd_bag", "#2b2b2b", 0.6), rng.uniform(0, 90))
    for i in range(60):                                                  # scraps of paper and litter everywhere
        x = rng.uniform(-50, 50)
        y = rng.uniform(-7, 20)
        D.box((x, y, 0.04), (rng.uniform(0.25, 0.6), rng.uniform(0.2, 0.45), 0.03), paper, rng.uniform(0, 180))
    for i in range(30):                                                  # dry weeds
        x = rng.uniform(-55, 55)
        y = rng.uniform(-7.5, -5.5)
        for j in range(3):
            D.cone((x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), 0), 0.12, 0.0, rng.uniform(0.6, 1.3), weed, sides=4)
    for (x, y, r) in ((-30, 1.5, 1.8), (8, 2.8, 1.4), (30, 0.5, 2.2), (-52, 2.0, 1.6), (44, 3.0, 1.3)):
        D.cone((x, y, 0.035), r, r, 0.01, puddle, sides=20)
    # a sagging broken fence between two shacks, rags on a line
    fence = mat("sd_fence", "#5a4c3e", 0.95)
    for k in range(8):
        if k in (3, 6):
            continue                                                     # missing pickets
        x = -5.5 + k * 0.7
        D.box((x, -7.0, 1.0 + rng.uniform(-0.25, 0.1)), (0.35, 0.12, 2.0 + rng.uniform(-0.6, 0.0)), fence,
              rng.uniform(-6, 6))
    for (x0, x1, y) in ((38, 46, -6.9), (-50, -42, -6.9)):
        D.box(((x0 + x1) / 2, y, 5.6), (x1 - x0, 0.05, 0.05), mat("sd_line", "#2a2a2a", 0.8))
        for k in range(4):
            x = x0 + 1.0 + k * (x1 - x0 - 2) / 3
            D.box((x, y, 4.9), (1.1, 0.06, 1.3), mat("sd_rag%d" % k, ("#6b6458", "#59605f", "#74685a", "#4f4b47")[k], 0.95),
                  rng.uniform(-6, 6))


def _far_capitol(lk):
    """The capitol far away down the lane (-x), on a hill, lit up: what the district looks at. Set option
    "capitol": true. Centre (-330, 11); it fills the end of the lane seen from x 0..10 looking -x."""
    C = Batch("sd_capitol")
    cx, cy = -330.0, 11.0
    white = mat("sd_cap_white", "#f1ece2", 0.5)
    gold = emit_mat("sd_cap_gold", "#ffcf5a", 2.5)
    win = emit_mat("sd_cap_win", "#ffe7a3", 3.0)
    C.blob((cx + 20, cy, -30), 70, mat("sd_cap_hill", "#4b5a3e", 0.95), None, squash=0.55)
    z0 = 6.0
    C.box((cx, cy, z0 + 3), (30, 70, 6), white)                              # steps / podium
    C.box((cx, cy, z0 + 17), (24, 56, 22), white)                            # main block
    for k in range(9):                                                       # columns on the front (+x face)
        y = cy - 24 + k * 6
        C.cone((cx + 12.8, y, z0 + 6), 1.3, 1.3, 20, white, sides=10)
        C.box((cx + 12.2, y, z0 + 14), (0.3, 2.0, 7.0), win)                 # lit windows between columns
    C.box((cx + 12.5, cy, z0 + 28.5), (3, 58, 3), white)
    C.quad([(cx + 14, cy - 29, z0 + 30), (cx + 14, cy + 29, z0 + 30), (cx + 14, cy + 0.5, z0 + 40), (cx + 14, cy - 0.5, z0 + 40)], white, thick=1.0)
    C.cone((cx, cy, z0 + 28), 13, 13, 8, white, sides=24)                    # drum
    C.blob((cx, cy, z0 + 38), 13, white, None, squash=0.9)                   # dome
    C.cone((cx, cy, z0 + 49), 2.0, 0.0, 12, gold, sides=10)                  # gold spire
    for sy in (-1, 1):                                                       # two towers
        C.box((cx, cy + sy * 40, z0 + 22), (12, 10, 44), white)
        C.cone((cx, cy + sy * 40, z0 + 44), 7.5, 0.0, 14, gold, sides=4, rot=0.785)
        for j in range(4):
            C.box((cx + 6.1, cy + sy * 40, z0 + 10 + j * 8), (0.3, 4, 3), win)
    C.build()
