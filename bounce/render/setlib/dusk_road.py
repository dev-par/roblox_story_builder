"""dusk_road: a road on the edge of town at blue hour (saved set; metadata in dusk_road.json). For walking home,
waiting at night, a lonely road, a car stopping.

A two-lane road runs along x (centre y 6, 12 wide); the actors' sidewalk is y -1..2 (walk along it in x). Behind
the sidewalk: a low metal railing (y -2.5), a strip of grass, dark hills and a line of street lamps (lit). A big
billboard stands behind the railing at (4, -9) facing +y; its words come from env BILLBOARD (default
"LOOK UP.\\nHE'S THERE."), a smiling sun on its left half. Use "look": "twilight".
"""
import math
import os

import proplib
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    plane("dr_grass", -300, -300, 300, -2.0, 0.0, S.grass_mat("dr_grass"))
    plane("dr_walk", -300, -2.0, 300, 2.0, 0.02, S.concrete_mat("dr_walk", "#9aa1ad"))
    plane("dr_road", -300, 2.0, 300, 12.0, 0.0, S.asphalt_mat("dr_road"))
    plane("dr_verge", -300, 12.0, 300, 300, 0.0, S.grass_mat("dr_grass2"))
    B = Batch("dr_build")
    metal, post = mat("dr_rail", "#9ca3af", 0.35, spec=0.7), mat("dr_post", "#6b7280", 0.4)
    for z in (1.0, 2.0):
        B.box((0, -2.5, z), (600, 0.15, 0.15), metal)
    for x in range(-150, 151, 4):
        B.box((x, -2.5, 1.0), (0.2, 0.2, 2.0), post)
    line = emit_mat("dr_line", "#f5e7a1", 0.4)
    for x in range(-150, 151, 8):
        B.box((x, 7.0, 0.03), (4.0, 0.3, 0.05), line)
    for x in range(-120, 121, 24):                              # street lamps along the railing
        B.box((x, -3.4, 6.0), (0.35, 0.35, 12.0), post)
        B.box((x, -2.4, 12.0), (0.3, 2.2, 0.3), post)
        B.box((x, -1.4, 11.8), (0.9, 0.9, 0.35), emit_mat("dr_lamp", "#ffe9b8", 6.0))
        if abs(x) <= 48:
            S.point((x, -1.4, 11.0), "#ffd9a0", 900.0 * lk.get("lights", 1.0), 1.0)
    hm = mat("dr_hill", "#1f3550", 0.95)
    for k in range(16):
        B.blob((rng.uniform(-260, 260), rng.uniform(-200, -90), -6), rng.uniform(30, 70), hm, rng, squash=0.35)
    B.build()
    r = proplib.build("billboard")
    r.location = (4.0, -9.0, 0.0)
    t = K.text(os.environ.get("BILLBOARD", "LOOK UP.\nHE'S THERE."), (7.2, -8.6, 12.6), 1.25, "#9a3412",
               extrude=0.03)
    S.city_skyline(rng, True, n=50, r=(150, 230), tall_side=-1, name="dr_city")
