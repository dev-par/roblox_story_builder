"""city_park: a big lawn in a city park, with a tall grey tower and the skyline beyond the trees (saved set; metadata
in city_park.json). Day by default; a beat's "look" can be dusk, city_night or night.

Open lawn around the origin (room for chairs, a crowd, a gathering). A path crosses left-right behind the actors
(y -9) and another runs toward the camera on screen-right (x 16). Full leafy trees ring the lawn, thicker behind,
leaving the camera side (+y) open. Benches and lamps along the back path, flower beds and bushes. A tall grey tower
block stands behind screen-left (x -26, y -70, about 110 high) so it fills the upper left of most shots, and the city
skyline rings the park beyond the trees.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, _noise_mat, plane


def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") == "night"
    plane("cp_lawn", -900, -900, 900, 900, 0.0, S.grass_mat("cp_lawn"))
    path = _noise_mat("cp_path", "#cfc6b6", "#e2dacb", scale=30.0, rough=0.9, speck="#a99f8c", bump=0.1)
    G = Batch("cp_paths")
    G.box((0, -9.0, 0.04), (300.0, 5.0, 0.08), path)
    G.box((16.0, 30.0, 0.04), (5.0, 78.0, 0.08), path)
    G.cone((-30.0, -9.0, 0.0), 7.0, 7.0, 0.1, path, sides=24)                   # a round plaza on the path
    beds = [mat("cp_bed%d" % i, c, 0.8) for i, c in enumerate(("#ff5d8f", "#ffd23f", "#b388ff", "#ffffff"))]
    soil = mat("cp_soil", "#5b3f2a", 0.95)
    for (x, y) in ((-30.0, -9.0), (40.0, -14.0)):
        G.cone((x, y, 0.0), 3.2, 3.2, 0.5, soil, sides=20)
        for k in range(26):
            a, r = rng.uniform(0, 2 * math.pi), 2.8 * math.sqrt(rng.random())
            G.box((x + math.cos(a) * r, y + math.sin(a) * r, 0.7), (0.45, 0.45, 0.45), rng.choice(beds))
    G.build()
    # trees: a ring round the lawn, thicker behind, open toward the camera
    leaves = [mat("cp_leaf%d" % i, c, 0.85) for i, c in enumerate(("#3f8f34", "#4fa63c", "#357a2e"))]
    trunk = mat("cp_trunk", "#6b4a30", 0.85)
    T = Batch("cp_trees")
    spots = [(-44, -22, 1.1), (-22, -24, 1.25), (6, -26, 1.15), (30, -22, 1.3), (52, -24, 1.1), (-58, -6, 1.0),
             (64, -4, 1.2), (-12, -40, 1.3), (20, -44, 1.2), (-40, -46, 1.1), (46, -48, 1.25), (-66, -34, 1.2),
             (74, -30, 1.1), (-30, 14, 1.0), (40, 16, 1.1), (-52, 30, 1.2), (60, 34, 1.15)]
    for (x, y, s) in spots:
        S.leafy_tree(T, x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), s, rng, leaves, trunk)
    for i in range(40):                                          # far trees: a wall of green before the city
        a = 2 * math.pi * i / 40 + rng.uniform(-0.05, 0.05)
        r = rng.uniform(85, 120)
        S.leafy_tree(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(1.2, 1.6), rng, leaves, trunk)
    for k in range(18):                                          # bushes along the back path
        x = rng.uniform(-70, 70)
        if abs(x) < 8:
            continue
        T.blob((x, rng.uniform(-14, -12.5), 1.0), rng.uniform(1.2, 1.8), rng.choice(leaves), rng, squash=0.7)
    T.build()
    # benches and lamps along the back path (free-standing: hidden when they would block the subject)
    Bn = Batch("cp_benches")
    wood, iron = mat("cp_bench_wood", "#9a6a3e", 0.7), mat("cp_bench_iron", "#26282c", 0.5)
    for x in (-18.0, 10.0, 34.0):
        S.park_bench(Bn, x, -12.6, 0.0, wood, iron)
    Bn.build()
    for x in (-38.0, -4.0, 24.0, 50.0):
        K.place("lamp", (x, -12.8, 0.05), yaw=0, scale=1.0, occ=True)
    # the tower and the city beyond
    S.tower_block(-26.0, -70.0, w=16.0, d=16.0, h=110.0, yaw=8.0, night=night, name="cp_tower")
    S.tower_block(48.0, -110.0, w=14.0, d=12.0, h=70.0, yaw=-12.0, night=night, color="#b9b2a6", name="cp_tower2")
    S.city_skyline(rng, night, n=90, r=(150, 260), tall_side=-1, name="cp_city")
