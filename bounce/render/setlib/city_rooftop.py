"""city_rooftop: the edge of a tall building's flat roof at night, high above a glittering city (saved set;
metadata in city_rooftop.json). For villains brooding on a ledge, heroes landing, phone calls on a roof, and (with a
high camera on a "frames" box over the city) aerial shots of a city at night.

The roof is the ground (z 0) over x -14..14, y -2..16; its edge runs along y -2 with a waist-high white parapet
(top z 2.6) and a wide ledge block jutting out at x 0 (top z 2.6: stand someone ON it at (0, -4), "z": 2.6 via
"fly" h 2.6, or on the roof behind it). Below and beyond: city_lights_below (ground at z -90), dark hills on the
horizon, and a lit spire with a glowing sun on top at (60, -260) (the hero's tower; env SPIRE=0 removes it).
Use "look": "city_night".
"""
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    roof = S.concrete_mat("cr_roof", "#7b8496")
    plane("cr_roof", -14, -2, 14, 16, 0.0, roof)
    B = Batch("cr_build")
    white = mat("cr_parapet", "#dfe6f2", 0.6)
    B.box((0, 7, -46), (28, 18, 92), mat("cr_tower", "#2b3550", 0.7))            # the building itself
    B.box((-8.5, -2.0, 1.3), (11.0, 1.2, 2.6), white)                           # parapet each side of the ledge
    B.box((8.5, -2.0, 1.3), (11.0, 1.2, 2.6), white)
    B.box((0, -4.0, 1.3), (6.0, 5.2, 2.6), white)                               # the ledge jutting out
    B.box((0, -6.8, 0.0), (7.0, 0.6, 5.2), white)
    for x in (-13.6, 13.6):
        B.box((x, 7, 1.3), (0.8, 18, 2.6), white)
    B.box((9.0, 10.0, 2.5), (5.0, 4.0, 5.0), mat("cr_hut", "#59637a", 0.7))     # stair hut + vents
    B.box((-9.0, 11.0, 1.0), (2.0, 2.0, 2.0), mat("cr_vent", "#8a93a6", 0.4))
    B.build()
    S.city_lights_below(rng, z=-90.0, r=(25, 430), n=1100)
    H = Batch("cr_hills")
    hm = emit_mat("cr_hill", "#0d1a3a", 0.6)
    for k in range(18):
        a = math.pi * (1.1 + 0.8 * k / 17)
        B2 = (math.cos(a) * 520, math.sin(a) * 520, -90)
        H.blob(B2, rng.uniform(60, 110), hm, rng, jitter=0.08, squash=0.35)
    H.build(shadows=False)
    if os.environ.get("SPIRE", "1") != "0":
        T = Batch("cr_spire")
        T.box((60, -260, -40), (8, 8, 140), mat("cr_spire", "#1f2a44", 0.6))
        T.cone((60, -260, 30), 4.0, 0.5, 14.0, mat("cr_spire2", "#2b3a5c", 0.6), 8)
        T.build()
        sun = Batch("cr_sun")
        sm = emit_mat("cr_sun", "#ffc83d", 7.0)
        sun.blob((60, -258, 48), 3.2, sm, rng, jitter=0.02)
        for k in range(9):
            a = math.pi * k / 8
            sun.box((60 + math.cos(a) * 6.0, -258, 48 + math.sin(a) * 6.0), (0.7, 0.4, 3.0), sm,
                    yaw=0.0)
        sun.build(shadows=False)
    L = lk.get("lights", 1.0)                                  # moonlight over the roof + a cool rim from the city
    K.area_light((0, 4, 22), (26.0, 26.0), 2600.0 * L, "#b8c8ff")
    K.area_light((0, -30, 6), (30.0, 12.0), 1800.0 * L, "#7f9cff", rot=(math.radians(-80), 0, 0))
    S.point((0, 2, 8), "#c8d6ff", 600.0 * L, 3.0)
    K.area_light((0, 14, 9), (16.0, 8.0), 1800.0 * L, "#d6e0ff", rot=(math.radians(70), 0, 0))   # face light
