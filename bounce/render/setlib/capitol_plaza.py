"""capitol_plaza: a grand civic plaza in front of a white columned capitol, set up for a ceremony (saved set; metadata
in capitol_plaza.json). Day.

The capitol is the back wall: a wide white building (front at y -34, x -36..36, 26 high) on broad steps, ten tall
columns, a pediment, a round clock high on each corner tower, purple-and-gold banners between the columns and a long
banner over the doors ("THE GAMES"; set option "banner" changes it). In front of it, a low wooden stage with a red
carpet (top z 0.05, x -11..11, y -16..-6) under a red arch with "REAPING DAY" on it (option "arch"; "" = no arch),
a chest-high stone pedestal with a glass bowl full of paper slips at (-5, -9) (option "bowl": false removes it) and two flag
poles. Pale stone paving underfoot; red-brick buildings with tall windows line both sides (x +-34, y -24..46) and close the square behind the camera (y 52)
and rope lines mark out rows for a crowd (x -14..14, y 0..18).
Set options go in a beat's look: {"base": "day", "banner": "THE ANNUAL GAMES", "arch": "REAPING DAY"}.
Any ceremony, election, award, parade or public announcement in front of a government building works.
"""
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane

YF = -34.0          # capitol front wall


def _columns(B, x0, x1, n, y, h, stone, cap):
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        B.cone((x, y, 1.8), 1.25, 1.1, h, stone, sides=16)
        B.box((x, y, 1.8 + h + 0.4), (3.2, 3.2, 0.8), cap)
        B.box((x, y, 1.4), (3.0, 3.0, 0.8), cap)


def build(rng, lk):
    paving = S._noise_mat("cpz_paving", "#d9d4ca", "#e7e2d8", scale=12.0, rough=0.85, speck="#b9b2a5", bump=0.1)
    plane("cpz_ground", -300, -300, 300, 300, 0.0, paving)
    white = mat("cpz_white", "#f3f1ea", 0.55)
    trim = mat("cpz_trim", "#e3dfd3", 0.6)
    dark = mat("cpz_dark", "#3a3f4a", 0.7)
    glass = mat("cpz_glass", "#8fb2cf", 0.12, spec=0.8)
    gold = mat("cpz_gold", "#e3b33a", 0.35)
    purple = mat("cpz_purple", "#7b3fbf", 0.6)
    red = mat("cpz_red", "#c62a2a", 0.6)
    B = Batch("cpz_capitol")
    # main block, towers, steps
    B.box((0, YF - 14.0, 13.0), (72.0, 28.0, 26.0), white)
    for sx in (-1, 1):
        B.box((sx * 30.0, YF - 6.0, 18.0), (12.0, 12.0, 36.0), white)              # corner towers
        B.box((sx * 30.0, YF - 6.0, 36.6), (13.0, 13.0, 1.2), trim)
        B.cone((sx * 30.0, YF - 6.0, 37.2), 5.0, 4.6, 4.0, trim, sides=8)
        B.cone((sx * 30.0, YF - 6.0, 41.2), 4.0, 0.0, 4.0, mat("cpz_roof", "#9aa7b2", 0.5), sides=8)
        for z in (8.0, 16.0, 24.0):                                                  # tower windows
            B.box((sx * 30.0, YF + 0.08, z), (3.0, 0.2, 4.5), glass)
    for k in range(4):                                                               # broad steps
        B.box((0, YF + 5.0 - k * 1.2, 0.3 + k * 0.45), (50.0 - k * 1.5, 2.4, 0.6 + k * 0.9), trim)
    B.box((0, YF + 1.0, 0.9), (48.0, 4.0, 1.8), trim)                                # porch floor (z 1.8)
    _columns(B, -18.0, 18.0, 10, YF + 2.0, 20.0, white, trim)
    B.box((0, YF + 2.0, 23.0), (44.0, 4.4, 2.2), trim)                               # beam
    B.quad([(-23.0, YF + 4.2, 24.1), (23.0, YF + 4.2, 24.1), (0, YF + 4.2, 31.0), (0, YF + 4.2, 31.0)], white,
           thick=3.0)                                                               # pediment
    B.box((0, YF - 14.0, 26.6), (60.0, 26.0, 1.2), trim)
    B.cone((0, YF - 14.0, 27.0), 9.0, 8.0, 6.0, white, sides=20)                      # dome
    B.blob((0, YF - 14.0, 33.0), 8.0, mat("cpz_dome", "#dfe4ea", 0.4), squash=0.7)
    for x in (-10.0, 0.0, 10.0):                                                     # doors behind the columns
        B.box((x, YF + 0.1, 5.8), (4.6, 0.3, 8.0), dark)
    # banners: purple with a gold stripe hanging between the columns
    for i in range(9):
        x = -18.0 + 36.0 * (i + 0.5) / 9
        if abs(x) < 3:
            continue
        B.box((x, YF + 2.6, 15.0), (2.2, 0.2, 7.0), purple)
        B.box((x, YF + 2.72, 15.0), (0.5, 0.1, 7.0), gold)
        B.cone((x, YF + 2.6, 11.0), 1.1, 0.0, -0.01, purple, sides=3)
    B.box((0, YF + 4.5, 19.4), (22.0, 0.3, 2.6), purple)                             # long banner over the doors
    B.box((0, YF + 4.6, 19.4), (21.0, 0.2, 2.1), mat("cpz_banner_in", "#5e2a9c", 0.6))
    B.build()
    banner = lk.get("banner", os.environ.get("CAPITOL_BANNER", "THE GAMES"))
    if banner:
        K.text(str(banner), (0, YF + 4.85, 19.4), 1.3, "#f7d774", extrude=0.04)
    for sx in (-1, 1):
        S.clock_face((sx * 30.0, YF + 0.3, 30.0), r=3.4, hhmm="10:10", name="cpz_clock")
    # the stage, arch, bowl and flags
    St = Batch("cpz_stage")
    wood = mat("cpz_stage_wood", "#7a4b2a", 0.75)
    St.box((0, -11.0, -0.2), (24.0, 12.0, 0.5), wood)
    St.box((0, -11.0, 0.03), (22.0, 10.0, 0.06), red)                               # red carpet (flush: actors stand)
    for sx in (-1, 1):
        St.box((sx * 11.6, -11.0, 0.45), (0.8, 12.4, 0.9), mat("cpz_skirt", "#5a1414", 0.7))
    arch = lk.get("arch", "REAPING DAY")
    if arch:
        for sx in (-1, 1):
            St.box((sx * 10.5, -15.5, 5.5), (1.6, 1.6, 11.0), red)
            St.box((sx * 10.5, -15.5, 11.2), (2.2, 2.2, 0.6), gold)
        for k in range(13):                                                          # curved top
            a = math.pi * k / 12
            x, z = -10.5 * math.cos(a), 11.5 + 2.2 * math.sin(a)
            St.box((x, -15.5, z), (2.8, 1.4, 1.6), red, 0.0)
    if lk.get("bowl", True):
        St.cone((-5.0, -9.0, 0.0), 0.6, 0.5, 2.6, white, sides=12)                       # chest-high pedestal
        St.box((-5.0, -9.0, 2.65), (1.5, 1.5, 0.2), trim)
        St.cone((-5.0, -9.0, 2.75), 0.45, 1.05, 0.9, mat("cpz_bowl", "#cfe7f2", 0.08, spec=0.9), sides=16)
        paper = mat("cpz_paper", "#fbf7ea", 0.7)
        for k in range(12):
            a, r = rng.uniform(0, 6.28), rng.uniform(0, 0.75)
            St.box((-5.0 + math.cos(a) * r, -9.0 + math.sin(a) * r, 3.55 + rng.uniform(0, 0.15)), (0.4, 0.28, 0.05),
                   paper, rng.uniform(0, 180))
    for sx in (-1, 1):
        St.cone((sx * 14.0, -14.0, 0), 0.18, 0.12, 14.0, mat("cpz_pole", "#d7d9dd", 0.3), sides=8)
        St.box((sx * 14.0 + sx * 2.0, -14.0, 12.4), (4.0, 0.15, 2.6), purple)
    St.build()
    if arch:
        K.text(str(arch), (0, -14.7, 13.7), 1.15, "#fff7e6", extrude=0.04)
    # rope lines for the crowd rows
    R = Batch("cpz_ropes")
    rope = mat("cpz_rope", "#b8202a", 0.5)
    post = mat("cpz_post", "#c9a43a", 0.3)
    for y in (0.0, 6.0, 12.0, 18.0):
        for x in (-15.0, 15.0):
            R.cone((x, y, 0), 0.25, 0.2, 2.4, post, sides=8)
        R.box((-15.0, y + 3.0, 2.1), (0.12, 6.0, 0.12), rope)
        R.box((15.0, y + 3.0, 2.1), (0.12, 6.0, 0.12), rope)
    R.build()
    # brick buildings on both sides
    brick = S._brick_mat("cpz_brick", "#a5533f", "#934634", "#d8cbbf")
    H = Batch("cpz_town")
    for sx in (-1, 1):
        y = -24.0
        while y < 46.0:
            w = rng.uniform(12.0, 16.0)
            h = rng.uniform(18.0, 26.0)
            x = sx * (36.0 + rng.uniform(0, 2.0))
            H.box((x + sx * 6.0, y + w / 2, h / 2), (12.0, w - 0.4, h), brick)
            H.box((x + sx * 6.0, y + w / 2, h + 0.4), (12.6, w, 0.8), trim)
            for z in range(4, int(h) - 3, 6):
                for j in range(int(w // 4.5)):
                    yy = y + 2.5 + j * 4.5
                    H.box((x - sx * 0.05, yy, z + 1.5), (0.3, 2.2, 3.4), glass)
                    H.box((x - sx * 0.15, yy, z - 0.3), (0.4, 2.8, 0.4), trim)
            y += w
    x = -60.0                                                                        # the far end of the square
    while x < 60.0:
        w, h = rng.uniform(12.0, 16.0), rng.uniform(18.0, 28.0)
        H.box((x + w / 2, 58.0, h / 2), (w - 0.4, 12.0, h), brick)
        H.box((x + w / 2, 58.0, h + 0.4), (w, 12.6, 0.8), trim)
        for z in range(4, int(h) - 3, 6):
            for j in range(int(w // 4.5)):
                xx = x + 2.5 + j * 4.5
                H.box((xx, 51.95, z + 1.5), (2.2, 0.3, 3.4), glass)
                H.box((xx, 51.85, z - 0.3), (2.8, 0.4, 0.4), trim)
        x += w
    for sx in (-1, 1):
        for y in (-6.0, 10.0, 26.0):
            H.cone((sx * 30.0, y, 0), 0.25, 0.2, 9.0, dark, sides=8)                 # street lamps
            H.box((sx * 30.0, y, 9.3), (1.0, 1.0, 1.2), emit_mat("cpz_lamp", "#fff1c9", 1.5))
    H.build()
