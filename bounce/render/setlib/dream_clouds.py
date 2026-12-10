"""dream_clouds: standing on a floor of soft purple clouds under a huge moon (saved set; metadata in dream_clouds.json).

For the start of a dream, a sleeper drifting, a lullaby, a floaty memory. The floor is a flat soft-lilac cloud sheet
at z 0 (actors stand on it); lumpy cloud banks ring the horizon and drift at different heights; a giant pale moon
hangs behind at y -90 (z 40) with a glow, and stars dot a deep purple-blue sky. Looks: "dream" (default).
Look keys: "moon" (false = no moon).
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    L = lk.get("lights", 1.0)
    plane("dc_floor", -300, -300, 300, 300, 0.0, mat("dc_cloudfloor", "#b79be0", 0.95))
    B = Batch("dc_clouds")
    cm = [mat("dc_c%d" % i, c, 0.95) for i, c in enumerate(("#d6c2f5", "#c3a9ee", "#e6d7fa", "#a98be0"))]
    for _ in range(46):                                   # banks round the horizon, none on the stage or camera side
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(45, 150)
        x, y = math.cos(a) * d, math.sin(a) * d - 10
        if y > 12 and abs(x) < 60:
            continue
        B.blob((x, y, rng.uniform(-1, 3)), rng.uniform(6, 14), rng.choice(cm), rng, 0.2, squash=0.55)
    B.build()
    if lk.get("moon", True):
        S.moon((0.0, -130.0, 48.0), r=15.0, glow=2.5)
    st = Batch("dc_stars")
    sm = emit_mat("dc_star", "#ffffff", 7.0)
    for _ in range(90):
        a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.15, 1.2)
        d = 230.0
        st.box((math.cos(a) * d, math.sin(a) * d, 40 + math.sin(e) * 150), (0.6, 0.6, 0.6), sm)
    st.build(shadows=False)
    S.point((0.0, 6.0, 14.0), "#d9c2ff", 400.0 * L, 4.0)
    S.point((0.0, -20.0, 14.0), "#fff0d0", 300.0 * L, 4.0)
