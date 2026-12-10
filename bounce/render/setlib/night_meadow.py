"""night_meadow: a wide meadow of tall grass far from town at blue hour or night, dark trees and soft hills, a
full moon, no houses anywhere (saved set; metadata in night_meadow.json). Twilight by default; "night" works too.
Lost, wandering off, following a firefly, a field at night, sleeping under the stars.

Sized for small animals: the grass is 5-9 studs tall (taller than a sitting cat). Around the origin a trampled
patch (radius ~9, out to y 22 toward the camera) has short grass, so a cat at the middle stays visible from the
default camera; tall blades ring it and lean in at the edges of most shots. A path of short grass also runs from
the patch to -y (y 0..-60, x -3..3) for walking away. Dark trees stand at y -45..-70 and on both sides; hills and
the moon (at (120, -380, 120)) sit behind them.
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane


def _blade(B, x, y, h, lean, ang, w, m):
    """One grass blade: a thin tapered quad that leans (lean = tip offset in studs) toward ang."""
    dx, dy = math.cos(ang) * lean, math.sin(ang) * lean
    px, py = -math.sin(ang) * w, math.cos(ang) * w
    B.quad([(x - px, y - py, 0.0), (x + px, y + py, 0.0), (x + dx + px * 0.15, y + dy + py * 0.15, h),
            (x + dx - px * 0.15, y + dy - py * 0.15, h)], m)


def build(rng, lk):
    night = lk.get("name") == "night"
    plane("nm_ground", -900, -900, 900, 900, 0.0, mat("nm_soil", "#1f3a24" if night else "#2c5232", 0.95))
    greens = [mat("nm_g%d" % i, c, 0.8) for i, c in enumerate(
        ("#3f7a3a", "#4c8c42", "#356b33", "#5b9a4a", "#2f5f30"))]
    G = Batch("nm_grass")

    def short(x, y):
        return (math.hypot(x, y) < 9.0 or (abs(x) < 9.0 and 0 < y < 22) or (abs(x) < 3.0 and -60 < y < 0))
    for k in range(26000):
        r = 75.0 * math.sqrt(rng.random())
        a = rng.uniform(0, 2 * math.pi)
        x, y = math.cos(a) * r, math.sin(a) * r
        if short(x, y):
            if rng.random() < 0.55:
                continue
            h = rng.uniform(0.8, 2.2)
        else:
            h = rng.uniform(5.0, 9.0) * (0.75 if r > 50 else 1.0)
        _blade(G, x, y, h, h * rng.uniform(0.1, 0.35), rng.uniform(0, 2 * math.pi), rng.uniform(0.18, 0.3),
               rng.choice(greens))
    G.build()
    T = Batch("nm_trees")
    leaves = [mat("nm_leaf%d" % i, c, 0.85) for i, c in enumerate(("#1f4a2a", "#24563a", "#1a3d27"))]
    trunk = mat("nm_trunk", "#3a2a22", 0.9)
    for (x, y, s) in ((-30, -50, 2.0), (6, -62, 2.4), (40, -48, 2.1), (-62, -20, 2.2), (66, -14, 2.0),
                      (-48, -78, 2.3), (30, -86, 2.2), (-70, 30, 2.0), (72, 34, 2.1), (-18, -96, 2.4)):
        S.leafy_tree(T, x + rng.uniform(-3, 3), y + rng.uniform(-3, 3), s, rng, leaves, trunk)
    for i in range(46):                                          # a dark tree line all round
        a = 2 * math.pi * i / 46
        r = rng.uniform(110, 150)
        S.leafy_tree(T, math.cos(a) * r, math.sin(a) * r, rng.uniform(2.0, 2.8), rng, leaves, trunk)
    T.build()
    H = Batch("nm_hills")
    hm = mat("nm_hill", "#203b36" if night else "#2d4f4a", 0.95)
    for k in range(22):
        a = 2 * math.pi * k / 22
        H.blob((math.cos(a) * 300, math.sin(a) * 300, -10), rng.uniform(70, 120), hm, rng, jitter=0.08, squash=0.4)
    H.build(shadows=False)
    S.moon((120.0, -380.0, 120.0), 24.0)
    L = lk.get("lights", 1.0)                                  # cool moonlight from behind-right + a soft front fill
    import sets_school as K
    K.area_light((30, -40, 40), (40.0, 40.0), 5000.0 * L, "#9fb4ff", rot=(math.radians(-50), 0, 0))
    K.area_light((0, 30, 14), (30.0, 12.0), 1500.0 * L, "#c8d4ff", rot=(math.radians(70), 0, 0))
