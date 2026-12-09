"""Ghost check: python bounce/run.py bounce/scenes/ghosttest.py --fps 24 --sheet-only

An old man stands in the park; a giant pink see-through copy of him rises out of his body and fades in.
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C, act as A  # noqa
import plan_story as P  # noqa


def build():
    S = anim.Scene("ghosttest", duration=2.0, set_name=os.environ.get("SET", "park"))
    old = S.actor("old", avatar="gary", x=0, y=0, yaw=0)
    sp = S.actor("spirit", avatar="gary", x=0, y=0.4, yaw=0)
    sp.ghost = "#ff8fd0"
    sp.ghost_keys = [(0.0, 0.0, 0.0), (0.1, 1.0, 0.8)]
    sp.size_keys = [(0.0, 0.9, 0.0), (0.1, 1.6, 1.2)]
    P.fly_to(sp, 0.1, 2.4, 1.3)
    A.pose(sp, 0.3, "both_arms_up", face="joy")
    C.shot(S, 0.0, old, size="wide", height="chest", az=15, move="push", amount=0.1)
    return S
