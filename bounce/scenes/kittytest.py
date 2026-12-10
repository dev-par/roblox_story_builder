"""Acting-cat check: python bounce/run.py bounce/scenes/kittytest.py --fps 24 --sheet-only -> one still per frame.

Frames: one sitting cat per expression (neutral happy meow sad smug shock closed) with its meow dots, then a
standing cat mid-walk (side), a cat looking up, and four coat presets side by side.
"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa

ORANGE = "kitty:sit;fur=#f0902a;dark=#c4631a;eye=#58c46a;collar=#14b8a6;bell"
GREY = "kitty:sit;fur=#7c84a8;dark=#4f5679;belly=#e6e8f2;eye=#2a2340"
WHITE = "kitty:sit;fur=#f2f0ec;dark=#d9d3c8;belly=#ffffff;eye=#22223a;plain"
CALICO = "kitty:sit;fur=#f7efe2;dark=#e08a3c;belly=#ffffff;eye=#3a2a1a"


def build():
    S = anim.Scene("kittytest", duration=12 / 24, set_name=os.environ.get("SET", "park"))
    shots = []

    def cat(style, x, y, yaw, rig, path=None):
        keys = path or [(t / 12.0, x, y, yaw, 0.0, 0.0) for t in range(int(2 * 12) + 2)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=1.0, path=keys, style=style, rig=rig))

    faces = ["neutral", "happy", "meow", "sad", "smug", "shock", "closed"]
    for i, f in enumerate(faces):
        x = i * 12
        cat(ORANGE, x, 0, 0, dict(face=[[0, f]], dots=[[0, 3 - min(3, i // 2)]]))
        shots.append((dict(pos=(x, 0, 2.2), size=(2.0, 2.0, 4.6)), "medium", "chest", 15))
    x = 96                                                      # walking, side view
    cat("kitty:stand;fur=#7c84a8;dark=#4f5679;belly=#e6e8f2;eye=#2a2340", x, 0, 90, dict(face=[[0, "happy"]], dots=[[0, 0]]),
        path=[(t / 24.0, x - t * 0.15, 0, 90, 0.0, 0.0) for t in range(60)])
    shots.append((dict(pos=(x - 0.4, 0, 1.8), size=(3.0, 2.0, 3.4)), "medium", "chest", 90))
    x = 108                                                     # looking up, worried
    cat(GREY, x, 0, 0, dict(face=[[0, "sad"]], head=[[0, 0, 30]], dots=[[0, 0]]))
    shots.append((dict(pos=(x, 0, 2.2), size=(2.0, 2.0, 4.4)), "medium", "chest", 10))
    for j, st in enumerate((ORANGE, GREY, WHITE, CALICO)):     # the coats side by side
        cat(st, 120 + j * 2.4, 0, 0, dict(face=[[0, "neutral"]]))
    shots.append((dict(pos=(123.6, 0, 1.8), size=(10.0, 2.0, 3.6)), "medium", "chest", 0))
    S.duration = len(shots) / 24
    for i, (subj, size, h, az) in enumerate(shots):
        C.shot(S, i / 24, subj, size=size, height=h, az=az, move="hold")
    return S
