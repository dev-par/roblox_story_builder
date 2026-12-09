"""Glove and pie check: python bounce/run.py bounce/scenes/pietest.py --fps 24 --sheet-only -> one still per frame."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa
import propinfo  # noqa


def build():
    S = anim.Scene("pietest", duration=1.0, set_name=os.environ.get("SET", "baseplate"))
    shots = []
    for i, (name, sc) in enumerate((("glove", 1.0), ("pie", 1.8), ("pie_half", 1.8))):
        x = i * 14
        S.props.append(dict(kind="lib", prop=name, name=name, pos=(x, 0, 0), yaw=0, scale=sc,
                            size=tuple(v * sc for v in propinfo.size(name))))
        sz = tuple(v * sc for v in propinfo.size(name))
        for az, h in ((0, "chest"), (35, "high")):
            shots.append((dict(pos=(x, 0, sz[2] / 2), size=sz), "medium", h, az))
    S.duration = len(shots) / 24
    for i, (subj, size, h, az) in enumerate(shots):
        C.shot(S, i / 24, subj, size=size, height=h, az=az, move="hold")
    return S
