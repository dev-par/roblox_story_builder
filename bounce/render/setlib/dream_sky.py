"""dream_sky: a dark grassy hilltop under a deep starry sky with glowing constellation lines (saved set; metadata in
dream_sky.json). For memories, dreams, visions, ghosts and "looking back" moments.

The ground is a gentle dark-green hill (flat around the stage); tall golden grass grows in a band at y -6..-12
behind the stage. Constellation lines (thin glowing white lines joining bright stars) hang in the sky behind the
stage (around y -120). A small red cottage floats in the sky at (0, -24, 16) (bottom; ~10 tall) (env COTTAGE=0 removes it): use a
"frames" box there to frame it. Use "look": "night" (stars) or "dream" (purple glow).
"""
import math
import os

import proplib
import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    plane("ds_ground", -300, -300, 300, 300, 0.0, S.grass_mat("ds_grass"))
    H = Batch("ds_hills")
    hm = mat("ds_hill", "#28592a", 0.95)
    for k in range(10):
        H.blob((rng.uniform(-150, 150), rng.uniform(-200, -80), -4), rng.uniform(30, 60), hm, rng, squash=0.3)
    gold = [mat("ds_gold%d" % i, c, 0.9) for i, c in enumerate(("#b8902f", "#c9a23e", "#9c7a26"))]
    for _ in range(260):                                          # tall golden grass blades behind the stage
        x, y = rng.uniform(-20, 20), rng.uniform(-12, -6)
        H.box((x, y, 0.9), (0.08, 0.08, rng.uniform(1.2, 2.4)), rng.choice(gold),
              yaw=rng.uniform(0, 180))
    H.build()
    L = Batch("ds_lines")
    lm, sm = emit_mat("ds_line", "#cfe0ff", 2.5), emit_mat("ds_bright", "#ffffff", 9.0)
    for c in range(5):                                            # constellations: 4-6 stars joined by lines
        cx, cz = rng.uniform(-90, 90), rng.uniform(40, 120)
        pts = [(cx + rng.uniform(-25, 25), -120.0, cz + rng.uniform(-18, 18)) for _ in range(rng.randint(4, 6))]
        for p in pts:
            L.box(p, (1.2, 0.5, 1.2), sm)
        for a, b in zip(pts, pts[1:]):
            _seg(L, a, b, lm)
    L.build(shadows=False)
    if os.environ.get("COTTAGE", "1") != "0":
        r = proplib.build("cottage")
        r.location = (0.0, -24.0, 16.0)
        r.rotation_euler = (math.radians(-8), 0, math.radians(10))
        r.scale = (1.3, 1.3, 1.3)
    S.point((0.0, 6.0, 10.0), "#c9d6ff", 400.0 * lk.get("lights", 1.0), 3.0)


def _seg(B, a, b, m, w=0.3):
    """A thin line from a to b (both in the plane y = const) built from short boxes."""
    n = max(1, int(math.hypot(b[0] - a[0], b[2] - a[2]) / 0.8))
    for i in range(n):
        u = (i + 0.5) / n
        B.box((a[0] + (b[0] - a[0]) * u, a[1] - 0.3, a[2] + (b[2] - a[2]) * u), (w * 1.6, 0.3, w * 1.6), m)
