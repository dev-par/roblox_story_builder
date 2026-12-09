"""Check the power/magic effects on any set and colour:
    FX=streaks,ring,arcs,bubble,sparks COLOR=#ff8fd0 SET=park WHO=gary python bounce/run.py bounce/scenes/fxtest.py --fps 24 --sheet-only --out <dir>
Each effect gets its own 1.5 s window (36 frames at 24 fps) on a person standing at the middle, filmed wide from a little above (SIZE=wide|medium|close, HEIGHT=high|chest change it).
Render a few frames per window to see it start, peak and end, e.g. --frames 6-6, 14-14, 26-26 for the first one.
LIGHT=400 adds the coloured light the effects can cast.
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C, act as A  # noqa

WIN = 1.5


def build():
    kinds = os.environ.get("FX", "streaks,ring,arcs,bubble,sparks").split(",")
    col = os.environ.get("COLOR", "#ff8fd0")
    light = float(os.environ.get("LIGHT", "0"))
    S = anim.Scene("fxtest", duration=len(kinds) * WIN, set_name=os.environ.get("SET", "park"))
    a = S.actor("who", avatar=os.environ.get("WHO", "gary"), x=0, y=0, yaw=0)
    for i, k in enumerate(kinds):
        t = i * WIN + 0.1
        A.pose(a, i * WIN, "neutral", face="shock")
        pos = {"streaks": (0, 0, 0), "ring": (0, 0, 0), "sparks": (0, 0, 3.0)}.get(k, (0, 0, 2.6))
        S.effect(t, k, pos=pos, color=col, light=light, dur=1.2)
        C.shot(S, i * WIN, a, size=os.environ.get("SIZE", "wide"), height=os.environ.get("HEIGHT", "high"), az=20, move="hold")
    return S
