"""race_track: a straight running track on the edge of town (saved set; metadata in race_track.json). Day look;
with the "sepia" look it is an old memory.

Six reddish lanes with white lines run along y, from the start far away (y -120) toward the camera side. The
FINISH line is at y 0: a white line across the lanes (x -9..9) under a red FINISH banner on two posts (banner text =
look key "finish", default "FINISH", at z 9). Bleachers full of nothing (put extras on them) stand on the left at
x -16, y -6..6, rows rising toward -x. On the right, at (12, 3), a wooden bench faces the finish line (yaw 90: it
faces -x) for someone who waits there. Grass all round, a row of houses far behind the start, a few trees.
Look keys: "finish" (text).
"""
import sets as S
import sets_school
from sets import Batch, mat, _noise_mat, plane


def build(rng, lk):
    plane("rt_grass", -400, -400, 400, 400, 0.0, _noise_mat("rt_grass", "#6fae4a", "#5f9c3e", scale=30.0, rough=0.95))
    B = Batch("rt_track")
    lane = _noise_mat("rt_lane", "#c0583e", "#b04e36", scale=50.0, rough=0.95, bump=0.1)
    line = mat("rt_line", "#f6f4ee", 0.6)
    B.box((0, -60, 0.05), (19, 260, 0.1), lane)
    for k in range(7):
        B.box((-9 + k * 3, -60, 0.11), (0.2, 260, 0.02), line)
    B.box((0, 0, 0.12), (18.4, 0.9, 0.02), line)                         # the finish line
    red = mat("rt_red", "#c8202a", 0.55)
    post = mat("rt_post", "#e9e9ee", 0.4)
    for sx in (-1, 1):
        B.box((sx * 10.2, 0, 5.5), (0.6, 0.6, 11), post)
    B.box((0, 0, 9.3), (21, 0.4, 2.6), red)
    t = sets_school.text(lk.get("finish", "FINISH"), (0, 0.22, 8.8), 1.9, "#ffffff", extrude=0.06)
    # bleachers on the left (rows rising toward -x)
    wood = mat("rt_bleach", "#b9bfc8", 0.5)
    frame = mat("rt_frame", "#5d6570", 0.6)
    for r in range(5):
        x = -14.5 - r * 1.6
        B.box((x, 0, 0.5 + r * 0.9), (1.6, 14, 0.25), wood)
        B.box((x + 0.6, 0, 0.25 + r * 0.45), (0.2, 14, 0.5 + r * 0.9), frame)
    # a bench by the finish line
    bench = mat("rt_bench", "#8a5a34", 0.7)
    B.box((12, 3, 1.4), (1.6, 5, 0.3), bench)
    B.box((12.8, 3, 2.3), (0.25, 5, 1.6), bench)
    for sy in (-1, 1):
        B.box((12, 3 + sy * 2.2, 0.7), (1.4, 0.3, 1.4), frame)
    # houses far behind the start, trees
    for k in range(9):
        x = -48 + k * 12
        h = rng.uniform(8, 11)
        B.box((x, -150, h / 2), (10, 8, h), mat("rt_house%d" % k, rng.choice(("#e8dcc4", "#d9c2a8", "#cfd4c8")), 0.9))
        B.box((x, -150, h + 1.4), (11, 8.6, 2.8), mat("rt_roof%d" % k, rng.choice(("#6b4a3c", "#8c3f2e")), 0.8))
    leaf = mat("rt_leaf", "#4f8f3a", 0.8)
    for (x, y) in ((-30, -40), (26, -50), (-34, 20), (30, 24), (22, -110)):
        B.box((x, y, 2.5), (1.2, 1.2, 5), mat("rt_trunk", "#6b4a2b", 0.8))
        B.box((x, y, 7.0), (6, 6, 5), leaf)
    B.build()
    return t
