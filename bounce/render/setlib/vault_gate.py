"""vault_gate: the entrance of a high-security vault / super-prison dug into a concrete cliff (saved set; metadata in
vault_gate.json). Grey and cold, by day.

A huge grey concrete wall at y -14 with a round vault doorway (radius 7, centre (0, -14, 7)) rolled open: a thick
stepped ring, a dark tunnel behind it with a faint light deep inside, two black boxes (cameras / speakers) above.
A two-lane road with a dashed centre line runs from the camera (+y) into the tunnel. Guards stand either side of
the door (spots). A glowing sun emblem over the door: env VAULT_SIGN=0 removes it. Use "look": "day" or "dusk".
"""
import math
import os

import sets as S
from sets import Batch, mat, emit_mat, plane


def build(rng, lk):
    plane("vg_ground", -200, -200, 200, 200, 0.0, S.concrete_mat("vg_ground", "#b9bcc2"))
    plane("vg_road", -6, -14, 6, 200, 0.02, S.asphalt_mat("vg_road"))
    B = Batch("vg_wall")
    con = S.concrete_mat("vg_wall", "#a6a9b0")
    B.box((-31.0, -15.0, 20), (48, 2, 40), con)
    B.box((31.0, -15.0, 20), (48, 2, 40), con)
    B.box((0, -15.0, 27.0), (14, 2, 26), con)
    ring = mat("vg_ring", "#8d9099", 0.5)
    for k in range(48):                                         # stepped round door frame (three rings)
        a = 2 * math.pi * k / 48
        for (rr, dy, sz) in ((7.6, -13.6, 1.3), (8.8, -13.9, 1.4), (10.0, -14.2, 1.4)):
            x, z = rr * math.cos(a), 7.0 + rr * math.sin(a)
            if z < 0:
                continue
            B.box((x, dy, z), (sz, 1.2, sz), ring, yaw=0.0)
    dark = mat("vg_tunnel", "#141619", 0.9)
    B.box((0, -30, 7), (14, 30, 14), dark)                       # the tunnel (seen as a dark hole)
    B.box((0, -44, 4), (4, 0.5, 4), emit_mat("vg_far", "#9fb3c8", 1.2))
    for x in (-5.0, 5.0):
        B.box((x, -13.6, 17.5), (2.6, 1.6, 1.8), mat("vg_box", "#1f2227", 0.5))
    line = emit_mat("vg_line", "#f2e5a0", 0.3)
    for y in range(-12, 120, 6):
        B.box((0, y, 0.05), (0.3, 3.0, 0.05), line)
    for x in (-6.2, 6.2):
        B.box((x, 50, 0.05), (0.25, 128, 0.05), mat("vg_edge", "#e5e7eb", 0.5))
    B.build()
    if os.environ.get("VAULT_SIGN", "1") != "0":
        sun = Batch("vg_sun")
        sm = emit_mat("vg_sun", "#ffc83d", 4.0)
        sun.blob((0, -13.4, 22.0), 2.0, sm, rng, jitter=0.02)
        for k in range(9):
            a = math.pi * k / 8
            sun.box((3.4 * math.cos(a), -13.4, 22.0 + 3.4 * math.sin(a)), (0.5, 0.3, 1.8), sm)
        sun.build(shadows=False)
