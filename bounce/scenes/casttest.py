"""Close-up check of characters with video faces:
    CAST=mia,ben,gary FACE=neutral,happy,angry python bounce/run.py bounce/scenes/casttest.py --fps 24 --sheet-only
One frame per character per face, a chest-up close-up from the front (character by character). SIZE=medium or wide
shows more of the body (outfits).
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C, act as A  # noqa


def build():
    names = os.environ.get("CAST", "red").split(",")
    faces = os.environ.get("FACE", "shock").split(",")
    S = anim.Scene("casttest", duration=len(names) * len(faces) * 4 / 24, set_name=os.environ.get("SET", "park"))
    for i, n in enumerate(names):
        a = S.actor(n, avatar=n, x=i * 14.0, y=0, yaw=0)
        for j, f in enumerate(faces):
            t = (i * len(faces) + j) * 4 / 24      # 4 frames each: render the 3rd (no cut blur)
            A.pose(a, t, "neutral", face=f)
            C.shot(S, t, a, size=os.environ.get("SIZE", "close"), height="chest", az=0, move="hold")
    return S
