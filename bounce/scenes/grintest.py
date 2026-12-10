"""Grinner (monster) check: python bounce/run.py bounce/scenes/grintest.py --fps 24 --sheet-only -> one still per pose.

Frames: full body front, three-quarter, face close-up, jaw open, the widest grin, leaning down to a kid-sized
box (5 studs, a Roblox kid), arms reaching forward, from below. Each monster stands on its own spot.
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa

STYLE = os.environ.get("GRINNER", "grinner")


def build():
    S = anim.Scene("grintest", duration=12 / 24, set_name=os.environ.get("SET", "baseplate"))
    shots = []

    def mon(x, rig=None, y=0.0, yaw=0.0):
        rig = rig or {}
        keys = [(t / 12.0, x, y, yaw, 0.0, 0.0) for t in range(30)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=1.0, path=keys, style=STYLE, rig=rig))

    mon(0, {})                                                                   # 1 full body
    shots.append((dict(pos=(0, 0, 0), size=(5.0, 3.0, 13.0)), "medium", "chest", 0))
    shots.append((dict(pos=(0, 0, 0), size=(5.0, 3.0, 13.0)), "medium", "chest", -35))   # 2 three-quarter
    shots.append((dict(pos=(0, 0.6, 8.7), size=(3.4, 3.0, 3.4)), "close", 11.3, 0))      # 3 face
    mon(20, y=-20.0, rig={"joints": {"jaw": [[0, -38, 0, 0]], "head": [[0, 8, 0, 0]]}})       # 4 jaw open
    shots.append((dict(pos=(20, -19.4, 8.4), size=(3.4, 3.0, 3.4)), "close", 10.8, 0))
    mon(40, y=-40.0, rig={"scale": {"grin": [[0, 1.12, 1, 1]]}, "joints": {"head": [[0, 8, 0, 6]]}})   # 5 widest grin
    shots.append((dict(pos=(40, -39.4, 8.7), size=(3.4, 3.0, 3.4)), "close", 11.3, 0))
    mon(60, y=-60.0, rig={"joints": {"spine": [[0, -48, 0, 0]], "head": [[0, 30, 0, 0]],                # 6 leaning down to a kid
                        "arm_L": [[0, 30, 0, 0]], "arm_R": [[0, 30, 0, 0]]}})
    S.props.append(dict(kind="box", pos=(60, -54.8, 0), size=(1.6, 1.0, 5.0), color="#2563eb"))
    shots.append((dict(pos=(60, -57.0, 0), size=(6.0, 8.0, 12.0)), "medium", "chest", 70))
    mon(80, y=-80.0, rig={"joints": {"arm_L": [[0, 80, 0, 10]], "arm_R": [[0, 80, 0, -10]], "jaw": [[0, -25, 0, 0]]}})  # 7 reach
    shots.append((dict(pos=(80, -80, 0), size=(6.0, 6.0, 13.0)), "medium", "chest", 80))
    shots.append((dict(pos=(0, 0, 0), size=(5.0, 3.0, 13.0)), "medium", "ground", 10))      # 8 from below
    S.duration = len(shots) / 24
    for i, (subj, size, h, az) in enumerate(shots):
        C.shot(S, i / 24, subj, size=size, height=h, az=az, move="hold")
    return S
