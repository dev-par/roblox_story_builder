"""Biscuit check: python bounce/run.py bounce/scenes/cattest.py --fps 24 --sheet-only -> one still per frame.

Frames: the cat running (front, side, low), the cat sitting (front, 3/4), the white console, the teddy, the cat carrying
a prop (homework, skateboard, console) and a kid petting the cat.
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C, act as A  # noqa
import propinfo  # noqa


def build():
    S = anim.Scene("cattest", duration=12 / 24, set_name=os.environ.get("SET", "park"))
    dur = S.duration

    def creature(style, x, y, yaw, scale=1.0, z=0.0):
        keys = [(t / 12.0, x, y, yaw, z, 0.0) for t in range(int(dur * 12) + 2)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=scale, path=keys, style=style))

    def prop(name, x, y, yaw=0.0, z=0.0):
        S.props.append(dict(kind="lib", prop=name, name=name, pos=(x, y, z), yaw=yaw, scale=1.0,
                            size=propinfo.size(name)))

    shots = []
    creature("cat", 0, 0, 0)                                           # running pose, from the front
    shots.append((dict(pos=(0, 0, 1.4), size=(2.2, 3.0, 3.0)), "medium", "chest", 0))
    shots.append((dict(pos=(0, 0, 1.4), size=(2.2, 3.0, 3.0)), "medium", "chest", 90))   # side
    shots.append((dict(pos=(0, 0, 1.4), size=(2.2, 3.0, 3.0)), "medium", "ground", 35))  # low 3/4
    creature("cat:sit", 14, 0, 0)
    shots.append((dict(pos=(14, 0, 1.6), size=(2.2, 2.4, 3.6)), "medium", "chest", 0))
    shots.append((dict(pos=(14, 0, 1.6), size=(2.2, 2.4, 3.6)), "medium", "chest", -40))
    prop("console_tower", 28, 0, 0)
    shots.append((dict(pos=(28, 0, 1.7), size=(2.0, 3.0, 3.4)), "medium", "chest", 25))
    prop("teddy", 36, 0, 0)
    shots.append((dict(pos=(36, 0, 0.9), size=(1.4, 1.0, 1.9)), "medium", "chest", 20))
    # the cat carrying things (offsets in the cat's frame: x right, y forward, z up)
    creature("cat", 46, 0, 0)
    prop("homework", 46, 1.9, 0, 1.3)
    shots.append((dict(pos=(46, 0.8, 1.6), size=(2.2, 3.2, 3.2)), "medium", "chest", 0))
    creature("cat", 60, 0, 0)
    prop("skateboard", 60, -2.2, 0, 0.0)
    shots.append((dict(pos=(60, -1, 1.0), size=(3.0, 6.0, 3.0)), "medium", "chest", 40))
    creature("cat", 74, 0, 0)
    prop("console_tower", 74, -3.2, 0, 0.0)
    shots.append((dict(pos=(74, -1.5, 1.7), size=(3.0, 6.0, 3.4)), "medium", "chest", 40))
    # a kid and the cat side by side, for scale
    kid = S.actor("kid", avatar="red", x=88, y=-2.5, yaw=0)
    creature("cat:sit", 88, 1.2, 0)
    shots.append((dict(pos=(88, -0.5, 2.6), size=(3.0, 4.0, 5.2)), "medium", "chest", 0))

    S.duration = len(shots) / 24
    for i, (subj, size, h, az) in enumerate(shots):
        C.shot(S, i / 24, subj, size=size, height=h, az=az, move="hold")
    return S
